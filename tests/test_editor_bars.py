"""FSC-0080 (KONZEPT-002): the big editor without the bar on the left – cutting has its words above the timeline, the signs there
are explained, the library is folded away until it is needed."""
import shutil
import sys

import pytest
import test_editor
import test_editor_functions
from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtGui import QImage
from PySide6.QtTest import QTest
from test_editor import FF, _pump, _window
from test_editor_claude import KEY
from test_editor_column import _ask, _open, _press, _two

from fogscout import annotate, clipedit, editorcolumn, i18n, qt_theme, qt_timeline
from fogscout.editormoments import KIND_WORDS

clip = test_editor.clip
qapp = test_editor.qapp
win = test_editor_functions.win

pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
BOX = [0.1, 0.1, 0.2, 0.2]


def _drag(w, a, b, release=True):
    """The mouse over the picture, from one place of it to another (shares of its size)."""
    f = w.preview.view_rect()
    a, b = (QPoint(round(f.x() + x * f.width()), round(f.y() + y * f.height())) for x, y in (a, b))
    QTest.mousePress(w.preview, Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(w.preview, (a + b) / 2)
    QTest.mouseMove(w.preview, b)
    if release:
        QTest.mouseRelease(w.preview, Qt.LeftButton, Qt.NoModifier, b)
    return b


def _tempo(w):
    w.tl_speed_btn.menu().aboutToShow.emit()
    return {a.text(): a for a in w.tl_speed_btn.menu().actions() if a.text()}


# ------------------------------------------------------------------ above the timeline
def test_the_picture_begins_at_the_left_and_cutting_has_its_words(win):
    assert win.preview.x() == 0 and win.preview.width() == win.preview.parentWidget().width()
    assert [b.text() for b in (win.tl_split_btn, win.tl_delete_btn, win.tl_speed_btn)] == ["Teilen", "Löschen", "Tempo"]
    win.goto(3.0)
    win.tl_split_btn.click()
    assert len(win.parts) == 2
    win.timeline.select(1)
    win.tl_delete_btn.click()
    assert len(win.parts) == 1


def test_the_speed_above_the_timeline_is_for_the_marked_clip_or_the_one_that_is_seen(win, monkeypatch):
    monkeypatch.setattr(clipedit, "reverse_max_s", lambda _info: 5.0)
    _two(win)
    entries = _tempo(win)
    assert win.timeline.selection == 1 and [a.text() for a in entries.values() if a.isChecked()] == [win.speed_box.itemText(win.speed_box.findData(1.0))]
    entries[win.speed_box.itemText(win.speed_box.findData(2.0))].trigger()
    assert [p.speed for p in win.parts] == [1.0, 2.0]
    win.timeline.select(0)
    _tempo(win)["Rückwärts"].trigger()
    assert [p.reverse for p in win.parts] == [True, False] and _tempo(win)["Rückwärts"].isChecked()
    win.undo()
    monkeypatch.setattr(clipedit, "reverse_max_s", lambda _info: 2.0)         # longer than what can be played backwards
    win._refresh()
    assert not _tempo(win)["Rückwärts"].isEnabled()
    win.undo()
    assert [(p.speed, p.reverse) for p in win.parts] == [(1.0, False)] * 2
    win.timeline.select(None)
    win.goto(1.0)
    win.insert_hold()
    win.timeline.select(next(i for i, p in enumerate(win.parts) if p.hold))
    assert not any(a.isEnabled() for a in _tempo(win).values())


def test_picture_by_picture_is_beside_the_still(win):
    _open(win, "hold")
    win.goto(2.0)
    win.b_fwd1.click()
    assert win.b_fwd1.isVisible() and 2.0 < win.pos < 2.1
    win.b_back1.click()
    assert win.pos == pytest.approx(2.0)


# ------------------------------------------------------------------ the signs of the timeline
def test_the_signs_of_this_recording_are_explained_beside_the_timeline(win):
    assert win.legend.kinds == ["mark", "hook", "down"] and win.legend.isVisible()
    assert [word.text() for _sign, word in win.legend.items.values() if word.isVisible()] == [i18n._(KIND_WORDS[k]) for k in win.legend.kinds]
    assert win.legend.mapTo(win, QPoint()).y() < win.timeline.mapTo(win, QPoint()).y()
    win.game_filter_box.setCurrentIndex(win.game_filter_box.findData("down"))
    assert win.legend.kinds == ["mark", "hook", "down"]
    win.legend_btn.click()
    win._refresh()
    assert not win.legend.isVisible()
    win._layout_save()
    assert win._layout["legend"] is False
    kept, room = win._layout["v"], win.timeline.height()
    win.legend_btn.click()
    _pump(win.app, seconds=0.05)
    assert win.legend.isVisible() and win.timeline.height() == room            # its line is taken from the picture, not from the tracks
    win._layout_save()
    assert win._layout["v"] == kept


def test_the_signs_do_not_wear_the_timeline_down(qapp, clip, tmp_path):
    kept = {"v": [520, 260]}
    seen = []
    for n in range(4):
        w = _window(qapp, clip, tmp_path, marks=[2.0] if n else [], layout=kept)
        try:
            # the saved project is found and checked: until then a line above the picture takes its room (slow runner)
            assert _pump(qapp, lambda: w.notice.key is None and w._pstate == "bound")
            _pump(qapp, seconds=0.1)
            if n == 2:                                     # switched off and on while the timeline is folded away
                w.tl_btn.click()
                w.legend_btn.click()
                w._layout_save()
                w.legend_btn.click()
                w.tl_btn.click()
                _pump(qapp, seconds=0.05)
            w._layout_save()
            kept = w._layout
            seen.append((kept["v"], w.timeline.height()))
        finally:
            w.close()
    assert all(abs(a - b) <= 2 for v, _h in seen for a, b in zip(v, seen[0][0], strict=True)), seen
    assert all(abs(h - seen[0][1]) <= 2 for _v, h in seen), seen


def test_the_help_explains_every_sign_there_can_be(win):
    win.toggle_help()
    shown = win.key_help.findChild(qt_timeline.MarkLegend)
    assert shown.isVisible() and set(shown.kinds) == {"mark", *qt_timeline.GAME_LOOK} and set(shown.kinds) <= set(KIND_WORDS)
    pictures = set()
    for sign, _word in shown.items.values():
        img = sign.pixmap().toImage().convertToFormat(QImage.Format_ARGB32)
        pictures.add(bytes(img.constBits()))
    assert len(pictures) == len(shown.kinds) and not any(set(p) == {0} for p in pictures)


def test_without_anything_to_explain_there_is_nothing(qapp, clip, tmp_path):
    w = _window(qapp, clip, tmp_path, layout={"legend": False})
    try:
        assert w.legend.kinds == [] and not w.legend.isVisible() and not w.legend_btn.isVisible()
        w.marks = [1.0]
        w.timeline.set_marks(w.marks)
        w._refresh()
        assert w.legend.kinds == ["mark"] and w.legend_btn.isVisible() and not w.legend.isVisible()       # as it was left
    finally:
        w.close()


# ------------------------------------------------------------------ the library
def test_the_library_is_folded_away_until_the_user_opens_it(qapp, clip, tmp_path):
    kept = {"lib": True}                                   # as every version before kept it
    for opened in (False, True, False):
        w = _window(qapp, clip, tmp_path, layout=kept)
        try:
            assert w.library.isVisible() == opened
            w.lib_btn.click()
            w._layout_save()
            kept = w._layout
        finally:
            w.close()


def test_a_montage_opens_the_library_and_that_is_not_remembered(win, tmp_path):
    assert not win.library.isVisible()
    _open(win, "media")
    assert win.library.isVisible() and "Zeitleiste ziehen" in win.page_empty.text() and win.page == "media"
    win.lib_btn.setChecked(False)
    other = shutil.copy(win.video, str(tmp_path / "zweite.mkv"))
    assert _pump(win.app, lambda: win._pstate not in ("loading", "verify"))
    win.timeline.dropped.emit(other)
    assert _pump(win.app, lambda: win._montage and win.library.isVisible())
    win.lib_btn.setChecked(False)
    win._refresh()
    assert not win.library.isVisible()                     # closed by hand it stays closed
    win._layout_save()
    assert win._layout["library"] is False


@pytest.mark.parametrize("code", i18n.CODES)
def test_the_page_is_found_by_the_word_the_library_has(code):
    was = i18n.current()
    try:
        i18n.set_language(code)
        assert i18n._("Bibliothek").lower() in editorcolumn.ALSO["media"][code].split()
    finally:
        i18n.set_language(was)


def test_the_page_about_the_library_does_not_come_back_by_itself(qapp, clip, tmp_path):
    w = _window(qapp, clip, tmp_path, layout={"page": "media"})
    try:
        assert w.page == "more" and not w.library.isVisible()
    finally:
        w.close()


# ------------------------------------------------------------------ the tools without their bar
def test_drawing_a_box_ends_with_the_box(win):
    _two(win)
    win.timeline.select(0)
    _open(win, "censor")
    win.tool_btn.click()
    assert win.mode == "censor" and win.tool_btn.isChecked()
    _drag(win, (0.1, 0.1), (0.3, 0.3))
    assert len(win.preview.boxes) == 1 and not win.tool_btn.isChecked() and win.preview.selected == 0
    _drag(win, (0.2, 0.2), (0.4, 0.4))                     # it can still be moved
    assert len(win.preview.boxes) == 1 and win.preview.boxes[0][0] == pytest.approx(0.3, abs=0.02)
    _press(win, Qt.Key_Delete)                             # … and Entf is for it, not for the clip
    assert win.preview.boxes == [] and len(win.parts) == 2
    _press(win, Qt.Key_X)
    _drag(win, (0.1, 0.1), (0.3, 0.3))
    _drag(win, (0.6, 0.6), (0.8, 0.8))                     # beside it: no second one, the tool is over
    assert len(win.preview.boxes) == 1 and win.mode == "select" and not win.preview.editing
    win.tool_btn.click()
    _drag(win, (0.6, 0.6), (0.8, 0.8))
    assert len(win.preview.boxes) == 2


def test_a_tool_that_is_pressed_again_is_over(win):
    _open(win, "censor")
    for button in (win.tool_btn, win.crop_btn, win.draw_btns["rect"]):
        button.click()
        assert win.mode != "select" and button.isChecked()
        button.click()
        assert win.mode == "select" and not button.isChecked()
        assert not (win.preview.editing or win.preview.crop_edit or win.preview.shape_tool)


def test_a_box_that_is_clicked_does_not_begin_another(win):
    win.preview.set_boxes([BOX])
    _drag(win, (0.2, 0.2), (0.2, 0.2))
    assert win.mode == "censor" and win.preview.selected == 0 and not win.tool_btn.isChecked()
    _drag(win, (0.6, 0.6), (0.8, 0.8))
    assert [b[:4] for b in win.preview.boxes] == [pytest.approx(BOX)] and win.mode == "select"


@pytest.mark.parametrize("tool", ["draw", "crop", "censor"])
def test_what_is_being_drawn_ends_when_the_tool_changes(win, tool):
    if tool == "crop":
        win.crop_box.setCurrentIndex(win.crop_box.findData("free"))
        win.preview.set_crop((0.2, 0.2, 0.5, 0.5), None)
        win._commit()
    win._set_mode(tool)
    before = win._state()
    at = _drag(win, (0.3, 0.3), (0.5, 0.5), release=False)
    assert win.preview._drag is not None
    _press(win, Qt.Key_V if tool == "censor" else Qt.Key_X)
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, at)
    assert win._state() == before


def test_a_drawing_is_not_changed_after_its_tool_ended(win):
    win._set_mode("draw")
    win.draw_btns["text"].click()
    win.preview._new_shape(annotate.Shape("text", [(0.4, 0.3)], text="A"))
    assert win.preview.selected_shape() is not None
    _open(win, "sound")
    _open(win, "textzoom")
    win.draw_text.setText("B")
    win.draw_text.textEdited.emit("B")
    assert [s.text for s in win.preview.shapes] == ["A"] and win.preview.selected_shape() is None


def test_found_text_waits_on_the_page_it_belongs_to(win):
    found = [[0.3, 0.3, 0.1, 0.1]]
    _open(win, "sound")
    win._text_src = win.video
    win._text_arrived(found)
    assert win.page == "sound" and win.mode == "select" and "Zensieren" in win.status.text()
    _open(win, "censor")
    assert win.preview.suggest == found and win.text_take_btn.isVisibleTo(win)
    win._text_arrived(found)
    assert win.mode == "censor"


# ------------------------------------------------------------------ one step back, and what is said
def test_the_boxes_of_the_preview_are_one_step(win):
    before, taken = win._state(), []
    assert not win._censor_on
    win._boxes_come(([list(BOX), [0.5, 0.5, 0.2, 0.2]], True, lambda: taken.append(1)), False)
    win._take_boxes()
    assert len(win.preview.boxes) == 2 and win._censor_on and win.censor_box.isChecked() and taken == [1]
    win.undo()
    assert win._state() == before and not win.censor_box.isChecked() and not win.history.can_undo()
    win.redo()
    assert len(win.preview.boxes) == 2 and win._censor_on


def test_a_format_that_came_with_a_proposal_goes_with_it(win, monkeypatch):
    win.mode_box.setCurrentIndex(win.mode_box.findData("copy"))
    win._add_names_box()
    boxes, before = [list(b) for b in win.preview.boxes], win._state()
    for ops in ([{"op": "mode", "value": "gif"}], [{"op": "mode", "value": "gif"}, {"op": "cut", "from": 0, "to": 2}]):
        _open(win, "ai")
        win.cl_field.setText("Als GIF")
        _ask(win, monkeypatch, "cl_ask_btn", {"summary": "G", "ops": ops})
        win.cl_take_btn.click()
        assert win.mode_box.currentData() == "gif"
        win.undo()
        assert win.mode_box.currentData() == "copy" and win._state() == before and win.preview.boxes == boxes
        win.redo()
        assert win.mode_box.currentData() == "gif"
        win.mode_box.setCurrentIndex(win.mode_box.findData("exact"))          # picked by hand since: that stays
        win.undo()
        assert win.mode_box.currentData() == "exact" and win._state() == before
        win.mode_box.setCurrentIndex(win.mode_box.findData("copy"))


def test_an_answer_does_not_hide_that_an_export_failed(win, monkeypatch):
    _open(win, "ai")
    win.cl_field.setText("Anfang weg")

    def failed():
        win.set_page("sound")                              # nothing may arrive in between
        win._saved(False, "x.mp4", "erfunden")
    _ask(win, monkeypatch, "cl_ask_btn", {"summary": "W", "ops": [{"op": "cut", "from": 0, "to": 2}]}, during=failed)
    assert "erfunden" in win.status.text() and "KI und Vorlagen" in win.status.text()


def test_all_functions_are_one_click_away_while_the_column_is_folded(win):
    assert not win.all_btn.isVisible()
    _open(win, "sound")
    win.insp_btn.click()
    assert win.all_btn.isVisible() and not win.inspector.isVisible()
    win.all_btn.click()
    assert win.inspector.isVisible() and win.page == "more" and not win.all_btn.isVisible() and win.more_btns["hold"].isVisible()


# ------------------------------------------------------------------ room
@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("code", i18n.CODES)
def test_the_bars_are_read_whole_in_the_smallest_window(qapp, clip, tmp_path, code, zoom):
    from PySide6.QtWidgets import QAbstractButton, QLabel
    dark, was, w = qt_theme.current_dark(), qt_theme.current_zoom(), None
    try:
        i18n.set_language(code)
        qt_theme.set_dark(True, zoom)
        w = _window(qapp, clip, tmp_path, marks=[3.0], qss=qt_theme.stylesheet(True, zoom), layout={"insp": False})
        w.app, w.claude_key = qapp, (lambda: KEY)
        w._game_events = {0: [(float(i), k, 1) for i, k in enumerate(qt_timeline.GAME_LOOK)]}
        w.insp_btn.setChecked(True)
        w.resize(w.minimumSize())
        for n in range(12):                                # as many clips as make the words beside the buttons long
            w.goto(n + 0.5)
            w.split_at_playhead()
        w._refresh()
        w.pos_label.setText(f"{clipedit.fmt_pos(5025.6)} / {clipedit.fmt_pos(5025.6)}")
        _pump(qapp, seconds=0.1)
        assert w.pos_label.width() >= w.pos_label.fontMetrics().horizontalAdvance(w.pos_label.text())
        assert w.pos_label.geometry().right() < w.b_start.x() and w.volume.geometry().right() < w.fs_btn.x()
        assert w.fs_btn.geometry().right() <= w.fs_btn.parentWidget().width() and w.inspector.geometry().right() <= w.hsplit.width()
        w.insp_btn.setChecked(False)                       # … and „Mehr“ joins the bar at the top
        _pump(qapp, seconds=0.05)
        for _n in range(3):                                # a word that has just changed („Speichert …“) gets its room first
            qapp.sendPostedEvents(None, QEvent.LayoutRequest)
        assert w.width() <= 1024 and w.legend.kinds == list(qt_timeline.MARK_KINDS), (w.width(), w.minimumSizeHint().width())
        for bar in (w.legend, w.tl_split_btn.parentWidget(), w.topbar):
            for x in bar.findChildren(QAbstractButton) + bar.findChildren(QLabel):
                if x.isVisible() and x.parentWidget() is bar:
                    assert x.width() >= x.sizeHint().width() and x.height() >= x.sizeHint().height() - 4, (code, x.text(), x.size(), x.sizeHint())
                    assert bar.rect().contains(x.geometry()), (code, x.text())
        w.toggle_help()
        _pump(qapp, seconds=0.05)
        for x in w.key_help.findChild(qt_timeline.MarkLegend).findChildren(QLabel):
            there = x.rect().translated(x.mapTo(w.key_help, QPoint()))
            assert x.width() >= x.sizeHint().width() and w.key_help.rect().contains(there), (code, x.text())
        body, room = w.key_help.body, w.key_help.area.viewport()
        assert body.width() <= room.width()                # down it scrolls, to the side nothing is out of sight
        for x in body.findChildren(QLabel):
            need = x.heightForWidth(x.width()) if x.wordWrap() else x.sizeHint().height()
            assert x.height() >= need and x.width() >= x.minimumSizeHint().width(), (code, x.text(), x.size(), need)
            assert body.rect().contains(x.rect().translated(x.mapTo(body, QPoint()))), (code, x.text())
    finally:
        i18n.set_language("de")
        qt_theme.set_dark(dark, was)
        if w is not None:
            w._closing_asked = True
            w.close()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("code", i18n.CODES)
def test_the_time_and_the_status_in_the_smallest_window(qapp, clip, tmp_path, code, zoom, monkeypatch):
    """With larger text a longer time pushed the buttons beside it, and what is to be done with a clip for Discord was cut off."""
    import types

    from fogscout import qt_clip
    dark, was, w = qt_theme.current_dark(), qt_theme.current_zoom(), None
    monkeypatch.setattr(qt_clip, "copy_files", lambda files: True)
    try:
        i18n.set_language(code)
        qt_theme.set_dark(True, zoom)
        w = _window(qapp, clip, tmp_path, qss=qt_theme.stylesheet(True, zoom))
        w.resize(w.minimumSize())
        _pump(qapp, seconds=0.1)
        places = set()
        for text in ("0:00.0 / 0:12.0", f"{clipedit.fmt_pos(5025.6)} / {clipedit.fmt_pos(5025.6)}  ×4"):
            w.pos_label.setText(text)
            _pump(qapp, seconds=0.05)
            assert w.pos_label.width() >= w.pos_label.fontMetrics().horizontalAdvance(text)
            places.add(w.b_start.x())
        w.pos_edit.left.disconnect()                       # another test's window may take the focus: it is about the room here
        w.edit_time()
        _pump(qapp, seconds=0.05)
        assert w.pos_edit.isVisible()
        places.add(w.b_start.x())
        assert len(places) == 1, places
        name = "2026-12-17 21-40 Coal Tower – Nurse – Clip 3m12s-3m40s.mp4"
        w.status.file = name
        said = w._saved_line(types.SimpleNamespace(copies=True), str(tmp_path / name), "9.8")
        w.status.setText(said)
        _pump(qapp, seconds=0.05)
        shown, end = w.status.shown(), said.partition(name)[2]
        assert w.width() <= 1024 and shown.endswith(end) and shown.startswith(said.partition(name)[0]), shown
        assert w.status.fontMetrics().horizontalAdvance(shown) <= w.status.width()
        pixels = w.status.grab().toImage()                 # … and it is drawn
        assert len({pixels.pixel(x, y) for x in range(0, pixels.width(), 2) for y in range(pixels.height())}) > 5
        assert w.hint.text().startswith("?") and w.hint.geometry().right() <= w.hint.parentWidget().width()
        assert w.hint.shown() == w.hint.text() or w.hint.shown().endswith("…") or w.hint.width() < 20
    finally:
        i18n.set_language("de")
        qt_theme.set_dark(dark, was)
        if w is not None:
            w._closing_asked = True
            w.close()


@pytest.mark.parametrize("wider", [0, 1, 4])
def test_the_time_has_its_room_in_any_font(qapp, wider):
    """The width of the digits is not the same on every Windows: 4 px too few there, and the buttons moved after all."""
    from fogscout.qt_editor import ClickLabel
    line = ClickLabel("0:00.0 / 0:00.0")
    font = line.font()
    font.setLetterSpacing(font.SpacingType.AbsoluteSpacing, wider)
    font.setPixelSize(20)
    line.setFont(font)
    short = line.sizeHint().expandedTo(line.minimumSizeHint()).width()
    line.setText("83:45.6 / 83:45.6  ×4")
    assert line.sizeHint().expandedTo(line.minimumSizeHint()).width() == short >= line.fontMetrics().horizontalAdvance(line.text())


def test_the_name_gives_way_before_what_is_to_be_done(qapp):
    from fogscout.editorparts import StatusLine
    line = StatusLine()
    line.setText("Kopiert: a.mp4 – einfügen.", "wer")
    assert line.owner == "wer" and line.shown().startswith("Kopiert")
    line.file = "Eine sehr lange Karte mit einem langen Namen.mp4"
    line.setText(f"Kopiert: {line.file} – im Chat einfügen.")
    fm = line.fontMetrics()
    line.resize(fm.horizontalAdvance(line.text()) - fm.horizontalAdvance(line.file) // 2, 20)
    assert line.shown().endswith("Namen.mp4 – im Chat einfügen.") and "…" in line.shown() and not line.is_whole()
    line.resize(fm.horizontalAdvance("Kopiert: …"), 20)
    assert line.shown().endswith("…") and fm.horizontalAdvance(line.shown()) <= line.width()
    line.resize(fm.horizontalAdvance(line.text()), 20)
    assert line.shown() == line.text() and line.is_whole()
