"""FSC-0080 package I: „Schnell teilen“ – names hidden or not, which sounds, what for, without the big editor. What the strip
shows and plays is what the file has: compared are pictures and tones of finished clips. Generated recordings; nothing is sent."""
import os
import sys
import threading

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, encoders, obsrec  # noqa: E402

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QHBoxLayout, QScrollArea, QWidget  # noqa: E402

from fogscout import qt_clip  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402
import test_clip_export as sounds  # noqa: E402
import test_export_for as purposes  # noqa: E402

FF = obsrec.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
qapp, reg, editor, written, board = zoom.qapp, zoom.reg, zoom.editor, purposes.written, purposes.board      # the fixtures
_done, _heard = purposes._done, purposes._heard
NAMES = [round(v, 4) for v in clipedit.NAMES_BOX]


@pytest.fixture
def settings():
    return {"clip_censor_boxes": [], "clip_censor_on": False, "clip_censor_style": "black", "clip_purpose": ""}


@pytest.fixture(params=[True, False], ids=["tile", "list"])
def view(request):
    return request.param


@pytest.fixture
def shared(qapp, tmp_path, settings, view):
    """The player of a tile or the compact editor beside the table, as the App makes them, with the strip open."""
    made = []

    def make(path=None, share=True, player=view, **kw):
        path = path or zoom._video(str(tmp_path / "c.mkv"))
        win = qt_clip.ClipWindow(path, [], str(tmp_path / "Clips"), sound=False, player_only=player, censor_on=settings["clip_censor_on"],
                                 censor_style=settings["clip_censor_style"], censor_boxes=settings["clip_censor_boxes"],
                                 on_setting=settings.__setitem__, encoding=encoders.Encoding(), **kw)       # by the CPU
        win.kept_now = lambda: settings["clip_censor_boxes"]
        win.purpose_now = lambda: settings["clip_purpose"]
        win._volume = 0.0                                                          # the tests are not heard
        win.resize(900, 800)
        win.show()
        made.append(win)
        assert zoom._pump(qapp, lambda: win.preview._img is not None, 30)
        if share:
            win.share_btn.click()
            assert win.sharing and win.strip.isVisible()
        return win
    yield make
    for win in made:
        win.close()
    zoom._pump(qapp, lambda: not qt_clip._SAVES, 30)


def _frames(path, *seconds):
    info = clipedit.probe(path, FF)
    return [clipedit.frame_at(path, t, info.height, info, FF).convert("RGB") for t in seconds]


def _black(img, box):
    """Whether ``box`` of the picture is hidden (its middle and near each corner)."""
    x, y, w, h = box
    return all(max(img.getpixel((int((x + fx * w) * img.width), int((y + fy * h) * img.height)))) < 40
               for fx, fy in ((0.5, 0.5), (0.1, 0.15), (0.9, 0.15), (0.1, 0.85), (0.9, 0.85)))


# ---- names
@needs_ffmpeg
@pytest.mark.parametrize("cut", [(1.0, 3.0), (0.4, 2.7)], ids=["on a key frame", "between two"])
@pytest.mark.parametrize("purpose", ["discord", "fast"])
def test_the_names_are_hidden_from_the_first_picture_to_the_last(shared, settings, qapp, cut, purpose):
    win = shared()
    win.timeline.set_range(*cut)
    win.strip.censor.click()
    assert win.preview.boxes == [pytest.approx(NAMES, abs=0.001)] and win.preview.active
    assert settings["clip_censor_on"] is True and settings["clip_censor_boxes"] == [pytest.approx(NAMES, abs=0.001)]
    win.preview.add_box(zoom.AROUND)
    win.export_for(purpose)
    _done(qapp, win)
    assert win._last_out, win.status.text()
    length = clipedit.probe(win._last_out, FF).duration
    assert length == pytest.approx(cut[1] - cut[0], abs=0.15)
    for img in _frames(win._last_out, 0.0, length / 2, length - 0.1):
        assert _black(img, NAMES) and zoom._where(img, zoom.GREEN) is None


@needs_ffmpeg
def test_the_names_of_an_ultrawide_recording_are_where_the_game_draws_them(shared, qapp, tmp_path):
    win = shared(zoom._video(str(tmp_path / "wide.mkv"), size=(860, 360)))
    win.strip.censor.click()
    box = clipedit.names_box(860, 360)
    assert win.preview.boxes == [pytest.approx(list(box), abs=0.001)] and box[0] > NAMES[0] + 0.05
    win.export_for("discord")
    _done(qapp, win)
    assert _black(_frames(win._last_out, 1.0)[0], box)


@needs_ffmpeg
def test_off_exports_the_picture_as_it_is_and_on_again_adds_no_second_box(shared, settings, qapp):
    win = shared()
    for _i in range(3):
        win.strip.censor.click()
    assert len(win.preview.boxes) == 1 and len(settings["clip_censor_boxes"]) == 1
    win.strip.censor.click()
    assert settings["clip_censor_on"] is False and not win.preview.active and len(win.preview.boxes) == 1
    win.export_for("youtube")
    _done(qapp, win)
    img, = _frames(win._last_out, 1.0)
    assert not _black(img, NAMES) and zoom._where(img, zoom.GREEN)


@needs_ffmpeg
def test_the_remembered_boxes_are_the_ones_of_the_big_editor(shared, settings):
    settings.update(clip_censor_boxes=[list(zoom.AROUND)], clip_censor_on=True)
    win = shared(share=False)
    win.share_btn.click()
    assert win.strip.censor.isChecked() and win.preview.boxes == [pytest.approx(zoom.AROUND)] and win.preview.active
    assert len(win.preview._tags()) == 1                                           # it can be forgotten from here


@needs_ffmpeg
def test_without_a_box_nothing_is_exported_until_it_is_answered(shared, settings, written, qapp):
    settings["clip_censor_on"] = True
    win = shared()
    assert win.strip.censor.isChecked() and win.preview.boxes == [] and not win.strip.question.isVisible()
    win.export_for("youtube")
    assert written.calls == [] and win.strip.question.isVisible() and settings["clip_purpose"] == ""
    _button(win, "Kasten auf die Namen setzen").click()
    assert len(win.preview.boxes) == 1 and not win.strip.question.isVisible() and written.calls == []
    win.export_for("youtube")
    _done(qapp, win)
    assert len(written.calls) == 1
    win.preview.selected = 0
    QTest.keyClick(win, Qt.Key_Delete)
    assert win.preview.boxes == []
    win.export_for("gif")
    assert len(written.calls) == 1 and win.strip.question.isVisible()
    _button(win, "Ohne Zensur exportieren").click()
    _done(qapp, win)
    assert [m for m, _t, _n in written.calls] == ["exact", "gif"]
    assert settings["clip_censor_on"] is False and not win.strip.censor.isChecked() and not win.strip.question.isVisible()


@needs_ffmpeg
@pytest.mark.parametrize("way", ["save", "a still"])
def test_every_way_to_a_file_asks_when_no_box_hides_the_names(shared, settings, written, qapp, way):
    """Also with the strip closed: it opens for the question. A still is of the moment it was asked for."""
    settings["clip_censor_on"] = True
    win = shared(share=False)

    def go():
        win._timeline_pick("still", 1.5) if way == "a still" else win.save_btn.click()
    before = set(_files(win))
    go()
    assert win.sharing and win.strip.question.isVisible() and not qt_clip._SAVES and written.calls == []
    _button(win, "Kasten auf die Namen setzen").click()
    assert not win.strip.question.isVisible() and not qt_clip._SAVES                         # asked for again, not by itself
    win.preview.selected = 0
    win.preview.remove_selected()
    win.share_btn.click()
    go()
    win.goto(0.2)
    _button(win, "Ohne Zensur exportieren").click()
    assert zoom._pump(qapp, lambda: not qt_clip._SAVES, 30)
    new = set(_files(win)) - before
    assert len(new) == 1 and settings["clip_censor_on"] is False
    assert way != "a still" or "0-01" in new.pop()


def _files(win):
    return os.listdir(win.clips_dir) if os.path.isdir(win.clips_dir) else []


CHANGED = "Der Schnitt hat sich inzwischen geändert – bitte noch einmal."


@needs_ffmpeg
@pytest.mark.parametrize("what", ["the range", "the sound", "the format", "the file", "nothing"])
@pytest.mark.parametrize("way", ["export", "save"])
def test_a_yes_counts_for_the_clip_that_was_asked_about(shared, settings, written, tmp_path, qapp, way, what):
    settings["clip_censor_on"] = True
    win = shared(sounds._recording(tmp_path / "one.mkv", tones=(500,), seconds=6))
    win.timeline.set_range(1.0, 3.0)
    win.strip.sound.click()

    def go():
        win.export_for("youtube") if way == "export" else win.save_btn.click()
    go()
    assert win.strip.question.isVisible()
    if what == "the range":
        win.timeline.set_range(2.0, 3.0)
    elif what == "the sound":
        win.strip.sound.click()
    elif what == "the format":
        win.mode_box.setCurrentIndex(win.mode_box.findData("gif"))
    elif what == "the file":
        os.utime(win.path, (1, 1))
    _button(win, "Ohne Zensur exportieren").click()
    if what == "nothing" or (what, way) == ("the format", "export"):                # for YouTube, whatever the card has
        _done(qapp, win)
        assert len(written.calls) == 1 and settings["clip_censor_on"] is False
        return
    assert not qt_clip._SAVES and written.calls == [] and win.status.text() == CHANGED
    assert settings["clip_censor_on"] is True and win.strip.censor.isChecked() and not win.strip.question.isVisible()
    go()
    assert win.strip.question.isVisible() and written.calls == []
    _button(win, "Ohne Zensur exportieren").click()
    _done(qapp, win)
    assert len(written.calls) == 1


@needs_ffmpeg
@pytest.mark.parametrize("answer", ["Ohne Zensur exportieren", "Kasten auf die Namen setzen"])
@pytest.mark.parametrize("view", [False], indirect=True, ids=["list"])
def test_the_question_leaves_the_sound_chosen_on_the_card(shared, settings, written, tmp_path, qapp, answer):
    """A quiet „Hintergrund“ has no switch in the strip, but on the card: the strip that opens for the question has it too."""
    settings["clip_censor_on"] = True
    win = shared(sounds._recording(tmp_path / "round.mkv", tones=(300, *sounds.TONES.values()), seconds=3), share=False)
    win._silent = {"other"}
    win._mix_fill()
    for key in ("dbd", "discord", "mic"):
        win.mix_boxes[key].click()
    chosen = win.mix()
    assert chosen == {"dbd": 0, "discord": 0, "mic": 0, "other": 1}
    win.save_btn.click()
    assert win.strip.question.isVisible() and win.mix() == chosen and win.strip.sources["other"].isVisible()
    _button(win, answer).click()
    if answer.startswith("Kasten"):
        win.export_for("youtube")
    _done(qapp, win)
    assert written.mixes == [chosen]
    win.share_btn.click()
    assert win.mix() == chosen
    win.share_btn.click()                                                           # opened by hand: without that switch, as before
    assert not win.strip.sources["other"].isVisible() and not any(win.mix().values())


@needs_ffmpeg
def test_the_question_is_over_when_the_strip_closes(shared, settings, written):
    settings["clip_censor_on"] = True
    win = shared()
    win.export_for("youtube")
    assert win.strip.question.isVisible()
    win.share_btn.click()
    win.share_btn.click()
    assert not win.strip.question.isVisible() and win.strip.again is None and written.calls == []


def _button(win, text):
    from PySide6.QtWidgets import QPushButton
    return next(b for b in win.strip.findChildren(QPushButton) if b.text() == text)


@needs_ffmpeg
def test_a_box_in_motion_is_not_exported_at_its_old_place(shared, settings, written, qapp):
    win = shared()
    win.strip.censor.click()
    zoom._still(qapp, zoom._wishes(win), 0.2)
    f, (x, y, w, h) = win.preview.view_rect(), win.preview.boxes[0]
    at = QPoint(int(f.left() + (x + w / 2) * f.width()), int(f.top() + (y + h / 2) * f.height()))
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, at)
    QTest.mouseMove(win.preview, at - QPoint(0, 60))
    win.export_for("discord")
    assert written.calls == [] and "erst die laufende Bearbeitung beenden" in win.status.text()
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, at - QPoint(0, 60))
    assert win.preview.boxes[0][1] < y - 0.05
    win.export_for("discord")
    _done(qapp, win)
    assert len(written.calls) == 1


@needs_ffmpeg
def test_the_export_has_what_was_set_when_it_was_asked_for(shared, qapp, tmp_path, monkeypatch):
    """Changed while it waits or runs: the next one has it. The tile may be another one by then too."""
    win = shared()
    win.timeline.set_range(1.0, 3.0)
    win.strip.censor.click()
    go, real, saved = threading.Event(), clipedit.export, []

    def export(*a, **kw):
        go.wait(20)
        return real(*a, **kw)
    monkeypatch.setattr(clipedit, "export", export)
    win.on_saved = saved.append
    win.export_for("youtube")
    win.preview.selected = 0
    win.preview.remove_selected()
    win.strip.censor.click()
    win.timeline.set_range(0.0, 0.5)
    other = shared(zoom._video(str(tmp_path / "d.mkv")))
    win.close()
    go.set()
    _done(qapp, win)
    assert zoom._pump(qapp, lambda: saved, 10) and other._last_out is None
    assert clipedit.probe(saved[0], FF).duration == pytest.approx(2.0, abs=0.15)
    assert all(_black(img, NAMES) for img in _frames(saved[0], 0.0, 1.0, 1.9))


@needs_ffmpeg
@pytest.mark.parametrize("on", [True, False], ids=["hidden", "not hidden"])
def test_delete_never_reaches_the_page_while_the_strip_is_open(shared, qapp, on):
    """There it deletes the clip."""
    got = []

    class Page(QWidget):
        def keyPressEvent(self, e):
            got.append(e.key())
    win, page = shared(), Page()
    try:
        lay = QHBoxLayout(page)
        lay.addWidget(win)
        page.resize(900, 800)
        page.show()
        if on:
            win.strip.censor.click()
            win.preview.selected = 0
        for _i in range(2):
            QTest.keyClick(win, Qt.Key_Delete)
        assert got == [] and win.preview.boxes == []
        win.share_btn.click()
        QTest.keyClick(win, Qt.Key_Delete)
        assert got == [Qt.Key_Delete]
    finally:
        win.setParent(None)
        page.close()


# ---- sound
@needs_ffmpeg
@pytest.mark.parametrize("off", ["dbd", "discord", "mic", "other"])
def test_a_source_that_is_off_is_not_in_the_clip(shared, qapp, tmp_path, off):
    path = sounds._recording(tmp_path / "round.mkv", tones=(300, *sounds.TONES.values()), seconds=3)
    win = shared(path)
    assert win.strip.sources["other"].isVisible() and not win.strip.sound.isVisible() and not win.strip.hint.isVisible()
    win.strip.sources[off].click()
    assert not win.mix_boxes[off].isChecked() and win.mix()[off] == 0
    win.export_for("youtube")
    _done(qapp, win)
    assert clipedit.probe(win._last_out, FF).audio_tracks == 1
    loud = {s: _heard(win._last_out, tone) for s, tone in sounds.TONES.items()}
    assert max(loud, key=loud.get) != off and all(loud[s] > loud[off] + 20 for s in loud if s != off)


@needs_ffmpeg
def test_the_background_has_a_switch_only_when_there_is_a_sound(shared, tmp_path):
    path = sounds._recording(tmp_path / "round.mkv", tones=(300, *sounds.TONES.values()), seconds=3)
    win = shared(path)
    win._silent = {"other", "mic"}
    win._mix_show()
    assert not win.strip.sources["other"].isVisible()
    assert win.strip.sources["mic"].isVisible() and "still" in win.strip.sources["mic"].text()     # these three are always named
    win._silent, win._absent = set(), {"other"}
    win._mix_show()
    assert not win.strip.sources["other"].isVisible()
    win._absent = set()
    win._mix_show()
    assert win.strip.sources["other"].isVisible()


@needs_ffmpeg
def test_one_track_is_on_or_off(shared, qapp, tmp_path):
    win = shared(sounds._recording(tmp_path / "one.mkv", tones=(500,), seconds=3))
    assert win.strip.sound.isVisible() and win.strip.hint.isVisible() and not any(b.isVisible() for b in win.strip.sources.values())
    win.export_for("youtube")
    _done(qapp, win)
    assert _heard(win._last_out, 500) > -30
    win.strip.sound.click()
    win.export_for("youtube")
    _done(qapp, win)
    assert (sounds._loud(win._last_out, 0, 3) or -91) <= -80


@needs_ffmpeg
def test_the_sound_that_is_off_stays_off_when_the_strip_is_closed(shared, qapp, tmp_path):
    """One choice for the clip: the card, the strip and the big editor it goes on to have the same."""
    path = sounds._recording(tmp_path / "one.mkv", tones=(500,), seconds=3)
    win = shared(path, player=False)
    win.strip.sound.click()
    win.share_btn.click()
    assert win.clip_sound.isVisible() and not win.clip_sound.isChecked()
    win.save_btn.click()
    _done(qapp, win)
    assert (sounds._loud(win._last_out, 0, 3) or -91) <= -80
    assert win.hand_over([], False)["muted"] is True
    win.clip_sound.click()
    win.save_btn.click()
    _done(qapp, win)
    assert _heard(win._last_out, 500) > -30
    win.share_btn.click()
    assert win.strip.sound.isChecked() and win.hand_over([], False)["muted"] is False


@needs_ffmpeg
def test_the_big_editor_goes_on_with_the_sound_that_is_off(qapp, tmp_path, editor):
    path = sounds._recording(tmp_path / "one.mkv", tones=(500,), seconds=3)
    win = editor(path, muted=True)
    assert not win.clip_sound.isHidden() and not win.clip_sound.isChecked() and not any(win.mix().values())
    win._apply_project_extra({"mix_on": {}})                                       # the project of before: off all the same
    assert not win.clip_sound.isChecked() and win._project_extra()["muted"] is True
    win.clip_sound.setChecked(True)
    assert win.mix() is None and "muted" not in win._project_extra()               # as the projects of before have it
    win._apply_project_extra({"muted": True})
    assert not win.clip_sound.isChecked()
    win._apply_project_extra({})
    assert win.clip_sound.isChecked()


@needs_ffmpeg
def test_the_strip_plays_the_sound_the_clip_will_have(shared, tmp_path, monkeypatch):
    """„Ton beim Abspielen“ is a switch of the card: while that is not seen it does not make the clip a silent one."""
    win = shared(sounds._recording(tmp_path / "one.mkv", tones=(500,), seconds=3), share=False)
    win._volume = 1.0
    assert win.sound_box.text() == "Ton beim Abspielen" and not win.sound_box.isChecked() and not win._sound_wanted()
    win.share_btn.click()
    assert win._sound_wanted() is (os.name == "nt") and win.mix() is None
    win.strip.sound.click()
    assert not any(win.mix().values())
    win.share_btn.click()
    assert not win._sound_wanted()


@needs_ffmpeg
def test_a_source_without_a_switch_is_not_in_the_clip(shared, settings, tmp_path):
    path = sounds._recording(tmp_path / "round.mkv", tones=(300, *sounds.TONES.values()), seconds=3)
    win = shared(path)
    win._silent = {"other"}
    win._mix_show()
    assert win.mix()["other"] == 0 and win.mix()["dbd"] == 1
    for key in ("dbd", "discord", "mic"):
        win.strip.sources[key].click()
    assert not any(win.mix().values()) and obsrec.audio_graph(5, win.mix()) == ("", None)
    assert win.mix_boxes["other"].isChecked() and settings["clip_mix_on"]["other"] is True      # what is remembered stays


@needs_ffmpeg
def test_a_recording_without_sound_offers_none(shared):
    win = shared()
    assert not win.strip.sound.isVisible() and not win.strip.hint.isVisible() and not any(b.isVisible() for b in win.strip.sources.values())


# ---- playing
class _View(QWidget):
    """Plays nothing: QtMultimedia is not there for every version of Qt."""

    def open(self, _path):
        return True

    def nothing(self, *_a):
        pass
    play = pause = set_sound = release = dispose = nothing


@needs_ffmpeg
@pytest.mark.parametrize("running", [False, True], ids=["no round", "a round"])
def test_the_player_goes_on_with_what_the_clip_will_have(shared, qapp, tmp_path, running):
    path = sounds._recording(tmp_path / "round.mkv", tones=(300, *sounds.TONES.values()), seconds=6)
    win = shared(path, share=False, player=True)
    if win.media is not None:
        win.media.dispose()
    win.media = _View(win)
    win.round_now = lambda: running
    assert win._media_ok() and win.mix() is None
    win.goto(1.0)
    win.toggle_play()
    assert win.playing and win.player is None                                      # QtMultimedia: no boxes, track 1
    win.share_btn.click()
    assert not win._media_ok() and set(win.mix()) == set(obsrec.SOURCES)
    assert win.playing is not running and (win.player is None) is running          # beside a round nothing starts by itself
    if not running:
        assert zoom._pump(qapp, lambda: win.timeline.pos > 1.2, 20)
        win.strip.sources["mic"].click()
        assert win.playing or not win._sound_wanted()
        win.toggle_play()
    win.share_btn.click()
    assert win._media_ok() and win.mix() is None and not win.preview.editing


@needs_ffmpeg
@pytest.mark.parametrize("tracks", [1, 5], ids=["one track", "sources"])
def test_the_sound_is_changed_and_nothing_starts_beside_a_round(shared, qapp, tmp_path, tracks):
    tones = (300, *sounds.TONES.values())[:tracks]
    win, running = shared(sounds._recording(tmp_path / "round.mkv", tones=tones, seconds=6)), []
    win.round_now = lambda: bool(running)
    win._sound_wanted = lambda: True
    win._sound_file = None
    switch = win.strip.sound if tracks == 1 else win.strip.sources["mic"]
    for beside in (False, True):
        running[:] = [1] * beside
        win.goto(1.0)
        win.playing, began = True, []
        win.toggle_play = lambda: began.append(1)
        switch.click()
        del win.toggle_play
        assert bool(began) is not beside and win._play_to is None
    assert not win.playing


@needs_ffmpeg
def test_esc_takes_back_one_thing_at_a_time_and_leaves_the_player(shared, qapp):
    from fogscout.qt_pages import HostView
    win, host = shared(), HostView()
    try:
        host.set_content(win)
        host.resize(900, 800)
        host.show()
        zoom._pump(qapp, lambda: False, 0.1)
        win.strip.censor.click()
        zoom._still(qapp, zoom._wishes(win), 0.2)
        f, box = win.preview.view_rect(), list(win.preview.boxes[0])
        at = QPoint(int(f.left() + (box[0] + box[2] / 2) * f.width()), int(f.top() + (box[1] + box[3] / 2) * f.height()))
        QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, at)
        QTest.mouseMove(win.preview, at - QPoint(0, 60))
        assert win.preview.gesture_active()
        QTest.keyClick(win, Qt.Key_Escape)
        QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, at - QPoint(0, 60))
        assert win.sharing and win.preview.boxes == [box] and not win.preview.gesture_active()
        tl = win.timeline
        tl.set_range(0.5, 3.0)
        edge, y = QPoint(int(tl._x(3.0)), tl.height() // 2), tl.height() // 2
        QTest.mousePress(tl, Qt.LeftButton, Qt.NoModifier, edge)
        QTest.mouseMove(tl, QPoint(int(tl._x(2.0)), y))
        assert tl.end < 2.5
        QTest.keyClick(win, Qt.Key_Escape)
        QTest.mouseRelease(tl, Qt.LeftButton, Qt.NoModifier, QPoint(int(tl._x(2.0)), y))
        assert (tl.start, tl.end) == (0.5, 3.0) and win.sharing
        QTest.keyClick(win, Qt.Key_Escape)
        assert not win.sharing
        QTest.keyClick(win, Qt.Key_Escape)
        assert not win._closed and win.isVisible() and host.content is win
        win.toggle_play()
        assert win.playing
        win.toggle_play()
    finally:
        host.box.removeWidget(win)
        win.setParent(None)
        host.close()


@needs_ffmpeg
def test_what_the_youtube_upload_takes_is_said_before_the_export(shared):
    win, on = shared(share=False), [True]
    win.uploads_now = lambda: on[0]
    win.share_btn.click()
    assert win.strip.uploads.isVisible() and "hochgeladen" in win.strip.uploads.text()
    assert "verschickt nichts" not in win.strip.export_btn.toolTip()
    on[0] = False
    purposes._menu(win)
    assert not win.strip.uploads.isVisible() and "verschickt nichts" in win.strip.export_btn.toolTip()
    on[0] = True
    win.hide()
    win.show()
    assert win.strip.uploads.isVisible()


@pytest.mark.parametrize("on, linked, said", [(True, True, True), (True, False, False), (False, True, False)])
def test_what_is_said_of_the_upload_is_what_it_does(monkeypatch, on, linked, said):
    from types import SimpleNamespace
    from fogscout.app_youtube import YouTubeUpload
    app = SimpleNamespace(settings={"youtube_on": on}, youtube=SimpleNamespace(linked=linked), _in_clips=lambda _p: True, sent=[])
    app._yt_enqueue = lambda *a, **k: app.sent.append(a)
    app._yt_takes_clips = lambda: YouTubeUpload._yt_takes_clips(app)
    YouTubeUpload._yt_auto_clip(app, "c.mp4", "", "", "", 1.0)
    assert app._yt_takes_clips() is said and bool(app.sent) is said


@needs_ffmpeg
def test_without_encoding_is_for_the_whole_recording_only(shared, settings, written, qapp):
    """A stretch would begin at the key frame before it, with what nobody looked at."""
    def names():
        top, files = purposes._menu(win)
        return [t for t, _e, _a in top + files if t.startswith("Schnell")]
    win, settings["clip_purpose"] = shared(), "fast"
    assert len(names()) == 2                                                       # the last choice, and among the files
    win.export_for("fast")
    _done(qapp, win)
    win.timeline.set_range(0.5, win.info.duration)
    assert names() == []
    win.export_for("fast")                                                         # asked for before it was cut
    _done(qapp, win)
    win.timeline.set_range(0.0, win.info.duration - 0.5)
    assert names() == []
    win.timeline.set_range(0.0, win.info.duration)
    assert len(names()) == 2
    for key, mods in ((Qt.Key_End, Qt.NoModifier), (Qt.Key_Left, Qt.ControlModifier), (Qt.Key_O, Qt.NoModifier)):
        QTest.keyClick(win, key, mods)
    assert win.timeline.end == pytest.approx(win.info.duration - 1 / 30) and names() == []       # one picture is off
    win.timeline.set_range(0.0, win.info.duration)
    for key, mods in ((Qt.Key_Home, Qt.NoModifier), (Qt.Key_Right, Qt.ControlModifier), (Qt.Key_I, Qt.NoModifier)):
        QTest.keyClick(win, key, mods)
    assert names() == []
    QTest.keyClick(win, Qt.Key_Home)
    QTest.keyClick(win, Qt.Key_I)
    QTest.keyClick(win, Qt.Key_End)
    QTest.keyClick(win, Qt.Key_O)
    assert len(names()) == 2
    assert [m for m, _t, _n in written.calls] == ["copy", "exact"]


@needs_ffmpeg
def test_the_labels_show_their_text_as_it_is(shared):
    from PySide6.QtWidgets import QLabel
    win = shared()
    assert {w.textFormat() for w in win.strip.findChildren(QLabel)} == {Qt.PlainText}
    assert win.status.textFormat() == Qt.PlainText


@needs_ffmpeg
@pytest.mark.parametrize("view", [False], indirect=True, ids=["list"])
def test_the_strip_takes_the_place_of_the_cards_beside_the_table(shared):
    win = shared(share=False, player=False)
    row, cards = win.share_btn.parentWidget(), win._cards
    assert all(c.isVisible() for c in cards) and not win.strip.isVisible()
    win.share_btn.click()
    assert not any(c.isVisible() for c in cards) and win.strip.isVisible()
    assert win.share_btn.isVisible() and win.expand_btn.isVisible() and win.status.parentWidget() is win.strip
    win.share_btn.click()
    assert all(c.isVisible() for c in cards) and not win.strip.isVisible()
    assert win.share_btn.parentWidget() is row and win.status.parentWidget() is row and win.expand_btn.isVisible()


@needs_ffmpeg
def test_the_menu_of_the_strip_has_no_format_of_a_section_it_does_not_have(shared, settings, written, qapp, board):
    win = shared()
    settings["clip_purpose"] = "set"
    top, files = purposes._menu(win)
    assert [t for t, _e, _a in top] == ["Discord, 10 MB", "Discord Nitro, 500 MB", "YouTube", "Short", "Datei …"]
    assert files[0][0] == "Schnell (ohne Neukodieren)" and board() == "mine"
    assert not win.strip.show_btn.isEnabled()
    top[0][2].trigger()
    _done(qapp, win)
    assert settings["clip_purpose"] == "discord" and board() == [written.calls[0][2]] and win.strip.show_btn.isEnabled()
    assert win.status.isVisible() and win.status.text().startswith("Kopiert: ")
    assert purposes._menu(win)[0][0][0] == "Discord, 10 MB"


# ---- the page
@needs_ffmpeg
def test_the_strip_is_seen_when_it_opens_below_the_edge_of_the_page(shared, qapp):
    """On a small window the player fills the page: the strip opened below what is seen."""
    win, page = shared(share=False), QScrollArea()
    try:
        page.setWidgetResizable(True)
        page.setWidget(win)
        page.resize(900, 420)
        page.show()
        zoom._pump(qapp, lambda: False, 0.1)
        for _ in range(2):
            win.share_btn.click()
            assert zoom._pump(qapp, lambda: page.viewport().rect().contains(win.strip.mapTo(page.viewport(), win.strip.rect().bottomLeft())), 3)
            win.share_btn.click()
            page.verticalScrollBar().setValue(0)
        assert not win.strip.isVisible()
    finally:
        page.takeWidget()
        page.close()


def test_the_player_is_beside_the_tiles_on_a_wide_page_only(qapp):
    from fogscout.qt_pages import SideBySide
    row, tiles, player = SideBySide(1240, weights=(1, 1), over=True), QWidget(), QWidget()
    try:
        tiles.setMinimumHeight(460)
        player.setMinimumHeight(300)
        row.add(tiles)
        row.add(player)
        row.resize(1239, 1000)
        row.show()
        zoom._pump(qapp, lambda: False, 0.05)
        assert not row.beside() and player.geometry().bottom() < tiles.y() and tiles.width() == player.width() == 1239
        assert player.height() == 300 and tiles.height() == row.height() - 310         # what is left is for the tiles
        row.resize(1300, 1000)
        zoom._pump(qapp, lambda: False, 0.05)
        assert row.beside() and tiles.geometry().right() < player.x() and abs(tiles.width() - player.width()) <= 1 and player.width() >= 640
        player.hide()
        zoom._pump(qapp, lambda: False, 0.05)
        assert tiles.width() == 1300
        row.resize(1000, 1000)
        player.show()
        zoom._pump(qapp, lambda: False, 0.05)
        assert not row.beside() and player.geometry().bottom() < tiles.y() and player.height() == 300
    finally:
        row.close()
