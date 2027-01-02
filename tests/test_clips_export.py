"""FSC-0133: what the editor makes goes into the folder for clips, once its drive is awake, and beside the recordings when it is away. Real
windows on a made-up recording; the drive answers when the test says so, and no video is encoded."""
import os
import queue
import threading
import types

import pytest

from fogscout import clipedit, qt_clip
from fogscout.app_recordings import RecordingsTab
from fogscout.recindex import Recording
import test_clip_window
from test_clip_window import _pump, _window

clip, qapp, _no_save_left, pytestmark = test_clip_window.clip, test_clip_window.qapp, test_clip_window._no_save_left, test_clip_window.pytestmark
AWAY = "Das Clip-Laufwerk ist nicht angeschlossen. {} liegt jetzt im normalen Aufnahmeordner unter „Clips“."


@pytest.fixture
def win(qapp, clip, tmp_path, monkeypatch):
    """An editor with a folder for clips of its own, ``win.there``; ``win.answer(folder or None)`` = its drive was asked."""
    def export(path, edit, out, mode, ffmpeg, **kw):
        with open(out, "xb") as f:
            f.write(b"\0" * 2048)
        return True, ""
    monkeypatch.setattr(clipedit, "export", export)
    saved, logs, asked = [], [], []
    w = _window(qapp, clip, tmp_path, on_saved=saved.append, log=lambda text, kind="System": logs.append((text, kind)))
    w.there, w.saved, w.logs, w.asked, w.choice = str(tmp_path / "F" / "Clips"), saved, logs, asked, True
    w.out_now = lambda then: w.choice and not asked.append(then)
    w.answer = lambda folder: asked.pop(0)(folder)
    yield w
    if not w._closed:
        w._closing_asked = True
        w.close()
    _pump(qapp, lambda: False, 0.1)


def _thumb(w):
    w._claude_rows_hold = lambda: True
    w._thumb = "Hex", (1.0, w.path, w.info, 1.0), w._state()
    w.thumb_save()


MADE = {"clip": lambda w: w.save(), "still": lambda w: w.save_still(1.0), "picture": _thumb}


@pytest.mark.parametrize("what", MADE)
@pytest.mark.parametrize("away", [False, True])
def test_it_is_written_once_the_drive_answers(qapp, win, tmp_path, what, away):
    MADE[what](win)
    MADE[what](win)                                                                      # clicked again: it is under way
    assert len(win.asked) == 1 and win.status.text() == "Warte auf das Clip-Laufwerk …" and not os.path.exists(tmp_path / "Clips")
    win.answer(None if away else win.there)
    assert _pump(qapp, lambda: win.saved) and len(win.saved) == 1 and not win.asked
    [out] = win.saved
    assert os.path.dirname(out) == (str(tmp_path / "Clips") if away else win.there) and os.path.isfile(out) and win._last_out == out
    assert os.path.exists(tmp_path / "Clips") is away and os.path.exists(win.there) is not away
    said = AWAY.format(os.path.basename(out))
    assert (said in win.status.text()) is away and ((said, "Fehler") in win.logs) is away
    assert ".." not in win.status.text() and not any(str(tmp_path) in text for text, _kind in win.logs)
    assert win.saved_key[out].rel == "Clips/" + os.path.basename(out)
    MADE[what](win)                                                                      # the next one asks anew
    assert len(win.asked) == 1


@pytest.mark.parametrize("what", MADE)
def test_without_a_choice_it_is_as_ever(qapp, win, tmp_path, what):
    win.choice = False
    MADE[what](win)
    assert _pump(qapp, lambda: win.saved) and os.path.dirname(win.saved[0]) == str(tmp_path / "Clips") and not win.asked
    assert any(win.saved[0] in text for text, _kind in win.logs) and "Laufwerk" not in win.status.text()


def test_what_is_there_when_the_drive_answers_is_written(qapp, win, monkeypatch):
    made = []
    monkeypatch.setattr(clipedit, "export", lambda _p, edit, out, mode, _f, **kw: made.append((edit.seconds(), kw.get("censor"))) or (False, "x"))
    win.save()
    win.preview.add_box([0.1, 0.1, 0.2, 0.2])
    win.censor_box.setChecked(True)
    win.answer(win.there)
    assert _pump(qapp, lambda: made) and made[0][1]


def test_a_window_closed_meanwhile_writes_nothing_and_it_is_said(qapp, win, tmp_path):
    told = []
    win.on_away = lambda what, text: told.append((what, text))
    win.save()
    win._closing_asked = True
    win.close()
    assert _pump(qapp, lambda: win._closed)
    win.answer(win.there)
    _pump(qapp, lambda: False, 0.2)
    assert not win.saved and not os.path.exists(win.there) and not os.path.exists(tmp_path / "Clips")
    assert [kind for text, kind in win.logs if text.startswith("Clip nicht gespeichert")] == ["Fehler"]
    assert [what for what, _text in told] == ["failed"]


def test_closed_during_the_export_it_is_still_said_where_it_lies(qapp, win, monkeypatch):
    told, goes, export = [], threading.Event(), clipedit.export
    win.on_away = lambda what, text: told.append((what, text))
    monkeypatch.setattr(clipedit, "export", lambda *a, **kw: goes.wait(20) and export(*a, **kw))
    win.save()
    win.answer(None)
    win._closing_asked = True
    win.close()
    goes.set()
    assert _pump(qapp, lambda: win.saved)
    assert told[-1] == ("saved", AWAY.format(os.path.basename(win.saved[0])))


@pytest.mark.parametrize("what", MADE)
def test_another_drive_under_that_letter_gets_nothing(qapp, win, monkeypatch, what):
    """It waited for its turn meanwhile."""
    places = iter(["f|rec"] + ["g|rec"] * 9)
    monkeypatch.setattr(qt_clip.filekey, "clip_place", lambda _path: next(places))
    MADE[what](win)
    win.answer(win.there)
    assert _pump(qapp, lambda: not qt_clip._SAVES)
    assert not win.saved and os.listdir(win.there) == []


@pytest.mark.parametrize("error", ["told", "raised"])
def test_what_went_wrong_is_logged_without_the_folder(qapp, win, monkeypatch, caplog, error):
    def export(_path, _edit, out, *_a, **_kw):
        if error == "raised":
            raise PermissionError(13, "Permission denied", out)
        return False, f"{out}.tmp: Permission denied"
    monkeypatch.setattr(clipedit, "export", export)
    win.save()
    win.answer(win.there)
    assert _pump(qapp, lambda: any("nicht gespeichert" in text for text, _kind in win.logs))
    said = caplog.text + " ".join(text for text, _kind in win.logs)
    assert "Permission denied" in said and win.there not in said and repr(win.there)[1:-1] not in said


def test_two_of_one_name_lie_side_by_side(qapp, win):
    for n in (1, 2):
        win.save()
        win.answer(win.there)
        assert _pump(qapp, lambda: len(win.saved) == n)
    assert len(set(win.saved)) == 2 and len(os.listdir(win.there)) == 2


def test_projects_stay_beside_the_recordings(qapp, win, tmp_path):
    win.save()
    win.answer(win.there)
    assert _pump(qapp, lambda: win.saved)
    assert win.clips_dir == str(tmp_path / "Clips") and os.listdir(win.there) == [os.path.basename(win.saved[0])]
    assert os.path.dirname(win._project_folder()) == win.clips_dir


def test_the_folder_that_is_opened_is_the_one_for_clips(win, monkeypatch, tmp_path):
    opened = []
    monkeypatch.setattr(qt_clip.ClipBase, "_open_dir", lambda _win, folder: opened.append(folder))
    for answer in (win.there, None):
        win._open_clips()
        win.answer(answer)
    win.choice = False
    win._open_clips()
    assert opened == [win.there, str(tmp_path / "Clips"), str(tmp_path / "Clips")]


# ------------------------------------------------------------------ the marks as single clips
@pytest.mark.parametrize("answer", ["there", "away", "no choice"])
def test_the_clips_of_the_marks_go_there_too(tmp_path, monkeypatch, answer):
    there, asked, text, said, added = str(tmp_path / "F" / "Clips"), [], [], [], []
    os.makedirs(there)
    path = str(tmp_path / "r.mkv")
    open(path, "wb").close()
    widget = types.SimpleNamespace(winfo_manager=lambda: "", set=text.append, configure=lambda **_k: None, pack=lambda **_k: None)
    recorder = types.SimpleNamespace(folder=lambda: str(tmp_path), add_clip=lambda **k: added.append(k["key"].rel),
                                     clip_folder=lambda then: answer != "no choice" and not asked.append(then))
    app = types.SimpleNamespace(
        recorder=recorder, settings={}, events=queue.Queue(), _log=lambda t, *_a: said.append(t), rec_marks_btn=widget, rec_job_var=widget,
        rec_job_cancel_btn=widget, _rec_editable=lambda _r: path, _rec_protect=lambda *_a: False,
        _rec_selected=lambda: Recording(t=5.0, file="r.mkv", label="Ormond", marks=[60.0, 200.0]))
    for name in ("_rec_marks_progress", "_rec_marks_done"):
        setattr(app, name, types.MethodType(getattr(RecordingsTab, name), app))
    monkeypatch.setattr(clipedit, "probe", lambda _p: types.SimpleNamespace(ok=True, duration=300.0, audio_tracks=0))
    monkeypatch.setattr(clipedit, "cut", lambda _p, _s, _e, out, *_a, **_k: (bool(open(out, "xb").close() or 1), ""))
    os.makedirs(tmp_path / "Clips")
    RecordingsTab._rec_marks_clips(app)
    RecordingsTab._rec_marks_clips(app)                                                 # one job at a time, also while it waits
    if answer != "no choice":
        assert len(asked) == 1 and not [t for t in threading.enumerate() if t.name == "mark-clips"]
        asked[0](there if answer == "there" else None)
    for t in threading.enumerate():
        if t.name == "mark-clips":
            t.join(30)
    while not app.events.empty():
        _kind, do, args = app.events.get()
        do(*args)
    full, empty = (there, str(tmp_path / "Clips")) if answer == "there" else (str(tmp_path / "Clips"), there)
    assert len(os.listdir(full)) == len(added) == 2 and not os.listdir(empty)
    assert said[-1].endswith("Sie liegen jetzt im normalen Aufnahmeordner unter „Clips“.") is (answer == "away") and str(tmp_path) not in said[-1]
