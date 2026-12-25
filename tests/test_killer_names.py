"""1.57.206: which killer a recording or a clip is shown with – the killer of its round in the statistics (official
match data, own corrections) before the name read in the lobby, and what a misread name still resolves to."""
import json
import os
import sys
import time
from types import SimpleNamespace as N

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import lobby, obsrec  # noqa: E402
from fogscout.app_lobby import LobbyInfo  # noqa: E402
from fogscout.app_recordings import RecordingsTab  # noqa: E402
from fogscout.app_scenes import ScenesTab  # noqa: E402
from fogscout.app_youtube import YouTubeUpload  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = time.mktime((2026, 10, 17, 21, 40, 0, 0, 0, -1))


# ------------------------------------------------------------------ the name as read
@pytest.mark.parametrize("read, killer", [
    ("Mephistussts", "The Nurse"), ("Norse Ee", "The Nurse"), ("The Norse Ee", "The Nurse"),
    ("Thenursenra", "The Nurse"), ("The Nursetva", "The Nurse"), ("Mephiste", "The Nurse"),
    ("Mephis", "The Nurse"), ("Mephist S", "The Nurse"), ("The Blight Sege", "The Blight"),
    ("The Execuhoner", "The Executioner"), ("The Hillilly", "The Hillbilly"),
    # too far from every name: stays as read, only the match data know the killer
    ("Thehlily", "Thehlily"), ("The Iingment", "The Iingment"), ("Aeaiily", "Aeaiily"),
    ("The Hunter", "The Hunter"), ("The New One", "The New One"), ("Nurs", "Nurs"),
])
def test_a_misread_name_counts_for_the_killer_it_is_clearly_closest_to(read, killer):
    assert lobby.resolve_killer(read, {}) == killer


def _forms(name):
    bare = name[4:] if name.startswith("The ") else name
    return {name, name.upper(), bare, bare.upper(), "The " + bare, "THE " + bare.upper()}


def test_no_listed_name_counts_for_another_killer():
    """Every killer and outfit, with and without "The", in capitals: itself or nothing."""
    for name in list(lobby.KILLERS) + list(lobby.SKINS):
        own = lobby.SKINS.get(name, name)
        for form in _forms(name):
            hit = lobby.fuzzy_killer(form)
            assert hit is None or lobby.SKINS.get(hit, hit) == own, (form, hit)
            assert lobby.resolve_killer(form, {}) in (own, form), form


def test_a_killer_missing_from_the_list_is_not_taken_for_a_listed_one():
    """A new killer the list does not know yet: tried with every name of today left out. The Hag and the Pig are the
    closest pair (a smaller FUZZY_GAP makes the one the other)."""
    names = tuple(lobby.KILLERS) + tuple(lobby.SKINS)
    for name in names:
        own = lobby.SKINS.get(name, name)
        rest = tuple(n for n in names if lobby.SKINS.get(n, n) != own)
        assert [(f, lobby.fuzzy_killer(f, rest)) for f in _forms(name) if lobby.fuzzy_killer(f, rest)] == []
    assert lobby.resolve_killer("THE HAG", {}) in ("The Hag", "THE HAG")
    assert lobby.resolve_killer("THE PIG", {}) in ("The Pig", "THE PIG")


def test_two_names_of_one_killer_do_not_stand_in_each_others_way():
    """An outfit counts for its killer: only the best OTHER killer has to be clearly behind."""
    assert lobby.SKINS["Mephisto"] == "The Nurse"
    assert lobby.fuzzy_killer("NURSEY", ("The Nurse", "Mephisto", "The Pig")) == "The Nurse"
    assert lobby.fuzzy_killer("MEPHIST", ("The Nurse", "Mephisto", "The Pig")) == "Mephisto"


# ------------------------------------------------------------------ the killer of the round (without the whole app)
class Page(RecordingsTab, ScenesTab, YouTubeUpload, LobbyInfo):
    """What the pages ask, without a window (runs on Windows too)."""

    def __init__(self, rounds, folder=None, aliases=None):
        self.settings = {"killer_aliases": aliases or {}}
        self.recorder = N(folder=lambda: folder)
        self.rounds, self.jobs = rounds, []
        self.youtube = N(add=self.jobs.append, linked=True)
        self._yt_queued = set()

    def _joined(self):
        return N(rounds=self.rounds)

    def _yt_ident(self, rel):
        return ""

    def _log(self, *a):
        pass


def _rnd(t, role, killer):
    return N(t=t, role=role, killer=killer, farming=False)


def _rec(t, role="killer", killer="", **kw):
    return obsrec.Recording(t=t, file=f"{int(t)}.mkv", label="Coal Tower", role=role, killer=killer, end=t + 600, **kw)


@pytest.mark.parametrize("rec, rnd, expected", [
    # the round knows better than the lobby reading – also one that would resolve to somebody else
    (("killer", "Aeaiily"), ("killer", "The Hillbilly"), ("killer", "The Hillbilly")),
    (("killer", "The Nurse"), ("killer", "The Blight"), ("killer", "The Blight")),
    (("", ""), ("killer", "The Wraith"), ("killer", "The Wraith")),
    # no round, or one without a killer: the name as read, as before
    (("killer", "Mephisto"), None, ("killer", "The Nurse")),
    (("killer", "Aeaiily"), None, ("killer", "Aeaiily")),
    (("killer", "The Nurse"), ("killer", ""), ("killer", "The Nurse")),
    (("killer", "The Nurse"), ("", ""), ("killer", "The Nurse")),
    (("killer", ""), None, ("killer", "")),
    # a survivor round carries no killer, whoever says that it was one
    (("survivor", "The Hillbilly"), None, ("survivor", "")),
    (("survivor", ""), ("killer", "The Hillbilly"), ("survivor", "")),
    (("killer", "The Hillbilly"), ("survivor", ""), ("killer", "")),
    (("", "The Hillbilly"), ("survivor", ""), ("survivor", "")),
    (("", ""), None, ("", "")),
])
def test_the_killer_of_the_round_goes_before_the_name_as_read(rec, rnd, expected):
    page = Page([])
    assert page._who_played(N(role=rec[0], killer=rec[1]), _rnd(T, *rnd) if rnd else None) == expected


def test_an_own_assignment_still_counts():
    page = Page([], aliases={"AEAIILY": "The Oni"})
    assert page._who_played(N(role="killer", killer="Aeaiily"), None) == ("killer", "The Oni")


def test_scenes_and_the_editors_library_name_the_same_killer(tmp_path):
    rounds = [_rnd(T, "killer", "The Hillbilly"), _rnd(T + 900, "survivor", "")]
    recs = [_rec(T, killer="Aeaiily"), _rec(T + 900, killer="The Hillbilly"), _rec(T + 1800, killer="The Nurse")]
    cdir = tmp_path / obsrec.CLIPS_DIR
    cdir.mkdir()
    for r in recs:
        (tmp_path / r.file).write_bytes(b"\0" * 100)
    (cdir / "clip.mp4").write_bytes(b"\0" * 100)
    obsrec.save_index(str(tmp_path), recs)
    obsrec.save_clips(str(cdir), [obsrec.Clip(file="clip.mp4", t=T + 60, kind="clip", source=T, label="Coal Tower",
                                              role="killer", killer="Aeaiily", seconds=20.0, size=100)])
    before = {p: p.read_bytes() for p in tmp_path.rglob("*.jsonl")}
    page = Page(rounds, folder=str(tmp_path))
    assert [(s.role, s.killer) for s in page._scene_recs(recs)] == \
        [("killer", "The Hillbilly"), ("killer", ""), ("killer", "The Nurse")]
    items = {os.path.basename(i.path): i for i in page._media_items()}
    assert items[recs[0].file].killer == items["clip.mp4"].killer == "The Hillbilly"
    assert items[recs[1].file].killer == "" and items[recs[2].file].killer == "The Nurse"
    assert "Aeaiily" not in items[recs[0].file].name
    assert before and {p: p.read_bytes() for p in tmp_path.rglob("*.jsonl")} == before       # shown, never rewritten


def test_a_new_youtube_title_names_the_killer_of_the_round():
    """Rounds by their start, clips (by hand and by themselves) by the round they came from; a clip without one keeps
    the name as read. A job that waits already is not touched."""
    page = Page([_rnd(T, "killer", "The Hillbilly"), _rnd(T + 900, "survivor", "")])
    page.settings["youtube_on"] = True
    waiting = N(rel="Clips/old.mp4", title="Clip: Coal Tower – Aeaiily")
    page.jobs.append(waiting)
    page._yt_queued.add("Clips/old.mp4")
    assert page._yt_enqueue("round", "a.mkv", "Coal Tower", "killer", "Aeaiily", T, 600.0)
    assert page._yt_enqueue("clip", "Clips/b.mp4", "Coal Tower", "killer", "Aeaiily", T + 60, 20.0, source=T)
    page._yt_auto_clip("c.mp4", "Coal Tower", "killer", "Aeaiily", T + 70, 20.0, source=T)
    assert page._yt_enqueue("clip", "Clips/d.mp4", "Coal Tower", "killer", "Aeaiily", T + 60, 20.0)
    assert page._yt_enqueue("round", "e.mkv", "Coal Tower", "killer", "The Nurse", T + 900, 600.0)
    assert not page._yt_enqueue("clip", "Clips/old.mp4", "Coal Tower", "killer", "Aeaiily", T, 20.0, source=T)
    titles = {j.rel: j.title for j in page.jobs}
    assert page.jobs[0] is waiting and titles["Clips/old.mp4"] == "Clip: Coal Tower – Aeaiily" and len(page.jobs) == 6
    assert all("Hillbilly" in titles[r] and "Aeaiily" not in titles[r] for r in ("a.mkv", "Clips/b.mp4", "Clips/c.mp4"))
    assert "Aeaiily" in titles["Clips/d.mp4"] and "Nurse" not in titles["e.mkv"]


# ------------------------------------------------------------------ the page itself
@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


def test_choice_filter_table_and_tiles_show_the_killer_of_the_round(app_root, tmp_path, monkeypatch):
    """User: rounds of the Nurse and the Hillbilly stood under the names the lobby reading had made of them, as
    killers of their own in the choice."""
    from fogscout.app import App
    folder = str(tmp_path / "rec")
    cdir = os.path.join(folder, obsrec.CLIPS_DIR)
    os.makedirs(cdir)
    recs = [_rec(T, killer="Aeaiily", size=100), _rec(T + 900, killer="The Hillbilly", size=100),
            _rec(T + 1800, killer="Mephistussts", size=100), _rec(T + 2700, killer="The Trapper", size=100)]
    for r in recs:
        with open(os.path.join(folder, r.file), "wb") as fh:
            fh.write(b"\0" * 100)
    obsrec.save_index(folder, recs)
    clips = [obsrec.Clip(file=f"{n}.mp4", t=r.t + 60, kind="clip", source=r.t, label="Coal Tower", role="killer",
                         killer=r.killer, seconds=20.0, size=100) for n, r in zip("abcd", recs)]
    for c in clips:
        with open(os.path.join(cdir, c.file), "wb") as fh:
            fh.write(b"\0" * 100)
    obsrec.save_clips(cdir, clips)
    # the statistics: the first is the Hillbilly's (corrected), the last was a survivor round
    with open(app_root / "rounds.jsonl", "w", encoding="utf-8") as fh:
        for t, role, killer in ((T, "killer", "The Hillbilly"), (T + 900, "killer", "The Hillbilly"),
                                (T + 2700, "survivor", "")):
            fh.write(json.dumps({"t": t, "seconds": 600.0, "map": "Coal Tower", "map_id": "coal-tower",
                                 "source": "auto", "role": role, "killer": killer}) + "\n")
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "rec_on": True, "rec_folder": folder}),
                                            encoding="utf-8")
    before = {p: open(p, "rb").read() for p in (os.path.join(folder, obsrec.INDEX), os.path.join(cdir, obsrec.CLIPS_INDEX))}
    app = App(str(app_root), simulate=str(app_root / "sim"))
    monkeypatch.setattr(app.recorder, "folder", lambda: folder)
    billy, nurse = lobby.killer_label("The Hillbilly"), lobby.killer_label("The Nurse")
    try:
        app._rec_render(force=True)
        assert [k for k, _lbl in app._rec_killers] == [None, "The Hillbilly", "The Nurse"]
        assert [k for k, _lbl in app._clip_killers] == [None, "The Hillbilly", "The Nurse"]
        col = [c for c in app.rec_table.cget("columns")].index("role")
        assert [app.rec_table.item(i, "values")[col] for i in app.rec_table.get_children()] == \
            ["Killer", nurse, billy, billy]                                        # newest first
        assert [app.clip_table.item(i, "values")[2] for i in app.clip_table.get_children()] == \
            ["Killer", nurse, billy, billy]
        app.rec_killer_var.set(billy)
        app.clip_killer_var.set(billy)
        app._rec_render(force=True)
        assert sorted(os.path.basename(t[0]) for t in app._rec_tiles) == sorted(r.file for r in recs[:2])
        assert sorted(os.path.basename(t[0]) for t in app._clip_tiles) == ["a.mp4", "b.mp4"]
        assert {p: open(p, "rb").read() for p in before} == before                  # the indexes keep what was read
    finally:
        app.quit()
