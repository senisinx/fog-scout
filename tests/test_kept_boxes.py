"""FSC-0080 package B: the censor boxes remembered for the next clip are changed, never replaced by one clip's boxes –
none is lost without a word, none is there twice – and a remembered box says so. The real windows, generated recordings;
nothing is sent."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, hudnames, obsrec  # noqa: E402

A, B, C = [0.1, 0.1, 0.2, 0.1], [0.5, 0.5, 0.2, 0.2], [0.6, 0.1, 0.1, 0.1]
AT = [1.0, 2.0]


# ---- the rules, without a window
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
    assert clipedit.swap_kept(kept, clipedit.kept_changes(kept, before, after, known)) == wanted
    assert kept == copy


@pytest.mark.parametrize("before", [[A, B], [A + AT, B]], ids=["always", "for a while"])
def test_a_box_that_is_not_wanted_any_more_goes(before):
    assert clipedit.swap_kept([A, B, A], clipedit.kept_changes([A, B, A], before, [B], [A, B], forget=True)) == [B]


# ---- the windows
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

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
        win = editor(path, censor_on=settings["clip_censor_on"], censor_style=settings["clip_censor_style"],
                     censor_boxes=settings["clip_censor_boxes"], on_setting=settings.__setitem__, **kw)
        win.kept_now = lambda: settings["clip_censor_boxes"]
        if project:
            assert zoom._pump(qapp, lambda: win._project_loaded)
        zoom._look(qapp, win, [Part(0, 4)], 2.0)
        return win
    return make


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
def test_redo_takes_the_step_that_was_undone(opened, settings):
    """The same box taken away twice: here only, then for good."""
    win = opened([A])
    win.preview.selected = 0
    win._remove_box()
    win.preview.add_box(A)
    win.preview.selected = 0
    win._forget_box()
    assert _kept(settings) == []
    for _i in range(3):
        win.undo()
    assert win.preview.boxes == [A] and _kept(settings) == [A]
    win.redo()
    assert win.preview.boxes == [] and _kept(settings) == [A]                       # „Löschen“ was here only
    win.redo()
    win.redo()
    assert win.preview.boxes == [] and _kept(settings) == []


@needs_ffmpeg
def test_the_labels_are_back_when_a_montage_cannot_be_shown(opened):
    win = opened([A])
    win._blank, win._blank_last = project.to_dict2(project.content_dict(win._state(), win._project_extra()), "", {}, {}, None), [A]
    win._apply_data(project.to_dict2(project.content_dict(win._state(), {}), "", {}, {}, None))
    assert win.preview._tags() == []
    win._montage_blank()
    assert win.preview.boxes == [A] and len(win.preview._tags()) == 1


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
def test_the_cross_takes_the_box_out_of_this_clip_only(opened, settings, qapp):
    win = opened([A, B])
    assert win.mode == "select"
    _click(win, _tag(win, A)[1])
    assert win.preview.boxes == [B] and _kept(settings) == [A, B] and win.mode == "select"
    assert "nur in diesem Clip" in win.status.text()
    assert opened().preview.boxes == [A, B]
    win.undo()
    assert win.preview.boxes == [A, B] and _tag(win, A) and _kept(settings) == [A, B]
    win.redo()
    assert win.preview.boxes == [B] and _kept(settings) == [A, B]


@needs_ffmpeg
@pytest.mark.parametrize("how", ["_remove_box", "_clear_boxes"])
def test_removing_a_remembered_box_is_for_this_clip(opened, settings, how):
    win = opened([A])
    win.preview.selected = 0
    getattr(win, how)()
    assert win.preview.boxes == [] and _kept(settings) == [A]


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
    win._remove_box()                                                              # still one of last time's
    assert clipedit.has_box(_kept(settings), moved) and len(_kept(settings)) == 2


@needs_ffmpeg
def test_not_to_be_remembered_any_more(opened, settings):
    win = opened([A, B])
    win.preview.selected = 0
    win._forget_box()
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
        assert ("Nicht mehr merken" in [a.text() for a in win._menu.actions()]) is there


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
    assert win.preview.boxes == [MARKED, C] and _kept(settings) == [MARKED, B, C]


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
    assert win.preview.boxes == [B] and _kept(settings) == [A, B] and win.left_out() == [A]
    assert win._censor_args()["censor"] == [tuple(B)] and "nur in diesem Clip" in win.status.text()


@needs_ffmpeg
def test_the_player_above_the_tiles_has_none(compact):
    assert compact([A], player_only=True).preview._tags() == []


def test_the_big_editor_opens_without_what_the_compact_one_left_out(monkeypatch):
    """„Grosser Editor …“ is the same clip."""
    from types import SimpleNamespace
    from fogscout import app_recordings, encoders, qt_editor
    got = {}

    class Window:
        def __init__(self, *_a, **kw):
            got.update(kw)
    monkeypatch.setattr(qt_editor, "EditorWindow", Window)
    monkeypatch.setattr(encoders, "from_settings", lambda _s: None)
    memory = {"clip_censor_boxes": [A, B]}
    app = SimpleNamespace(settings=SimpleNamespace(get=lambda k, d=None: memory.get(k, d), set=memory.__setitem__), qt=None,
                          data_dir=".", root_dir=".", recorder=SimpleNamespace(folder=lambda: "."), _media_items=None,
                          _editor_open=None, _log=None, _sound_known=None)
    cls = next(c for c in vars(app_recordings).values() if isinstance(c, type) and "_clip_window" in vars(c))
    win = cls._clip_window(app, SimpleNamespace(marks=[], extra={}, t=0), "a.mkv", without=[A])
    assert got["censor_boxes"] == [B] and win.kept_now() == [A, B]
