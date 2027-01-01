"""FSC-0132: farming rounds in a folder of their own, on another drive too. Drives with a volume name are made up (``sticks``), no thread
runs, every file is a small invented one."""
import dataclasses
import json
import os
import shutil
import sys
import threading
import time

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
        ((v, "Rec") for v, f in where.items() if isinstance(f, str) and os.path.normcase(f) == os.path.normcase(str(path))), ("", str(path))))
    where["asked"] = asked
    monkeypatch.setattr(recroots, "one_drive", lambda a, b: False)
    return where


def _raise(error):
    raise error


def _spot(volume):
    return Spot(volume, "Rec", "")


def _awake(r):
    """The drives answer at once: who asks for the other folders gets them as they are now, no thread runs."""
    real = r.others.seen
    r.others._do = lambda places, then: (r.others._look(places), then and then())
    r.others.seen = lambda: (r.others.look(), real())[1]
    return r


def _recorder(sticks, farming="E", former=(), **cfg):
    said = []
    r = obsrec.Recorder(lambda kind, **d: said.append((kind, d)))
    r.cfg = obsrec.Config(on=True, volume="D", rel="Rec", farming=_spot(farming) if farming else Spot(),
                          former=tuple(map(_spot, former)), **cfg)
    r._look_at_space, r.said = lambda **_k: None, said
    return _awake(r)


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
    r = _recorder(sticks, "D", "DE")
    assert [x.place for x in r.roots()] == ["d|rec", "e|rec"]
    sticks["D"] = None
    assert [x.place for x in _recorder(sticks, "D", "DE").roots()] == ["d|rec", "e|rec"]


# ------------------------------------------------------------------ where they are
def test_each_folder_is_found_whatever_letter_its_drive_has(sticks, tmp_path):
    r = _recorder(sticks, "E", "F")
    assert [(x.folder, x.role) for x in r.roots()] == [(sticks["D"], NORMAL), (sticks["E"], FARMING), (sticks["F"], FORMER)]
    os.makedirs(tmp_path / "G" / "Rec")
    sticks["E"], sticks["F"] = str(tmp_path / "G" / "Rec"), None
    assert [x.folder for x in r.roots()] == [sticks["D"], sticks["E"], None]
    assert r.folder_of("e|rec") == sticks["E"] and r.folder_of("f|rec") is None and r.folder_of("") == r.folder_of("d|rec") == sticks["D"]
    assert r.folder_of("x|rec") is None                                                   # not one of ours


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


def test_a_path_from_before_says_nothing_of_a_drive_that_is_away(tmp_path, monkeypatch):
    """The normal folder was E:\\Rec, now another drive is E: – a folder on that one is not in the normal one."""
    main, farm = str(tmp_path / "Rec"), str(tmp_path / "Rec" / "Farm")
    os.makedirs(farm)
    monkeypatch.setattr(filekey, "volume_of", lambda p: ("NEW", os.path.relpath(p, tmp_path)))
    assert recroots.verdict(recroots.spot(farm), Spot("OLD", "Rec", main)) == ""
    assert recroots.verdict(recroots.spot(farm), Spot("NEW", "Rec", main)) == INSIDE


@pytest.mark.parametrize("new, says", [("Rec", SUB), ("Rec/Sub", AROUND), (".", INSIDE), ("Other", "")])
def test_another_normal_folder_beside_the_one_for_farming_rounds(new, says):
    assert recroots.main_verdict(Spot("V", os.path.normpath(new), ""), Spot("V", "Rec", "")) == says
    assert recroots.main_verdict(Spot("V", new, ""), Spot()) == ""


# ------------------------------------------------------------------ the recordings of all folders
def test_a_recording_knows_its_folder_and_no_index_ever_says_so(sticks):
    r = _recorder(sticks)
    recindex.save_index(sticks["D"], [obsrec.Recording(t=1.0, file="a.mkv"), obsrec.Recording(t=3.0, file="Farming/c.mkv")])
    recindex.save_index(sticks["E"], [obsrec.Recording(t=2.0, file="a.mkv", farming=True)])
    recs = recroots.merged([recroots.load(root) for root in r.roots()])
    assert [(x.t, recroots.place_of(x)) for x in recs] == [(1.0, ""), (2.0, "e|rec"), (3.0, "")]
    assert [recroots.path_of(x, sticks["D"]) for x in recs] == [os.path.join(sticks["D"], "a.mkv"), os.path.join(sticks["E"], "a.mkv"),
                                                                os.path.join(sticks["D"], "Farming", "c.mkv")]
    assert "root" not in dataclasses.asdict(recs[1])
    recindex.save_index(sticks["E"], [recs[1]])
    assert "root" not in json.loads(open(os.path.join(sticks["E"], recindex.INDEX), encoding="utf-8").read())
    assert recroots.path_of(recs[1], None) and recroots.path_of(recs[0], None) is None
    recs[1].file = "../b.mkv"
    assert recroots.path_of(recs[1], sticks["D"]) is None


# ------------------------------------------------------------------ the page, the editor, the scenes
T = 1_790_000_000.0                                                                       # (a time the page takes for plausible)


class _Table:
    """The table of the rounds: what was put in."""

    def __init__(self):
        self.rows, self.marked = {}, []

    def insert(self, _parent, _end, iid, values):
        self.rows[iid] = values

    def delete(self, *_iids):
        self.rows = {}

    def free_iid(self, iid):
        while iid in self.rows:
            iid += "#"
        return iid

    def selection(self):
        return self.marked

    def selection_set(self, iids):
        self.marked = list(iids)

    def exists(self, iid):
        return iid in self.rows

    def get_children(self):
        return list(self.rows)


@pytest.fixture
def page(sticks, tmp_path, monkeypatch):
    """The recordings page without its window (a mock for every widget): D has a normal round and a farming one, E two farming rounds –
    one of them with the name and the start of the normal one."""
    from types import SimpleNamespace as N
    from unittest.mock import MagicMock
    from fogscout.app_recordings import RecordingsTab
    from fogscout.app_scenes import ScenesTab
    from fogscout.app_youtube import YouTubeUpload

    class Page(RecordingsTab, ScenesTab, YouTubeUpload):
        def __getattr__(self, name):
            if name.startswith("__") or name in ("_rec_previews", "_rec_protected", "_mark_job", "_tile_warmer"):
                raise AttributeError(name)
            self.__dict__[name] = MagicMock(name=name)
            return self.__dict__[name]
    app = Page.__new__(Page)
    app.settings = type("Settings", (dict,), {"set": dict.__setitem__})()
    app.settings.update({"rec_on": True, "rec_volume": "D", "rec_rel": "Rec", "rec_folder": sticks["D"],
                         **recroots.chosen({}, _spot("E"))})
    app.recorder = _recorder(sticks)
    post = app.recorder._post
    app.recorder._post = lambda kind, **d: d["then"]() if kind == "asked" else post(kind, **d)
    app.data_dir, app._clip_windows, app._yt_queued, app._yt_up, app._yt_coming = str(tmp_path / "data"), [], set(), set(), ()
    app._obs_state = None
    app._rec_maps = app._rec_killers = app._clip_killers = []
    app.rec_table, app._joined = _Table(), lambda: N(rounds=[], off={})
    app.said = []
    app._log = lambda text, _kind="": app.said.append(text)
    app.hint = lambda: app.rec_hint_var.set.call_args[0][0]
    for name, value in (("_rec_filters", lambda: ("all", None, None, None)), ("_farming_hidden", lambda: False), ("_rec_role", lambda *_a: "–"),
                        ("_sort_key", lambda _v: "old"), ("_clips_render", lambda *_a: None), ("_shots_look", lambda **_k: None),
                        ("_rec_tiles_sync", lambda: None), ("_rec_buttons", lambda: None), ("_scenes_look", lambda: None),
                        ("_rec_empty_shown", lambda *_a: None), ("_yt_ready", lambda: True), ("_yt_linking", lambda _rel, _at="": False)):
        setattr(Page, name, staticmethod(value))
    for folder, name, fill in (("D", "a.mkv", b"D"), ("D", "Farming/f.mkv", b"F"), ("E", "a.mkv", b"E"), ("E", "e.mkv", b"e")):
        _file(os.path.join(sticks[folder], *name.split("/")), 100, fill)
    recindex.save_index(sticks["D"], [obsrec.Recording(t=T, file="a.mkv", end=T + 60, size=100),
                                      obsrec.Recording(t=T + 100, file="Farming/f.mkv", end=T + 160, size=100, farming=True)])
    recindex.save_index(sticks["E"], [obsrec.Recording(t=T, file="a.mkv", end=T + 60, size=100, farming=True),
                                      obsrec.Recording(t=T + 200, file="e.mkv", end=T + 260, size=100, farming=True)])
    app.row = lambda place, name: next(r for r in app._rec_rows.values() if (recroots.place_of(r), r.file) == (place, name))
    app.mark = lambda place, name: app.rec_table.selection_set([i for i, r in app._rec_rows.items() if r is app.row(place, name)])
    return app


def _paths(sticks, *names):
    return [os.path.join(sticks[v], *n.split("/")) for v, n in names]


def test_the_list_and_the_tiles_show_the_rounds_of_every_folder(page, sticks):
    page._rec_render()
    assert sorted(p for p, *_rest in page._rec_tiles) == sorted(_paths(sticks, ("D", "a.mkv"), ("E", "a.mkv"), ("D", "Farming/f.mkv"), ("E", "e.mkv")))
    assert len(page.rec_table.rows) == 4 and all("fehlt" not in v for v in page.rec_table.rows.values())
    assert page.hint() == "" and page.rec_summary_var.set.call_args[0][0].startswith("4 Aufnahmen")


@pytest.mark.parametrize("choice", ["another", "none", "again"])
def test_another_choice_leaves_the_rounds_in_the_list(page, sticks, choice):
    """The folder before stays one of the page, nothing is moved."""
    before = {p: open(p, "rb").read() for v in "DE" for p in [os.path.join(b, n) for b, _d, ns in os.walk(sticks[v]) for n in ns]}
    page.settings.update(recroots.chosen(page.settings, _spot("F") if choice != "none" else None))
    if choice == "again":
        page.settings.update(recroots.chosen(page.settings, _spot("E")))
    page.recorder.cfg = dataclasses.replace(page.recorder.cfg, farming=recroots.farming(page.settings), former=recroots.former(page.settings))
    page._rec_render()
    assert len(page._rec_rows) == 4 and page._rec_path(page.row("e|rec", "e.mkv")) == os.path.join(sticks["E"], "e.mkv")
    assert page.row("e|rec", "e.mkv").root.role == (FARMING if choice == "again" else FORMER)
    assert before == {p: open(p, "rb").read() for p in before} and os.listdir(sticks["F"]) == []


def test_with_the_drive_away_the_page_says_so_and_no_entry_is_lost(page, sticks):
    page._rec_render()
    there, index = sticks["E"], open(os.path.join(sticks["E"], recindex.INDEX), "rb").read()
    sticks["E"] = None
    page._rec_render()
    assert {r.file for r in page._rec_rows.values()} == {"a.mkv", "Farming/f.mkv"} and page.hint() == "Farming-Laufwerk nicht angeschlossen."
    sticks["E"] = there
    page._rec_render()
    assert len(page._rec_rows) == 4 and page.hint() == "" and open(os.path.join(there, recindex.INDEX), "rb").read() == index


def test_with_the_normal_drive_away_the_farming_rounds_are_listed(page, sticks):
    sticks["D"] = None
    page._rec_render()
    assert [r.file for r in page._rec_rows.values()] == ["a.mkv", "e.mkv"]
    assert page._recording_for(T + 200) == os.path.join(sticks["E"], "e.mkv")


def test_the_index_is_read_again_only_where_it_changed(page, sticks, monkeypatch):
    read, real = [], recindex.load_index
    for where in (recroots, obsrec):
        monkeypatch.setattr(where, "load_index", lambda folder, *a: read.append(folder) or real(folder, *a))
    for _ in range(3):
        page._rec_index(sticks["D"])
    assert sorted(read) == [sticks["D"], sticks["E"]]
    recindex.save_index(sticks["E"], [obsrec.Recording(t=T + 300, file="e.mkv", farming=True, label="Coal Tower")])
    recs, by_t = page._rec_index(sticks["D"])
    assert read[2:] == [sticks["E"]] and [r.t for r in recs] == [T, T + 100, T + 300] == list(by_t)


def test_a_rounds_recording_is_found_and_played_where_it_is(page, sticks, monkeypatch):
    assert page._recording_for(T + 200) == os.path.join(sticks["E"], "e.mkv")
    opened = []
    page._open = opened.append
    page._rec_render()
    for place in ("", "e|rec"):
        page.mark(place, "a.mkv")
        page._rec_play()
    assert opened == _paths(sticks, ("D", "a.mkv"), ("E", "a.mkv"))
    assert page._rec_key(page.row("", "a.mkv")) != page._rec_key(page.row("e|rec", "a.mkv"))      # the preview is made anew


def test_the_editors_library_has_them_and_opens_the_one_meant(page, sticks, monkeypatch):
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    items = page._media_items()
    assert [i.path for i in items] == _paths(sticks, ("D", "a.mkv"), ("E", "a.mkv"), ("D", "Farming/f.mkv"), ("E", "e.mkv"))
    made = []
    page._clip_window = lambda r, path, **k: made.append((recroots.place_of(r), path))
    page._editor_for = page._editor_show = lambda *_a: None
    for i in items[:2]:
        page._editor_open(i)
    assert made == [("", items[0].path), ("e|rec", items[1].path)]


def test_clips_of_a_round_elsewhere_go_into_the_normal_folder(page, sticks, monkeypatch):
    made = []
    fake = type(sys)("fogscout.qt_editor")
    fake.EditorWindow = lambda path, marks, clips, **k: made.append((path, clips)) or (_ for _ in ()).throw(KeyboardInterrupt)
    monkeypatch.setitem(sys.modules, "fogscout.qt_editor", fake)
    page.settings.update(clip_censor_boxes=[], clip_censor_formats={})
    page._rec_render()
    r = page.row("e|rec", "e.mkv")
    with pytest.raises(KeyboardInterrupt):
        page._clip_window(r, page._rec_path(r))
    assert made == [(os.path.join(sticks["E"], "e.mkv"), os.path.join(sticks["D"], "Clips"))]


def test_what_is_known_of_the_sound_is_that_of_this_file(page, sticks):
    for v, tracks in (("D", 3), ("E", 7)):
        recs = recindex.load_index(sticks[v])
        recs[0].extra["tracks"] = tracks
        recindex.save_index(sticks[v], recs)
    assert [page._sound_known(p) for p in _paths(sticks, ("D", "a.mkv"), ("E", "a.mkv"))] == [("round", 3), ("round", 7)]
    sticks["D"] = None
    assert page._sound_known(os.path.join(sticks["E"], "a.mkv")) == ("round", 7)


def test_the_scenes_are_looked_for_beside_the_recording(page, sticks):
    from fogscout import moments, scenes
    asked = []

    class Library:
        def events(self, path):
            asked.append(path)
            return ["x"]
    recs = page._rec_index(sticks["D"])[0]
    for r in recs:
        r.events = r.file + moments.EVENTS_SUFFIX
    found = scenes.find
    try:
        scenes.find = lambda *_a: [(1.0, 2.0, 1)]
        os.remove(os.path.join(sticks["D"], "a.mkv"))
        hits, known, unknown = scenes.search(sticks["D"], page._scene_recs(recs), "any", 1, 0, Library())
    finally:
        scenes.find = found
    assert [(s.rec.t, s.rec.root.place if s.rec.root else "") for s in hits] == [(T + 200, "e|rec"), (T + 100, ""), (T, "e|rec")]
    assert (known, unknown) == (4, 0) and {os.path.dirname(p) for p in asked} == {sticks["D"], sticks["E"], os.path.join(sticks["D"], "Farming")}


def test_an_upload_is_of_one_folder_in_the_list_too(page):
    """Two recordings of one name: the marks, the button and the menu go by the folder."""
    page._rec_render()
    mine, other = page.row("", "a.mkv"), page.row("e|rec", "a.mkv")
    assert page._rec_uploadable(mine) and page._rec_uploadable(other)
    page._yt_queued = {("e|rec", "a.mkv")}
    page._rec_render()
    mine, other = page.row("", "a.mkv"), page.row("e|rec", "a.mkv")
    assert page._rec_uploadable(mine) and not page._rec_uploadable(other)
    assert [page._yt_mark(r.file, "", recroots.place_of(r)) for r in (mine, other)] == ["", "…"]
    assert [page._tile_note(r.file, at=recroots.place_of(r)) for r in (mine, other)] == ["", "wartet auf YouTube"]
    assert [page._yt_menu(r.file, "", True, False, recroots.place_of(r))[0][0] for r in (mine, other)] == ["youtube", "yt_cancel"]
    page._yt_queued, page._yt_coming = {"a.mkv"}, {("e|rec", "e.mkv")}
    assert not page._rec_uploadable(mine) and page._rec_uploadable(other)
    page.recorder._protected = None
    type(page)._rec_protect(page)
    _work(page.recorder)
    assert page.recorder._protected == {("", "a.mkv"), ("e|rec", "e.mkv")}


def test_what_is_asked_for_an_upload_is_asked_of_its_folder(page):
    """The button, „Erneut“ and „Aus der Warteschlange nehmen“, for a recording whose name is in the normal folder too."""
    page._rec_render()
    page.mark("e|rec", "a.mkv")
    done = []
    for name in ("_yt_enqueue", "_yt_ask_round", "_yt_ask_again", "_yt_dequeue"):
        page.__dict__[name] = lambda *a, _n=name, **k: done.append((_n, a[1] if _n == "_yt_enqueue" else a[0], k.get("at", a[-1])))
    page._yt_round_text = lambda *_a: ""
    page._rec_youtube()
    page._yt_round_text = lambda *_a: "covered"
    page._rec_youtube()
    page.row("e|rec", "a.mkv").yt = "v"
    page._rec_youtube_again()
    page._rec_menu_act("yt_cancel")
    assert done == [(n, "a.mkv", "e|rec") for n in ("_yt_enqueue", "_yt_ask_round", "_yt_ask_again", "_yt_dequeue")]


def test_a_new_link_is_shown_at_once_at_its_own_row(page):
    page._rec_render()
    page._rec_changed({"what": "link", "file": "a.mkv", "item": "round", "id": "v", "here": False, "place": "e|rec"})
    assert (page.row("", "a.mkv").yt, page.row("e|rec", "a.mkv").yt) == ("", "v")
    page._rec_changed({"what": "link", "file": "a.mkv", "item": "round", "id": "w"})
    assert (page.row("", "a.mkv").yt, page.row("e|rec", "a.mkv").yt) == ("w", "v")
    page._rec_changed({"what": "link", "file": "a.mkv", "item": "round", "id": "x", "here": False})       # of a folder nobody shows
    assert (page.row("", "a.mkv").yt, page.row("e|rec", "a.mkv").yt) == ("w", "v")


# ------------------------------------------------------------------ montages
def _montage_of(paths, **changed):
    from fogscout import filehash
    items = [{"size": os.path.getsize(p), "qfp": filehash.qfp(p), **changed} for p in paths]
    return {"sources": list(paths), "source": {"kind": "montage", "items": items}}


def test_a_montage_finds_a_recording_that_went_to_the_other_folder(page, sticks, tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    old = os.path.join(sticks["D"], "e.mkv")
    _file(old, 100, b"e")
    data = _montage_of([old, os.path.join(sticks["D"], "a.mkv")])
    os.remove(old)
    file = tmp_path / "m.json"
    file.write_text(json.dumps(data), encoding="utf-8")
    made = []
    page._montage_window = page._editor_show = lambda *_a: None
    page._clip_window = lambda _r, path, **k: made.append((path, k["montage_moved"], k["others"]))
    page._montage_open(str(file))
    now = os.path.join(sticks["E"], "e.mkv")
    assert made == [(now, {old: now}, [os.path.join(sticks["D"], "a.mkv")])]
    os.remove(now)
    page._montage_open(str(file))
    assert len(made) == 1 and "e.mkv" in page.said[-1]


@pytest.mark.parametrize("changed", [{"size": 99}, {"qfp": "0" * 64}, {"qfp": None}, {"size": 0}])
def test_a_montage_takes_no_other_file_of_that_name(page, sticks, changed):
    old = os.path.join(sticks["D"], "e.mkv")
    now = os.path.join(sticks["E"], "e.mkv")
    recs = page._rec_index(sticks["D"])[0]
    same = _montage_of([now])["source"]
    assert recroots.moved([old], same, recs, sticks["D"]) == {old: now}
    assert recroots.moved([old], _montage_of([now], **changed)["source"], recs, sticks["D"]) == {}
    assert recroots.moved([old], {"items": None}, recs, sticks["D"]) == recroots.moved([old], None, recs, sticks["D"]) == {}
    assert recroots.moved([os.path.join(sticks["D"], "a.mkv")], _montage_of([os.path.join(sticks["E"], "a.mkv")])["source"], recs, sticks["D"]) == {}


# ------------------------------------------------------------------ the commands
def _work(r):
    while not r.cmds.empty():
        r._command(*r.cmds.get())


def _index(folder):
    return {r.file: r for r in recindex.load_index(folder)}


def _bytes(sticks, volume, name=recindex.INDEX):
    with open(os.path.join(sticks[volume], name), "rb") as fh:
        return fh.read()


def test_several_marked_in_two_folders_go_with_one_yes(page, sticks):
    """Each from its own folder, after the other drive was asked too."""
    asks = []
    page._ask = lambda _title, text, *_a, **_k: asks.append(text) or True
    page.recorder.protect(())
    page._rec_render()
    page.rec_table.selection_set([i for i, r in page._rec_rows.items() if r.t == T])
    page._rec_delete()
    _work(page.recorder)
    assert len(asks) == 1 and asks[0].count("a.mkv") == 2
    assert not any(r.t == T for v in "DE" for r in _index(sticks[v]).values())
    assert not any(os.path.exists(os.path.join(sticks[v], "a.mkv")) for v in "DE")


@pytest.mark.parametrize("place, mine, other", [("", "D", "E"), ("e|rec", "E", "D")])
def test_keep_delete_and_farming_mean_the_row_that_is_marked(page, sticks, place, mine, other):
    """Two rounds with one name and one start, each in its own folder."""
    page._ask = lambda *_a, **_k: True
    page.recorder.protect(())
    before = _bytes(sticks, other)
    page._rec_render()
    page.mark(place, "a.mkv")
    page._rec_keep()
    page.recorder.set_farming(T, not place, "a.mkv", **recroots.which(page.row(place, "a.mkv")))
    _work(page.recorder)
    entry = next(r for r in _index(sticks[mine]).values() if r.t == T)
    assert entry.keep and entry.farming is not bool(place) and _bytes(sticks, other) == before
    page._rec_render()
    page.rec_table.selection_set([i for i, r in page._rec_rows.items() if r.t == T and recroots.place_of(r) == place])
    page._rec_delete()
    for then in [d["then"] for k, d in page.recorder.said if k == "asked"]:               # (its drive is awake)
        then()
    _work(page.recorder)
    assert T not in {r.t for r in _index(sticks[mine]).values()} and not os.path.exists(os.path.join(sticks[mine], *entry.file.split("/")))
    assert _bytes(sticks, other) == before and os.path.exists(os.path.join(sticks[other], "a.mkv"))


def test_the_yes_counts_for_the_drive_it_was_given_for(page, sticks, tmp_path):
    """Another drive answers for the folder between the question and the click: nothing goes."""
    r = page.recorder
    r.protect(())
    meant = r.meant("a.mkv", "e|rec")
    other = tmp_path / "X" / "Rec"
    _file(str(other / "a.mkv"), 100, b"X")
    os.utime(other / "a.mkv", (1, 1))
    recindex.save_index(str(other), [obsrec.Recording(t=T, file="a.mkv", farming=True)])
    sticks["E"] = str(other)
    r.delete(T, "a.mkv", meant, "e|rec")
    _work(r)
    assert os.path.exists(other / "a.mkv") and [k for k, _d in r.said].count("changed") == 0


def test_with_the_drive_away_a_command_says_so_and_touches_nothing(page, sticks):
    r = page.recorder
    r.protect(())
    before, meant = _bytes(sticks, "D"), r.meant("a.mkv", "e|rec")
    there, sticks["E"] = sticks["E"], None
    r.set_keep(T, True, "a.mkv", "e|rec")
    r.delete(T, "a.mkv", meant, "e|rec")
    r.set_farming(T, False, "a.mkv", "e|rec")
    r.adopt([("x.mkv", "e|rec")])
    _work(r)
    said = [d for _k, d in r.said if d.get("text") == "Farming-Laufwerk nicht angeschlossen." and "ok" in d]
    assert len(said) == 3 and _bytes(sticks, "D") == before and len(_index(there)) == 2 and os.path.exists(os.path.join(there, "a.mkv"))


def test_a_recording_open_in_an_editor_is_not_deleted_there_either(page, sticks):
    r = page.recorder
    r.roots()
    for names, stays in (({os.path.join(sticks["E"], "a.mkv")}, True), ({os.path.join(sticks["D"], "a.mkv")}, False)):
        r.protect(names)
        r.delete(T, "a.mkv", r.meant("a.mkv", "e|rec"), "e|rec")
        _work(r)
        assert os.path.exists(os.path.join(sticks["E"], "a.mkv")) is stays


def test_it_is_still_open_when_its_drive_has_another_letter(page, sticks, tmp_path):
    r = page.recorder
    r.roots()
    r.protect({os.path.join(sticks["E"], "a.mkv")})
    os.rename(sticks["E"], tmp_path / "G")
    sticks["E"] = str(tmp_path / "G")
    r.delete(T, "a.mkv", r.meant("a.mkv", "e|rec"), "e|rec")
    _work(r)
    assert os.path.exists(tmp_path / "G" / "a.mkv") and len(_index(str(tmp_path / "G"))) == 2


def test_a_round_of_another_folder_is_marked_where_it_is(page, sticks):
    r = page.recorder
    r.protect(())
    for on in (False, True):
        r.set_farming(T + 200, on, "e.mkv", "e|rec")
        _work(r)
        assert _index(sticks["E"])["e.mkv"].farming is on and sorted(os.listdir(sticks["E"])) == ["a.mkv", "e.mkv", recindex.INDEX]


def test_the_statistics_reach_the_round_in_whichever_folder(page, sticks):
    """They know its start only."""
    r = page.recorder
    r.protect(())
    r.set_farming(T + 200, False)
    r.set_farming(T + 100, False)
    r.set_farming(T + 999, True)
    _work(r)
    assert not _index(sticks["E"])["e.mkv"].farming and os.path.exists(os.path.join(sticks["E"], "e.mkv"))
    assert not _index(sticks["D"])["f.mkv"].farming                                       # out of the subfolder, as ever


def test_videos_without_an_entry_are_taken_into_the_index_of_their_folder(page, sticks, monkeypatch):
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: None)
    r, old = page.recorder, __import__("time").time() - 3600
    for v, name in (("D", "new.mkv"), ("E", "new.mkv"), ("E", "more.mkv")):
        os.utime(_file(os.path.join(sticks[v], name), 50), (old, old))
    r.find_unindexed()
    _work(r)
    files = [d for k, d in r.said if k == "unindexed"][-1]["files"]
    assert sorted((f[0], f[3] if len(f) > 3 else "") for f in files) == [("more.mkv", "e|rec"), ("new.mkv", ""), ("new.mkv", "e|rec")]
    page._ask = lambda *_a, **_k: True
    page._rec_unindexed({"files": files, "folder": sticks["D"], "busy": False})
    _work(r)
    assert set(_index(sticks["D"])) == {"a.mkv", "Farming/f.mkv", "new.mkv"} and not _index(sticks["D"])["new.mkv"].farming
    mine = _index(sticks["E"])
    assert set(mine) == {"a.mkv", "e.mkv", "new.mkv", "more.mkv"} and mine["new.mkv"].farming and mine["new.mkv"].extra["adopted"]
    assert [d["n"] for k, d in r.said if k == "changed" and d["what"] == "adopt"] == [3]


# ------------------------------------------------------------------ a drive that sleeps
@pytest.fixture
def asleep(page, sticks, monkeypatch):
    """The real thread, and a drive E that answers only once ``asleep`` is set."""
    gate, find = threading.Event(), obsrec.find_folder
    monkeypatch.setattr(obsrec, "find_folder", lambda volume, *a: (volume == "E" and gate.wait(30), find(volume, *a))[1])
    r = page.recorder
    r.others = recroots.Others(r._spots, r._find_spot, r.folder, lambda: r.cmds.put(("others", None)))
    r.protect(())
    yield gate
    gate.set()


def _until(done, s=10.0):
    end = time.monotonic() + s
    while not done() and time.monotonic() < end:
        time.sleep(0.01)
    return done()


def test_neither_the_window_nor_a_round_waits_for_a_drive_that_sleeps(page, sticks, asleep, monkeypatch):
    from fogscout import overview
    r = page.recorder
    r._look_at_space = obsrec.Recorder._look_at_space.__get__(r)
    r.cfg = dataclasses.replace(r.cfg, limit_gb=1, farming_days=99999)
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: shutil._ntuple_diskusage(10 ** 12, 0, 10 ** 12))
    t = time.monotonic()
    r._look_others()                                                                    # asks for it, from its own thread
    page._rec_render()
    assert page._recording_for(T) and page._recording_for(T + 200) is None and len(page._rec_rows) == 2 and page.hint() == ""
    r._prune(sticks["D"], recindex.load_index(sticks["D"]), 1, "a.mkv")                 # the end of a round
    r._expire_farming(force=True)
    r._look_at_space(force=True)
    assert "2 Runden" in overview.recordings(page).sub and len(r.roots()) == 2
    r.delete(T, "a.mkv", None, "e|rec")                                                 # the command waits, not who gives it
    _work(r)
    r._look_others()
    assert time.monotonic() - t < 5 and len(os.listdir(sticks["E"])) == 3
    asleep.set()
    assert _until(lambda: (_work(r), not os.path.exists(os.path.join(sticks["E"], "a.mkv")))[1])
    assert _until(lambda: (_work(r), page._recording_for(T + 200))[1])
    assert _until(lambda: (_work(r), r._look_at_space(force=True), "3 Runden" in overview.recordings(page).sub)[2])


def test_no_file_there_is_asked_for_to_show_the_list(page, sticks, monkeypatch):
    """Known since the last look, asleep again: neither the list nor the overview touches it."""
    others = page.recorder.others
    others.look()
    os.remove(os.path.join(sticks["E"], "e.mkv"))
    asked, real = [], os.stat
    with monkeypatch.context() as m:
        m.setattr(others, "seen", lambda _s=recroots.Others.seen(others): _s)
        for name in ("exists", "isfile"):
            m.setattr(os.path, name, lambda p, _f=getattr(os.path, name): asked.append(str(p)) or _f(p))
        m.setattr(os, "stat", lambda p, *a, **k: asked.append(str(p)) or real(p, *a, **k))
        page._rec_render()
        page._media_items()
        assert page._recording_for(T + 200) and asked and not [p for p in asked if p.startswith(sticks["E"])]
    assert page._recording_for(T + 200) is None
    page._rec_render()
    assert [("fehlt" in page.rec_table.rows[i], r.file) for i, r in page._rec_rows.items() if recroots.place_of(r)] == [(False, "a.mkv"), (True, "e.mkv")]


def test_the_window_hears_of_it_and_the_recorder_of_a_round(page):
    import inspect
    from fogscout import app, app_settings
    page._rec_dirty = False
    app_settings.SettingsTab._rec_event(page, "others", {})
    assert page._rec_dirty
    page.recorder.others._told()
    _work(page.recorder)
    assert page.recorder.said[-1] == ("others", {"empty": []})
    assert "self.recorder.in_round = lambda: self._hist is not None" in inspect.getsource(app.App)


@pytest.mark.parametrize("comes", [True, False])
@pytest.mark.parametrize("what", ["upload", "covered", "again", "delete"])
def test_a_click_on_a_round_there_does_not_wait_for_its_drive(page, sticks, asleep, monkeypatch, what, comes):
    """The overlay stands on the same thread as the window."""
    from fogscout import app_settings
    r = page.recorder
    page._rec_render()
    r.others._seen["e|rec"] = seen = recroots.Seen(recroots.Root(sticks["E"], "e|rec", FARMING), looked=True)       # it was there last
    for rec in (recs := recroots.load(seen.root)):
        rec.yt = "v" if what == "again" else ""
    page._rec_rows, page._rec_selected = {str(k): rec for k, rec in enumerate(recs)}, lambda: recs[0]
    asked, queued = [], []
    page._ask = lambda title, _text, yes, **_k: asked.append((title, yes))
    page._yt_round_text = lambda *_a: "text" if what == "covered" else ""
    page._joined, page.youtube.twin = lambda: type("J", (), {"rounds": []}), lambda *_a: False
    page._who_played, page._yt_who, page._yt_hides = (lambda *_a: ("", "")), (lambda *_a: ""), lambda: False
    page.youtube.add = queued.append
    t = time.monotonic()
    page._rec_delete() if what == "delete" else page._rec_youtube_again() if what == "again" else page._rec_youtube()
    assert time.monotonic() - t < 1 and not asked and not queued
    inform = []
    page._inform, page._yt_not_queued = lambda *a: inform.append(a), lambda *a, **k: inform.append(a)

    def pump():
        _work(r)
        while r.said:
            kind, d = r.said.pop(0)
            if kind == "asked":
                app_settings.SettingsTab._rec_event(page, kind, d)
            elif kind == "warn":
                inform.append(d["text"])
        while asked and asked[-1][1]:
            title, yes = asked.pop()
            asked.append((title, None))
            page._ask = lambda *_a, **_k: True                                           # (deleting asks by its answer)
            yes()
            page._ask = lambda title, _text, yes, **_k: asked.append((title, yes))
        return queued or not os.path.exists(os.path.join(sticks["E"], "a.mkv")) or inform
    if comes:
        asleep.set()
        assert _until(pump) and inform == []
        assert (what == "delete") != os.path.exists(os.path.join(sticks["E"], "a.mkv")) and os.path.exists(os.path.join(sticks["D"], "a.mkv"))
        assert [(j.rel, j.folder, j.ident.split("-")[0]) for j in queued] == ([] if what == "delete" else [("a.mkv", "e|rec", "100")])
        assert len(asked) == (what != "upload")
    else:
        monkeypatch.setattr(recroots, "HANGS_S", 0.0)
        r.others.give_up()
        pump()
        assert inform == ["Farming-Laufwerk nicht angeschlossen."] and not queued and not asked


def test_a_drive_that_never_answers_counts_as_away(page, sticks, asleep, monkeypatch):
    r = page.recorder
    r.delete(T, "a.mkv", None, "e|rec")
    r.find_unindexed()
    r.others.give_up()
    assert r.cmds.empty()
    monkeypatch.setattr(recroots, "HANGS_S", 0.0)
    r.in_round = lambda: True                                                           # also then
    r._look_others()
    r.in_round = lambda: False
    _work(r)
    assert [d["text"] for k, d in r.said if k == "warn"] == ["Farming-Laufwerk nicht angeschlossen."] and [k for k, _d in r.said].count("unindexed") == 1
    page._rec_render()
    assert page.hint() == "Farming-Laufwerk nicht angeschlossen." and os.path.exists(os.path.join(sticks["E"], "a.mkv"))
    asleep.set()
    r.others.look()
    assert _until(lambda: len(page._rec_index(sticks["D"])[0]) == 4)


def test_the_other_folders_are_looked_at_when_a_drive_comes_and_never_in_a_round(sticks, monkeypatch):
    now, drives, looks = [100.0], [4], []
    monkeypatch.setattr(obsrec.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(obsrec.sys, "platform", "win32")
    monkeypatch.setattr(obsrec, "_kernel32", lambda: type("K", (), {"GetLogicalDrives": staticmethod(lambda: drives[0])}))
    r = _recorder(sticks)
    r.others.look = lambda: looks.append(now[0])
    r.in_round = lambda: True
    r._look_others()
    assert looks == []
    r.in_round = lambda: False
    r.active = {"t": 1.0}
    r._look_others()
    assert looks == []
    r.active = None
    for _ in range(3):
        r._look_others()
    assert looks == [100.0]
    now[0], drives[0] = 200.0, 12
    r._look_others()
    r._look_others()
    now[0] += obsrec.FARMING_CHECK_S
    r._look_others()
    assert looks == [100.0, 200.0, 200.0 + obsrec.FARMING_CHECK_S]
    none = _recorder(sticks, farming="")
    none.others.look = lambda: looks.append("none")
    none._look_others()
    assert "none" not in looks


# ------------------------------------------------------------------ room, by drive
GB = 1024 ** 3


@pytest.fixture
def room(sticks, monkeypatch):
    """``room(D=…, E=…, shared=…)``: the bytes free on each drive; three rounds in each folder, the sizes made up (1 GB each)."""
    free, gone = {}, []

    def usage(path):
        v = "D" if free["shared"] else next(v for v in "DEF" if os.path.normcase(str(path)).startswith(os.path.normcase(sticks[v])))
        return shutil._ntuple_diskusage(1000 * GB, 0, free[v])
    size, delete = os.path.getsize, obsrec.fsops.delete_inside

    def deleted(folder, path):
        delete(folder, path)
        gone.append(next(v for v in "DEF" if folder == sticks[v]) + "/" + os.path.basename(path))
        free["D" if free["shared"] else gone[-1][0]] += GB
    monkeypatch.setattr(shutil, "disk_usage", usage)
    monkeypatch.setattr(os.path, "getsize", lambda p: GB if str(p).endswith(".mkv") else size(p))
    monkeypatch.setattr(obsrec.fsops, "delete_inside", deleted)
    monkeypatch.setattr(recroots, "one_drive", lambda a, b: free["shared"])
    for v in "DEF":
        recs = [obsrec.Recording(t=T + k, file=f"{v}{k}.mkv", end=T + k + 900, size=GB, farming=v != "D") for k in range(3)]
        for r in recs:
            _file(os.path.join(sticks[v], r.file))
        recindex.save_index(sticks[v], recs)

    def make(D=500 * GB, E=500 * GB, F=500 * GB, shared=False, former="", **cfg):
        free.update(D=D, E=E, F=F, shared=shared)
        r = _recorder(sticks, former=former, **{"farming_days": 0, **cfg})
        r.protect(())
        return r

    def filed(r):
        """A round is filed in the normal folder, then nothing runs for a while."""
        left, _gone = r._prune(sticks["D"], recindex.load_index(sticks["D"]), int(r.cfg.limit_gb) * GB, "D2.mkv")
        recindex.save_index(sticks["D"], left)
        r._others_t = None
        r._look_others()
        _work(r)
        return sorted(gone)
    make.filed, make.gone = filed, gone
    return make


@pytest.mark.parametrize("full, goes", [("D", ["D/D0.mkv", "D/D1.mkv"]), ("E", ["E/E0.mkv", "E/E1.mkv"]), ("", [])])
def test_a_full_drive_takes_nothing_from_the_other_one(room, sticks, full, goes):
    r = room(**{full: 8 * GB} if full else {})
    assert room.filed(r) == goes
    for v in "DE":
        assert list(_index(sticks[v])) == [f"{v}{k}.mkv" for k in range(3) if f"{v}/{v}{k}.mkv" not in goes]


def test_the_limit_counts_for_each_drive(room):
    assert room.filed(room(limit_gb=2)) == ["D/D0.mkv", "E/E0.mkv"]


@pytest.mark.parametrize("limit, goes", [(5, ["E/E0.mkv"]), (4, ["E/E0.mkv", "E/E1.mkv"]), (2, ["D/D0.mkv", "E/E0.mkv", "E/E1.mkv", "E/E2.mkv"]),
                                         (3, ["E/E0.mkv", "E/E1.mkv", "E/E2.mkv"]), (0, [])])
def test_on_one_drive_both_folders_share_the_limit_and_farming_rounds_go_first(room, limit, goes):
    assert room.filed(room(shared=True, limit_gb=limit)) == goes


def test_kept_farming_rounds_that_fill_the_limit_do_not_lift_it(room, sticks):
    recs = recindex.load_index(sticks["E"])
    for r in recs:
        r.keep = True
    recindex.save_index(sticks["E"], recs)
    assert room.filed(room(shared=True, limit_gb=3)) == ["D/D0.mkv", "D/D1.mkv"]


def test_on_one_drive_the_free_space_is_made_once(room):
    assert room.filed(room(shared=True, D=8 * GB)) == ["E/E0.mkv", "E/E1.mkv"]


def test_farming_days_count_there_and_not_in_a_former_folder(room, monkeypatch):
    monkeypatch.setattr(obsrec.time, "time", lambda: T + 5 * 86400)
    assert room.filed(room(former="F", farming_days=3)) == ["E/E0.mkv", "E/E1.mkv", "E/E2.mkv"]


def test_a_former_folder_is_never_cleaned_up(room):
    assert room.filed(room(former="F", F=GB, limit_gb=1)) == ["D/D0.mkv", "D/D1.mkv", "E/E0.mkv", "E/E1.mkv"]


def test_a_folder_that_is_a_former_one_by_now_is_not_cleaned_up_any_more(room):
    """The command was on its way already."""
    r = room(E=GB, farming_days=1)
    r._look_others()
    r.cfg = dataclasses.replace(r.cfg, farming=Spot(), former=(_spot("E"),))
    _work(r)
    assert room.gone == []


def test_on_one_drive_only_a_round_makes_room(room):
    r = room(shared=True, D=8 * GB)
    r._look_others()
    _work(r)
    assert room.gone == []


def test_what_is_open_or_kept_or_unknown_stays_there(room, sticks):
    r = room(E=8 * GB)
    r.protect({os.path.join(sticks["E"], "E0.mkv")})
    assert room.filed(r) == ["E/E1.mkv", "E/E2.mkv"]


def test_nothing_goes_there_before_the_files_in_use_are_known(room):
    r = room(E=8 * GB)
    r.protect(None)
    assert room.filed(r) == []
    r._look_others()
    assert r.cmds.empty()                                                                # nor is the drive woken for it again and again
    r.protect(())
    r._look_others()
    _work(r)
    assert room.gone == ["E/E0.mkv", "E/E1.mkv"]


def test_an_index_that_is_locked_does_not_keep_the_drive_awake(room, monkeypatch):
    """Looked at again after a minute, not with every idle step."""
    now, woken, load = [1000.0], [], obsrec.load_index
    monkeypatch.setattr(obsrec.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(obsrec.sys, "platform", "linux")                                # no letters
    r = room(E=8 * GB, farming_days=9999)
    wake = r.others.wake
    r.others.wake = lambda places, then: woken.append(now[0]) or wake(places, then)
    locked = [True]

    def index(folder, strict=False):
        if locked[0] and strict and folder.endswith(os.path.join("E", "Rec")):
            raise PermissionError(13, "locked")
        return load(folder, strict)
    monkeypatch.setattr(obsrec, "load_index", index)
    for _ in range(100):
        r._look_others()
        _work(r)
        now[0] += 1
    assert woken == [1000.0, 1060.0] and room.gone == []
    locked[0] = False
    now[0] += obsrec.CLEAN_RETRY_S
    for _ in range(5):
        r._look_others()
        _work(r)
    assert len(woken) == 3 and room.gone == ["E/E0.mkv", "E/E1.mkv"]


def test_a_round_that_begins_meanwhile_comes_first(room):
    r = room(E=8 * GB)
    r._look_others()
    r.in_round = lambda: True
    _work(r)
    assert room.gone == []
    r.in_round = lambda: False
    r._look_others()
    _work(r)
    assert room.gone == ["E/E0.mkv", "E/E1.mkv"]


@pytest.mark.parametrize("how", ["away", "unreadable", "another drive"])
def test_with_the_drive_away_its_index_stays_as_it_is(room, sticks, monkeypatch, how):
    r, folder, before = room(E=8 * GB, farming_days=1), sticks["E"], _bytes(sticks, "E")
    r.others.look()
    if how == "unreadable":
        monkeypatch.setattr(obsrec, "readable", lambda p: p != folder)
    elif how == "away":
        sticks["E"] = None
    else:                                                                                 # its letter is another one's when the command comes
        r._look_others()
        monkeypatch.setattr(r.others, "seen", lambda _s=r.others.seen(): _s)
        sticks["E"], sticks["F"] = None, folder
    if how == "another drive":
        _work(r)
    else:
        room.filed(r)
    assert room.gone == [] and open(os.path.join(folder, recindex.INDEX), "rb").read() == before


def test_an_entry_that_names_a_file_elsewhere_deletes_nothing(room, sticks, tmp_path):
    other = _file(tmp_path / "own" / "x.mkv")
    recindex.save_index(sticks["E"], [obsrec.Recording(t=T, file=n, farming=True) for n in ("../../own/x.mkv", other, recindex.INDEX)])
    room.filed(room(E=GB, farming_days=1))
    assert os.path.exists(other) and os.path.exists(os.path.join(sticks["E"], recindex.INDEX)) and room.gone == []


def test_the_overview_and_the_page_tell_the_room_on_both_drives(room, page, sticks):
    from fogscout import overview
    r = page.recorder = room(D=300 * GB, E=7 * GB)
    r._look_at_space = obsrec.Recorder._look_at_space.__get__(r)
    r._look_at_space(force=True)
    fact = overview.recordings(page)
    assert fact.value == "300 GB frei" and "4 Runden" in fact.sub and "Farming: 7 GB frei" in fact.sub and fact.colour
    page._rec_render()
    assert "Farming: 7" in page.rec_summary_var.set.call_args[0][0]
    r = page.recorder = room(D=300 * GB, shared=True)
    r._look_at_space = obsrec.Recorder._look_at_space.__get__(r)
    r._look_at_space(force=True)
    assert "Farming" not in overview.recordings(page).sub and overview.recordings(page).colour is None


# ------------------------------------------------------------------ videos without an entry, one folder in another
@pytest.mark.parametrize("upper", ["former", "normal"])
def test_a_folder_in_another_one_is_asked_for_its_videos_once(tmp_path, monkeypatch, upper):
    """The rounds for farming went to E:\\Rec, now to E:\\Rec\\Farming; or a normal folder was chosen above a former one."""
    up, low = str(tmp_path / "Rec"), str(tmp_path / "Rec" / "Farming")
    old = time.time() - 3600
    for name in ("new.mkv", "listed.mkv", "above.mkv"):
        os.utime(_file(os.path.join(low, name)), (old, old))
    os.utime(_file(os.path.join(up, "own.mkv")), (old, old))
    recindex.save_index(up, [obsrec.Recording(t=1.0, file="Farming/above.mkv", farming=True)])
    recindex.save_index(low, [obsrec.Recording(t=2.0, file="listed.mkv", farming=True)])
    main = str(tmp_path / "D")
    os.makedirs(main)
    said = []
    r = _awake(obsrec.Recorder(lambda kind, **d: said.append((kind, d))))
    r._look_at_space = lambda **_k: None
    spots = {k: Spot("", "", p) for k, p in (("up", up), ("low", low), ("main", main))}
    r.cfg = obsrec.Config(on=True, folder=main, farming=spots["low"], former=(spots["up"],)) if upper == "former" else \
        obsrec.Config(on=True, folder=up, farming=spots["main"], former=(spots["low"],))
    r.find_unindexed()
    _work(r)
    files = next(d["files"] for k, d in said if k == "unindexed")
    offered = {(f[0], f[3] if len(f) > 3 else "") for f in files}
    assert offered == {("own.mkv", spots["up"].place if upper == "former" else ""), ("new.mkv", spots["low"].place)}
    r.adopt([("Farming/listed.mkv", spots["up"].place) if upper == "former" else "Farming/listed.mkv", ("above.mkv", spots["low"].place),
             ("new.mkv", spots["low"].place)])
    _work(r)
    assert list(_index(up)) == ["Farming/above.mkv"] and sorted(_index(low)) == ["listed.mkv", "new.mkv"]
    assert [d["n"] for k, d in said if k == "changed"] == [1]


def test_only_of_a_folder_that_is_away_nothing_more_is_said(page, sticks):
    sticks["E"] = None
    page.recorder.adopt([("x.mkv", "e|rec")])
    _work(page.recorder)
    assert [k for k, _d in page.recorder.said if k in ("warn", "changed")] == ["warn"]


# ------------------------------------------------------------------ a former folder without recordings
@pytest.mark.parametrize("what, gone", [("none", True), ("cleared", True), ("one", False), ("unreadable", False), ("away", False), ("locked", False),
                                        ("chosen", False), ("on its way", False), ("normal away", False)])
def test_a_former_folder_is_forgotten_once_it_holds_nothing(sticks, monkeypatch, what, gone):
    r = _recorder(sticks, farming="F" if what != "chosen" else "E", former=("E",))
    recindex.save_index(sticks["D"], [obsrec.Recording(t=T, file="a.mkv", end=T + 60, size=100, farming=True, extra={"move": {
        "to": "e|rec" if what == "on its way" else "f|rec", "files": [["a.mkv", "a.mkv", 100, "0", "1"]]}})])
    index = os.path.join(sticks["E"], recindex.INDEX)
    if what in ("one", "locked"):
        recindex.save_index(sticks["E"], [obsrec.Recording(t=T, file="b.mkv", end=T + 60, size=100)])
    elif what in ("cleared", "unreadable"):
        _file(index, *((0,) if what == "cleared" else (5, b"x")))
    if what == "locked":
        real = recroots.load_index
        monkeypatch.setattr(recroots, "load_index", lambda folder, strict=False: real(folder, strict) if folder != sticks["E"] else _raise(
            PermissionError(13, "locked")))
    if what in ("away", "normal away"):
        sticks["E" if what == "away" else "D"] = None
    r.others.look()
    r._command("others", None)
    said = [d["empty"] for kind, d in r.said if kind == "others"]
    assert said[-1] == (["e|rec"] if gone else [])


def test_only_the_forgotten_one_leaves_the_settings():
    values = {"rec_farming_was": [["E", "Rec", "E:\\Rec"], ["F", "Rec", "F:\\Rec"]], "rec_farming_volume": "G", "rec_farming_rel": "Rec"}
    assert recroots.without(values, ["e|rec", "g|rec"]) == {"rec_farming_was": [["F", "Rec", "F:\\Rec"]]}


@pytest.mark.parametrize("shared", [False, True])
def test_the_bar_of_the_settings_counts_the_drive_of_the_recording_folder(page, sticks, monkeypatch, shared):
    """The limit counts per drive: what lies on the other one takes nothing of it."""
    from fogscout import settingstate
    GiB = 1024 ** 3
    monkeypatch.setattr(recroots, "one_drive", lambda a, b: shared)
    monkeypatch.setattr(settingstate, "changes", lambda *_a: [])
    monkeypatch.setattr(settingstate, "hotkey_facts", lambda *_a: dict.fromkeys(("used", "total", "free", "double", "combos", "front"), 0))
    for v, size in (("D", 20), ("E", 30)):
        recindex.save_index(sticks[v], [obsrec.Recording(t=T, file="a.mkv", end=T + 60, size=size * GiB, farming=v == "E")])
    page.settings.update(rec_limit_gb=100, hotkeys={})
    r = page.recorder
    r.others.look()
    obsrec.Recorder._look_at_space(r, force=True)
    r.space.free, r.space.farming_free = 500 * GiB, None if shared else 70 * GiB
    share, text = settingstate.facts(page, {}, "1", [], ("", ""), ("", ""), None, [])["disk"]
    assert share == pytest.approx(0.5 if shared else 0.2)
    assert text.startswith("50 GB belegt" if shared else "20 GB belegt") and ("Farming: 70 GB frei" in text) is not shared


# ------------------------------------------------------------------ the window never asks a drive that may sleep
@pytest.fixture
def waits(page, sticks, monkeypatch):
    """The drives of the other folders answer only when ``waits()`` is called; what the window asked of folder E before: ``waits.asked``."""
    from fogscout import app_recordings
    page._rec_render()
    jobs, asked, real, other = [], [], os.path.exists, sticks["E"]
    page.recorder.others._do = lambda places, then: jobs.append((places, then))
    page.recorder.others.seen = recroots.Others.seen.__get__(page.recorder.others)

    def exists(path):
        if not waits.awake and str(path).startswith(waits.other):
            asked.append(path)
        return real(path)
    monkeypatch.setattr(app_recordings.os.path, "exists", exists)
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")

    def waits():
        waits.awake = True
        while jobs:
            places, then = jobs.pop(0)
            page.recorder.others._look(places)
            then()
    waits.awake, waits.asked, waits.jobs, waits.other = False, asked, jobs, other
    return waits


def test_marking_a_recording_asks_no_other_drive(page, sticks, waits):
    r = page.row("e|rec", "e.mkv")
    assert page._rec_editable(r, quiet=True) == os.path.join(sticks["E"], "e.mkv") and not waits.asked and not waits.jobs
    r.there = False
    assert page._rec_editable(r, quiet=True) is None
    os.remove(os.path.join(sticks["D"], "a.mkv"))
    assert page._rec_editable(page.row("", "a.mkv"), quiet=True) is None                 # of the normal folder as ever


@pytest.mark.parametrize("what", ["play", "clip", "editor", "montage", "marks", "montage of them"])
def test_what_is_clicked_waits_for_the_drive_and_the_window_does_not(page, sticks, waits, tmp_path, monkeypatch, what):
    at, did = os.path.join(sticks["E"], "e.mkv"), []
    r = page.row("e|rec", "e.mkv")
    r.marks = [3.0]
    page.mark("e|rec", "e.mkv")
    page._open = did.append
    page._montage_window = page._editor_for = page._editor_show = lambda *_a: None
    page._clip_window = lambda _r, path, **_k: did.append(path)
    page._recs_selected = lambda: [page.row("", "a.mkv"), r]
    page._montage_new = lambda files: did.extend(f[0] for f in files[1:])
    from fogscout import clipedit
    monkeypatch.setattr(clipedit, "probe", lambda path: did.append(path) or _raise(OSError()))
    monkeypatch.setattr(threading.Thread, "start", lambda self: self.run())
    file = tmp_path / "m.json"
    file.write_text(json.dumps(_montage_of([at])), encoding="utf-8")
    item = next(i for i in page._media_items() if i.path == at)
    waits.asked.clear()
    {"play": page._rec_play, "clip": page._rec_clip, "editor": lambda: page._editor_open(item), "montage": lambda: page._montage_open(str(file)),
     "marks": page._rec_marks_clips, "montage of them": page._recs_montage}[what]()
    assert not did and not waits.asked and [p for p, _then in waits.jobs] and not page.said
    page.mark("", "a.mkv")                                                               # another row meanwhile
    waits()
    assert did == [at]


def test_with_the_drive_away_a_click_says_so_and_a_montage_of_others_opens(page, sticks, waits, tmp_path):
    opened = []
    page._open = opened.append
    page._montage_window = page._editor_show = lambda *_a: None
    page._clip_window = lambda _r, path, **_k: opened.append(path)
    mine = os.path.join(sticks["D"], "a.mkv")                                            # there is one of that name on the other drive
    file = tmp_path / "m.json"
    file.write_text(json.dumps(_montage_of([mine])), encoding="utf-8")
    page.mark("e|rec", "a.mkv")
    sticks["E"] = None
    page._rec_play()
    page._montage_open(str(file))
    waits()
    assert opened == [mine] and [d["text"] for k, d in page.recorder.said if k == "warn"] == ["Farming-Laufwerk nicht angeschlossen."]


@pytest.mark.parametrize("closed, pristine, goes", [(False, True, True), (False, False, False), (True, True, False)])
def test_a_window_worked_in_while_the_drive_woke_up_is_not_replaced(page, sticks, waits, closed, pristine, goes):
    from types import SimpleNamespace as N
    old, shown = N(_closed=closed, pristine=lambda: pristine), []
    page._editor_for = lambda *_a: None
    page._clip_window = lambda *_a, **_k: "new"
    page._editor_show = lambda win, replacing=None: shown.append((win, replacing))
    page._editor_open(next(i for i in page._media_items() if i.name == "e"), old)
    waits()
    assert shown == [("new", old if goes else None)]


def test_taking_videos_in_wakes_every_folder_that_is_read(sticks):
    r, woken = _recorder(sticks, "E", "F"), []
    wake = r.others.wake
    r.others.wake = lambda places, then: woken.extend(places) or wake(places, then)
    r.adopt(["new.mkv"])
    assert woken == ["e|rec", "f|rec"]
    while not r.cmds.empty():
        r.cmds.get_nowait()
    del woken[:]
    r.adopt([("new.mkv", "f|rec"), "x.mkv"])
    assert sorted(woken) == ["e|rec", "f|rec"] and (("new.mkv", "f|rec"), "x.mkv") in [r.cmds.get_nowait()[1] for _ in range(r.cmds.qsize())]


def test_an_error_with_a_file_is_told_by_its_kind(sticks, caplog):
    r = _recorder(sticks)
    r._find_unindexed = lambda: _raise(PermissionError(13, "Zugriff verweigert", os.path.join(sticks["E"], "e.mkv")))
    r.find_unindexed()
    _work(r)
    said = [d["text"] for k, d in r.said if k == "status"]
    assert said == ["Fehler: PermissionError"] and "PermissionError 13" in caplog.text
    assert not any(w in caplog.text + said[0] for w in (sticks["E"], "e.mkv", "verweigert"))


def test_the_window_never_waits_for_a_sleeping_drive_to_copy_or_to_add_to_a_montage(monkeypatch):
    """Both asked the disk in the window's thread: with the farming drive asleep the window stood still until it had spun up."""
    import threading
    from types import MethodType, SimpleNamespace as N
    from fogscout import app_recordings, editormontage, recroots
    far, asked, copied, later = "Q:/farming/x.mp4", [], [], []
    for name in ("exists", "isfile", "isdir"):
        real = getattr(os.path, name)
        monkeypatch.setattr(os.path, name, lambda p, real=real: (asked.append(threading.current_thread()) or True) if p == far else real(p))
    r = N(file="x.mp4", t=1.0, root=recroots.Root("Q:/farming", "V|farming", recroots.FARMING))
    app = N(_log=lambda *_a: None, root=N(clipboard_files=copied.extend), _rec_selected=lambda: r, _rec_path=lambda _r: far,
            recorder=N(ask_there=lambda _place, _ask, then: later.append(then)))
    for name in ("_rec_asleep", "_copy_file", "_rec_copy"):
        setattr(app, name, MethodType(getattr(app_recordings.RecordingsTab, name), app))
    app._rec_copy()
    assert (asked, copied, len(later)) == ([], [], 1)
    later[0](None)                                                       # it is awake
    assert copied == [far]

    asked.clear()
    told = []
    win = N(_wanted_done=lambda _p: None, _pstate="bound", info=N(ok=True), status=N(setText=lambda _t: None), sources=[], wanted=[],
            ffmpeg=None, bridge=N(montage=N(emit=lambda *a: told.append(a))), path="a.mp4", _items=[{"size": 1}])
    monkeypatch.setattr(editormontage.clipedit, "probe", lambda p, _f: os.path.isfile(p) and N(ok=False))
    monkeypatch.setattr(editormontage, "_identity", lambda *_a: {})
    editormontage.MontageMixin._montage_add_many(win, [(far, [])])
    for th in [t for t in threading.enumerate() if t.name == "montage-add"]:
        th.join(20)
    assert told and asked and threading.main_thread() not in asked and win.wanted == [far]
