"""FSC-0080 (KONZEPT-002): the big editor's column on the right – four buttons, „Mehr“ with all the rest. That nothing got lost
is asked in test_editor_functions.py."""
import sys

import pytest
import test_editor
import test_editor_functions
import test_kept_boxes
from test_editor import FF, _pump, _window
from test_editor_claude import KEY, FakeOpener
from test_layout_items import widgets_of

from fogscout import askai, i18n
from fogscout.editorcolumn import BUTTONS, EMPTY, MORE, PAGE_OF, SECTIONS, TITLES

clip = test_editor.clip
qapp = test_editor.qapp
win = test_editor_functions.win
page = test_kept_boxes.page
reg = test_kept_boxes.reg
settings = test_kept_boxes.settings

pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
LANGS = ["de", "en", "it", "ru", "zh", "ja", "ko"]
BOX, OTHER = [0.1, 0.1, 0.2, 0.1], [0.5, 0.6, 0.2, 0.1]


def _open(w, place):
    """As a hand does: one of the four, or „Mehr“ and its line."""
    if place in w.page_bar.btns:
        w.page_bar.btns[place].click()
    else:
        w.page_bar.btns["more"].click()
        w.more_btns[place].click()
    w.app.processEvents()


def _shown(w):
    return [k for k, s in w.sections.items() if s.isVisibleTo(w)]


def _format(w, mode):
    w.mode_box.setCurrentIndex(w.mode_box.findData(mode))


def _press(w, key):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QKeyEvent
    w.keyPressEvent(QKeyEvent(QKeyEvent.Type.KeyPress, key, Qt.NoModifier, ""))


# ------------------------------------------------------------------ the pages
def test_every_section_is_on_exactly_one_page_and_every_page_has_its_button(win):
    listed = [s for secs in SECTIONS.values() for s in secs]
    assert sorted(listed) == sorted(win.sections) and len(set(listed)) == len(listed)
    assert list(win.page_bar.btns) == [b[0] for b in BUTTONS] == ["censor", "textzoom", "sound", "more"]
    assert list(win.more_btns) == [key for _g, rows in MORE for key, _t in rows]
    assert {*win.page_bar.btns, *win.more_btns} == set(SECTIONS)
    for place, secs in SECTIONS.items():
        _open(win, place)
        assert win.page == place and _shown(win) == list(secs)
        assert win.more_list.isVisibleTo(win) == (place == "more")
        assert win.page_bar.btns[place if place in win.page_bar.btns else "more"].isChecked()
        assert win.back_btn.isVisibleTo(win) == win.page_title.isVisibleTo(win) == (place in win.more_btns)


def test_back_leads_to_the_list(win):
    for place in win.more_btns:
        _open(win, place)
        assert win.page_title.text() == i18n._(TITLES[place]) and win.back_btn.text() == "Zurück zu Mehr"
        win.back_btn.click()
        assert win.page == "more" and win.more_list.isVisibleTo(win) and not _shown(win)


def test_the_page_is_remembered_and_a_strange_one_is_not_taken(win, clip, tmp_path):
    saved = {}
    win._setting = lambda key, value: saved.__setitem__(key, value)
    _open(win, "find")
    win._layout_save()
    assert saved["editor_layout"]["page"] == "find"
    for kept, wanted in ((saved["editor_layout"], "find"), ({}, "censor"), ({"page": "nix"}, "censor"), ({"page": ["find"]}, "censor"),
                         ({"folded": ["censor", "claude", "draw", 3], "page": "censor"}, "censor")):   # folded in an older version
        other = _window(win.app, clip, tmp_path, layout=kept)
        try:
            assert other.page == wanted and all(PAGE_OF[s] == wanted for s in _shown(other)) and _shown(other)
            assert not other.sections["censor"].is_folded() and other.mode == "select"
            assert other.sections["draw"].is_folded() == ("folded" in kept and "draw" in kept["folded"])
        finally:
            other.close()


def test_a_page_with_nothing_to_show_says_why(win):
    _format(win, "exact")
    win._input_events = {}
    win.timeline.select(None)
    for place in EMPTY:
        win.set_page(place)                                              # not the user's click: nothing is marked or set
        win._inspector_refresh()
        if place != "find":
            assert not _shown(win) and win.page_empty.isVisibleTo(win) and win.page_empty.text() == i18n._(EMPTY[place])
        assert win.short_mode_btn.isVisibleTo(win) == (place == "short")
    assert win.timeline.selection is None and win.mode_box.currentData() == "exact"
    win.set_page("short")
    win.short_mode_btn.click()
    assert _shown(win) == ["short"] and not win.page_empty.isVisibleTo(win)


def test_a_field_that_goes_away_leaves_the_keys_to_the_window(win):
    from PySide6.QtWidgets import QApplication
    win.activateWindow()
    _open(win, "ai")
    win.cl_field.setFocus()
    if not _pump(win.app, lambda: QApplication.focusWidget() is win.cl_field, 3):
        pytest.skip("the window did not get the focus")
    _open(win, "sound")
    assert QApplication.focusWidget() is win


# ------------------------------------------------------------------ the tools
@pytest.mark.parametrize("tool, place", [("crop", "picture"), ("draw", "textzoom"), ("censor", "censor")])
def test_a_tool_opens_the_page_of_its_settings_and_ends_with_it(win, tool, place):
    from PySide6.QtCore import Qt
    key = {"crop": Qt.Key_C, "draw": Qt.Key_D, "censor": Qt.Key_X}[tool]
    win.sections["draw"].set_folded(True)
    for take in (lambda: win._set_mode(tool), lambda: _press(win, key)):
        _open(win, "sound")
        assert win.mode == "select"
        take()
        assert win.mode == tool and win.page == place and win.sections[PAGE_KEY[tool]].isVisibleTo(win)
        assert not win.sections[PAGE_KEY[tool]].is_folded()
        win._inspector_refresh()
        assert win.mode == tool                                          # it does not end by itself
    _press(win, Qt.Key_Escape)
    assert win.mode == "select" and win.page == place
    take()
    _open(win, "sound")
    assert win.mode == "select" and not (win.preview.editing or win.preview.crop_edit or win.preview.shape_tool)


PAGE_KEY = {"crop": "picture", "draw": "draw", "censor": "censor"}


def test_only_a_click_or_a_tool_changes_the_page(win):
    win.preview.set_boxes([[0.4, 0.4, 0.2, 0.2]])
    _open(win, "sound")
    win.timeline.select(0)
    win.goto(3.0)
    win.split_at_playhead()
    win.undo()
    _format(win, "shorts")
    assert win.page == "sound" and _shown(win) == ["sound"]
    win.preview.box_pressed.emit(0)
    assert win.page == "censor" and win.mode == "censor"


# ------------------------------------------------------------------ the clip that is meant
def _two(w):
    w.timeline.select(None)
    w.goto(3.0)
    w.split_at_playhead()
    w.timeline.select(None)
    w.goto(w.timeline.total() - 0.5)
    assert w.timeline.selection is None and len(w.parts) == 2


@pytest.mark.parametrize("place", ["speed", "colour"])
def test_opened_by_hand_the_page_marks_the_clip_under_the_playhead(win, place):
    _two(win)
    _open(win, place)
    assert win.timeline.selection == 1 and _shown(win) == list(SECTIONS[place])
    assert "2" in (win.clip_title if place == "speed" else win.colour_for).text()
    win.timeline.select(0)
    _open(win, place)
    assert win.timeline.selection == 0                                   # a marked one stays marked


@pytest.mark.parametrize("place", ["speed", "colour"])
def test_opened_with_the_page_of_last_time_no_clip_is_marked(win, clip, tmp_path, place):
    from PySide6.QtCore import Qt
    other = _window(win.app, clip, tmp_path, layout={"page": place})
    try:
        assert _pump(win.app, lambda: other.preview._img is not None, 30)
        assert other.page == place and other.timeline.selection is None and other.page_empty.isVisibleTo(other)
        n = len(other.parts)
        _press(other, Qt.Key_Delete)
        assert len(other.parts) == n > 0
    finally:
        other._closing_asked = True
        other.close()


def test_the_zoom_marks_the_clip_it_is_for(win):
    _two(win)
    _open(win, "textzoom")
    assert win.timeline.selection is None and "Abspielkopf" in win.zoom_for.text() and not win.zoom_clear_btn.isEnabled()
    win.zoom_btns[0].click()
    assert win.timeline.selection == 1 and win._zoom_edit == (1, 0) and "2" in win.zoom_for.text()
    _open(win, "sound")
    assert win._zoom_edit is None and not win.preview.crop_edit


# ------------------------------------------------------------------ Short
def test_short_sets_its_format_and_the_way_back_leaves_it(win):
    from fogscout import shorts
    _format(win, "exact")
    state = win._state()
    state.short = shorts.ShortSpec(title="Hallo", subs=[shorts.Sub(1.0, 2.0, "eins")])
    win._apply(state)
    _open(win, "short")
    assert win.mode_box.currentData() == "shorts" and win.short_title.text() == "Hallo" and win.sub_list.count() == 1
    win.back_btn.click()
    assert win.mode_box.currentData() == "shorts" and "bleibt" in win.status.text()
    _open(win, "export")
    _format(win, "exact")
    win.set_page("short")
    win.status.setText("")
    win.back_btn.click()
    assert win.mode_box.currentData() == "exact" and not win.status.text()


# ------------------------------------------------------------------ the AI service
FOUND = {"summary": "S", "findings": [{"at": 2, "kind": "name", "why": "Ein Name", "box": [0.1, 0.1, 0.2, 0.1]}]}


def _ask(w, monkeypatch, button, said, during=lambda: None):
    monkeypatch.setattr(askai, "OPENER", FakeOpener(said))
    getattr(w, button).click()
    during()
    assert _pump(w.app, lambda: not w._claude_busy, 60)
    w.app.processEvents()


def test_everything_that_asks_the_service_is_on_one_page(win):
    parts = [n for n in vars(win) if n.startswith(("cl_", "tpl_")) and hasattr(getattr(win, n), "isAncestorOf")]
    assert {"cl_check_btn", "cl_thumb_btn", "cl_take_btn", "tpl_box"} <= set(parts)
    assert [n for n in parts if not win.sections["claude"].isAncestorOf(getattr(win, n))] == ["cl_names_btn"]


def test_an_answer_never_changes_the_page_and_nothing_is_done_before_the_yes(win, monkeypatch):
    _open(win, "ai")
    before = win._state()
    win.cl_field.setText("Anfang weg")
    _ask(win, monkeypatch, "cl_ask_btn", {"summary": "W", "ops": [{"op": "cut", "from": 0, "to": 2}]},
         during=lambda: _open(win, "sound"))
    assert win.page == "sound" and "KI und Vorlagen" in win.status.text() and win._state() == before
    _open(win, "ai")
    assert win.cl_take_btn.isVisibleTo(win) and win._state() == before
    win.cl_take_btn.click()
    assert win._state() != before


def test_a_finding_opens_censoring_and_the_way_back_to_the_others(win, monkeypatch):
    _open(win, "ai")
    _ask(win, monkeypatch, "cl_check_btn", FOUND)
    for _again in range(2):
        win.finding_pick(0)
        assert win.page == "censor" and win.mode == "censor" and win.text_take_btn.isVisibleTo(win)
        assert win.back_btn.isVisibleTo(win) and win.back_btn.text() == "Zurück zu KI und Vorlagen"
        win.back_btn.click()
        assert win.page == "ai" and widgets_of(win.cl_hl_rows)[0].isVisibleTo(win) and win.mode == "select"
    _open(win, "censor")
    assert not win.back_btn.isVisibleTo(win)


def test_exporting_has_only_the_way_to_the_check(win):
    win.insp_btn.setChecked(False)
    win._export_menu()
    way = [a for a in win._menu.actions() if "KI und Vorlagen" in a.text()]
    assert len(way) == 1
    way[0].trigger()
    win._menu.close()
    assert win.page == "ai" and win.inspector.isVisibleTo(win) and not win._claude_busy


# ------------------------------------------------------------------ the project, the preview
def test_no_page_is_a_change_of_the_project(win):
    from fogscout import project
    _format(win, "shorts")
    win.timeline.select(0)
    before, steps = win._state(), win.history.can_undo()
    for place in SECTIONS:
        _open(win, place)
    assert win._state() == before and win.history.can_undo() == steps and project.CURRENT == 8


def _names(w):
    from fogscout import clipedit
    return [pytest.approx(v, abs=0.001) for v in clipedit.names_box(w.info.width, w.info.height)]


def test_an_editor_that_is_open_goes_on_with_what_the_preview_has(page, settings):
    compact = page.beside(page.a)
    compact.preview.add_box(list(BOX))
    big = page.big(compact)
    assert big.preview.boxes == [BOX]
    page.app._editor_for = lambda _path: big
    names = _names(compact)
    compact.share_censor(True)                                           # BOX leaves the names readable: theirs comes with it
    compact.preview.add_box(list(OTHER))
    compact._expand()
    assert big.preview.boxes == [BOX, names, OTHER] and big._censor_on and big.history.can_undo()
    kept = settings["clip_censor_boxes"]
    assert len(kept) == 3                                                # remembered once
    compact._expand()
    assert big.preview.boxes == [BOX, names, OTHER] and settings["clip_censor_boxes"] == kept
    big.preview.selected = 2
    big.preview.remove_selected()                                        # taken away here on purpose
    compact._expand()
    assert big.preview.boxes == [BOX, names]
    big.undo()
    assert big.preview.boxes == [BOX, names, OTHER]


def test_what_the_preview_has_waits_until_the_project_is_known(page):
    compact = page.beside(page.a)
    big = page.big(compact)
    page.app._editor_for = lambda _path: big
    big._pstate, known = "verify", big._pstate
    compact.preview.add_box(list(BOX))
    compact._expand()
    compact.preview.add_box(list(OTHER))
    compact._expand()
    assert big.preview.boxes == []
    big._pstate = known
    big._take_sound()
    assert big.preview.boxes == [BOX, OTHER]


def _switched_on(w):
    """The window comes to the front, as with a click on it or Alt+Tab."""
    from PySide6.QtCore import QEvent
    w.event(QEvent(QEvent.WindowActivate))


def test_a_box_made_here_is_there_once_the_open_editor_comes_to_the_front(page, settings):
    compact = page.beside(page.a)
    big = page.big(compact)
    page.app._editor_for = lambda _path: big
    compact.share_censor(True)
    compact.preview.add_box(list(BOX))
    _switched_on(big)
    assert BOX in big.preview.boxes and big._censor_on
    n = len(big.preview.boxes)
    _switched_on(big)
    assert len(big.preview.boxes) == n
    big.preview.selected = big.preview.boxes.index(BOX)
    big.preview.remove_selected()                                        # taken away here on purpose
    _switched_on(big)
    assert BOX not in big.preview.boxes
    compact.preview.add_box(list(OTHER))
    page.beside(page.b)                                                  # the next row is marked, this preview goes
    assert OTHER in big.preview.boxes and BOX not in big.preview.boxes


def _saved_in_two(page, w):
    """Cut once and saved, the recording's hash with it: a project without one is not opened by itself."""
    assert _pump(page.qapp, lambda: w._rec.get("sha256"), 30)
    w.goto(1.0)
    w.split_at_playhead()
    w.save_project()
    w.project_flush()
    assert len(w.parts) == 2


def test_a_box_is_handed_over_only_once_it_has_arrived(page):
    compact = page.beside(page.a)
    first = page.big(compact)
    page.app._editor_for = lambda _path: first
    _saved_in_two(page, first)
    first._pstate = "verify"
    compact.preview.add_box(list(BOX))
    compact._expand()
    compact._expand()
    first._closing_asked = True
    first.close()
    page.app._editor_for = lambda _path: None
    again = page.big(compact)
    assert len(again.parts) == 2 and again.preview.boxes == [BOX]
    assert compact.boxes_over()[0] == []


def test_switching_it_on_in_the_preview_counts_also_for_a_box_that_is_there(page):
    compact = page.beside(page.a)
    big = page.big(compact)
    page.app._editor_for = lambda _path: big
    big._add_names_box()
    big.censor_box.setChecked(False)
    compact.share_censor(True)
    compact._expand()
    assert big._censor_on and big.censor_box.isChecked() and len(big.preview.boxes) == 1
    big.censor_box.setChecked(False)
    compact._expand()
    assert not big._censor_on                                            # nothing new was said there
    compact.share_censor(False)
    compact.share_censor(True)
    compact._expand()
    assert big._censor_on and len(big.preview.boxes) == 1


def test_the_range_of_the_preview_leaves_an_edited_cut_alone(page):
    compact = page.beside(page.a)
    big = page.big(compact)
    page.app._editor_for = lambda _path: big
    big._autosave = False
    big.timeline.select(0)
    big.speed_box.setCurrentIndex(big.speed_box.findData(2.0))
    big.fx_sliders["brightness"].setValue(20)
    edited = list(big.parts)
    assert edited[0].speed == 2.0
    compact._expand()                                                    # the same range
    assert big.parts == edited and big.notice.key != "take_over"
    compact.timeline.start = 0.5
    compact._expand()                                                    # another one: asked, saved or not
    assert big.parts == edited and big.notice.key == "take_over"
    big.notice.choose("keep")
    assert big.parts == edited
    compact._expand()
    big.notice.choose("take")
    assert [(p.start, p.speed) for p in big.parts] == [(0.5, 1.0)] and big.timeline.selection is None
    compact.timeline.start = 0.8
    compact._expand()                                                    # nothing edited since: no question
    assert big.parts[0].start == 0.8


def test_a_few_pictures_less_are_a_range_of_their_own(page):
    compact = page.beside(page.a)
    big = page.big(compact)
    page.app._editor_for = lambda _path: big
    compact.timeline.start = 2 / 60
    compact._expand()
    assert big.parts[0].start == pytest.approx(2 / 60)
    part = big.parts[0]
    assert not big._differs(round(part.start, 3), round(part.end, 3))     # as a project keeps it
    assert big._differs(part.start + 0.002, part.end)
    big.timeline.select(0)
    big.speed_box.setCurrentIndex(big.speed_box.findData(2.0))
    edited = list(big.parts)
    compact._expand()
    assert big.parts == edited


def test_a_box_set_anew_where_one_was_arrives_too(page):
    compact = page.beside(page.a)
    big = page.big(compact)
    page.app._editor_for = lambda _path: big
    compact.share_censor(True)
    names = [list(b) for b in compact.preview.boxes]
    _switched_on(big)
    assert big.preview.boxes == names
    big.preview.boxes[0] = list(OTHER)                                   # moved there
    big.preview.boxes_changed.emit()
    _switched_on(big)
    assert big.preview.boxes == [OTHER]
    compact.preview.selected = 0
    compact.preview.remove_selected()
    compact.share_censor(False)
    compact.share_censor(True)
    assert compact.preview.boxes == names
    _switched_on(big)
    assert big.preview.boxes == [OTHER, *names]
    compact.preview.boxes[0] = list(BOX)                                 # moved here, and back
    compact.preview.boxes_changed.emit()
    _switched_on(big)
    big.preview.set_boxes([])
    big.preview.boxes_changed.emit()
    compact.preview.boxes[0] = list(names[0])
    compact.preview.boxes_changed.emit()
    _switched_on(big)
    assert big.preview.boxes == names


@pytest.mark.parametrize("state", ["loading", "verify"])
def test_a_box_that_waits_outlives_both_windows(page, state):
    compact = page.beside(page.a)
    first = page.big(compact)
    page.app._editor_for = lambda _path: first
    _saved_in_two(page, first)
    first._pstate = state
    compact.share_censor(True)
    compact.preview.remove_selected()
    compact.preview.clear_boxes()
    compact.preview.add_box(list(BOX))
    page.beside(page.b)                                                  # its preview goes …
    first._closing_asked = True
    first.close()                                                        # … and the window it went to
    page.app._editor_for = lambda _path: None
    again = page.big(page.beside(page.a))
    assert len(again.parts) == 2 and again.preview.boxes == [BOX] and again._censor_on
    again.preview.clear_boxes()                                          # taken: it does not come a second time
    again.project_flush()
    again._closing_asked = True
    again.close()
    last = page.big(page.app.host.content)
    assert last.preview.boxes == []


@pytest.mark.parametrize("elsewhere", [False, True])
def test_a_box_that_waited_and_was_removed_stays_away(page, elsewhere):
    compact = page.beside(page.a)
    windows = [page.big(compact)]
    assert _pump(page.qapp, lambda: windows[0]._rec.get("sha256"), 30)          # by it the second one finds the project
    windows[0].save_project()
    windows[0].project_flush()
    if elsewhere:                                                        # the project is open in the first one: nothing is saved here
        windows.append(page.big(compact))
    big = windows[-1]
    page.app._editor_for = lambda _path: big
    known, big._pstate = big._pstate, "verify"
    assert known == ("unbound" if elsewhere else "bound")
    compact.share_censor(True)
    compact.preview.clear_boxes()
    compact.preview.add_box(list(BOX))
    _switched_on(big)
    assert big.preview.boxes == []
    big._pstate = known
    big._take_sound()
    assert big.preview.boxes == [BOX]
    big.preview.clear_boxes()
    compact.preview.clear_boxes()
    compact.preview.add_box(list(OTHER))
    _switched_on(big)
    assert big.preview.boxes == [OTHER]


def test_what_was_switched_on_meanwhile_is_not_taken_for_said(page, settings):
    settings.update(clip_censor_boxes=[list(BOX)], clip_censor_on=False)
    compact = page.beside(page.a)
    big = page.big(compact)
    page.app._editor_for = lambda _path: big
    assert big.preview.boxes == [BOX] and not big._censor_on
    big._pstate, known = "verify", big._pstate
    compact._expand()
    compact.share_censor(True)                                           # after that, and the check ends
    big._pstate = known
    big._take_sound()
    _switched_on(big)
    assert big._censor_on and big.preview.boxes == [BOX, _names(compact)]  # the names box that came with it, once


# ------------------------------------------------------------------ what a key or a button is about
def test_a_box_beside_the_zoomed_picture_is_not_seen(win):
    from dataclasses import replace
    corner = (0.0, 0.0, 0.5, 0.5)
    win.parts = [replace(p, zoom=(corner, corner)) for p in win.parts]
    win.timeline.set_parts(win.parts)
    win._commit()
    inside, beside = [0.1, 0.1, 0.2, 0.2], [0.7, 0.7, 0.2, 0.2]
    win.preview.set_boxes([inside, beside])
    _open(win, "censor")
    win.goto(2.0)
    assert _pump(win.app, lambda: win._box_now() is not None and win._box_now()[0] > 1
                 and not win.preview._box_rect(beside).intersects(win.preview.view_rect()), 20)
    assert not win.preview.editing
    for _n in range(2):
        win._remove_box()
        assert win.preview.boxes == [beside]
    for act in (win.box_from_here, win.box_until_here):
        act()
        assert win.preview.boxes == [beside]
    win._set_mode("censor")                                              # with the tool the whole picture is seen
    assert _pump(win.app, lambda: win.preview._box_rect(beside).intersects(win.preview.view_rect()), 20)
    win.preview.selected = 0
    win._remove_box()
    assert win.preview.boxes == []


def test_a_cut_built_anew_marks_no_clip(win):
    from PySide6.QtCore import Qt

    from fogscout.clipedit import Part
    a, b, b1, b2 = Part(0, 4), Part(4, 8), Part(4, 6), Part(6, 8)
    for parts in ([a, b], [b1, b2]):
        state = win._state()
        state.parts = parts
        win._apply(state)
        win._commit()
    win.timeline.select(0)
    win.undo()
    assert win.parts == [a, b] and win.timeline.selection is None
    _press(win, Qt.Key_Delete)
    assert win.parts == [a, b]


def test_only_a_clip_changed_where_it_stands_is_the_same(win):
    from fogscout.clipedit import Part
    from fogscout.sequence import same_clip
    a, b, c = Part(0, 4), Part(4, 8), Part(8, 12)
    fast = Part(4, 8, speed=2.0)
    assert same_clip([a, b, c], [a, fast, c], 1) and same_clip([a, b], [a, Part(5, 8)], 1) and same_clip([a, b], [a, Part(4, 7)], 1)
    for old, new, i in (([a, b], [b, a], 0), ([b, fast], [fast, b], 0), ([a, b], [a, b, c], 1), ([a, b], [a, Part(5, 7)], 1),
                        ([a, b], [a, c], 1), ([a, b], [a, Part(4, 8, src=1)], 1), ([Part(4, 6), Part(6, 8)], [a, b], 0)):
        assert not same_clip(old, new, i), (old, new)


def test_entf_takes_the_box_that_was_just_set(win):
    from PySide6.QtCore import Qt
    _two(win)
    for add, there in ((win._add_names_box, False), (win._add_names_box, True), (win._add_spectate_boxes, False)):
        win.preview.clear_boxes()
        if there:
            add()
        _open(win, "speed")
        assert win.timeline.selection is not None
        _open(win, "censor")
        add()
        n = len(win.preview.boxes)
        assert n and win.preview.selected is not None
        _press(win, Qt.Key_Delete)
        assert len(win.preview.boxes) == n - 1 and len(win.parts) == 2
    win.preview.set_boxes([BOX])
    _open(win, "speed")
    _open(win, "censor")
    win._set_box_window(0, (0.0, 3.0))
    _press(win, Qt.Key_Delete)
    assert win.preview.boxes == [] and len(win.parts) == 2


def test_the_page_censoring_is_about_the_boxes_that_are_seen(win):
    _format(win, "shorts")
    win.preview.add_box(list(BOX))
    win.preview.add_box(list(OTHER))
    _open(win, "short")
    win.short_view_box.setChecked(True)
    assert not win.preview.overlays
    _open(win, "censor")
    assert win.preview.overlays and not win.short_view_box.isChecked()
    win.preview.overlays, win.preview.selected = False, None
    for act in (win._remove_box, win.box_from_here, win.box_until_here, win.box_always):
        act()
        assert win.preview.boxes == [BOX, OTHER]
    win.preview.overlays = True
    win.preview.set_boxes([BOX, [*OTHER, 8.0, 9.0]])
    win.goto(2.0)
    assert _pump(win.app, lambda: win._box_now() is not None and win._box_now()[0] < 3, 20)
    win._remove_box()                                                    # the other one is not in this picture
    assert win.preview.boxes == [[*OTHER, 8.0, 9.0]]


def test_undo_marks_no_other_clip(win):
    from PySide6.QtCore import Qt

    from fogscout import sequence
    _two(win)
    a, b = win.parts
    win.timeline.selection = 0
    win.timeline.edited.emit("move", sequence.move(win.parts, 1, 0))
    win.timeline.selected.emit(0)
    assert win.parts == [b, a] and win.timeline.selection == 0
    win.undo()
    assert win.parts == [a, b] and win.timeline.selection is None and not win.delete_btn.isEnabled()
    _press(win, Qt.Key_Delete)
    assert win.parts == [a, b]
    win.timeline.select(1)
    win.speed_box.setCurrentIndex(win.speed_box.findData(2.0))
    win.undo()
    assert win.parts == [a, b] and win.timeline.selection == 1           # still the same clip


def test_the_words_of_the_column_are_plain_text(win):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QLabel
    labels = [win.page_title, win.page_empty, win.clip_title, win.colour_for, win.zoom_for, *win.more_list.findChildren(QLabel)]
    assert all(x.textFormat() == Qt.PlainText for x in labels)


# ------------------------------------------------------------------ the languages
@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("code", LANGS)
@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_no_word_is_cut_off_in_the_narrowest_column(qapp, clip, tmp_path, code, zoom):
    from PySide6.QtWidgets import (QAbstractButton, QComboBox, QLabel, QLineEdit, QPushButton, QSlider, QStyle,
                                   QStyleOptionComboBox)

    from fogscout import qt_theme
    dark, was, w, bad = qt_theme.current_dark(), qt_theme.current_zoom(), None, []
    try:
        assert i18n.set_language(code) == code
        qt_theme.set_dark(True, zoom)
        w = _window(qapp, clip, tmp_path, marks=[3.0], qss=qt_theme.stylesheet(True, zoom))
        w.app, w.claude_key, w.claude_frame = qapp, (lambda: KEY), (lambda: True)
        w.templates_from = lambda: [{"name": "T", "ops": [{"op": "fade", "in": 1.0}]}]
        w._tpl_source = (w._state(), [], "copy")
        w._templates_refresh()
        w._input_events = {0: [(1.0, 87)]}
        w.timeline.select(0)
        w.hsplit.setSizes([300, 1400, 10])
        for place in SECTIONS:
            _open(w, place)
            _pump(qapp, seconds=0.05)
            assert w.inspector.width() == w.inspector.minimumWidth()
            for b in w.page_bar.btns.values():
                assert b.fontMetrics().horizontalAdvance(b.word) <= b.width(), (place, b.word)
            body, room = w.insp_area.widget(), w.insp_area.viewport().width()
            assert body.width() <= room, place
            out = [(type(x).__name__, x.objectName(), getattr(x, "text", str)())
                   for kind in (QAbstractButton, QComboBox, QLineEdit, QSlider, QLabel) for x in body.findChildren(kind)
                   if x.isVisible() and x.mapTo(body, x.rect().topRight()).x() >= room]
            out += [b.text() for b in w.inspector.findChildren(QPushButton)
                    if b.isVisible() and b.text() and b.width() < b.minimumSizeHint().width()]
            out += [x.text() for x in body.findChildren(QLabel)
                    if x.isVisible() and not x.wordWrap() and x.width() < x.sizeHint().width()]
            for x in body.findChildren(QComboBox):
                opt = QStyleOptionComboBox()
                x.initStyleOption(opt)
                field = x.style().subControlRect(QStyle.CC_ComboBox, opt, QStyle.SC_ComboBoxEditField, x).width()
                need = [x.fontMetrics().boundingRect(x.itemText(i)).width() for i in range(x.count())]     # what is drawn
                if not x.isVisible() or max(need) <= field + 1:
                    continue
                assert x.sizeHint().width() > room - 40, (place, x.currentText())     # only what no room is wide enough for
                x.showPopup()
                assert x.view().viewport().width() >= max(need), (place, x.currentText())
                x.hidePopup()
                out += [x.currentText()] * (need[x.currentIndex()] > field + 1)       # the first choice is read whole
            bad += [(place, o) for o in out]
        assert not bad
    finally:
        i18n.set_language("de")
        qt_theme.set_dark(dark, was)
        if w is not None:
            w._closing_asked = True
            w.close()
