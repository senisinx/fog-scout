"""FSC-0086: „{file} von der Platte löschen?“ – the yes counts for the file the question named, whatever is marked, moved or put
in its place until then. The page's own question and answer, a recorder that is not started, throwaway folders."""
import os
import shutil
import types

import pytest

from fogscout import obsrec
from fogscout.app_qt import QtShell
from fogscout.app_recordings import RecordingsTab

KINDS = pytest.mark.parametrize("kind", ["clip", "round"])


class Page:
    """The two delete buttons of the recordings page: what is marked, the question on the screen, the recorder behind it."""
    qt = None
    _ask, _qt_put_question, _qt_answer = QtShell._ask, QtShell._qt_put_question, QtShell._qt_answer
    _clip_delete, _rec_delete, _clip_rel = RecordingsTab._clip_delete, RecordingsTab._rec_delete, staticmethod(RecordingsTab._clip_rel)
    _delete_many, _delete_asked = RecordingsTab._delete_many, RecordingsTab._delete_asked
    _delete_words = staticmethod(RecordingsTab._delete_words)
    both = False

    def _rec_preview_stop(self):
        self.said.append(("stopped", {}))

    def __init__(self, tmp_path, kind):
        self.kind, self.said, self.folder = kind, [], tmp_path / "rec"
        self.recorder = r = obsrec.Recorder(lambda event, **d: self.said.append((event, d)))
        r.cfg, r._look_at_space = obsrec.Config(on=True, folder=str(self.folder)), lambda **_k: None
        r.protect(())
        self.fill(self.folder)
        self.marked = "a"

    def fill(self, folder):
        (folder / "Clips").mkdir(parents=True)
        for n in "ab":
            self.path(n, folder).write_bytes(n.encode() * 100)
        obsrec.save_index(str(folder), [obsrec.Recording(t=float(i), file=f"{n}.mkv") for i, n in enumerate("ab")]
                          if self.kind == "round" else [])
        obsrec.save_clips(obsrec.clips_dir(str(folder)), [obsrec.Clip(file=f"{n}.mp4", t=1.0, kind="clip") for n in "ab"]
                          if self.kind == "clip" else [])

    def path(self, n, folder=None):
        folder = folder or self.folder
        return folder / "Clips" / f"{n}.mp4" if self.kind == "clip" else folder / f"{n}.mkv"

    def _clip_selected(self):
        return self.marked and obsrec.Clip(file=f"{self.marked}.mp4", t=1.0, kind="clip")

    def _rec_selected(self):
        return self.marked and obsrec.Recording(t=float("ab".index(self.marked)), file=f"{self.marked}.mkv")

    def _clips_selected(self):
        return [obsrec.Clip(file=f"{n}.mp4", t=1.0, kind="clip") for n in ("ab" if self.both else self.marked or "")]

    def _recs_selected(self):
        return [obsrec.Recording(t=float("ab".index(n)), file=f"{n}.mkv") for n in ("ab" if self.both else self.marked or "")]

    def _rec_protect(self):
        pass

    def click(self):
        (self._clip_delete if self.kind == "clip" else self._rec_delete)()

    def answer(self, ok=True):
        self._qt_answer(ok, seen=self._qt_question)
        while not self.recorder.cmds.empty():
            self.recorder._command(*self.recorder.cmds.get())

    def left(self):
        return [n for n in "ab" if self.path(n).exists()]

    def refused(self):
        """What was said of it (as a line of the log and as the status: once)."""
        return {d.get("text", "") for _w, d in self.said if "Nichts gelöscht: a." in d.get("text", "")}


@pytest.fixture
def page(tmp_path, kind):
    return Page(tmp_path, kind)


@KINDS
def test_the_file_of_the_question_is_deleted_whatever_is_marked_by_then(page):
    page.click()
    assert page.path("a").name in page._qt_question[1]
    page.marked = "b"
    page.answer()
    assert page.left() == ["b"] and not page.refused()
    assert [d["what"] for w, d in page.said if w == "changed"] == ["delete" if page.kind == "round" else "clip_delete"]


@KINDS
def test_all_that_are_marked_go_with_one_yes(page):
    """Only the first went, and the question named only that one."""
    page.both = True
    page.click()
    assert all(page.path(n).name in page._qt_question[1] for n in "ab") and page.left() == ["a", "b"]
    page.both = False                                       # (whatever is marked by then)
    page.answer()
    assert page.left() == [] and not page.refused()


@KINDS
def test_a_no_to_several_deletes_nothing(page):
    page.both = True
    page.click()
    page.answer(False)
    assert page.left() == ["a", "b"] and page.recorder.cmds.empty()


@KINDS
def test_of_several_one_that_was_replaced_since_stays(page):
    page.both = True
    page.click()
    page.path("a").unlink()
    page.path("a").write_bytes(b"another one")
    page.answer()
    assert page.left() == ["a"] and len(page.refused()) == 1


@KINDS
def test_nothing_is_deleted_when_the_file_is_gone(page, tmp_path):
    page.click()
    shutil.move(page.path("a"), tmp_path / "elsewhere")
    page.marked = "b"
    page.answer()
    assert page.left() == ["b"] and len(page.refused()) == 1


@KINDS
def test_nothing_is_deleted_when_another_file_has_its_name(page):
    page.click()
    page.path("a").unlink()
    page.path("a").write_bytes(b"another one")
    page.answer()
    assert page.left() == ["a", "b"] and len(page.refused()) == 1
    page.click()                                                                            # asked about this one it goes
    page.answer()
    assert page.left() == ["b"]


@KINDS
def test_nothing_is_deleted_in_another_folder(page, tmp_path):
    page.click()
    page.folder = tmp_path / "other"
    page.fill(page.folder)
    shutil.copystat(tmp_path / "rec" / page.path("a").relative_to(page.folder), page.path("a"))
    page.recorder.cfg = obsrec.Config(on=True, folder=str(page.folder))
    page.answer()
    assert page.left() == ["a", "b"] and len(page.refused()) == 1


@pytest.mark.parametrize("kind", ["round"])
def test_an_entry_of_another_folder_stays_though_its_file_is_missing_there_too(page, tmp_path):
    page.path("a").unlink()
    page.click()
    page.folder = tmp_path / "other"
    page.fill(page.folder)
    page.path("a").unlink()
    page.recorder.cfg = obsrec.Config(on=True, folder=str(page.folder))
    page.answer()
    assert [r.file for r in obsrec.load_index(str(page.folder))] == ["a.mkv", "b.mkv"] and len(page.refused()) == 1


@KINDS
@pytest.mark.parametrize("later", [True, False], ids=["later it can be", "never"])
def test_a_file_that_could_not_be_looked_at_stays(page, monkeypatch, later):
    real = os.stat

    def stat(path, *a, **k):
        if os.fspath(path) == str(page.path("a")):
            raise PermissionError(path)
        return real(path, *a, **k)
    with monkeypatch.context() as m:
        m.setattr(obsrec.os, "stat", stat)
        page.click()
        if not later:
            page.answer()
    if later:
        page.answer()
    assert page.left() == ["a", "b"] and len(page.refused()) == 1


@KINDS
def test_no_leaves_everything_and_the_next_question_is_a_new_one(page):
    page.click()
    page.answer(False)
    page.marked = "b"
    page.click()
    assert page.path("b").name in page._qt_question[1]
    page.answer()
    assert page.left() == ["a"]


@KINDS
def test_two_questions_each_delete_their_own_file(page):
    page.click()
    page.marked = "b"
    page.click()                                                                            # waits behind the first
    page.marked = None
    page.answer()
    assert page.left() == ["b"]
    page.answer(False)
    assert page.left() == ["b"]


@pytest.mark.parametrize("kind", ["round"])
def test_an_entry_whose_file_is_missing_already_can_still_be_removed(page):
    page.path("a").unlink()
    page.click()
    page.answer()
    assert [r.file for r in obsrec.load_index(str(page.folder))] == ["b.mkv"] and not page.refused()


def test_the_buttons_and_the_menu_ask_anew(tmp_path):
    """They hand nothing over: what is marked counts."""
    asked = []
    app = types.SimpleNamespace(_clip_selected=lambda: None, _rec_selected=lambda: None, _clips_selected=list, _recs_selected=list, _ask=lambda *a, **k: asked.append(a))
    RecordingsTab._clip_delete(app)
    RecordingsTab._rec_delete(app)
    assert asked == []


@pytest.mark.parametrize("held, tries", [(3, 4), (99, obsrec.DELETE_TRIES)], ids=["for a moment", "for good"])
def test_a_file_that_is_open_is_tried_again_for_a_while(monkeypatch, held, tries):
    """Test round 2.0: what the page's player still reads of it ends a moment later; the user is told what it is, not "PermissionError"."""
    asked, error = [], PermissionError(13, "open")
    error.winerror = obsrec.SHARING_VIOLATION

    def delete(*a):
        asked.append(a)
        if len(asked) <= held:
            raise error
    monkeypatch.setattr(obsrec.fsops, "delete_inside", delete)
    monkeypatch.setattr(obsrec, "DELETE_WAIT_S", 0)
    if held < obsrec.DELETE_TRIES:
        obsrec._delete_asked("folder", "file", "ident")
    else:
        with pytest.raises(PermissionError):
            obsrec._delete_asked("folder", "file", "ident")
        assert obsrec._why_not(error) == "die Datei ist noch in einem Programm geöffnet"
    assert asked == [("folder", "file", "ident")] * tries


def test_a_file_that_may_not_be_deleted_is_not_tried_again(monkeypatch):
    asked = []

    def delete(*a):
        asked.append(a)
        raise PermissionError(13, "read only")
    monkeypatch.setattr(obsrec.fsops, "delete_inside", delete)
    with pytest.raises(PermissionError) as e:
        obsrec._delete_asked("folder", "file")
    assert len(asked) == 1 and obsrec._why_not(e.value) == "PermissionError"
