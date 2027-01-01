"""FSC-0086: „{file} von der Platte löschen?“ – the yes counts for the file the question named, whatever is marked, moved or put
in its place until then. The page's own question and answer, a recorder that is not started, throwaway folders."""
import os
import shutil
import time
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

    def _rec_let_go(self, *_a):
        pass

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


# ------------------------------------------------------------------ test round 2.0: a file that is open
@pytest.fixture
def open_files(monkeypatch):
    """The names in the set are open in some program: Windows does not delete them. ``tries``: what was to be deleted, in order."""
    held, real = set(), obsrec.fsops.delete_inside

    def delete(folder, path, *a, **k):
        name = os.path.basename(path)
        tries.append(name)
        if name in held:
            error = PermissionError(13, "open")
            error.winerror = obsrec.SHARING_VIOLATION
            raise error
        real(folder, path, *a, **k)
    tries = []
    monkeypatch.setattr(obsrec.fsops, "delete_inside", delete)
    return types.SimpleNamespace(held=held, tries=tries)


def _until(done, s=10.0):
    end = time.monotonic() + s
    while not done():
        assert time.monotonic() < end, "never came"
        time.sleep(0.01)


@pytest.fixture
def running(page):
    """The page with the recorder's own thread; what it is told of a round and of F8 is only noted."""
    r, page.came = page.recorder, []
    r._begin, r._instant_clip = lambda _meta: page.came.append("start"), lambda _meta: page.came.append("clip")
    r.start()

    def yes(n="a"):
        page.marked = n
        page.click()
        page._qt_answer(True, seen=page._qt_question)
    page.yes = yes
    page.warned = lambda: [d["text"] for w, d in page.said if w == "warn"]
    page.listed = lambda: [os.path.basename(x.file)[0] for x in (
        obsrec.load_index(str(page.folder)) if page.kind == "round" else obsrec.load_clips(obsrec.clips_dir(str(page.folder))))]
    yield page
    r.quit()
    r.join(20)


@KINDS
def test_a_round_and_a_clip_do_not_wait_for_files_that_are_open(running, open_files):
    page = running
    open_files.held |= {page.path(n).name for n in "ab"}
    page.both = True
    page.yes()
    page.recorder.start_round(t=1.0)
    page.recorder.instant_clip()
    _until(lambda: len(page.came) == 2, obsrec.DELETE_WAIT_S * 5)
    _until(lambda: len(open_files.tries) >= 6)                       # both are tried again …
    assert page.came == ["start", "clip"] and page.left() == ["a", "b"] == sorted(page.listed()) and not page.warned()
    assert not page.recorder.deleting(str(page.path("a")))
    open_files.held.clear()
    _until(lambda: not page.left() and not page.listed())           # … and go once they are free
    assert not page.warned()


@KINDS
def test_a_file_that_stays_open_is_said_once(running, open_files, monkeypatch):
    page = running
    monkeypatch.setattr(obsrec, "DELETE_FOR_S", 1.0)
    open_files.held.add(page.path("a").name)
    page.yes()
    _until(lambda: len(open_files.tries) >= 2)
    assert not page.warned()
    _until(page.warned)
    n = len(open_files.tries)
    page.recorder.start_round(t=1.0)
    _until(lambda: page.came)
    assert len(page.warned()) == 1 and "die Datei ist noch in einem Programm geöffnet" in page.warned()[0]
    assert not page.recorder._still_open and len(open_files.tries) == n and page.left() == ["a", "b"] == sorted(page.listed())
    open_files.held.clear()
    page.yes()                                                      # asked anew it goes
    _until(lambda: page.listed() == ["b"])
    assert page.left() == ["b"] and len(page.warned()) == 1


@KINDS
def test_the_end_of_the_program_does_not_wait_for_files_that_are_open(running, open_files):
    page = running
    open_files.held |= {page.path(n).name for n in "ab"}
    page.both = True
    page.yes()
    _until(lambda: len(open_files.tries) >= 2)
    page.recorder.quit()
    page.recorder.join(obsrec.DELETE_FOR_S / 2)
    assert not page.recorder.is_alive() and page.left() == ["a", "b"] == sorted(page.listed())


@KINDS
def test_what_is_free_once_the_program_ends_still_goes(running, open_files):
    """FSC-0138: deleted, and the program closed within the time it is tried again: the file stayed, in the list too. The windows that had
    it open are closed before the recorder ends."""
    page = running
    open_files.held |= {page.path(n).name for n in "ab"}
    page.both = True
    page.yes()
    _until(lambda: len(open_files.tries) >= 2)
    with page.recorder._use_lock:                                   # no try between the two: each asks for it
        open_files.held.discard(page.path("a").name)
        page.recorder.quit()
    page.recorder.join(obsrec.DELETE_FOR_S / 2)
    assert not page.recorder.is_alive() and page.left() == ["b"] == sorted(page.listed())


@KINDS
def test_nothing_new_is_tried_once_the_program_ends(page, open_files):
    open_files.held.add(page.path("a").name)
    page.click()
    page.recorder._leaving.set()
    page.answer()
    assert not page.recorder._still_open and page.left() == ["a", "b"]


@KINDS
def test_every_try_looks_anew_at_what_was_asked_for(running, open_files):
    page = running
    open_files.held.add(page.path("a").name)
    page.yes()
    _until(lambda: len(open_files.tries) >= 2)
    other = page.folder / "other"
    other.write_bytes(b"another one")
    os.replace(other, page.path("a"))
    open_files.held.clear()
    _until(page.warned)
    assert page.left() == ["a", "b"] and len(page.refused()) == 1 and not page.recorder._still_open


@KINDS
def test_what_an_editor_opened_meanwhile_stays(running, open_files):
    page = running
    open_files.held.add(page.path("a").name)
    page.yes()
    _until(lambda: len(open_files.tries) >= 2)
    page.recorder.protect({str(page.path("a"))})
    open_files.held.clear()
    _until(page.warned)
    assert page.left() == ["a", "b"] and len(page.warned()) == 1 and "Editor" in page.warned()[0]


@KINDS
def test_a_second_yes_while_it_is_tried_again_is_no_error(running, open_files):
    page = running
    open_files.held.add(page.path("a").name)
    page.yes()
    page.yes()
    _until(lambda: len(open_files.tries) >= 4)
    open_files.held.clear()
    _until(lambda: page.listed() == ["b"] and not page.recorder._still_open)
    page.recorder.start_round(t=1.0)
    _until(lambda: page.came)
    assert page.left() == ["b"] and not page.warned()


@pytest.mark.parametrize("kind", ["round"])
@pytest.mark.parametrize("free", [True, False], ids=["for a moment", "for good"])
def test_what_is_left_of_a_round_goes_with_the_next_try(running, open_files, monkeypatch, free):
    page, before = running, running.folder / "a (Vorlauf).mkv"
    before.write_bytes(b"before")
    obsrec.save_index(str(page.folder), [obsrec.Recording(t=0.0, file="a.mkv", pre=before.name), obsrec.Recording(t=1.0, file="b.mkv")])
    monkeypatch.setattr(obsrec, "DELETE_FOR_S", 5.0 if free else 0.5)
    open_files.held.add(before.name)
    page.yes()
    _until(lambda: open_files.tries.count(before.name) >= 2)
    assert page.left() == ["b"] and open_files.tries.count("a.mkv") == 1
    if not free:
        _until(page.warned)
        assert before.name in page.warned()[0] and sorted(page.listed()) == ["a", "b"]       # the entry still names what is there
    open_files.held.clear()
    if not free:
        page.yes()
    _until(lambda: page.listed() == ["b"])
    _until(lambda: any(w == "deleted" for w, _d in page.said))
    assert not before.exists() and len(page.warned()) == (0 if free else 1)
    assert [d["files"] for w, d in page.said if w == "deleted"] == [["a.mkv", before.name] if free else [before.name]]


@pytest.mark.parametrize("kind", ["round"])
@pytest.mark.parametrize("there", [True, False], ids=["another one", "a new one"])
def test_another_file_that_got_such_a_name_meanwhile_stays(running, open_files, there):
    """The video went with the first try; what is left is asked for by its name only then – and by which file it was."""
    page, before, held = running, running.folder / "a (Vorlauf).mkv", running.folder / "a.inputs.json"
    if there:
        before.write_bytes(b"before")
    held.write_bytes(b"{}")
    obsrec.save_index(str(page.folder), [obsrec.Recording(t=0.0, file="a.mkv", pre=before.name, inputs=held.name),
                                         obsrec.Recording(t=1.0, file="b.mkv")])
    open_files.held |= {before.name, held.name} if there else {held.name}
    page.yes()
    _until(lambda: page.left() == ["b"] and len(open_files.tries) >= 3)
    before.write_bytes(b"something else of the user")
    open_files.held.clear()
    _until(page.warned if there else lambda: page.listed() == ["b"])
    assert before.read_bytes() == b"something else of the user" and held.exists() is there


@KINDS
def test_a_file_that_may_not_be_deleted_is_not_tried_again(page, monkeypatch):
    tried = []

    def delete(*a):
        tried.append(a)
        raise PermissionError(13, "read only")
    monkeypatch.setattr(obsrec.fsops, "delete_inside", delete)
    page.click()
    page.answer()
    assert len(tried) == 1 and not page.recorder._still_open and page.left() == ["a", "b"]
    assert ["PermissionError" in d["text"] for w, d in page.said if w == "warn"] == [True]
