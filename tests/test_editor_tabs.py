"""FSC-0110: the pages „Zensieren“, „Text & Zoom“ and „Ton“ of the big editor, the free colour and the button „Speichern“.
Invented recordings; nothing is sent."""
import os
import sys
from types import SimpleNamespace

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QEvent, QPoint, Qt  # noqa: E402
from PySide6.QtGui import QHelpEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QApplication, QLabel  # noqa: E402

from fogscout import annotate, clipedit, editorparts, i18n, musictrack, obsrec, qt_theme  # noqa: E402

import test_editor  # noqa: E402
import test_image_window  # noqa: E402
from layoutfit import misfits  # noqa: E402
from test_editor import FF, _pump, _window  # noqa: E402

clip, qapp = test_editor.clip, test_editor.qapp
app, opened = test_image_window.app, test_image_window.opened
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
THREE = ("censor", "textzoom", "sound")


@pytest.fixture
def win(qapp, clip, tmp_path):
    kept = {}
    w = _window(qapp, clip, tmp_path, on_setting=kept.__setitem__)
    w.app, w.kept = qapp, kept
    yield w
    w._closing_asked = True
    w.close()


def _four_tracks(w):
    w._tracks_now = lambda: ({s: i for i, s in enumerate(obsrec.SOURCES)}, True, True)
    w._tracks_follow()


def _music(w, path):
    w._music_set(musictrack.MusicSpec(clips=[musictrack.AudioClip(path, 0.0, 0.0, 2.0)]))
    w.timeline.select_music(0)
    w._music_show()


def _everything(w, path):
    """Every control of the three pages is there."""
    _four_tracks(w)
    w._silent = {"discord", "other"}
    w._mix_fill()
    _music(w, path)
    w._add_names_box()
    w.preview.add_box([0.4, 0.4, 0.2, 0.2, 2.0, 5.0])
    w.preview.set_suggest([[0.3, 0.3, 0.1, 0.1]])
    w.claude_key, w.claude_frame = (lambda: "x"), (lambda: True)
    w.censor_box.setChecked(False)
    w._censor_hint()
    w.colour_row.pick.show()


def _cards(w):
    cards = [c for c in [*w.box_cards.rows, w.box_cards.marked] if not c.isHidden()]
    return {c.index: (c.name.text(), c.time.text(), c is w.box_cards.marked) for c in cards}


# ---- nothing is cut off
@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("code", i18n.CODES)
def test_every_word_is_whole_in_the_narrowest_column(qapp, clip, tmp_path, code, zoom):
    was, dark = i18n.current(), qt_theme.current_dark()
    i18n.set_language(code)
    qt_theme.set_dark(True, zoom)
    w = _window(qapp, clip, tmp_path, qss=qt_theme.stylesheet(True, zoom))
    try:
        w.resize(w.minimumSize())
        _everything(w, clip)
        w.hsplit.setSizes([0, 5000, 1])
        cut = []

        def look(top, name):
            for b in top.findChildren(QAbstractButton) + top.findChildren(QLabel):
                if b.isVisible() and not (isinstance(b, QLabel) and b.wordWrap()):
                    at = b.mapTo(top, QPoint(0, 0)).x()
                    if b.width() < b.minimumSizeHint().width() or at < 0 or at + b.width() > top.width():
                        cut.append((name, b.text() or b.accessibleName(), b.width(), b.minimumSizeHint().width()))
        for page in THREE:
            w.set_page(page)
            _pump(qapp, seconds=0.15)
            assert w.insp_area.widget().width() <= w.insp_area.viewport().width()
            look(w.insp_area.widget(), page)
        look(w.topbar, "top bar")
        assert w.save_status.is_whole()
        assert w.brand.isHidden() or w.name_edit.width() >= w.NAME_ROOM      # the name before the words beside the logo
        w.busy.show()                                      # … also while an export runs
        w.save_status.setText(i18n._("⚠ Nicht im Projekt gespeichert – lokal gesichert"))
        w._brand_room()
        _pump(qapp, seconds=0.05)
        look(w.topbar, "top bar, export and warning")
        QApplication.sendEvent(w.save_status, QHelpEvent(QEvent.ToolTip, QPoint(2, 2), w.save_status.mapToGlobal(QPoint(2, 2))))
        assert w.save_status.is_whole() or w.save_status.toolTip() == w.save_status.text() and w.save_status.width() > 90
        assert cut == [] and w.name_edit.width() >= 140
        w.busy.hide()
        w.save_status.setText("")
        w.hide()
        w.setAttribute(Qt.WA_DontShowOnScreen)             # Windows makes no window larger than the screen (CI: a small one)
        w.show()
        w.resize(1900, 900)
        _pump(qapp, seconds=0.05)
        assert w.width() == 1900 and w.brand.isVisible()
    finally:
        w._closing_asked = True
        w.close()
        i18n.set_language(was)
        qt_theme.set_dark(dark, 1.0)


# ---- „Zensieren“
def test_the_boxes_are_a_list_with_their_time(win):
    win.set_page("censor")
    assert _cards(win) == {} and win.censor_off.isHidden()
    win._add_names_box()
    win.preview.add_box([0.4, 0.4, 0.2, 0.2, 2.0, 5.0])
    win.preview.add_box([0.7, 0.4, 0.2, 0.2])
    whole = "Ganze Aufnahme"
    assert _cards(win) == {0: ("Namen", whole, False), 1: ("Kasten 2", "0:02.0 – 0:05.0", False), 2: ("Kasten 3", whole, True)}
    assert win.box_cards.isVisibleTo(win) and win.box_from_btn.isVisibleTo(win) and win.remove_btn.isVisibleTo(win)
    win.preview.selected = None
    assert not any(marked for _n, _t, marked in _cards(win).values()) and not win.box_from_btn.isVisibleTo(win)
    win.preview.clear_boxes()
    assert _cards(win) == {}


def test_a_click_on_a_card_marks_its_box_and_the_bin_takes_away_that_one(win):
    win.set_page("censor")
    for x in (0.1, 0.4, 0.7):
        win.preview.add_box([x, 0.4, 0.1, 0.1])
    win._set_mode("select")
    QTest.mouseClick(win.box_cards.rows[1], Qt.LeftButton, pos=QPoint(40, 10))
    assert win.preview.selected == 1 and win.preview.editing and _cards(win)[1][2]
    win.box_cards.rows[0].bin.click()
    assert [b[0] for b in win.preview.boxes] == [0.4, 0.7]
    win.undo()
    assert [b[0] for b in win.preview.boxes] == [0.1, 0.4, 0.7]
    win._card_picked(2)
    win.remove_btn.click()
    assert [b[0] for b in win.preview.boxes] == [0.1, 0.4]


def test_a_second_click_on_a_tile_leaves_it_chosen(win):
    tiles = win.draw_size_box
    for _again in range(2):
        tiles.btns[2].click()
        assert tiles.currentIndex() == 2 and [b.isChecked() for b in tiles.btns] == [i == 2 for i in range(len(tiles.btns))]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("code, zoom", [("de", 1.0), ("de", 1.5), ("ru", 1.5), ("it", 1.5)])
def test_the_window_fits_at_every_width(qapp, clip, tmp_path, code, zoom):
    was, dark = i18n.current(), qt_theme.current_dark()
    i18n.set_language(code)
    qt_theme.set_dark(True, zoom)
    w = _window(qapp, clip, tmp_path, qss=qt_theme.stylesheet(True, zoom))
    try:
        _everything(w, clip)
        bad = {}
        for page in THREE:
            w.set_page(page)
            for width in [*range(w.minimumWidth(), 2000, 48), 2560, 3440]:
                w.resize(width, 720)
                _pump(qapp, seconds=0.02)
                found = [m for part in (w.topbar, w.insp_area.widget(), w.page_bar) for m in misfits(part)]
                if w.insp_area.widget().width() > w.insp_area.viewport().width():
                    found.append("the column scrolls sideways")
                if found:
                    bad[page, width] = found
        assert bad == {}
    finally:
        w._closing_asked = True
        w.close()
        i18n.set_language(was)
        qt_theme.set_dark(dark, 1.0)


def test_the_buttons_of_a_card_are_for_its_box_also_when_the_picture_does_not_show_it(win):
    """Without the tool only the boxes of this moment are drawn: the button must not take another one instead."""
    win.set_page("censor")
    win.preview.add_box([0.1, 0.1, 0.1, 0.1])
    win.preview.add_box([0.5, 0.5, 0.1, 0.1, 6.0, 8.0])
    win.goto(2.0)
    assert _pump(win.app, lambda: win.preview.shown.t == pytest.approx(2.0, abs=0.05))

    def alone():
        win._set_mode("select")
        win.preview.boxes[1] = [0.5, 0.5, 0.1, 0.1, 6.0, 8.0]
        win.preview.selected = 1
        win._censor_hint()
        assert win.preview.boxes_seen() == [0]
    for button, window in ((win.box_from_btn, (2.0, 8.0)), (win.box_until_btn, (0.0, 2.0)), (win.box_always_btn, None)):
        alone()
        button.click()
        assert len(win.preview.boxes[0]) == 4
        assert clipedit.box_window(win.preview.boxes[1]) == (window and pytest.approx(window, abs=0.05))
    alone()
    win.remove_btn.click()
    assert win.preview.boxes == [[0.1, 0.1, 0.1, 0.1]]


def test_boxes_that_are_not_applied_are_said_to_be_so(win):
    win.set_page("censor")
    win.preview.add_box([0.1, 0.1, 0.1, 0.1])
    win.censor_box.setChecked(False)
    assert win.censor_off.isVisibleTo(win) and win.box_cards.marked.name.property("class") == "off"
    win.censor_box.click()
    assert win._censor_on and win.kept["clip_censor_on"] is True
    assert not win.censor_off.isVisibleTo(win) and win.box_cards.marked.name.property("class") != "off"
    win.undo()
    assert not win._censor_on and not win.censor_box.isChecked() and win.censor_off.isVisibleTo(win)


def test_the_look_is_chosen_by_a_tile(win):
    win.set_page("censor")
    said = []
    win.style_box.currentIndexChanged.connect(said.append)
    for key in clipedit.CENSOR_STYLES[1:]:
        i = win.style_box.findData(key)
        win.style_box.btns[i].click()
        win.style_box.btns[i].click()                      # … it stays chosen
        assert win._censor_style == win.kept["clip_censor_style"] == win.preview.style == key
        assert [b.isChecked() for b in win.style_box.btns] == [k == i for k in range(win.style_box.count())]
    assert said == list(range(1, len(clipedit.CENSOR_STYLES)))


def test_what_was_found_has_its_buttons_only_while_it_is_there(win):
    win.set_page("censor")
    win._censor_hint()
    assert not win.text_take_btn.isVisibleTo(win)
    win.preview.set_suggest([[0.3, 0.3, 0.1, 0.1]])
    win._censor_hint()
    assert win.text_take_btn.isVisibleTo(win) and win.text_drop_btn.isVisibleTo(win)
    win.text_take_btn.click()
    assert not win.text_take_btn.isVisibleTo(win) and len(_cards(win)) == 1


# ---- „Text & Zoom“
def test_the_old_colours_are_among_the_fixed_ones():
    assert annotate.COLOURS[0] == "#ffd23f" and len(set(annotate.COLOURS)) == 15
    assert {"#ffd23f", "#ff4d4d", "#4dabff", "#5ee27a", "#ffffff", "#000000"} <= set(annotate.COLOURS)


def _pick_free(row, x=0.5, y=0.25):
    row.pick.show()
    f = row.pick.shades
    f.moved.emit(x, y)
    f.let_go.emit()
    return row.pick.colour()


def test_a_free_colour_is_picked_in_the_column_and_remembered(win):
    win.set_page("textzoom")
    row, before = win.colour_row, set(QApplication.topLevelWidgets())
    assert not row.pick.isVisibleTo(win) and win.preview.pen["colour"] == "#ffd23f"
    row.free_btn.click()
    assert row.pick.isVisibleTo(win) and QApplication.activeModalWidget() is None
    assert set(QApplication.topLevelWidgets()) == before and win.preview.pen["colour"] == "#ffd23f"      # nothing chosen yet
    colour = _pick_free(row)
    assert colour not in annotate.COLOURS and win.preview.pen["colour"] == colour == win.kept["clip_draw_colour"]
    assert row.free_btn.isChecked() and not any(b.isChecked() for b in win.colour_btns.values())
    win.colour_btns["#4dabff"].click()
    assert win.preview.pen["colour"] == "#4dabff" and not row.free_btn.isChecked() and not row.pick.isVisibleTo(win)
    row.free_btn.click()
    assert win.preview.pen["colour"] == colour
    row.pick.number.setText("12ab9F")
    row.pick.number.returnPressed.emit()
    assert win.preview.pen["colour"] == "#12ab9f" == win.kept["clip_draw_colour"]
    row.pick.number.setText("rot")
    row.pick.number.returnPressed.emit()
    assert win.preview.pen["colour"] == "#12ab9f" == row.pick.number.text()


def test_a_marked_drawing_takes_the_free_colour_in_one_step(win):
    win.set_page("textzoom")
    win.draw_btns["rect"].click()
    win.preview.set_shapes([annotate.Shape("rect", [(0.2, 0.2), (0.6, 0.6)])])
    win.preview.shapes_changed.emit()
    win.preview.shape_sel = 0
    colour = _pick_free(win.colour_row)
    assert win.preview.shapes[0].colour == colour
    assert annotate.from_dict(annotate.to_dict(win.preview.shapes[0])).colour == colour          # as the project keeps it
    win.undo()
    assert win.preview.shapes[0].colour == annotate.COLOURS[0]


@pytest.mark.parametrize("kept", [None, "", "rot", "#12", 7, ["#ffffff"], "#ff88000"])
def test_a_remembered_colour_that_is_none_is_left_out(qapp, kept):
    row = editorparts.ColourRow()
    row.set_free(kept)
    assert row.free_btn.colour is None and row.now == annotate.COLOURS[0]
    row.set_free("#FF8800")
    assert row.free_btn.colour == "#ff8800" == row.pick.colour() and row.now == annotate.COLOURS[0]


def test_every_colour_comes_back_from_the_choice_as_it_was(qapp):
    pick = editorparts.ColourPick()
    for colour in (*annotate.COLOURS, "#808080", "#010203"):
        pick.set_colour(colour)
        assert pick.colour() == colour
    pick.set_colour("#00ff00")
    hue = pick.hues.hue
    pick.set_colour("#777777")                             # a grey has no hue: the strip stays
    assert pick.hues.hue == hue


def test_the_picture_editor_has_the_same_colours(opened):
    win, kept = opened(), {}
    win.on_setting = kept.__setitem__
    win.colour_row.set_free("#123456")
    win.draw_btns["rect"].click()
    win.colour_row.free_btn.click()
    assert win.canvas.pen["colour"] == "#123456" and set(win.colour_btns) == set(annotate.COLOURS) and not kept
    colour = _pick_free(win.colour_row)
    assert win.canvas.pen["colour"] == colour == kept["clip_draw_colour"]


def test_the_chosen_weight_also_counts_for_a_drawing_with_another(win):
    win.set_page("textzoom")
    win.draw_btns["text"].click()
    win.preview.set_shapes([annotate.Shape("text", [(0.3, 0.4)], size=0.063, text="Fog")])
    win.preview.shape_sel = 0
    assert win.draw_size_box.currentData() == 1
    win.draw_size_box.btns[1].click()
    assert win.preview.shapes[0].size == annotate.TEXT_SIZES[1]


# ---- „Ton“
def _lines(w):
    rows = [(w.mix_sliders[s], w.mix_values[s]) for s in obsrec.SOURCES]
    rows += [(sl, sl.value_label) for sl in (w.game_vol, w.music_vol, w.music_clip_vol)]
    top = w.insp_area.widget()
    return [(sl.mapTo(top, QPoint(0, 0)).x(), sl.width(), val.mapTo(top, QPoint(0, 0)).x() + val.width())
            for sl, val in rows if sl.isVisible()]


def test_every_slider_begins_and_ends_at_the_same_place(win, clip):
    win.set_page("sound")
    _four_tracks(win)
    _pump(win.app, seconds=0.1)
    assert len(_lines(win)) == 4 and len(set(_lines(win))) == 1
    win._silent = {"discord"}
    win._mix_fill()
    _music(win, clip)
    _pump(win.app, seconds=0.1)
    assert len(_lines(win)) == 7 and len(set(_lines(win))) == 1


def test_the_settings_of_the_music_are_there_with_the_music(win, clip):
    win.set_page("sound")
    _four_tracks(win)
    own = (win.music_vol, win.duck_box, win.music_in_box, win.music_out_box, win.music_clip_vol, win.music_del_btn, win.game_vol)
    assert not any(w.isVisibleTo(win) for w in own) and win.music_add_btn.isVisibleTo(win)
    _music(win, clip)
    assert all(w.isVisibleTo(win) for w in own)
    win.undo()
    assert not any(w.isVisibleTo(win) for w in own)


def test_the_sound_of_the_game_has_a_slider_in_every_recording(win):
    """With one track it is the only one; and where it was changed it is seen, so that it can be changed back."""
    win.set_page("sound")
    assert not win._sources and win.game_vol.isVisibleTo(win)
    win.game_vol.setValue(60)
    _four_tracks(win)
    assert win.game_vol.isVisibleTo(win)
    win.game_vol.setValue(100)
    assert not win.game_vol.isVisibleTo(win) and all(s.isVisibleTo(win) for s in win.mix_sliders.values())


def test_a_source_says_below_its_name_what_is_the_matter(win):
    win.set_page("sound")
    _four_tracks(win)
    win._silent, win._absent = {"discord"}, {"other", "dbd"}
    win._mix_fill()
    said = {s: b.said() for s, b in win.mix_boxes.items()}
    assert said == {"dbd": "in OBS aus", "discord": "nichts aufgenommen", "mic": "", "other": "keine Quelle"}
    assert "OBS hat dort nichts aufgenommen" in win.mix_boxes["discord"].toolTip()
    assert "Spur 4" in win.mix_boxes["mic"].toolTip()
    QTest.mouseClick(win.mix_boxes["mic"], Qt.LeftButton, pos=QPoint(win.mix_boxes["mic"].width() - 3, 5))
    assert win.mix_boxes["mic"].said() == "aus" and win.kept["clip_mix_on"]["mic"] is False


def test_the_sources_of_a_recording_made_without_obs_stand_in_the_same_grid(win):
    win.set_page("sound")
    names = obsrec.Named(("pc", "discord", "mic"))
    win._masks[win.path] = names
    win._used = lambda: [(win.path, SimpleNamespace(audio_tracks=3))]
    win._tracks_now = lambda: ({s: i for i, s in enumerate(names)}, True, True)
    win._tracks_follow()
    win._silent = {"mic"}
    win._mix_fill()
    _pump(win.app, seconds=0.1)
    boxes, sliders = win.mix_boxes, win.mix_sliders
    assert [s for s in sorted(boxes, key=lambda s: boxes[s].y()) if boxes[s].isVisible()] == list(names)      # the PC's is the first
    assert len({(sliders[s].x(), sliders[s].width()) for s in names}) == 1 and all(sliders[s].isEnabled() for s in names)
    assert boxes["pc"].name == "PC-Ton" and boxes["mic"].said() == "nichts aufgenommen" and boxes["pc"].said() == ""
    assert "OBS" not in "".join(boxes[s].toolTip() for s in names) + win.mix_hint.text()                      # it had no part in it


# ---- „Speichern“
def test_the_button_saves_the_project_and_says_so_for_a_moment(win, monkeypatch):
    assert _pump(win.app, lambda: win._pstate == "bound")
    monkeypatch.setattr(win, "SAVED_MS", 300)
    b = win.project_btn
    assert b.text() == "Speichern" and b.isVisible() and b.objectName() != "primary"
    assert b.geometry().right() < win.save_btn.geometry().left() and "Exportieren = das fertige Video." in b.toolTip()
    wide = b.width()
    b.click()                                              # nothing was changed: there is no project, and it does not say so
    assert _pump(win.app, lambda: "Noch nichts geändert" in win.status.text()) and b.text() == "Speichern"
    assert not os.path.isfile(win._slot.path)
    win.preview.add_box([0.1, 0.1, 0.1, 0.1])
    b.click()
    assert _pump(win.app, lambda: b.text() == "Gespeichert") and os.path.isfile(win._slot.path)
    assert win._slot.written_seq >= win._slot.latest_seq and b.width() == wide
    assert _pump(win.app, lambda: b.text() == "Speichern") and b.width() == wide
    b.click()                                              # nothing new: it is saved all the same
    assert _pump(win.app, lambda: b.text() == "Gespeichert")


def test_the_button_does_not_say_saved_when_it_is_not(win, monkeypatch):
    assert _pump(win.app, lambda: win._pstate == "bound")
    monkeypatch.setattr(win, "_submit", lambda **_k: None)
    monkeypatch.setattr(win._slot, "written_seq", -1)
    win.project_btn.click()
    _pump(win.app, seconds=0.3)
    assert win.project_btn.text() == "Speichern"
