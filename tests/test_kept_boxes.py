"""FSC-0080 package B: the censor boxes remembered for the next clip are changed, never replaced by one clip's boxes –
none is lost without a word, none is there twice – and a remembered box says so. The real windows, generated recordings;
nothing is sent."""
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, hudnames, keptboxes, obsrec  # noqa: E402

A, B, C = [0.1, 0.1, 0.2, 0.1], [0.5, 0.5, 0.2, 0.2], [0.6, 0.1, 0.1, 0.1]
AT = [1.0, 2.0]


# ---- the rules, without a window
def _kept_by(before, known=(), own=()):
    """A window that opened with ``known``, shows ``before`` and put ``own`` into the list itself."""
    keep = keptboxes.KeptBoxes([b for b in before if b in known], known)
    keep.change(list(known), [b for b in before if b not in own], before)
    return keep


@pytest.mark.parametrize("kept, before, after, known, wanted", [
    ([A], [A], [A, B], [A], [A, B]),                       # drawn: remembered too
    ([A, C], [], [B], [A, C], [A, C, B]),                  # … beside those this clip does not have
    ([A, C], [A, C], [B, C], [A, C], [B, C]),              # moved: the new place instead of the old one
    ([A], [A], [], [A], [A]),                              # taken away here: the next clip has it again
    ([A, B], [A, B], [A], [A], [A]),                       # an own one of this clip: gone
    ([A, B], [A, B], [], [A], [A]),                        # all of them
    ([A], [A], [A + AT], [A], [A]),                        # only for a while here
    ([A, B], [A, B], [A, B + AT], [A], [A]),               # an own one with a window is of this recording only
    ([A], [A + AT], [A], [A], [A]),                        # always again: not twice
    ([A], [A, B + AT], [A, B], [A], [A, B]),
    ([A], [A, B], [A, C], [A], [A]),                       # one that is not remembered (a project's) moved
    ([A, B], [A, C], [B, C], [A], [B]),                    # moved onto one that is remembered: once
    ([A], [A, A], [A], [], [A]),                           # one of two on each other: the other is still there
    ([], [A], [], [], []),
], ids=str)
def test_what_a_change_in_the_clip_does_to_the_remembered_boxes(kept, before, after, known, wanted):
    copy = [list(b) for b in kept]
    own = [b for b in kept if b not in known]
    keep = _kept_by(before, known, own)
    new = keep.change(kept, before, after)
    assert new == wanted and kept == copy
    back = keep.went(new, after, before, True)                                      # undo: as before, redo: the same again
    assert back == copy and keep.went(back, before, after, False) == wanted


@pytest.mark.parametrize("before", [[A, B], [A + AT, B]], ids=["always", "for a while"])
def test_a_box_that_is_not_wanted_any_more_goes(before):
    keep = keptboxes.KeptBoxes([A, B])
    assert keep.change([A, B, A], before, [B], forget=True) == [B]
    assert sorted(keep.went([B], [B], before, True)) == [A, B]                      # back, and not twice


def test_one_change_takes_one_entry_and_the_nearest_one():
    a, b = [0.1, 0.1, 0.2, 0.1], [0.1005, 0.1, 0.2, 0.1]
    keep = keptboxes.KeptBoxes([a, b])
    assert keep.change([a, b], [a, b], [a, C]) == [a, C]
    keep = keptboxes.KeptBoxes([a, b])
    assert keep.change([a, b], [a, b], [C, b]) == [C, b]


def test_a_box_that_came_from_elsewhere_is_not_taken_away():
    """Nobody here put it there and it was not remembered at opening: this window's box only lies at the same place."""
    for after, now in (([], [A]), ([A + AT], [A]), ([C], [A])):
        assert keptboxes.KeptBoxes([]).change([A], [A], after) == now


def test_a_box_dragged_onto_one_that_was_taken_away_here_and_back_leaves_it():
    """The big editor of a clip without A: B dragged to where A is, and back – by hand, then by undo."""
    a, b, beside = [0.1, 0.1, 0.1, 0.1], [0.3, 0.1, 0.1, 0.1], [0.100625, 0.1, 0.1, 0.1]
    keep = keptboxes.KeptBoxes([b], known=[a, b, a, b])
    kept = keep.change([a, b], [b], [beside])
    assert kept == [a]
    kept = keep.change(kept, [beside], [b])
    assert kept == [a, b]
    kept = keep.went(kept, [b], [beside], True)
    assert kept == [a] and keep.went(kept, [beside], [b], True) == [a, b]


def test_a_remembered_box_that_lay_on_another_one_is_still_one_of_last_time():
    """B dragged onto A and back, then taken away here: it is there again in the next clip, as the status says."""
    keep = keptboxes.KeptBoxes([A, B])
    kept = keep.change([A, B], [A, B], [A, A])
    kept = keep.change(kept, [A, A], [A, B])
    kept = keep.change(kept, [A, B], [A])
    assert kept == [A, B]


def _steps(keep, kept, *states):
    for before, after in zip(states, states[1:]):
        kept = keep.change(kept, before, after)
    return kept


@pytest.mark.parametrize("undone", [False, True])
def test_a_box_that_was_there_for_a_while_only_is_still_one_of_last_time(undone):
    """For a while, always again, another one dragged onto it and back: either of the two may be taken away here."""
    a, b = [0.1, 0.7, 0.2, 0.1], [0.7, 0.7, 0.2, 0.1]
    for taken in (a, b):
        keep = keptboxes.KeptBoxes([a, b])
        kept = _steps(keep, [a, b], [a, b], [a + AT, b], [a, b])
        assert kept == [a, b]
        if undone:
            for now, then in (([a, b], [a + AT, b]), ([a + AT, b], [a, b])):
                kept = keep.went(kept, now, then, True)
            for now, then in (([a, b], [a + AT, b]), ([a + AT, b], [a, b])):
                kept = keep.went(kept, now, then, False)
        kept = _steps(keep, kept, [a, b], [a, a], [a, b], [c for c in (a, b) if c != taken])
        assert sorted(kept) == [a, b]


def test_a_box_for_a_while_that_comes_back_moves_with_its_entry():
    keep = keptboxes.KeptBoxes([A, B])
    kept = _steps(keep, [A, B], [A, B], [A + AT, B], [A, B], [C, B])
    assert sorted(kept) == sorted([C, B]) and sorted(keep.change(kept, [C, B], [B])) == sorted([C, B])


def test_of_two_for_a_while_at_one_place_the_first_that_comes_back_takes_nothing_along():
    keep = keptboxes.KeptBoxes([A])
    kept = _steps(keep, [A], [A], [A + AT], [A + AT, A], [A + AT, A + AT], [A + AT, A], [A + AT, C])
    assert kept == [A, C]
    assert sorted(_steps(keep, kept, [A + AT, C], [A, C], [C])) == [A, C]


def test_another_box_where_one_for_a_while_was_takes_nothing_along():
    keep = keptboxes.KeptBoxes([A])
    kept = _steps(keep, [A], [A], [A + AT], [], [C + AT], [A + AT], [A], [B])
    assert kept == [A, B]


def test_of_an_own_box_on_a_remembered_one_neither_is_lost():
    """Nobody can tell which of the two is dragged away: both stay."""
    keep = keptboxes.KeptBoxes([A, B])
    kept = _steps(keep, [A, B], [A, B], [A, B, C], [A, C, C], [A, C, B], [A, C])
    assert sorted(kept) == sorted([A, B, C])


def test_a_new_box_where_the_names_box_was_once_is_not_the_remembered_one():
    old = [round(v, 4) for v in (6 / 1600, 0.5, 416 / 1600, 288 / 900)]
    names, far = keptboxes.entry(old), [old[0] + 0.5, *old[1:]]
    keep = keptboxes.KeptBoxes([names])
    kept = keep.change([names], [names], [names + AT])
    kept = keep.change(kept, [names + AT], [names + AT, old])
    assert keep.change(kept, [names + AT, old], [names + AT, far]) == [names, far]


def test_the_names_box_and_one_where_it_was_once_are_two():
    """Both are in the clip: the one moved is the one meant, the other keeps what it may."""
    old = [round(v, 4) for v in (6 / 1600, 0.5, 416 / 1600, 288 / 900)]
    names = keptboxes.entry(old)
    keep = keptboxes.KeptBoxes([names])
    kept = keep.change([names], [names], [names, old])
    kept = keep.change(kept, [names, old], [names, B])
    assert kept == [names, B] and keep.change(kept, [names, B], [C, B]) == [C, B]


def test_a_box_for_a_while_on_the_remembered_one_goes_without_it():
    keep = keptboxes.KeptBoxes([A])
    kept = keep.change([A], [A], [A, A + AT])
    kept = keep.change(kept, [A, A + AT], [A], forget=True)
    assert kept == [A] and keep.change(kept, [A], [C]) == [C]


def test_a_box_beside_one_that_was_remembered_has_no_say_in_it():
    """The clip was opened with a box that only lies beside a remembered one: its own place was not in the list then."""
    keep = keptboxes.KeptBoxes([A], known=[[A[0] + 0.0005, *A[1:]]])
    assert keep.change([A], [A], [C]) == [A, C]


@pytest.mark.parametrize("closed", [False, True])
def test_undo_in_two_windows_brings_back_two_boxes_beside_each_other(closed):
    a, b, between = [0.083, 0.375, 0.18, 0.345], [0.084, 0.375, 0.18, 0.345], [0.0835, 0.375, 0.18, 0.345]
    one = keptboxes.KeptBoxes([a, b])
    kept = one.change([a, b], [a, b], [a, between])
    two = keptboxes.KeptBoxes([a, between], known=kept)
    kept = two.change(kept, [a, between], [a, between, b])
    kept = one.went(kept, [a, between], [a, b], True)
    if closed:
        del one
    assert sorted(two.went(kept, [a, between, b], [a, between], True)) == [a, b]


@pytest.mark.parametrize("after", [[], [A + AT], [C]], ids=["taken away", "for a while", "moved"])
def test_after_a_project_was_loaded_nothing_the_window_put_before_is_its_own(after):
    keep = keptboxes.KeptBoxes([])
    kept = keep.change([], [], [A])
    keep.shows([])                                                                 # the project has a box there too
    assert keep.change(kept, [A], after) == [A]


def test_a_move_repeated_after_undo_is_remembered_again_though_another_window_moved_the_entry():
    one, two = keptboxes.KeptBoxes([A]), keptboxes.KeptBoxes([A])
    kept = one.change([A], [A], [B])
    kept = two.change(kept, [A], [C])
    assert kept == [B, C]
    kept = two.went(kept, [C], [A], True)
    assert kept == [B] and two.went(kept, [A], [C], False) == [B, C]


def test_an_entry_a_box_of_another_window_came_to_count_on_stays_on_undo():
    """The box between two entries lay on the first; that one goes, so the second is what remembers it."""
    a, b, between = [0.083, 0.375, 0.18, 0.345], [0.084, 0.375, 0.18, 0.345], [0.0835, 0.375, 0.18, 0.345]
    one, two = keptboxes.KeptBoxes([a]), keptboxes.KeptBoxes([], known=[a])
    kept = one.change([a], [a], [a, between])
    kept = two.change(kept, [], [b])
    kept = one.change(kept, [a, between], [between], forget=True)
    assert kept == [b]
    assert two.went(kept, [b], [], True) == [b]


def test_not_to_be_remembered_any_more_leaves_the_one_beside_it():
    a, b = [0.1, 0.1, 0.2, 0.1], [0.1005, 0.1, 0.2, 0.1]
    keep = keptboxes.KeptBoxes([a, b])
    assert keep.change([a, b], [a, b], [b], forget=True) == [b]


def test_not_to_be_remembered_where_the_names_box_was_once_leaves_the_one_of_today():
    old = [round(v, 4) for v in (6 / 1600, 0.5, 416 / 1600, 288 / 900)]
    names = keptboxes.entry(old)
    keep = keptboxes.KeptBoxes([], known=[names])
    kept = keep.change([names], [], [old])
    assert keep.change(kept, [old], [], forget=True) == [names]


def test_undo_of_a_move_onto_the_old_names_box():
    """The setting has today's names box at that place at once (renewed_boxes): undo finds it there."""
    box, old = [0.024, 0.5, 0.26, 0.32], list(clipedit.OLD_NAMES_BOX)
    names, keep = keptboxes.entry(clipedit.NAMES_BOX), keptboxes.KeptBoxes([box])
    kept = clipedit.renewed_boxes(keep.change([box], [box], [old]))
    assert kept == [names] and keep.went(kept, [old], [box], True) == [box]


@pytest.mark.parametrize("a, b, same", [(0.1, 0.100625, True), (0.1, 0.1006, True), (0.1, 0.1007, False)])
def test_two_places_are_the_same_as_they_are_saved(a, b, same):
    one, two = [a, 0.1, 0.1, 0.1], [b, 0.1, 0.1, 0.1]
    assert clipedit.has_box([one], two) is clipedit.has_box([keptboxes.place(one)], keptboxes.place(two)) is same


# ---- the windows
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QVBoxLayout, QWidget  # noqa: E402

from fogscout import project, qt_clip  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
qapp, reg, editor = zoom.qapp, zoom.reg, zoom.editor                                        # the fixtures
MARKED = [round(v, 4) for v in zoom.AROUND]                                                  # hides the green mark


@pytest.fixture
def settings():
    return {"clip_censor_boxes": [], "clip_censor_on": True, "clip_censor_style": "black"}


@pytest.fixture
def opened(editor, qapp, settings):
    """A new clip, as the App opens it with the settings of now (``project``: its saved project is waited for)."""
    def make(boxes=None, path=None, project=False, **kw):
        if boxes is not None:
            settings["clip_censor_boxes"] = [list(b) for b in boxes]
            info = clipedit.probe(path) if path else None                          # drawn on this format
            part = clipedit.game_part(info.width, info.height) if path else 1.0
            settings["clip_censor_formats"] = [[*keptboxes.place(b), part] for b in boxes]
        win = editor(path, censor_on=settings["clip_censor_on"], censor_style=settings["clip_censor_style"],
                     censor_boxes=_entries(settings), on_setting=settings.__setitem__, **kw)
        win.kept_now = lambda: _entries(settings)
        if project:
            assert zoom._pump(qapp, lambda: win._project_loaded)
        zoom._look(qapp, win, [Part(0, 4)], 2.0)
        return win
    return make


def _entries(settings):
    """As the App reads it."""
    return keptboxes.remembered(settings.get("clip_censor_boxes"), settings.get("clip_censor_formats"))


def _kept(settings):
    return settings["clip_censor_boxes"]


def _tag(win, box):
    """(the label's middle, its ×) of the box, None = it has none."""
    for i, tag, cross in win.preview._tags():
        if clipedit.has_box([box], win.preview.boxes[i]):
            return QPoint(int(tag.left()) + 12, int(tag.center().y())), cross.center().toPoint()
    return None


def _click(win, at):
    QTest.mouseClick(win.preview, Qt.LeftButton, Qt.NoModifier, at)


def _limit(win, box):
    win.preview.selected = next(i for i, b in enumerate(win.preview.boxes) if clipedit.has_box([b], box))
    win.box_from_here()


@needs_ffmpeg
def test_a_remembered_box_that_gets_a_time_is_there_in_the_next_clip(opened, settings):
    win = opened([A, B])
    _limit(win, A)
    assert len(win.preview.boxes[0]) == 6 and _tag(win, A) is None
    assert _kept(settings) == [A, B] and opened().preview.boxes == [A, B]


@needs_ffmpeg
def test_the_label_grows_with_the_text_size(opened, monkeypatch):
    pv = opened([A]).preview
    (_i, small, _x), = pv._tags()
    monkeypatch.setattr(qt_clip.qt_theme, "_zoom", 1.5)
    (_i, big, cross), = pv._tags()
    assert big.height() == 1.5 * small.height() == cross.width() and big.width() > 1.3 * small.width()


@needs_ffmpeg
def test_the_label_says_when_the_box_hides_nothing(opened):
    """Test round 2.0 ("muss ich die entfernen davor?"): with the censoring off a remembered box is only kept."""
    win = opened([A])
    for on, text in ((True, "vom letzten Mal"), (False, "verdeckt nichts"), (True, "vom letzten Mal")):
        win._censor_toggled(on)
        assert win.preview._tag_text() == text and len(win.preview._tags()) == 1


@needs_ffmpeg
def test_redo_takes_the_step_that_was_undone(opened, settings):
    """The same box taken away twice: here only, then for good."""
    win = opened([A])
    win.preview.selected = 0
    win._remove_box_here()
    win.preview.add_box(A)
    win.preview.selected = 0
    win._remove_box()
    assert _kept(settings) == []
    for _i in range(3):
        win.undo()
    assert win.preview.boxes == [A] and _kept(settings) == [A]
    win.redo()
    assert win.preview.boxes == [] and _kept(settings) == [A]                       # that was here only
    win.redo()
    win.redo()
    assert win.preview.boxes == [] and _kept(settings) == []


@needs_ffmpeg
def test_the_labels_are_back_when_a_montage_cannot_be_shown(opened, settings):
    win = opened([A])
    win._blank, win._blank_last = project.to_dict2(project.content_dict(win._state(), win._project_extra()), "", {}, {}, None), [A]
    win._apply_data(project.to_dict2(project.content_dict(win._state(), {}), "", {}, {}, None))
    assert win.preview._tags() == []
    win._montage_blank()
    assert win.preview.boxes == [A] and len(win.preview._tags()) == 1
    _move(win, A, C)                                                               # … and it is the remembered one again
    assert _kept(settings) == [C]


@needs_ffmpeg
def test_a_clip_with_a_project_does_not_replace_the_remembered_boxes(opened, settings, editor, qapp):
    own = [0.3, 0.3, 0.1, 0.1]
    first = opened([C])
    first.preview.add_box(own)
    path = first.path
    first.save_project()
    assert zoom._pump(qapp, lambda: not first._pdirty and (first._rec or {}).get("sha256"))
    editor.close(first)                                                            # saved as its project
    win = opened([A, B], path, project=True)
    assert win.preview.boxes == [C, own] and win.preview._tags() == []             # the project's, not last time's
    new = [0.7, 0.7, 0.1, 0.1]
    win.preview.add_box(new)
    assert _kept(settings) == [A, B, new]
    win.preview.selected = 0
    win._remove_box()                                                              # the project's own: nothing of theirs
    assert _kept(settings) == [A, B, new]


@needs_ffmpeg
def test_two_editors_do_not_take_each_others_boxes(opened, settings):
    one, two = opened([A]), opened()
    one.preview.add_box(B)
    two.preview.add_box(C)
    assert _kept(settings) == [A, B, C]


@needs_ffmpeg
def test_the_status_promises_a_box_only_that_is_still_remembered(opened, settings):
    """Another window put it there and took it away again."""
    one = opened()
    one.preview.add_box(B)
    two = opened()
    one.preview.selected = 0
    one.preview.remove_selected()
    assert _kept(settings) == [] and two.preview.boxes == [B]
    two.preview.selected = 0
    two.preview.remove_selected()
    assert two.preview.boxes == [] and "nur in diesem Clip" not in two.status.text()


@needs_ffmpeg
def test_the_cross_takes_the_box_out_of_the_next_clips_too(opened, settings, qapp):
    """1.65 (user: "die sind wieder von alleine gekommen obwohl ich die entfernt habe")."""
    win = opened([A, B])
    assert win.mode == "select"
    _click(win, _tag(win, A)[1])
    assert win.preview.boxes == [B] and _kept(settings) == [B] and win.mode == "select"
    assert "auch für die nächsten Clips" in win.status.text()
    assert opened().preview.boxes == [B]
    win.undo()
    assert win.preview.boxes == [A, B] and _tag(win, A) and sorted(_kept(settings)) == [A, B]
    win.redo()
    assert win.preview.boxes == [B] and _kept(settings) == [B]


@needs_ffmpeg
def test_a_box_can_go_in_this_clip_only(opened, settings):
    win = opened([A, B])
    win.preview.selected = 0
    win._remove_box_here()
    assert win.preview.boxes == [B] and _kept(settings) == [A, B] and "nur in diesem Clip" in win.status.text()
    assert opened().preview.boxes == [A, B]
    win.undo()
    assert win.preview.boxes == [A, B] and _tag(win, A) and _kept(settings) == [A, B]
    win.redo()
    assert win.preview.boxes == [B] and _kept(settings) == [A, B]


@needs_ffmpeg
@pytest.mark.parametrize("how", ["_remove_box", "_clear_boxes"])
def test_removing_a_remembered_box_is_for_the_next_clips_too(opened, settings, how):
    win = opened([A])
    win.preview.selected = 0
    getattr(win, how)()
    assert win.preview.boxes == [] and _kept(settings) == []


@needs_ffmpeg
def test_an_own_box_is_remembered_until_it_is_removed(opened, settings):
    win = opened([A])
    win.preview.add_box(B)
    assert _kept(settings) == [A, B] and _tag(win, B) is None and _tag(win, A)
    win._remove_box()
    assert _kept(settings) == [A]
    win.undo()
    assert _kept(settings) == [A, B]
    win.undo()
    assert win.preview.boxes == [A] and _kept(settings) == [A]


@needs_ffmpeg
def test_a_moved_box_is_remembered_at_its_new_place(opened, settings):
    win = opened([A, B])
    at = win.preview._box_rect(B).center().toPoint()
    zoom._drag(win, (at.x(), at.y()), (at.x() - 60, at.y() - 40))
    moved = win.preview.boxes[1]
    assert moved[:2] != B[:2] and clipedit.has_box(_kept(settings), moved) and not clipedit.has_box(_kept(settings), B)
    assert _tag(win, moved) is None and _tag(win, A)
    win.undo()
    assert _kept(settings) == [A, B] and _tag(win, B)
    win.redo()
    assert clipedit.has_box(_kept(settings), moved) and len(_kept(settings)) == 2
    win.preview.selected = 1
    win._remove_box_here()                                                         # still one of last time's
    assert clipedit.has_box(_kept(settings), moved) and len(_kept(settings)) == 2


@needs_ffmpeg
def test_not_to_be_remembered_any_more(opened, settings):
    win = opened([A, B])
    win.preview.selected = 0
    win._remove_box()
    assert win.preview.boxes == [B] and _kept(settings) == [B]
    win.undo()
    assert win.preview.boxes == [A, B] and sorted(_kept(settings)) == sorted([A, B]) and _tag(win, A)
    win.redo()
    assert win.preview.boxes == [B] and _kept(settings) == [B]
    assert opened().preview.boxes == [B]


@needs_ffmpeg
def test_the_menu_offers_it_for_a_remembered_box_only(opened, settings):
    win = opened([A])
    win.preview.add_box(B)
    for i, there in ((0, True), (1, False)):
        win._box_menu(i, win.mapToGlobal(QPoint(10, 10)))
        win._menu.close()
        assert ("Nur in diesem Clip löschen" in [a.text() for a in win._menu.actions()]) is there


@needs_ffmpeg
def test_the_names_boxes_are_there_once(opened, settings):
    win = opened([])
    for _n in range(2):
        win._add_spectate_boxes()
        win._add_names_box()
    want = [list(b) for b in hudnames.boxes("spectate", (640, 360))]
    assert len(win.preview.boxes) == len(want) + 1 == len(_kept(settings))
    again = opened()
    again._add_spectate_boxes()
    assert len(again.preview.boxes) == len(want) + 1 == len(_kept(settings))


@needs_ffmpeg
def test_the_names_box_of_an_older_version_is_replaced_not_added(opened, settings):
    old = [round(v, 4) for v in clipedit.OLD_NAMES_BOX]
    win = opened([old, A])
    assert win.preview.boxes[0] != old
    win.preview.add_box(B)
    assert len(_kept(settings)) == 3 and old not in _kept(settings)


@needs_ffmpeg
def test_the_label_marks_the_box_and_is_above_its_picture(opened, settings, qapp):
    win = opened([A])
    middle, cross = _tag(win, A)
    _click(win, middle)
    assert win.mode == "censor" and win.preview.selected == 0 and win.preview.boxes == [A]
    middle, cross = _tag(win, A)
    _click(win, cross)                                                             # with the tool on as well
    assert win.preview.boxes == [] and win.preview._drag is None
    for box in ([0.0, 0.0, 0.1, 0.1], [0.95, 0.9, 0.05, 0.1]):                       # at an edge it stays in the picture
        win = opened([box])
        (_i, tag, _c), = win.preview._tags()
        assert win.preview.view_rect().adjusted(-1, -1, 1, 1).contains(tag)


@needs_ffmpeg
@pytest.mark.parametrize("mode", ["draw", "crop"])
def test_with_another_tool_there_is_no_label_in_the_way(opened, qapp, mode):
    win = opened([A])
    zoom._mode(qapp, win, mode)
    assert win.preview._tags() == []


@needs_ffmpeg
@pytest.mark.parametrize("size", [(640, 360), (860, 360)], ids=["16:9", "ultrawide"])
def test_the_saved_clip_shows_what_the_editor_shows(opened, settings, tmp_path, qapp, size):
    """The green mark as a name: hidden by the remembered box, bare after the ×, hidden again after undo – at the pixel."""
    win = opened([MARKED], zoom._video(str(tmp_path / "wide.mkv"), size))
    assert zoom._where(zoom._export(win, tmp_path, [2.0])[0], zoom.GREEN) is None
    _click(win, _tag(win, MARKED)[1])
    assert zoom._where(zoom._export(win, tmp_path, [2.0])[0], zoom.GREEN)
    win.undo()
    assert zoom._where(zoom._export(win, tmp_path, [2.0])[0], zoom.GREEN) is None


@needs_ffmpeg
def test_with_censoring_off_the_boxes_are_remembered_all_the_same(opened, settings, tmp_path):
    win = opened([MARKED, B])
    win.censor_box.setChecked(False)
    assert len(win.preview._tags()) == 2 and settings["clip_censor_on"] is False    # drawn as outlines: labelled too
    assert zoom._where(zoom._export(win, tmp_path, [2.0])[0], zoom.GREEN)
    _click(win, _tag(win, B)[1])
    win.preview.add_box(C)
    assert win.preview.boxes == [MARKED, C] and _kept(settings) == [MARKED, C]


# ---- the compact editor
@pytest.fixture
def compact(qapp, tmp_path, settings):
    made = []

    def make(boxes, **kw):
        settings["clip_censor_boxes"] = [list(b) for b in boxes]
        path = str(tmp_path / "c.mkv")
        if not os.path.exists(path):
            zoom._video(path)
        win = qt_clip.ClipWindow(path, [], str(tmp_path / "Clips"), sound=False, censor_on=True, censor_style="black",
                                 censor_boxes=settings["clip_censor_boxes"], on_setting=settings.__setitem__, **kw)
        win.resize(900, 700)
        win.show()
        made.append(win)
        assert zoom._pump(qapp, lambda: win.preview._img is not None, 30)
        return win
    yield make
    for win in made:
        win.close()


@needs_ffmpeg
def test_the_compact_editor_has_the_label_and_the_cross(compact, settings):
    win = compact([A, B])
    middle, cross = _tag(win, A)
    _click(win, middle)
    assert win.preview.boxes == [A, B] and win.preview.selected is None
    _click(win, cross)
    assert win.preview.boxes == [B] and _kept(settings) == [B]
    assert win.hand_over([A, B, C], False)["censor_boxes"] == [B + [1.0], C]
    assert win._censor_args()["censor"] == [tuple(B)] and "auch für die nächsten Clips" in win.status.text()


@needs_ffmpeg
def test_the_player_above_the_tiles_has_none(compact):
    assert compact([A], player_only=True).preview._tags() == []


# ---- any order of changes, undo and redo
OLD = [round(v, 4) for v in (6 / 1600, 0.5, 416 / 1600, 288 / 900)]                         # where older versions put the names box
NOW = keptboxes.entry(OLD)                                                                  # [0.084, 0.375, 0.18, 0.345]
PLACES = [[0.1, 0.1, 0.1, 0.1], [0.3, 0.1, 0.1, 0.1], [0.5, 0.5, 0.1, 0.1], NOW, [0.083, 0.375, 0.18, 0.345], [0.7, 0.7, 0.1, 0.1],
          [0.1005, 0.1, 0.1, 0.1], [0.100625, 0.1, 0.1, 0.1], [0.3004, 0.1, 0.1, 0.1], [0.0835, 0.375, 0.18, 0.345], OLD]


def _near(entries, box, part=None):
    return clipedit.has_box([keptboxes.here(e, part) for e in entries], keptboxes.entry(box))


class _Box:
    """``own``: put or moved by its window, so it has to be in the list; ``of``: the entry it came from, unmoved since;
    ``then``: remembered when the clip was opened, wherever it is now – taken away, it is back in the next clip."""

    def __init__(self, at, own=False, of=None, listed=True, then=False):
        self.at, self.own, self.of, self.listed, self.then = list(at), own, of, listed, then         # not listed: a project's


class _Clip:
    """The boxes of one window as the editor changes them. It shows some of the remembered ones, the others were taken away."""

    def __init__(self, rnd, kept, part=None):
        self.part, shown = part, keptboxes.shown([b for b in kept if rnd.random() < 0.6], part)
        self.keep, self.undo, self.redo = keptboxes.KeptBoxes(shown, known=kept, part=part), [], []
        self.promised = None
        self.boxes = [_Box(b, of=next(e for e in reversed(kept) if keptboxes.here(e, part) == b), then=True) for b in shown]

    def places(self):
        return [b.at for b in self.boxes]

    def everywhere(self):
        return [b for boxes in [self.boxes, *(boxes for boxes, _ in self.undo + self.redo)] for b in boxes]

    def step(self, rnd, kept, free):
        """``free`` = called with an entry that may go now: moved or forgotten by the user."""
        self.promised = None
        what, before, now = rnd.choice("add add drop move move limit always forget undo undo redo project".split()), self.places(), list(self.boxes)
        if what in ("undo", "redo"):
            return self.back(kept, what == "undo", free)
        if what == "project":
            if rnd.random() < 0.6:
                return kept
            self.boxes, self.undo, self.redo = [_Box(b, listed=False) for b in rnd.sample(PLACES, 2)], [], []
            self.keep.shows([])
            return kept
        if what == "add":
            now.append(_Box(rnd.choice(PLACES), True))
        elif now:
            i = rnd.randrange(len(now))
            box = now[i]
            if what in ("drop", "forget"):
                del now[i]
                if what == "drop" and box.then and len(box.at) == 4:
                    self.promised = box.at
            elif what == "move":
                now[i] = _Box(rnd.choice(PLACES) + box.at[4:], box.listed, listed=box.listed, then=box.then and len(box.at) == 4)
            else:                                  # for a while and always again: still the same box
                now[i] = _Box(box.at[:4] + ([1.0, 2.0] if what == "limit" else []), what == "always" or box.own, box.of, box.listed, box.then)
                if what == "always" and len(box.at) == 4:
                    return kept
        after = [b.at for b in now]
        if after == before:
            return kept
        if what == "move" and box.of and len(box.at) == 4:
            free(self, box.of, moved=True)
        elif what == "forget":
            self.forget(kept, box, free)
        now = [_Box(b.at, b.own, b.of, b.listed,    # of two on each other nobody can tell which one the next step means: it stays
                    (any if len(b.at) == 4 else all)([o.then for o in now if o.at == b.at])) for b in now]
        self.undo, self.redo, self.boxes = self.undo + [(self.boxes, box if what == "forget" else None)], [], now
        return self.keep.change(kept, before, after, what == "forget")

    def forget(self, kept, box, free):
        for b in [b for b in kept if clipedit.has_box([keptboxes.here(b, self.part)], keptboxes.place(box.at))] + [box.of] * bool(box.of):
            free(self, b)
            for o in self.boxes:                                                    # one for a while there is a new one from now on
                o.then = o.then and not (len(o.at) > 4 and _near([b], o.at, self.part))

    def back(self, kept, undo, free=None):
        here, there = (self.undo, self.redo) if undo else (self.redo, self.undo)
        if not here:
            return kept
        before = self.places()
        boxes, forgotten = here.pop()
        there.append((self.boxes, forgotten))
        self.boxes = boxes
        if forgotten and not undo:                                                  # the user's word once more
            self.forget(kept, forgotten, free)
        return self.keep.went(kept, before, self.places(), undo)


@pytest.mark.parametrize("parts", [(None,), (1.0, 0.7442, 0.5)], ids=["one format", "formats"])
@pytest.mark.parametrize("windows, late", [(1, False), (3, False), (3, True)], ids=["one", "three", "opened later"])
def test_no_order_of_changes_loses_a_box_or_puts_it_twice(windows, late, parts):
    """After every step: every box a window put or moved is remembered while it is there, and so is every box that was remembered
    at first and that nobody moved or forgot – wherever else a box was put or dragged, and whatever a clip shows of them. All
    undone, what was remembered before is so again. FSC-0086: also with recordings and entries of several formats."""
    for seed in range(3000):
        rnd = random.Random(seed)
        first = [list(b) for b in rnd.sample(PLACES[:6], rnd.randint(0, 4))]
        if len(parts) > 1:                                                          # … also of a version that did not keep it
            first = keptboxes.remembered([b + rnd.choice([[]] + [[p] for p in parts]) for b in first])
        kept, stay = [list(b) for b in first], [list(b) for b in first]
        clips = [_Clip(rnd, kept, rnd.choice(parts)) for _ in range(1 if late else windows)]

        def free(by, entry, moved=False):
            stay[:] = [b for b in stay if b != entry]
            for c in [c for c in clips if c is not by]:
                here = [b for b in c.everywhere() if _near([entry], b.at, c.part)]
                for box in c.everywhere() if here and moved else here:              # undone, it stays where ``by`` put it
                    box.own = box.then = False
        for n in range(20):
            if late and n % 6 == 5 and len(clips) < windows:
                clips.append(_Clip(rnd, kept, rnd.choice(parts)))
            clip = rnd.choice(clips)
            was, kept = kept, clip.step(rnd, kept, free)
            for c, box in [(c, b) for c in clips if c is not clip for b in c.everywhere()]:        # its window took it out
                if box.then and _near([b for b in was if b not in kept], box.at, c.part):
                    box.then = False
            assert clip.promised is None or _near(kept, clip.promised, clip.part), seed             # "beim nächsten ist er wieder da"
            assert [b for b in stay if b not in kept] == [], seed
            assert [b.at for c in clips for b in c.boxes if b.own and len(b.at) == 4 and not _near(kept, b.at, c.part)] == [], seed
            assert all(b not in kept[:i] for i, b in enumerate(kept)), seed
        projects = any(not b.listed for c in clips for b in c.everywhere())
        for clip in clips:
            while clip.undo:
                kept = clip.back(kept, True)
                assert [b for b in stay if b not in kept] == [], seed
        assert late or projects or all(b in kept for b in first), seed
        assert windows > 1 or projects or kept == first, seed


# ---- several boxes on each other, several windows
def _index(win, box):
    return next(i for i, b in enumerate(win.preview.boxes) if clipedit.has_box([b], box))


def _delete(win, box):
    win.preview.selected = _index(win, box)
    win._remove_box()


def _move(win, box, to):
    """As the release of the mouse leaves it."""
    i = _index(win, box)
    win.preview.selected = i
    win.preview.boxes[i] = list(to)
    win.preview.boxes_changed.emit()


def _next(opened):
    return [[round(v, 4) for v in b] for b in opened().preview.boxes]


@needs_ffmpeg
def test_undo_of_a_box_dragged_onto_another_one_brings_back_both(opened, settings, qapp):
    a, b = [0.3, 0.3, 0.1, 0.1], [0.0, 0.0, 0.1, 0.1]
    win = opened([a, b])
    zoom._mode(qapp, win, "censor")
    at = win.preview._box_rect(a).center().toPoint()
    zoom._drag(win, (at.x(), at.y()), (at.x() - 600, at.y() - 400))                 # into the corner, where the other one is
    assert win.preview.boxes == [b, b] and _kept(settings) == [b]
    win.undo()
    assert win.preview.boxes == [a, b] and _next(opened) == [a, b]
    win.redo()
    assert _kept(settings) == [b]
    win.undo()
    assert _kept(settings) == [a, b]


@needs_ffmpeg
def test_of_two_boxes_on_each_other_the_one_that_stays_is_remembered(opened, settings):
    win = opened([A])
    win.preview.add_box(A)
    _move(win, A, B)
    assert win.preview.boxes == [B, A] and _next(opened) == [A, B]
    win = opened([])
    win.preview.add_box(A)
    win.preview.add_box(A)
    _limit(win, A)
    assert len(win.preview.boxes[0]) == 6 and win.preview.boxes[1] == A and _next(opened) == [A]


@needs_ffmpeg
def test_the_label_keeps_its_word_after_a_box_was_there_for_a_while_only(opened, settings):
    """„Gilt ab hier“, „Gilt immer“, another one of last time's dragged onto it and back: here only stays here only."""
    a, b = [0.1, 0.7, 0.2, 0.1], [0.7, 0.7, 0.2, 0.1]
    win = opened([a, b])
    _limit(win, a)
    win.box_always()
    assert win.preview.boxes == [a, b] and _tag(win, a)
    _move(win, b, a)
    win.preview.selected = 1
    win.preview.boxes[1] = list(b)
    win.preview.boxes_changed.emit()
    win.preview.selected = 1
    win._remove_box_here()
    assert win.preview.boxes == [a] and "nur in diesem Clip" in win.status.text()
    assert sorted(_kept(settings)) == [a, b] == sorted(_next(opened))


@needs_ffmpeg
def test_undo_in_one_window_leaves_what_another_one_added(opened, settings):
    one, two = opened([]), opened()
    one._add_names_box()
    names = _kept(settings)[0]
    one.undo()
    assert _kept(settings) == []
    two._add_names_box()
    one.redo()
    one.undo()
    assert two.preview.boxes and _next(opened) == [names]
    one.redo()
    two._remove_box()                                                              # now the first one has it still
    assert one.preview.boxes and _next(opened) == [names]


@needs_ffmpeg
def test_undo_of_a_move_does_not_bring_back_what_another_window_moved_on(opened, settings):
    one = opened([A])
    _move(one, A, B)
    two = opened()
    _move(two, B, C)
    assert _kept(settings) == [C]
    one.undo()
    assert one.preview.boxes == [A] and _next(opened) == [C]
    one.redo()
    assert _next(opened) == [C]


@needs_ffmpeg
def test_undo_leaves_a_box_that_another_window_moved_to_the_same_place(opened, settings):
    one, two = opened([A]), opened()
    one.preview.add_box(B)
    _move(two, A, B)
    one.undo()
    assert two.preview.boxes == [B] and _next(opened) == [B]


@needs_ffmpeg
@pytest.mark.parametrize("change", [_delete, _limit, lambda win, box: _move(win, box, C)], ids=["deleted", "for a while", "moved"])
def test_the_box_of_a_project_is_not_the_one_another_window_added(opened, settings, editor, qapp, change):
    first = opened([])
    first.preview.add_box(A)
    path = first.path
    first.save_project()
    assert zoom._pump(qapp, lambda: not first._pdirty and (first._rec or {}).get("sha256"))
    editor.close(first)
    win = opened([], path, project=True)
    assert win.preview.boxes == [A] and _kept(settings) == []
    opened().preview.add_box(A)
    change(win, A)
    assert _next(opened) == [A]


@needs_ffmpeg
def test_the_box_of_a_project_is_not_the_remembered_one(opened, settings, editor, qapp):
    first = opened([])
    first.preview.add_box(A)
    path = first.path
    first.save_project()
    assert zoom._pump(qapp, lambda: not first._pdirty and (first._rec or {}).get("sha256"))
    editor.close(first)
    win = opened([A], path, project=True)
    _move(win, A, C)
    assert win.preview.boxes == [C] and _next(opened) == [A]


@needs_ffmpeg
def test_a_box_dragged_next_to_another_one_takes_only_its_own_place_along(opened, settings, qapp):
    a, b = [0.1, 0.1, 0.1, 0.1], [0.3, 0.1, 0.1, 0.1]
    win = opened([a, b])
    beside = [0.100625, 0.1, 0.1, 0.1]                                              # 319 of 1600 pixels to the left
    _move(win, b, beside)
    assert _next(opened) == [a]                                                    # to four digits the same place
    win.preview.selected = 1
    win.preview.boxes[1] = list(C)
    win.preview.boxes_changed.emit()
    assert _next(opened) == [a, C]


# ---- from the compact editor into the big one
class _App:
    """As much of the App as shows a recording beside the table and opens the big editor from there."""

    def __new__(cls, *_a):
        from fogscout.app_recordings import RecordingsTab
        return object.__new__(type("App", (cls, RecordingsTab), {}))

    def __init__(self, tmp_path, settings):
        from types import SimpleNamespace as N
        self.settings = type("Settings", (dict,), {"set": lambda s, k, v: settings.__setitem__(k, v),
                                                   "get": lambda s, k, d=None: settings.get(k, d)})()
        self.folder = str(tmp_path / "rec")
        os.makedirs(obsrec.clips_dir(self.folder))
        self.data_dir, self.root_dir, self.wins = str(tmp_path / "data"), str(tmp_path), []
        self.recorder, self._clip_windows = N(folder=lambda: self.folder, protect=lambda *_a: None, deleting=lambda _p: False), []
        self.host = QWidget()
        QVBoxLayout(self.host)
        self.host.content, self.host.set_content = None, self._show_beside
        self.host.resize(900, 700)
        self.host.show()
        self.qt = N(host=lambda _m: self.host, _qss="")
        self._hist, self._probe_seq, self.marked = None, {}, None
        self._rec_jump = None

    _claude_editor_key = _log = _rec_dirty = _tour_editor = lambda self, *_a: None
    _rec_on_display = _clips_as_tiles = _recs_as_tiles = lambda self: False
    _rec_selected = _clip_selected = lambda self: self.marked
    _editor_for = _rec_jump_take = lambda self, *_a: None
    _clip_source = lambda self, c: c

    def _show_beside(self, win):
        self.host.content = win
        self.host.layout().addWidget(win)

    def _place(self):
        from types import SimpleNamespace as N
        return N(pack=lambda **_k: None), {}
    _rec_preview_place = _clip_preview_place = _place

    def _editor_show(self, win, *_a):
        self.wins.append(win)

    def beside(self, r, kind):
        """The compact editor of ``r``, as the page builds it once its row is marked."""
        self.marked = r
        self._rec_preview_t, self._clip_preview_key = (r.t, r.file), r.file
        path = os.path.join(obsrec.clips_dir(self.folder) if kind == "clip" else self.folder, r.file)
        info = clipedit.probe(path)
        if kind == "rec":
            self._rec_preview_build(self.host, r, path, info)
        else:
            self._clip_preview_build(self.host, r, path, info)
        return self.host.content


@pytest.fixture(params=["rec", "clip"])
def page(request, qapp, tmp_path, settings, monkeypatch, reg):
    """(the App, its recordings a and b, a function: the compact editor's „Grosser Editor …“ → the big editor)."""
    from types import SimpleNamespace as N
    from fogscout import qt_editor
    real = qt_editor.EditorWindow
    monkeypatch.setattr(qt_editor, "EditorWindow", lambda *a, **kw: real(*a, registry=reg, **kw))
    app, rows = _App(tmp_path, settings), []
    for n, name in enumerate("ab"):
        folder = obsrec.clips_dir(app.folder) if request.param == "clip" else app.folder
        zoom._video(os.path.join(folder, name + ".mkv"))
        rows.append(N(t=100.0 + n, file=name + ".mkv", marks=[], extra={}, kind="clip"))
    made = []

    def beside(r):
        win = app.beside(r, request.param)
        made.append(win)
        assert zoom._pump(qapp, lambda: win.preview._img is not None, 30)
        return win

    def big(compact):
        n = len(app.wins)
        compact._expand()
        assert len(app.wins) == n + 1
        win = app.wins[-1]
        assert zoom._pump(qapp, lambda: win._pstate not in ("loading", "verify") and win.preview._img is not None, 30)
        return win
    yield N(app=app, a=rows[0], b=rows[1], beside=beside, big=big, qapp=qapp)
    for win in app.wins:
        win._closing_asked = True
    for win in app.wins + made + [app.host]:
        win.close()
    zoom._pump(qapp, lambda: False, 0.2)
    assert reg.wait_idle(20)


@needs_ffmpeg
def test_the_big_editor_opens_the_recording_that_is_shown(page, settings):
    """Another row is marked, the compact editor still shows the one before it."""
    settings["clip_censor_boxes"] = [A, B]
    compact = page.beside(page.a)
    _click(compact, _tag(compact, A)[1])
    page.app.marked = page.b
    win = page.big(compact)
    assert os.path.basename(win.path) == "a.mkv" and win.preview.boxes == [B]
    assert page.big(page.beside(page.b)).preview.boxes == [B]


@needs_ffmpeg
def test_a_box_that_was_left_out_and_put_back_is_still_remembered(page, settings):
    names = [round(v, 4) for v in clipedit.NAMES_BOX]
    settings["clip_censor_boxes"] = [names]
    compact = page.beside(page.a)
    compact._this_clip_only = True                                                 # as „Nur in diesem Clip löschen“
    _click(compact, _tag(compact, names)[1])
    win = page.big(compact)
    assert win.preview.boxes == []
    win._add_names_box()
    win.goto(2.0)
    assert zoom._pump(page.qapp, lambda: win._box_now() is not None, 20)
    win.box_from_here()
    assert len(win.preview.boxes[0]) == 6 and _kept(settings) == [names]
    win.undo()
    _move(win, names, C)
    assert _kept(settings) == [names, C]


@needs_ffmpeg
def test_the_big_editor_hides_what_the_compact_one_hides(page, settings):
    settings["clip_censor_boxes"] = [A, C]
    compact = page.beside(page.a)
    _click(compact, _tag(compact, C)[1])
    settings.update(clip_censor_boxes=[B, C], clip_censor_on=False, clip_censor_style="pixel")     # meanwhile, elsewhere
    win = page.big(compact)
    assert win.preview.boxes == [A, B]                                             # what is seen there, and the new one
    assert win._censor_args() == {"censor": [tuple(A), tuple(B)], "censor_style": "black"} and win.censor_box.isChecked()
    assert _tag(win, A) and _kept(settings) == [B, C]
    win.preview.selected = 0
    win._remove_box()
    assert _kept(settings) == [B, C]


# ---- the label and the mouse
@needs_ffmpeg
def test_no_cross_outside_the_picture(opened, settings, monkeypatch):
    """A narrow picture, a large text: the label is as wide as the picture at most, its × in it."""
    from PySide6.QtCore import QPointF, QRectF
    win = opened([[0.4, 0.4, 0.2, 0.1]])
    pv = win.preview
    view = QRectF(300, 40, 99, 176)
    monkeypatch.setattr(qt_clip.PreviewView, "view_rect", lambda self: view)
    monkeypatch.setattr(qt_clip.qt_theme, "_zoom", 1.5)
    monkeypatch.setattr(qt_clip.PreviewView, "_box_rect", lambda self, _b: QRectF(330, 100, 40, 20))
    (_i, tag, cross), = pv._tags()
    assert view.contains(tag) and view.contains(cross)
    for x in range(int(view.right()) + 1, pv.width()):
        assert pv._tag_at(QPointF(x, cross.center().y())) is None
    monkeypatch.setattr(qt_clip.PreviewView, "_box_rect", lambda self, _b: QRectF(305, 100, 10, 20))
    assert len(pv._tags()) == 1
    view = QRectF(300, 40, 20, 176)                                                # not even room for the ×
    assert pv._tags() == []


@needs_ffmpeg
@pytest.mark.parametrize("what", ["save", "save_still", "thumb_save"])
def test_nothing_is_exported_while_a_box_is_dragged(opened, monkeypatch, qapp, what):
    win = opened([A])
    zoom._mode(qapp, win, "censor")
    jobs = []
    monkeypatch.setattr(qt_clip, "_SaveJob", lambda *a: jobs.append(a) or 1 / 0)
    monkeypatch.setattr(win, "_claude_rows_hold", lambda: True)
    win._thumb = ("", (1.0, win.path, win.info, 1.0), win._state())                 # a picture was proposed
    export = (lambda: win.save_still(1.0)) if what == "save_still" else getattr(win, what)
    at = win.preview._box_rect(A).center().toPoint()
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, at)
    QTest.mouseMove(win.preview, at + QPoint(60, 40))
    assert win.preview._boxes_shown() != win.preview.boxes
    export()
    assert jobs == [] and "Gerade nicht möglich" in win.status.text()
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, at + QPoint(60, 40))
    with pytest.raises(ZeroDivisionError):
        export()
    assert len(jobs) == 1 and win.preview.boxes[0] != A
