"""Editor projects beside each other: which file a window goes on with when several belong to one recording, one is being
saved, one cannot be read or changed since the folder was looked through. Offscreen; skipped without imageio-ffmpeg."""
import json
import os
import shutil
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import test_editor_project  # noqa: E402
from fogscout import filehash, project, projectsave  # noqa: E402
from test_editor_project import (  # noqa: E402
    FF, _again, _busy, _clips, _close, _closing, _cut, _files, _folder, _idle, _local, _other, _pump, _read, _saved, _window)

clip, held, qapp, reg, unhashed = (getattr(test_editor_project, name) for name in ("clip", "held", "qapp", "reg", "unhashed"))
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")


def _path(tmp_path, n=0):
    return os.path.join(_folder(tmp_path), _files(tmp_path)[n])


def _put(tmp_path, name, raw):
    path = os.path.join(_folder(tmp_path), name + project.EXT)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(raw)
    return path


def _written(qapp, win):
    return _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0 and win._slot.in_flight is None)


def _parts(path):
    return len(json.loads(_read(path))["parts"])


def _first_save_waits(qapp, clip, tmp_path, held, hashed=True):
    """A closed window whose project has no file yet, its first save stands: the slot."""
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert not hashed or _pump(qapp, lambda: win._rec.get("sha256"))
        held.step = 0
        _cut(win, 3.0)
        _cut(win, 8.0)
        win.save_project()
        assert held.reached.wait(60)
        return win._slot
    finally:
        _close(qapp, win)


# ------------------------------------------------------------------ one that cannot be read
def test_a_chosen_project_that_cannot_be_read_leaves_the_others_alone(qapp, unhashed, tmp_path, held):
    _saved(qapp, unhashed, tmp_path, held.reg, 3.0, hashed=False)
    raw, _id = _other(_path(tmp_path), unhashed)
    os.remove(_path(tmp_path))
    held.reg.slots.clear()
    a = _first_save_waits(qapp, unhashed, tmp_path, held, hashed=False)
    b = _put(tmp_path, "0", raw)
    win = _window(qapp, unhashed, tmp_path, held.reg)
    try:
        assert win.notice.key == "verify"
        with open(b, "wb") as fh:
            fh.write(b"{ broken")
        win._load_entry(win._resolution.entries[0], manual=True)
        assert win.notice.key == "broken" and win._pstate == "bound"
        assert win._slot is not a and win._slot.pid is None
        win.notice.choose("ignore")
        _cut(win, 5.0)
        win.save_project()
        held.go()
        assert _written(qapp, win) and win._slot.path not in (a.path, b)
        assert _parts(a.path) == 3 and _read(b) == b"{ broken"
    finally:
        _close(qapp, win)


def test_begin_anew_after_a_failed_look_leaves_the_closed_project(qapp, clip, tmp_path, held, monkeypatch):
    """The folder could not be looked through: the state a closed window left is shown; whoever begins anew writes
    a file of their own."""
    a = _first_save_waits(qapp, clip, tmp_path, held)
    monkeypatch.setattr(project, "scan", lambda _f: 1 / 0)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound") and win.notice.key == "broken"
        assert win._slot is a and len(win.parts) == 3
        win.notice.choose("ignore")
        assert win._slot is not a and win._slot.pid is None
        _cut(win, 10.0)
        win.save_project()
        held.go()
        assert _written(qapp, win) and win._slot.path != a.path
        assert _parts(a.path) == 3 and _parts(win._slot.path) == 4
        own = win._slot
        win._notice_choice("broken", "ignore")                         # an answer that comes late changes nothing any more
        assert win._slot is own
    finally:
        _close(qapp, win)


def test_begin_anew_beside_a_file_that_cannot_be_shown_leaves_the_closed_project(qapp, clip, tmp_path, held, monkeypatch):
    """The same for a file that can be read, but not be made a clip of."""
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    path = _path(tmp_path)
    _closing(qapp, clip, tmp_path, held, 0)
    a, real = next(s for s in held.reg.slots if s.path == path), project.validate

    def validate(data, *args, **kw):
        if data.get("rev", {}).get("seq"):                              # the file's; what is in memory has no number
            raise ValueError("made up")
        return real(data, *args, **kw)
    monkeypatch.setattr(project, "validate", validate)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound") and win.notice.key == "broken"
        assert win._slot is a and len(win.parts) == 3
        win.notice.choose("ignore")
        _cut(win, 10.0)
        win.save_project()
        held.go()
        assert _written(qapp, win) and win._slot.path != path and _parts(path) == 3 and _parts(win._slot.path) == 4
    finally:
        _close(qapp, win)


@pytest.mark.parametrize("how, says", [("nested too deep", "broken"), ("no version", "replaced")])
def test_a_file_that_was_broken_since_it_was_looked_at_is_not_loaded(qapp, clip, tmp_path, reg, monkeypatch, how, says):
    _saved(qapp, clip, tmp_path, reg, 3.0)
    path, real, deep = _path(tmp_path), project.scan, b"[" * 200000
    if how == "no version":
        deep = json.dumps({**json.loads(_read(path)), "version": "x"}).encode("utf-8")

    def scan(folder):
        got = real(folder)
        if threading.current_thread().name == "project-lookup":        # others look through the folder too
            with open(path, "wb") as fh:
                fh.write(deep)
        return got
    monkeypatch.setattr(project, "scan", scan)
    reg.slots.clear()
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert win._pstate == "bound" and win.notice.key == says and win._slot.pid is None
        assert _read(path) == deep
    finally:
        _close(qapp, win)


# ------------------------------------------------------------------ several for one recording
def test_two_files_with_one_id_are_two_projects(qapp, clip, tmp_path, held):
    """A copy of the project file is opened while the original is still being saved."""
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    a = _path(tmp_path)
    data = json.loads(_read(a))
    data["parts"] = [[0.0, 2.0, 1.0], [2.0, 4.0, 1.0], [4.0, 6.0, 1.0], [6.0, 8.0, 1.0]]
    raw = json.dumps(data).encode("utf-8")
    _closing(qapp, clip, tmp_path, held, 0, lambda: _put(tmp_path, "0", raw))
    b = _put(tmp_path, "0", raw)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win.notice.key == "ambiguous") and win._resolution.entries[0].path == b
        win.notice.choose("pick:0")
        assert len(win.parts) == 4 and win._slot.path != a
        win._save_due()
        assert held.reg.wait_idle(0.1) is False and len(_files(tmp_path)) == 2          # looked at only: no file
        _cut(win, 1.0)
        win.save_project()
        held.go()
        assert _written(qapp, win) and win._slot.path not in (a, b) and win._slot.pid != data["id"]
        assert _parts(a) == 3 and _read(b) == raw and _parts(win._slot.path) == 5
        mine = win._slot.path
    finally:
        _close(qapp, win)
    assert held.reg.wait_idle(30)
    again = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: again.notice.key == "ambiguous")
        assert mine in [e.path for e in again._resolution.entries]                       # it can be chosen too
    finally:
        _close(qapp, again)


@pytest.mark.parametrize("saving", [False, True])
def test_several_projects_without_the_check_are_a_choice(qapp, unhashed, tmp_path, held, saving):
    """``saving``: one of the two has no file yet."""
    _saved(qapp, unhashed, tmp_path, held.reg, 3.0, hashed=False)
    raw, pid = _other(_path(tmp_path), unhashed)
    if saving:
        os.remove(_path(tmp_path))
        held.reg.slots.clear()
        _first_save_waits(qapp, unhashed, tmp_path, held, hashed=False)
    b = _put(tmp_path, "0", raw)
    win = _window(qapp, unhashed, tmp_path, held.reg)
    try:
        assert win.notice.key == "verify"
        win.notice.choose("load_unverified")
        assert win.notice.key == "ambiguous" and not win._project_loaded and win._slot.pid is None
        at = [e.path for e in win._resolution.entries]
        assert len(at) == 2 and at[0] == b
        win.notice.choose("pick:1")
        assert win._project_loaded and win._slot.path == at[1] != b and len(win.parts) == (3 if saving else 2)
        assert win._slot.pid != pid and _read(b) == raw
    finally:
        _close(qapp, win)


def test_an_old_project_is_carried_on_in_a_file_of_its_own(qapp, clip, tmp_path, held, monkeypatch):
    """The recording's hash is known only after the window opened, and by it another project that is still being saved."""
    from fogscout import clipedit, sequence
    a = _first_save_waits(qapp, clip, tmp_path, held)
    state = sequence.EditState([clipedit.Part(1.0, 4.0), clipedit.Part(6.0, 9.0)], None, "none", [], 0.0, 0.0, [], False,
                               "pixel")
    assert project.save(project.project_path(str(tmp_path / "Clips"), clip), project.to_dict(state, clip, "Alt", {}))
    monkeypatch.setattr(filehash.hasher().cache, "get", lambda *_a: None)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert win.notice.key == "legacy" and _pump(qapp, lambda: win._rec.get("sha256"))
        win.notice.choose("load_legacy")
        assert [p.start for p in win.parts] == [1.0, 6.0] and win._slot is not a
        held.go()
        assert _written(qapp, win) and win._slot.path != a.path and _parts(a.path) == 3 and _parts(win._slot.path) == 2
    finally:
        _close(qapp, win)


@pytest.mark.parametrize("how", ["asked before", "another path", "hash since"])
def test_a_project_that_is_being_saved_stays_in_the_choice(qapp, clip, tmp_path, held, how):
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    a = _path(tmp_path)
    raw, _id = _other(a, clip)
    _closing(qapp, clip, tmp_path, held, 0 if how == "hash since" else 5, lambda: _put(tmp_path, "0", raw))
    path = clip
    if how == "asked before":
        win = _window(qapp, clip, tmp_path, held.reg)
        try:
            assert _pump(qapp, lambda: win.notice.key == "ambiguous")
        finally:
            _close(qapp, win)
    elif how == "another path":
        path = shutil.copy(clip, str(tmp_path / "anderswo.mkv"))
    else:                                                               # the file is from before the hash was known
        data = json.loads(_read(a))
        data["source"]["sha256"] = None
        with open(a, "wb") as fh:
            fh.write(json.dumps(data).encode("utf-8"))
    win = _window(qapp, path, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound")
        assert win.notice.key == "ambiguous" and not win._project_loaded
        at = [e.path for e in win._resolution.entries]
        assert sorted(at) == sorted([a, os.path.join(_folder(tmp_path), "0" + project.EXT)])
        win.notice.choose(f"pick:{at.index(a)}")
        assert win._project_loaded and win._slot.path == a and len(win.parts) == 3
    finally:
        _close(qapp, win)


def test_another_recording_at_the_same_path_does_not_bring_the_old_project(qapp, clip, tmp_path, held):
    """The slot is known by the path, its project is of what lay there before."""
    path = shutil.copy(clip, str(tmp_path / "runde.mkv"))
    _saved(qapp, path, tmp_path, held.reg, 3.0)
    a = _path(tmp_path)
    data = json.loads(_read(a))
    _closing(qapp, path, tmp_path, held, 5)
    with open(path, "ab") as fh:
        fh.write(b"\0" * 64)
    data["id"], data["source"]["size"], data["source"]["qfp"] = project.new_id(), os.path.getsize(path), filehash.qfp(path)
    data["source"]["sha256"] = projectsave.sha(_read(path))
    b = _put(tmp_path, "0", json.dumps(data).encode("utf-8"))
    win = _window(qapp, path, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound") and win._project_loaded and win._slot.path == b
    finally:
        _close(qapp, win)


# ------------------------------------------------------------------ changed since it was looked at
def test_a_file_that_does_not_say_its_recording_any_more_is_not_loaded(qapp, clip, tmp_path, reg, monkeypatch):
    _saved(qapp, clip, tmp_path, reg, 3.0)
    path, real = _path(tmp_path), project.scan
    data = json.loads(_read(path))
    data["parts"] = [[0.0, 6.0, 1.0]]
    data["source"].update(sha256=None, qfp=None, size=0)
    raw = json.dumps(data).encode("utf-8")

    def scan(folder):
        got = real(folder)
        if threading.current_thread().name == "project-lookup":        # others look through the folder too
            with open(path, "wb") as fh:
                fh.write(raw)
        return got
    monkeypatch.setattr(project, "scan", scan)
    reg.slots.clear()
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound") and win.notice.key == "replaced" and win._slot.path != path
    finally:
        _close(qapp, win)
    assert _read(path) == raw


@pytest.mark.parametrize("known", [True, False])
def test_a_file_put_back_while_it_is_loaded_never_hides_the_newer_state(qapp, clip, tmp_path, held, monkeypatch, known):
    """The save ends after the file was read, then the file is as it was before (a sync client). The state the slot holds is
    shown; without one, what was read is what goes on."""
    from fogscout import qt_editor
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    path = _path(tmp_path)
    old = _read(path)
    _closing(qapp, clip, tmp_path, held, 0)
    slot = next(s for s in held.reg.slots if s.path == path)
    slot.retry_at = held.reg.clock() + 600                                    # it stays known
    real, reads = qt_editor.EditorWindow._read_entry, []

    def read(self, entry):
        got = real(self, entry)
        reads.append(entry)
        if len(reads) == 1:
            held.go()
            assert _parts(path) == 3
            with open(path, "wb") as fh:
                fh.write(old)
            if not known:
                slot.latest = None
        return got
    monkeypatch.setattr(qt_editor.EditorWindow, "_read_entry", read)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        assert len(reads) == 2 and win._slot is slot and len(win.parts) == (3 if known else 2)
        _cut(win, 10.0)
        win.save_project()
        assert _pump(qapp, lambda: slot.status == "conflict" or slot.written_seq >= slot.latest_seq)
        assert (slot.status, _clips(tmp_path)) == (("conflict", [2]) if known else ("saved", [3]))
        slot.retry_at = None
    finally:
        _close(qapp, win)


def test_a_state_of_another_pc_is_not_hidden_by_what_was_saved_here(qapp, clip, tmp_path, held):
    """The slot of the closed window is known still; the other PC counted less far. Its file is shown, and a save asks."""
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    path = _path(tmp_path)
    theirs = json.loads(_read(path))
    _closing(qapp, clip, tmp_path, held, 0)
    slot = next(s for s in held.reg.slots if s.path == path)
    slot.retry_at = held.reg.clock() + 600                                    # it stays known
    held.go()
    assert _parts(path) == 3 and slot.latest is not None
    theirs["rev"].update(writer="another-pc", saved=time.time() + 60)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(theirs, fh)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        assert win._slot is slot and len(win.parts) == 2
        _cut(win, 10.0)
        win.save_project()
        assert _pump(qapp, lambda: slot.status == "conflict") and _parts(path) == 2
        slot.retry_at = None
    finally:
        _close(qapp, win)


def test_a_box_that_was_brought_back_is_there_after_a_second_state_too(qapp, clip, tmp_path, reg):
    """A project that is just being saved is loaded twice: from its file, then from memory."""
    _saved(qapp, clip, tmp_path, reg, 3.0)
    data = json.loads(_read(_path(tmp_path)))
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        win._boxes_come(([list(BOX)], True, None), False)
        win._take_boxes()
        win.preview.selected = 0
        assert win.preview.remove_selected() and win.preview.boxes == []
        win.undo()
        assert win.preview.boxes == [BOX]
        assert win._apply_data(data) is not None and win._apply_data(data) is not None
        win._take_boxes()
        assert win.preview.boxes == [BOX]
    finally:
        win._closing_asked = True
        _close(qapp, win)


@pytest.mark.parametrize("at", ["found", "taken"])
def test_a_save_that_ends_between_two_looks_is_read_from_its_file(qapp, clip, tmp_path, held, monkeypatch, at):
    """The file was put aside when it was read, and the slot is done with (``taken``: gone) when it is to be taken."""
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    path = _path(tmp_path)
    held.reg.slots.clear()
    old = _read(path)
    _closing(qapp, clip, tmp_path, held, 5)
    entry = project.Entry(path, json.loads(old), projectsave.sha(old), os.stat(__file__))
    monkeypatch.setattr(project, "scan", lambda _f: [entry])
    slot, ended = next(s for s in held.reg.slots if s.pid == entry.id), []
    known, newer = held.reg.known, held.reg.newer

    def end():
        if not ended:
            ended.append(1)
            held.go()
            slot.thread.join(30)
            held.reg._prune()
            assert held.reg.slots == []

    def found(keys):
        got = known(keys)
        if entry.id in keys:
            end()
        return got

    def asked(s):
        got = newer(s)
        end()
        return got
    monkeypatch.setattr(held.reg, *(("known", found) if at == "found" else ("newer", asked)))
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound") and ended
        assert win._project_loaded and len(win.parts) == 3 and win._slot.path == path
        _cut(win, 10.0)
        win.save_project()
        assert _idle(qapp, win) and win._slot.status == "saved" and _clips(tmp_path) == [4]
    finally:
        _close(qapp, win)


# ------------------------------------------------------------------ rescue copies
def _renumber(tmp_path, reg, by):
    """The rescue copy lies under a later number than its state has (its own was taken): its name."""
    folder = str(tmp_path / "local")
    name = next(n for n in _local(tmp_path) if ".rettung." in n)
    key, rest = name.rsplit("-", 1)
    new = f"{key}-{int(rest.split('.')[0]) + by:08d}.rettung.json"
    raw = _read(os.path.join(folder, name))
    os.rename(os.path.join(folder, name), os.path.join(folder, new))
    side = os.path.join(folder, name) + projectsave.SIDECAR_EXT
    if os.path.exists(side):
        os.remove(side)
        with open(os.path.join(folder, new) + projectsave.SIDECAR_EXT, "wb") as fh:
            fh.write(projectsave.sidecar_bytes(new, projectsave.sha(raw), len(raw), reg.writer, "rettung", reg.key))
    return new


def test_a_rescue_copy_counts_by_its_state_not_by_its_name(qapp, clip, tmp_path, held, monkeypatch):
    """File 1, rescue copy of 2 under a later number, the write of 3 is running."""
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        with monkeypatch.context() as m:
            m.setattr(projectsave, "write_guarded", _busy)
            _cut(win, 6.0)
            win.save_project()
            assert _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq > 0 and win._slot.in_flight is None)
        _renumber(tmp_path, held.reg, 7)
        held.step = 0
        _cut(win, 9.0)
        win.save_project()
        assert held.reached.wait(60)
    finally:
        _close(qapp, win)
    again = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: again._project_loaded and again._pstate == "bound") and len(again.parts) == 4
    finally:
        _close(qapp, again)
    held.go()
    assert _clips(tmp_path) == [4]


def test_a_rescue_copy_that_is_locked_just_now_is_offered(qapp, clip, tmp_path, reg, monkeypatch):
    _saved(qapp, clip, tmp_path, reg, 3.0)
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        with monkeypatch.context() as m:
            m.setattr(projectsave, "write_guarded", _busy)
            _cut(win, 8.0)
            win.save_project()
            assert _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq > 0)
            reg.stop()                                                        # the program ends here
    finally:
        _close(qapp, win)

    def locked(path, *a, **k):
        if ".rettung.json" in str(path) and str(path).endswith(".json"):
            raise PermissionError(13, "in use")
        return open(path, *a, **k)
    later = _again(tmp_path)
    try:
        with monkeypatch.context() as m:
            m.setattr(projectsave, "open", locked, raising=False)
            win = _window(qapp, clip, tmp_path, later)
            assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
            assert len(win.parts) == 2 and win.notice.key == "rescue"
            win.notice.choose("restore_rescue")                              # still locked: asked again
            assert len(win.parts) == 2
            win._status_tick()
            assert win.notice.key == "rescue"
        win.notice.choose("restore_rescue")
        assert len(win.parts) == 3 and _idle(qapp, win) and _clips(tmp_path) == [3]
        assert not any(".rettung." in n for n in _local(tmp_path))
    finally:
        _close(qapp, win)
        later.wait_idle(10)
        later.stop()


# ------------------------------------------------------------------ what the preview hands over
def test_the_range_of_the_preview_never_replaces_a_state_that_is_being_saved(qapp, clip, tmp_path, held):
    """No file yet, the first save is running: its cut is shown, and the range asked about."""
    a = _first_save_waits(qapp, clip, tmp_path, held)
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), sound=False, registry=held.reg)
    win.show()
    try:
        assert win._pstate == "loading"
        win.take_over(1.0, 5.0, 2.0)
        assert _pump(qapp, lambda: win._pstate == "bound")
        assert win._slot is a and len(win.parts) == 3 and win.notice.key == "take_over"
    finally:
        _close(qapp, win)


def test_a_sound_chosen_in_the_preview_waits_for_a_window_that_takes_it(qapp, unhashed, tmp_path, reg):
    """The big editor was closed while it still asked about the project: the next one gets the choice too."""
    from fogscout import qt_clip
    _saved(qapp, unhashed, tmp_path, reg, 3.0, hashed=False)
    small = qt_clip.ClipWindow(unhashed, [], str(tmp_path / "Clips"), sound=False, compact=True)
    try:
        assert _pump(qapp, lambda: small.preview._img is not None)
        small._sound_set.add("clip")
        small._muted = True
        for last in (False, True):
            big = _window(qapp, unhashed, tmp_path, reg)
            try:
                assert big.notice.key == "verify"
                big.take_over(0.0, big.info.duration, 0.0, sound=small.sound_over())
                assert small.sound_over()[2] == {"clip"}
                if last:
                    big.notice.choose("load_unverified")
                    assert small.sound_over()[2] == set()
                    small._muted, small._sound_set = False, {"clip"}
                    came = small.sound_over()
                    small._muted = True                                  # changed again before it was taken
                    came[3]()
                    assert small._sound_set == {"clip"}
            finally:
                big._closing_asked = True
                _close(qapp, big)
    finally:
        small.close()


BOX = [0.1, 0.1, 0.2, 0.2]


def _drag_box(win, by=(0.3, 0.3), corner=False):
    """The one box moved (or its lower right corner) with the mouse. Returns it."""
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    pv = win.preview
    if not pv.editing:
        pv.set_editing(True)
    x, y, w, h = pv.boxes[0][:4]
    at = (x + w, y + h) if corner else (x + w / 2, y + h / 2)

    def mouse(kind, held, point):
        r = pv.recording_rect()
        pos = QPointF(r.x() + point[0] * r.width(), r.y() + point[1] * r.height())
        ev = QMouseEvent(kind, pos, pv.mapToGlobal(pos), Qt.NoButton if kind == QEvent.MouseMove else Qt.LeftButton, held, Qt.NoModifier)
        {QEvent.MouseButtonPress: pv.mousePressEvent, QEvent.MouseMove: pv.mouseMoveEvent,
         QEvent.MouseButtonRelease: pv.mouseReleaseEvent}[kind](ev)
    mouse(QEvent.MouseButtonPress, Qt.LeftButton, at)
    for part in (0.5, 1.0):
        mouse(QEvent.MouseMove, Qt.LeftButton, (at[0] + by[0] * part, at[1] + by[1] * part))
    mouse(QEvent.MouseButtonRelease, Qt.NoButton, (at[0] + by[0], at[1] + by[1]))
    assert len(pv.boxes) == 1 and pv.boxes[0] != BOX
    return list(pv.boxes[0])


@pytest.mark.parametrize("then, there", [("removed", False), ("removed and back", True), ("moved", True), ("made larger", True),
                                         ("removed, back and moved", True), ("moved and back", True), ("moved, back and again", True),
                                         ("removed, back and again", False), ("nothing", True)])
def test_a_box_that_was_removed_does_not_come_with_the_next_project(qapp, clip, tmp_path, reg, then, there):
    _saved(qapp, clip, tmp_path, reg, 3.0)
    raw, _id = _other(_path(tmp_path), clip)
    _put(tmp_path, "0", raw)
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win.notice.key == "ambiguous")
        win._boxes_come(([list(BOX)], True, None), False)
        win._take_boxes()
        assert win.preview.boxes == [BOX]
        if then.startswith("removed"):
            win.preview.selected = 0
            assert win.preview.remove_selected() and win.preview.boxes == []
        if then.startswith("removed") and then != "removed":
            win.undo()
            assert win.preview.boxes == [BOX]
        if then == "removed, back and again":
            win.redo()
            assert win.preview.boxes == []
        lies = BOX
        if then == "made larger" or "moved" in then.replace("removed", ""):
            lies = _drag_box(win, corner=then == "made larger")
        if then.startswith("moved, back") or then == "moved and back":
            win.undo()
            assert win.preview.boxes == [BOX]
            if then == "moved and back":
                lies = BOX
            else:
                win.redo()
        win.notice.choose("pick:0")
        assert win._project_loaded and win.preview.boxes == ([pytest.approx(lies, abs=1e-4)] if there else [])
        win._boxes_come(([list(BOX)], True, None), False)                     # drawn there anew
        win._take_boxes()
        assert BOX in win.preview.boxes
    finally:
        win._closing_asked = True
        _close(qapp, win)


OTHER = [0.6, 0.6, 0.2, 0.2]


def _two(qapp, path, tmp_path, reg, hashed=True, change=lambda win: None):
    """Two projects of the recording, no window: the names of their files."""
    win = _window(qapp, path, tmp_path, reg)
    try:
        assert not hashed or _pump(qapp, lambda: win._rec.get("sha256"))
        change(win)
        _cut(win, 3.0)
        win.save_project()
        assert _written(qapp, win)
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30)
    raw, _id = _other(_path(tmp_path), path)
    _put(tmp_path, "0", raw)
    return _files(tmp_path)


@pytest.mark.parametrize("second", ["another box", "nothing new"])
def test_what_was_handed_over_first_comes_with_the_chosen_project_too(qapp, clip, tmp_path, reg, monkeypatch, second):
    """„Grosser Editor …“ twice while the question is open which project it is to be."""
    _two(qapp, clip, tmp_path, reg, change=lambda win: win._clip_sound_set(False))
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win.notice.key == "ambiguous")
        monkeypatch.setattr(win, "_one_track", lambda: True)
        took = []
        win.take_over(0.0, win.info.duration, 0.0, sound=({"clip": True}, {}, {"clip"}, lambda: took.append("sound")),
                      boxes=([list(BOX)], True, lambda: took.append(1)))
        assert win.preview.boxes == [BOX]                                       # it is hidden at once
        early = list(took)
        win.take_over(0.0, win.info.duration, 0.0, sound=({"clip": True}, {}, set(), lambda: took.append("sound")),
                      boxes=([list(OTHER)] if second == "another box" else [], False, lambda: took.append(2)))
        want = [BOX, OTHER] if second == "another box" else [BOX]
        assert win.preview.boxes == want and win.notice.key == "ambiguous"
        win.notice.choose("pick:0")
        assert win._project_loaded and win.preview.boxes == want and win.censor_box.isChecked()
        assert not win._muted
        assert early == [1] and took == [1, 2, "sound"]                         # the sound only with a project
    finally:
        win._closing_asked = True
        _close(qapp, win)


def test_a_box_that_was_removed_stays_removed_when_more_come(qapp, clip, tmp_path, reg):
    _two(qapp, clip, tmp_path, reg)
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win.notice.key == "ambiguous")
        win._boxes_come(([list(BOX)], True, None), False)
        win._take_boxes()
        win.preview.selected = 0
        assert win.preview.remove_selected()
        win._boxes_come(([list(OTHER)], True, None), False)
        win._take_boxes()
        assert win.preview.boxes == [OTHER]
        win.notice.choose("pick:0")
        assert win._project_loaded and win.preview.boxes == [OTHER]
    finally:
        win._closing_asked = True
        _close(qapp, win)


@pytest.mark.parametrize("hashed", [True, False])
@pytest.mark.parametrize("end", ["one of them", "none of them", "closed", "saved by hand", "cut"])
def test_nothing_is_saved_while_it_is_open_which_project_it_is(qapp, tmp_path, reg, request, end, hashed):
    path = request.getfixturevalue("clip" if hashed else "unhashed")
    files = _two(qapp, path, tmp_path, reg, hashed)
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(path, [], str(tmp_path / "Clips"), sound=False, registry=reg)
    win.show()
    try:
        win.take_over(1.0, 5.0, 2.0, boxes=([list(BOX)], True, None))
        assert _pump(qapp, lambda: win.notice.key == ("ambiguous" if hashed else "verify"))
        if not hashed:
            win.notice.choose("load_unverified")
        assert win.notice.key == "ambiguous" and [(p.start, p.end) for p in win.parts] == [(1.0, 5.0)] and win.preview.boxes == [BOX]

        def due():
            win._status_tick()
            win._save_due()
            win._safety_net()
            assert reg.wait_idle(30)
            return len(_files(tmp_path)) - len(files)

        def written():                          # a file another program holds for a moment is written again by itself
            return _pump(qapp, lambda: due() == 1)
        assert due() == 0
        win.take_over(1.0, 6.0, 2.0)                                              # and once more
        assert due() == 0 and [(p.start, p.end) for p in win.parts] == [(1.0, 6.0)] and win.notice.key == "ambiguous"
        win.undo()
        win.undo()
        assert due() == 0
        win.redo()
        win.redo()
        if end == "one of them":
            win.notice.choose("pick:0")
            assert win._project_loaded and win.preview.boxes == [BOX] and win.notice.key == "take_over"
            assert due() == 0
            win.notice.choose("take")
            assert [(p.start, p.end) for p in win.parts] == [(1.0, 6.0)]
        elif end == "none of them":
            pos = win.pos
            win.notice.choose("ignore")
            assert written() and win.pos == pos and win.notice.key is None and win._pending_take_over is None
        elif end == "saved by hand":
            win.save_project()
            assert _written(qapp, win) and due() == 1
        elif end == "cut":
            _cut(win, 3.0)
            assert written() and win.notice.key == "ambiguous"
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30)
    if end == "closed":
        assert _files(tmp_path) == files
        win = _window(qapp, path, tmp_path, reg)                                    # the box is not lost with it
        try:
            assert _pump(qapp, lambda: win.notice.key == ("ambiguous" if hashed else "verify"))
            if not hashed:
                win.notice.choose("load_unverified")
            assert win.preview.boxes == [BOX]
        finally:
            _close(qapp, win)


def test_a_question_that_took_the_place_of_the_choice_ends_it(qapp, clip, tmp_path, reg):
    files = _two(qapp, clip, tmp_path, reg)
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win.notice.key == "ambiguous")
        win.take_over(1.0, 5.0, 2.0)
        win._save_due()
        assert reg.wait_idle(30) and _files(tmp_path) == files
        win.notice.show_notice("local", "x", [("ignore", "x")])
        win._status_tick()
        win._save_due()
        assert _written(qapp, win) and len(_files(tmp_path)) == 3
    finally:
        _close(qapp, win)


def test_a_project_that_is_being_saved_is_in_a_choice_of_several_too(qapp, clip, tmp_path, held):
    files = _two(qapp, clip, tmp_path, held.reg)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win.notice.key == "ambiguous")
        win.notice.choose("ignore")
        held.step = 0
        _cut(win, 3.0)
        _cut(win, 8.0)
        win.save_project()
        assert held.reached.wait(60)
        a = win._slot
    finally:
        _close(qapp, win)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win.notice.key == "ambiguous") and _files(tmp_path) == files
        at = [e.path for e in win._resolution.entries]
        assert len(at) == 3 and a.path in at
        win.notice.choose(f"pick:{at.index(a.path)}")
        assert win._project_loaded and win._slot is a and len(win.parts) == 3
    finally:
        _close(qapp, win)


# ------------------------------------------------------------------ a project file that got another name
@pytest.mark.parametrize("when", ["change after it", "no change", "while it is saved"])
def test_a_renamed_project_file_does_not_hide_what_is_newer(qapp, clip, tmp_path, held, when):
    """The window was open meanwhile; its state is known still when the next one opens."""
    reg = held.reg
    _saved(qapp, clip, tmp_path, reg, 3.0)
    a, b = _path(tmp_path), os.path.join(_folder(tmp_path), "Mein Projekt" + project.EXT)
    if when == "while it is saved":
        _closing(qapp, clip, tmp_path, held, 0)
        slot = next(s for s in reg.slots if s.path == a)
        os.rename(a, b)
    else:
        win = _window(qapp, clip, tmp_path, reg)
        try:
            assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound") and _idle(qapp, win)
            os.rename(a, b)
            slot = win._slot
            if when == "change after it":
                _cut(win, 8.0)
                win.save_project()
                assert _pump(qapp, lambda: slot.status == "missing" and slot.reason == "renamed")
            slot.retry_at = reg.clock() + 600                                    # it stays known
        finally:
            _close(qapp, win)
    old = _read(b)
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        assert win._slot is slot and len(win.parts) == (2 if when == "no change" else 3)
        held.go()
        if when == "no change":
            _cut(win, 8.0)
            win.save_project()
        assert _pump(qapp, lambda: slot.status == "missing")
        win._status_tick()
        assert win.notice.key == "missing" and _files(tmp_path) == [os.path.basename(b)] and _read(b) == old
        slot.retry_at = None
    finally:
        _close(qapp, win)
