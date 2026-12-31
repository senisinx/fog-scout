"""FSC-0080 package H: „Exportieren“ asks what the clip is for – each choice with its format, one sound track, the file on the
clipboard for Discord and only then, and the clips list knows which ones went there. Generated recordings; nothing is sent."""
import json
import math
import os
import re
import subprocess
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, encoders, obsrec  # noqa: E402

FF = obsrec.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
INFO = clipedit.Info(60, 1920, 1080, 60)


# ---- the formats, without a window
def test_more_room_than_a_clip_needs_makes_it_no_larger():
    assert clipedit.discord_plan(10, 500, INFO) == (clipedit.MAX_VIDEO_KBPS, 1080, 60.0)
    assert clipedit.discord_plan(600, 500, INFO)[0] < clipedit.MAX_VIDEO_KBPS                      # ten minutes need it all
    assert clipedit.discord_plan(30, 10, INFO)[0] < 2600


def test_how_long_a_clip_for_each_may_be():
    longest = {p: clipedit.purpose_max_s(p) for p in clipedit.PURPOSES}
    assert 280 < longest["discord"] < 320 and longest["discord"] < longest["discord25"] < longest["discord50"] < longest["nitro"]
    assert (longest["short"], longest["gif"]) == (180, 60)
    assert all(longest[p] == math.inf for p in ("youtube", "fast", "exact"))
    for p, (mode, target) in clipedit.PURPOSES.items():
        assert mode in clipedit.MODES and (target in clipedit.TARGETS_MB) == (mode == "discord"), p


# ---- the clips list
def test_the_index_keeps_what_went_to_discord_and_reads_older_ones(tmp_path):
    old = {"file": "alt.mp4", "t": 5.0, "kind": "clip"}
    (tmp_path / obsrec.CLIPS_INDEX).write_text(json.dumps(old) + "\n" + json.dumps({**old, "file": "x.mp4", "shared": "ja"}) + "\n",
                                               encoding="utf-8")
    clips = obsrec.load_clips(str(tmp_path))
    assert [(c.file, c.shared) for c in clips] == [("alt.mp4", False), ("x.mp4", False)]
    obsrec.save_clips(str(tmp_path), clips + [obsrec.Clip("neu.mp4", t=9.0, shared=True)])
    again = obsrec.load_clips(str(tmp_path))
    assert {c.file: c.shared for c in again} == {"alt.mp4": False, "x.mp4": False, "neu.mp4": True}
    assert [c.file for c in obsrec.select_clips(again, hide_shared=True)] == ["alt.mp4", "x.mp4"]
    assert len(obsrec.select_clips(again)) == 3


@pytest.mark.parametrize("shared", [True, False])
def test_a_clip_for_discord_is_marked_and_not_uploaded_by_itself(tmp_path, shared):
    from fogscout.app_recordings import RecordingsTab
    added, sent, out = [], [], str(tmp_path / "a.mp4")
    app = SimpleNamespace(recorder=SimpleNamespace(folder=lambda: str(tmp_path), add_clip=lambda **m: added.append(m)),
                          _in_clips=lambda _p: True, _yt_auto_clip=lambda name, *a, **k: sent.append(name))
    r = SimpleNamespace(t=1.0, map_id="", label="", role="", killer="", farming=False)
    win = SimpleNamespace(saved_mix={}, saved_seconds={out: 3.0}, saved_shared={out: shared}, saved_key={out: None})
    RecordingsTab._clip_saved(app, r, out, win)
    assert added[0]["shared"] is shared and sent == ([] if shared else [out])


# ---- the editor
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut  # noqa: E402

from fogscout import qt_clip  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402
import test_clip_export as sounds  # noqa: E402

qapp, reg, editor = zoom.qapp, zoom.reg, zoom.editor                                        # the fixtures


@pytest.fixture
def settings():
    return {"clip_purpose": "", "clip_mode": "copy", "clip_target_mb": 50}


@pytest.fixture
def opened(editor, settings):
    def make(path=None, **kw):
        kw.setdefault("encoding", encoders.Encoding())                 # by the CPU: the same on every PC
        win = editor(path, mode=settings["clip_mode"], target_mb=settings["clip_target_mb"], on_setting=settings.__setitem__, **kw)
        win.purpose_now = lambda: settings["clip_purpose"]
        return win
    yield make
    QGuiApplication.clipboard().clear()      # a file left there outlives the QApplication: Python crashed at its end


@pytest.fixture
def written(monkeypatch):
    """Exports that only write a file, each when ``go`` lets it; [(mode, target, name)]. ``fail``: with this reason."""
    import threading
    state = SimpleNamespace(calls=[], mixes=[], fail="", go=threading.Event())
    state.go.set()

    def export(path, edit, out, mode="exact", ffmpeg=None, run=None, target_mb=None, **kw):
        state.calls.append((mode, target_mb, os.path.basename(out)))
        state.mixes.append(kw["mix"])
        state.go.wait(20)
        if state.fail:
            return False, state.fail
        with open(out, "wb") as fh:
            fh.write(b"x")
        return True, ""
    monkeypatch.setattr(clipedit, "export", export)
    yield state
    state.go.set()


@pytest.fixture
def board(qapp):
    """The clipboard with something of the user's on it; () → the file names there, or that text."""
    def now():
        mime = QGuiApplication.clipboard().mimeData()
        return [os.path.basename(u.toLocalFile()) for u in mime.urls()] or mime.text()
    QGuiApplication.clipboard().setText("mine")
    assert now() == "mine"
    yield now
    QGuiApplication.clipboard().clear()


def _done(qapp, win):
    assert zoom._pump(qapp, lambda: not any(j.win is win for j in qt_clip._SAVES), 240)       # a real export on a slow PC


def _menu(win):
    win._export_menu()
    menu = win._menu
    words = lambda a: re.sub("\t(?!.* MB$).*", "", a.text()).replace("\t", ", ")      # noqa: E731 – the size stands in a column of its own
    top = [(words(a), a.isEnabled(), a) for a in menu.actions() if a.text()]
    if hasattr(win, "page_bar"):                                               # the big editor
        assert top.pop()[0] == "Vorher prüfen lassen: KI und Vorlagen …"       # FSC-0080: only the way there
    files = [(words(a), a.isEnabled(), a) for a in next(a for _t, _e, a in top if a.menu()).menu().actions() if a.text()]
    menu.hide()
    return top, files


@needs_ffmpeg
def test_each_choice_has_its_format_and_what_is_set_stays(opened, settings, written, qapp):
    win = opened()
    top, files = _menu(win)
    assert [t for t, _e, _a in top] == ["Discord, 10 MB", "Discord Nitro, 500 MB", "YouTube", "Short", "Datei …"]
    assert [t for t, _e, _a in files] == ["Wie unter „Format und Qualität“ eingestellt: Schnell (ohne Neukodieren)", "Schnell (ohne Neukodieren)",
                                          "Genau (neu kodiert)", "Discord, 25 MB", "Discord, 50 MB", "GIF (ohne Ton)"]
    assert all(on for _t, on, _a in top + files)
    for _t, _e, line in top[:4] + files:
        line.trigger()
        _done(qapp, win)
    assert [(m, t) for m, t, _n in written.calls] == [("discord", 10), ("discord", 500), ("exact", 50), ("shorts", 50), ("copy", 50),
                                                      ("copy", 50), ("exact", 50), ("discord", 25), ("discord", 50), ("gif", 50)]
    assert written.calls[-1][2].endswith(".gif")
    assert (settings["clip_mode"], settings["clip_target_mb"], win.mode_box.currentData()) == ("copy", 50, "copy")


@needs_ffmpeg
def test_ctrl_e_asks_once_and_then_takes_the_last_choice(opened, settings, written, qapp):
    win = opened()
    ctrl_e = next(s for s in win.findChildren(QShortcut) if QKeySequence("Ctrl+E") in s.keys())
    ctrl_e.activated.emit()
    assert win._menu.isVisible() and written.calls == []
    win._menu.close()
    win.export_for("youtube")
    ctrl_e.activated.emit()
    _done(qapp, win)
    assert [m for m, _t, _n in written.calls] == ["exact", "exact"] and settings["clip_purpose"] == "youtube"
    top, _files = _menu(win)
    assert [t for t, _e, _a in top] == ["YouTube", "Discord, 10 MB", "Discord Nitro, 500 MB", "Short", "Datei …"]
    settings["clip_purpose"] = "gif"                                              # chosen in another editor
    assert _menu(win)[0][0][0] == "GIF (ohne Ton)"
    settings["clip_purpose"] = "weg"                                              # of a newer version
    assert _menu(win)[0][0][0] == "Discord, 10 MB"


@needs_ffmpeg
def test_the_button_under_export_takes_what_is_set_there(opened, settings, written, qapp, board):
    win = opened()
    win.mode_box.setCurrentIndex(win.mode_box.findData("discord"))
    win.export_btn.click()
    _done(qapp, win)
    assert [(m, t) for m, t, _n in written.calls] == [("discord", 50)] and settings["clip_purpose"] == "set"
    assert board() == "mine" and win.saved_shared == {win._last_out: True}
    assert _menu(win)[0][0][0] == "Wie unter „Format und Qualität“ eingestellt: Für Discord (Zielgrösse), 50 MB"


@needs_ffmpeg
def test_what_does_not_fit_says_so_before_the_export(opened, qapp, monkeypatch):
    win = opened()
    monkeypatch.setattr(win, "edit_plan", lambda: SimpleNamespace(seconds=lambda: 400.0))
    top, files = _menu(win)
    assert [(t, on) for t, on, _a in top] == [("Discord, 10 MB – zu lang (höchstens 4:59 min)", False), ("Discord Nitro, 500 MB", True),
                                              ("YouTube", True), ("Short – zu lang (höchstens 3:00 min)", False), ("Datei …", True)]
    assert [on for _t, on, _a in files] == [True, True, True, True, True, False]


@needs_ffmpeg
def test_only_a_finished_clip_for_discord_is_on_the_clipboard(opened, written, qapp, board, monkeypatch):
    win = opened()
    win.export_for("youtube")
    _done(qapp, win)
    assert board() == "mine" and win.status.text().startswith("Gespeichert: ")
    written.fail = "Platte voll"
    win.export_for("discord")
    _done(qapp, win)
    assert board() == "mine" and "Platte voll" in win.status.text()
    written.fail = ""
    win.export_for("discord")
    _done(qapp, win)
    first = os.path.basename(win._last_out)
    assert board() == [first] and win.status.text().startswith(f"Kopiert: {first}") and "Zwischenablage ist überschrieben" in win.status.text()
    assert list(win.saved_shared.values()) == [False, True]                       # the failed one's name was free again
    monkeypatch.setattr(qt_clip, "copy_files", lambda _paths: False)              # another program holds it
    win.export_for("nitro")
    _done(qapp, win)
    assert board() == [first] and "nicht kopiert" in win.status.text()


@needs_ffmpeg
def test_two_exports_one_after_the_other_and_one_of_a_closed_window(opened, editor, written, qapp, board):
    win = opened()
    written.go.clear()
    win.export_for("discord")
    win.export_for("youtube")
    assert "wartet" in win.status.text()
    written.go.set()
    _done(qapp, win)
    assert [m for m, _t, _n in written.calls] == ["discord", "exact"] and board() == [written.calls[0][2]]
    QGuiApplication.clipboard().setText("mine")
    written.go.clear()
    win.export_for("discord")
    saved = []
    win.on_saved = saved.append
    editor.close(win)
    written.go.set()
    _done(qapp, win)
    assert len(saved) == 1 and board() == "mine"                                   # nobody is told any more: not replaced either


@needs_ffmpeg
def test_an_export_stopped_by_quitting_leaves_the_clipboard(opened, written, qapp, board):
    win = opened()
    written.go.clear()
    written.fail = "gestoppt"
    win.export_for("discord")
    assert zoom._pump(qapp, lambda: written.calls, 20)
    for job in qt_clip._SAVES:
        job.stop()
    written.go.set()
    _done(qapp, win)
    assert board() == "mine" and "abgebrochen" in win.status.text()


@needs_ffmpeg
@pytest.mark.parametrize("way", ["menu", "again", "still"])
def test_nothing_is_written_while_no_box_hides_the_names(opened, settings, written, qapp, way):
    settings["clip_purpose"] = "youtube"
    win = opened(censor_on=True)
    win.notice.show_notice("zoom_boxes", "Vorher.", [("ok", "Verstanden")])

    def go():
        {"menu": lambda: win.export_for("discord"), "again": win.export_last, "still": lambda: win.save_still(1.5)}[way]()

    go()
    assert win.notice.key == "no_box" and not qt_clip._SAVES and settings["clip_purpose"] == "youtube"
    win.notice.choose("ignore")
    assert win.notice.key == "zoom_boxes" and not qt_clip._SAVES                    # what the bar had said before
    go()
    win.notice.choose("names_box")
    assert len(win.preview.boxes) == 1 and win.notice.key == "zoom_boxes" and not qt_clip._SAVES
    win.preview.selected = 0
    win.preview.remove_selected()
    go()
    assert win.notice.key == "no_box"
    win.undo()                                                                      # a box again: nothing to ask
    assert len(win.preview.boxes) == 1 and win.notice.key == "zoom_boxes"
    win.preview.selected = 0
    win.preview.remove_selected()
    go()
    win.notice.choose("unhidden")
    assert not win.censor_box.isChecked()
    assert zoom._pump(qapp, lambda: not qt_clip._SAVES, 30)
    done = [f for f in os.listdir(win.clips_dir) if os.path.isfile(os.path.join(win.clips_dir, f))]
    assert len(done) == 1 and ("0-01" in done[0]) is (way == "still")
    assert [m for m, _t, _n in written.calls] == {"menu": ["discord"], "again": ["exact"], "still": []}[way]


@needs_ffmpeg
def test_the_question_about_the_sound_keeps_what_the_export_is_for(opened, written, qapp, monkeypatch):
    win = opened()
    heard = {win.path: (("mic",), (), (1, 2), False)}
    monkeypatch.setattr(win, "_heard", lambda purpose: heard)
    monkeypatch.setattr(win, "_save_check", lambda: lambda: True)
    win.export_for("discord")
    assert written.calls == [] and win.notice.key == "still_heard"
    win._notice_choice("still_heard", "export_anyway")
    _done(qapp, win)
    assert [(m, t) for m, t, _n in written.calls] == [("discord", 10)]
    monkeypatch.setattr(win, "_save_check", lambda: lambda: False)                 # replaced while it waited: it ends there
    win.export_for("discord25")
    _done(qapp, win)
    assert len(written.calls) == 1 and "inzwischen ersetzt" in win.status.text()


@needs_ffmpeg
@pytest.mark.parametrize("what", ["the cut", "handed over", "the sound", "the format", "the target size", "nothing"])
@pytest.mark.parametrize("question", ["no_box", "still_heard"])
def test_a_yes_counts_for_the_export_that_was_asked_about(opened, settings, written, qapp, tmp_path, monkeypatch, question, what):
    settings["clip_mode"] = "gif" if what == "the format" else "discord"
    path = sounds._recording(tmp_path / "one.mkv", tones=(500,), seconds=6)
    win = opened(path, censor_on=question == "no_box")
    if question == "still_heard":
        monkeypatch.setattr(win, "_heard", lambda purpose: {path: (("mic",), (), (1, 2), False)})
        monkeypatch.setattr(win, "_save_check", lambda: lambda: True)
    assert zoom._pump(qapp, lambda: win._pstate == "bound", 20)
    win.take_over(1.0, 3.0, 1.0)
    win.clip_sound.click()
    win.export_btn.click()
    assert win.notice.key == question and written.calls == []
    if what == "the cut":
        win.timeline.select(0)
        win.goto(1.0)
        win.split_at_playhead()
    elif what == "handed over":
        win.take_over(5.0, 5.8, 5.0)
    elif what == "the sound":
        win.clip_sound.click()
    elif what == "the format":
        win.mode_box.setCurrentIndex(win.mode_box.findData("exact"))
    elif what == "the target size":
        win.target_box.setCurrentIndex(win.target_box.findData(10))
    yes = {"no_box": "unhidden", "still_heard": "export_anyway"}[question]
    win.notice.choose(yes)
    if what != "nothing":
        assert not qt_clip._SAVES and written.calls == [] and win.censor_box.isChecked() is (question == "no_box")
        assert win.status.text() == "Der Schnitt hat sich inzwischen geändert – bitte noch einmal."
        if question == "no_box":
            assert win.notice.key != question
            win.export_btn.click()
        assert win.notice.key == question and written.calls == []                   # asked again, about what it is now
        win.notice.choose(yes)
    _done(qapp, win)
    assert len(written.calls) == 1


@needs_ffmpeg
def test_a_yes_to_a_still_counts_for_that_picture(opened, settings, qapp):
    """The moment is the one it was asked for; the cut has no say in it, a frame has."""
    win = opened(censor_on=True)
    assert zoom._pump(qapp, lambda: win._pstate == "bound", 20)
    win.save_still(1.5)
    win.take_over(2.0, 3.0, 2.5)
    win.notice.choose("unhidden")
    assert zoom._pump(qapp, lambda: not qt_clip._SAVES, 30)
    assert ["0-01" in f for f in os.listdir(win.clips_dir) if f.endswith(".png")] == [True]
    win.censor_box.setChecked(True)
    win.preview.clear_boxes()                                          # on brought the one on the names
    win.save_still(1.5)
    win.preview.crop, now = (0.1, 0.1, 0.5, 0.5), win.crop_box
    now.setCurrentIndex(next(i for i in range(now.count()) if now.itemData(i) not in ("none", "content")))
    win.notice.choose("unhidden")
    assert not qt_clip._SAVES and win.censor_box.isChecked() and win.notice.key != "no_box"


def _heard(path, tone):
    """The loudest moment of ``tone`` Hz in dB."""
    err = subprocess.run([FF, "-hide_banner", "-i", path, "-vn", "-af", f"bandpass=f={tone}:width_type=h:w=40,bandpass=f={tone}:"
                          "width_type=h:w=40,volumedetect", "-f", "null", "-"], stdin=subprocess.DEVNULL, capture_output=True,
                         timeout=60).stderr.decode()
    return float(re.search(r"max_volume: (-?[\d.]+) dB", err)[1])


@needs_ffmpeg
@pytest.mark.parametrize("purpose", ["discord", "nitro", "youtube", "short", "fast"])
def test_a_clip_has_one_sound_track_with_what_is_switched_on(opened, qapp, tmp_path, purpose):
    path = sounds._recording(tmp_path / "round.mkv", tones=(300, *sounds.TONES.values()), seconds=3)
    win = opened(path, mix_on={"dbd": True, "discord": False, "mic": False, "other": False}, sound_known=lambda p: ("round", 31))
    win.parts = [Part(0, 2)]
    win.export_for(purpose)
    _done(qapp, win)
    assert win._last_out, win.status.text()
    assert clipedit.probe(win._last_out, FF).audio_tracks == 1
    game = _heard(win._last_out, sounds.TONES["dbd"])
    assert all(_heard(win._last_out, sounds.TONES[s]) < game - 25 for s in ("discord", "mic", "other"))


@needs_ffmpeg
def test_the_progress_is_told_while_the_status_speaks_of_the_export(opened, qapp, tmp_path, monkeypatch):
    path = sounds._recording(tmp_path / "round.mkv", seconds=12)
    win, seen = opened(path), []
    win.parts = [Part(0, 12)]
    real = win._save_progress

    def note(out, percent):
        real(out, percent)
        seen.append((percent, win.status.text(), win.busy.value()))
    win.bridge.handlers["save_progress"] = [note]
    win.export_for("short")
    _done(qapp, win)
    told = [p for p, _t, _b in seen]
    assert len(told) >= 2 and told == sorted(told) and 0 <= told[0] and told[-1] <= 99
    assert all(t.endswith(f"… {p} %") and b == p for p, t, b in seen)
    win.status.setText("etwas anderes")
    monkeypatch.setattr(qt_clip, "_SAVES", [SimpleNamespace(out="a.mp4", win=None)])
    real("a.mp4", 50)
    assert win.status.text() == "etwas anderes"


# ---- the tiles
def test_a_tile_carries_both_labels(qapp, tmp_path):
    from fogscout import qt_gallery
    g = qt_gallery.ShotGallery(None, dark=True)
    try:
        g.resize(420, 320)
        path = str(tmp_path / "a.png")

        def picture(*labels):
            g.set_items([(path, "Map", "heute", *labels)])
            g.show()
            assert zoom._pump(qapp, lambda: path in g._pix)            # „Kein Vorschaubild“, no longer „Bild wird erstellt …“
            return g.grab().toImage()
        none, kind, both = picture("", ""), picture("Clip", ""), picture("Clip", "geteilt")
        assert g.item(0).data(qt_gallery.INFO_ROLE) == ("Map", "heute", "Clip", "geteilt")
        half = none.width() // 2

        def differ(a, b):
            return {x < half for x in range(0, a.width(), 2) for y in range(0, a.height(), 2) if a.pixel(x, y) != b.pixel(x, y)}
        assert differ(none, kind) == {True} and differ(kind, both) == {False}          # left the kind, right „geteilt“
        assert g.set_items([(path, "Map", "heute", "")]) is None and g.item(0).data(qt_gallery.INFO_ROLE)[3] == ""
    finally:
        g.close()
