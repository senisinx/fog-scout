"""FSC-0040: from the click to the question that goes out, in the windows of the editors – what the user hides meanwhile, the
key while the pictures are made, and a second look at the same finds. No network, made-up keys only."""
import sys
import threading

import pytest
from PIL import Image

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

import test_ai_exact  # noqa: E402
import test_ai_exact_ui  # noqa: E402
import test_ai_review_ui  # noqa: E402
from fogscout import askai, clipedit  # noqa: E402
from test_ai_review_ui import BUTTONS, CLAUDE, _pump  # noqa: E402

ASK, REQUEST = askai.ask, askai.request
search, card, window = test_ai_exact.search, test_ai_review_ui.card, test_ai_exact_ui.window
qapp, held, editor = test_ai_review_ui.qapp, test_ai_review_ui.held, test_ai_review_ui.editor      # the fixtures

FINDS = [[0.1, 0.1, 0.2, 0.05], [0.5, 0.5, 0.2, 0.05], [0.7, 0.2, 0.1, 0.05]]
BOX, OTHER = [0.3, 0.3, 0.2, 0.2], [0.6, 0.6, 0.2, 0.2]
AGAIN = "Der Schnitt hat sich inzwischen geändert"
ASKS = dict(BUTTONS, claude_ask={"summary": "S", "ops": [], "question": ""})


class _Reading:
    """The first picture of a question waits until ``go``; ``read`` counts them."""

    def __init__(self, monkeypatch):
        self.asked, self.go, self.read, self.thread = threading.Event(), threading.Event(), 0, None
        real = clipedit.frame_at

        def frame_at(*a, **k):
            if threading.current_thread().name.startswith("claude-"):
                self.read, self.thread = self.read + 1, threading.current_thread()
                self.asked.set()
                assert self.go.wait(120)
            return real(*a, **k)
        monkeypatch.setattr(clipedit, "frame_at", frame_at)


def _click(qapp, editor, button):
    if button == "claude_text_names":
        editor.preview.set_suggest([list(b) for b in FINDS])
    if button == "claude_ask":
        editor.cl_frame_box.setChecked(True)
        editor.cl_field.setText("schneller")
    getattr(editor, button)()


def _hide(editor, boxes):
    editor.preview.boxes[:] = [list(b) for b in boxes]
    editor.preview.boxes_changed.emit()


def _end(qapp, editor, reading):
    reading.go.set()
    assert _pump(qapp, lambda: not editor._claude_busy)
    reading.thread.join(20)


def _line(editor, button):
    return (editor.status if button == "claude_text_names" else editor.cl_status).text()


@pytest.mark.parametrize("button", ASKS)
def test_a_place_hidden_while_the_pictures_are_read_ends_the_question(qapp, editor, held, monkeypatch, button):
    held.said, reading = ASKS[button], _Reading(monkeypatch)
    _click(qapp, editor, button)
    assert _pump(qapp, reading.asked.is_set)
    _hide(editor, [BOX])
    _end(qapp, editor, reading)
    assert held.bodies == [] and reading.read == 1 and AGAIN in _line(editor, button)
    if button == "claude_text_names":
        assert editor.preview.suggest == FINDS                                   # the user's own finds stay
    _click(qapp, editor, button)                                                 # the next one goes out, with the box
    assert _pump(qapp, lambda: len(held.bodies) == 1 and not editor._claude_busy)


@pytest.mark.parametrize("change", ["moved", "undone"])
def test_a_place_hidden_elsewhere_ends_it_too_and_for_good(qapp, editor, held, monkeypatch, change):
    held.said, reading = ASKS["claude_check"], _Reading(monkeypatch)
    _hide(editor, [BOX])
    editor.claude_check()
    assert _pump(qapp, reading.asked.is_set)
    _hide(editor, [OTHER])
    if change == "undone":
        _hide(editor, [BOX])
    _end(qapp, editor, reading)
    assert held.bodies == [] and AGAIN in editor.cl_status.text()


def test_a_box_taken_away_ends_it_as_well(qapp, editor, held, monkeypatch):
    """Drawn again it may hide something else."""
    held.said, reading = ASKS["claude_thumb"], _Reading(monkeypatch)
    _hide(editor, [BOX, OTHER])
    editor.claude_thumb()
    assert _pump(qapp, reading.asked.is_set)
    _hide(editor, [BOX])
    _end(qapp, editor, reading)
    assert held.bodies == [] and AGAIN in editor.cl_status.text()


def test_another_change_of_the_cut_lets_it_go_out(qapp, editor, held, monkeypatch):
    held.said, reading = ASKS["claude_thumb"], _Reading(monkeypatch)
    _hide(editor, [BOX])
    editor.claude_thumb()
    assert _pump(qapp, reading.asked.is_set)
    editor.fade_in_box.setCurrentIndex(editor.fade_in_box.count() - 1)
    _end(qapp, editor, reading)
    assert len(held.bodies) == 1


@pytest.mark.parametrize("change", ["box", "undo", "redo", "look"])
def test_it_ends_before_anything_else_is_done_with_the_change(qapp, editor, held, monkeypatch, change):
    held.said, reading = ASKS["claude_check"], _Reading(monkeypatch)
    _hide(editor, [BOX])
    if change == "redo":
        editor.undo()
    editor.claude_check()
    assert _pump(qapp, reading.asked.is_set)
    permit, seen = editor._claude_permit, []
    for name in ("_setting", "_show_size", "_state", "_zoom_leave", "_refresh"):
        def first(*a, _real=getattr(editor, name), **k):
            seen.append(permit.withdrawn)
            return _real(*a, **k)
        monkeypatch.setattr(editor, name, first)
    if change == "box":
        editor.preview.add_box(OTHER)
    elif change == "look":
        editor.style_box.setCurrentIndex(editor.style_box.findData("black"))
    else:
        getattr(editor, change)()
    assert seen and set(seen) == {"covered"}
    _end(qapp, editor, reading)
    assert held.bodies == []


# ------------------------------------------------------------------ closed
@pytest.mark.parametrize("button", ASKS)
def test_nothing_goes_out_for_a_window_that_was_closed(qapp, editor, held, monkeypatch, button):
    held.said, reading = ASKS[button], _Reading(monkeypatch)
    _click(qapp, editor, button)
    assert _pump(qapp, reading.asked.is_set)
    assert editor.close()
    reading.go.set()
    reading.thread.join(20)
    assert not reading.thread.is_alive() and held.bodies == [] and reading.read == 1


def test_a_window_that_stays_open_after_all_can_ask_again(qapp, editor, held, monkeypatch):
    held.said, reading = ASKS["claude_check"], _Reading(monkeypatch)
    editor.claude_check()
    assert _pump(qapp, reading.asked.is_set)
    with monkeypatch.context() as m:
        m.setattr(editor, "_project_close_ok", lambda: False)
        assert not editor.close()
    _end(qapp, editor, reading)
    assert held.bodies == [] and editor.isVisible() and editor.cl_status.text() == "Abgebrochen."
    editor.claude_check()
    assert _pump(qapp, lambda: editor._check_found) and len(held.bodies) == 1


def test_an_answer_on_its_way_to_a_closed_window_is_counted(qapp, editor, held):
    held.go.clear()
    held.said = ASKS["claude_check"]
    editor.claude_check()
    assert _pump(qapp, lambda: held.bodies)
    thread, meter = next(t for t in threading.enumerate() if t.name.startswith("claude-")), askai.service("claude").meter
    meter.take()
    editor.close()
    held.go.set()
    thread.join(20)
    assert not thread.is_alive() and meter.take() > 0


def test_a_question_without_a_picture_goes_out_whatever_is_hidden(qapp, editor, held, monkeypatch):
    held.said = ASKS["claude_ask"]
    ask, waits, go = askai.request, threading.Event(), threading.Event()

    def request(*a, **k):
        waits.set()
        assert go.wait(120)
        return ask(*a, **k)
    monkeypatch.setattr(askai, "request", request)
    editor.cl_frame_box.setChecked(False)
    editor.cl_field.setText("schneller")
    editor.claude_ask()
    assert _pump(qapp, waits.is_set)
    _hide(editor, [BOX])
    go.set()
    assert _pump(qapp, lambda: not editor._claude_busy) and len(held.bodies) == 1


CHANGES = {"box": lambda w: w.canvas.add_box(OTHER), "away": lambda w: w.canvas.clear_boxes(), "turn": lambda w: w.turn(1),
           "mirror": lambda w: w.flip(True), "undo": lambda w: w.undo(), "redo": lambda w: w.redo(), "reset": lambda w: w.reset_all(),
           "names": lambda w: w._names("match"), "look": lambda w: w.censor_style.setCurrentIndex(w.censor_style.findData("black")),
           "closed": lambda w: w.close(), "colour": lambda w: w.sliders["contrast"][0].setValue(150), "none": lambda w: None}


@pytest.mark.parametrize("change", CHANGES)
def test_the_image_editor_does_the_same(qapp, tmp_path, held, monkeypatch, change):
    from fogscout.qt_image import ImageWindow
    Image.new("RGB", (320, 180), (40, 90, 160)).save(tmp_path / "a.png")
    held.said = {"summary": "S", "ops": []}
    ask, waits, go = askai.request, threading.Event(), threading.Event()

    def request(*a, **k):
        waits.set()
        assert go.wait(120)
        return ask(*a, **k)
    monkeypatch.setattr(askai, "request", request)
    win = ImageWindow(str(tmp_path / "a.png"), str(tmp_path / "out"))
    win.show()
    try:
        win.claude_key = lambda: CLAUDE
        win.canvas.add_box(BOX)
        if change == "redo":
            win.canvas.add_box(OTHER)
            win.undo()
        win._claude_refresh()
        win.cl_field.setText("Namen")
        win.claude_ask()
        assert _pump(qapp, waits.is_set)
        thread = next(t for t in threading.enumerate() if t.name == "claude-image")
        permit, seen, goes = win._claude_permit, [], change in ("none", "colour")
        for name in ("_snapshot", "_turned_size", "_show_size", "_sync_crop_box", "_refresh", "_show_buttons"):
            def first(*a, _real=getattr(win, name), _name=name, **k):
                if not (change in ("turn", "mirror") and _name == "_turned_size"):      # needed to know the change
                    seen.append(permit.withdrawn)
                return _real(*a, **k)
            monkeypatch.setattr(win, name, first)
        CHANGES[change](win)
        assert set(seen) == ({""} if change == "colour" else set() if change in ("none", "closed") else {"covered"})
        go.set()
        thread.join(20)
        assert not thread.is_alive() and len(held.bodies) == goes
        if change != "closed":
            assert _pump(qapp, lambda: not win._claude_busy)
            assert ("Das Bild hat sich inzwischen geändert" in win.cl_status.text()) is (change != "none")
    finally:
        go.set()
        win.close()


@pytest.mark.parametrize("change", ["turn", "mirror"])
def test_a_box_in_the_middle_hides_another_place_after_a_turn(qapp, tmp_path, held, change):
    """Its numbers stay the same."""
    from fogscout.qt_image import ImageWindow
    Image.new("RGB", (320, 180), (40, 90, 160)).save(tmp_path / "a.png")
    win = ImageWindow(str(tmp_path / "a.png"), str(tmp_path / "out"))
    win.show()
    try:
        win.claude_key = lambda: CLAUDE
        win.canvas.add_box([0.25, 0.25, 0.5, 0.5])
        win._claude_refresh()
        held.go.clear()
        win.cl_field.setText("Namen")
        win.claude_ask()
        before, permit = [list(b) for b in win.edit.censor], win._claude_permit
        CHANGES[change](win)
        assert [list(b) for b in win.edit.censor] == before and permit.withdrawn == "covered"
    finally:
        held.go.set()
        win.close()


def test_a_box_drawn_again_after_the_picture_was_mirrored_is_another_place(qapp, tmp_path, held, monkeypatch):
    from fogscout.qt_image import ImageWindow
    Image.new("RGB", (320, 180), (40, 90, 160)).save(tmp_path / "a.png")
    ask, waits, go = askai.request, threading.Event(), threading.Event()
    monkeypatch.setattr(askai, "request", lambda *a, **k: (waits.set(), go.wait(120), ask(*a, **k))[2])
    win = ImageWindow(str(tmp_path / "a.png"), str(tmp_path / "out"))
    win.show()
    try:
        win.claude_key = lambda: CLAUDE
        win.canvas.add_box(BOX)
        win._claude_refresh()
        win.cl_field.setText("Namen")
        win.claude_ask()
        assert _pump(qapp, waits.is_set)
        win.canvas.clear_boxes()
        win.flip(True)
        win.canvas.add_box(BOX)
        go.set()
        assert _pump(qapp, lambda: not win._claude_busy) and held.bodies == []
    finally:
        go.set()
        win.close()


# ------------------------------------------------------------------ the search
@pytest.mark.parametrize("kind", ["ask", "ask_stats"])
@pytest.mark.parametrize("way", ["stays", "Esc", "typed on", "asked again", "opened again"])
def test_a_question_of_the_search_ends_with_what_was_typed(window, held, monkeypatch, kind, way):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    monkeypatch.setattr(askai, "ask", ASK)
    monkeypatch.setattr(askai, "request", REQUEST)
    held.said = {"answer": "x", "ids": []}
    window.click(kind)
    what, key, *rest = window.job()                                              # the asking thread has it
    if way == "Esc":
        QTest.keyClick(window.p.field, Qt.Key_Escape)
        assert not window.p.isVisible()
    elif way == "typed on":
        QTest.keyClicks(window.p.field, "x")
    elif way == "asked again":
        window.click(kind)
    elif way == "opened again":
        window.p.open([], [], claude=True)
    window.c.asker._do(what, key, *rest)
    assert len(held.bodies) == (way == "stays") and key.permit.withdrawn == ("" if way == "stays" else "closed")
    if way == "asked again":
        window.c.asker._do(*window.job())
        assert len(held.bodies) == 1


@pytest.mark.parametrize("button", ASKS)
def test_nothing_holds_the_key_while_the_pictures_are_made(qapp, editor, held, monkeypatch, button):
    held.said, reading = ASKS[button], _Reading(monkeypatch)
    _click(qapp, editor, button)
    assert _pump(qapp, reading.asked.is_set)
    frame, keys = sys._current_frames()[reading.thread.ident], []
    while frame is not None:
        keys += [name for name, v in frame.f_locals.items() if isinstance(v, askai.Key)]
        frame = frame.f_back
    editor.now["key"] = ""                                                       # deleted: no other picture is made
    _end(qapp, editor, reading)
    assert keys == [] and held.bodies == [] and reading.read == 1


# ------------------------------------------------------------------ „Nur Namen“ a second time
def _names(qapp, editor, held, names):
    n = len(held.bodies)
    held.said = {"names": names}
    editor.claude_text_names()
    assert _pump(qapp, lambda: len(held.bodies) == n + 1 and not editor._claude_busy)


def test_a_second_look_at_the_finds_is_about_all_of_them(qapp, editor, held):
    editor.preview.set_suggest([list(b) for b in FINDS])
    _names(qapp, editor, held, [2])
    assert editor.preview.suggest == [FINDS[1]]
    _names(qapp, editor, held, [1, 3])
    assert editor.preview.suggest == [FINDS[0], FINDS[2]] and editor.preview.suggest_of is not None
    was = editor.pos
    editor.goto(was + 5.0)
    assert editor.preview.suggest == FINDS                                       # the answer is about one picture only
    editor.goto(was)
    assert editor.preview.suggest == [FINDS[0], FINDS[2]]
    editor.now["key"] = ""
    editor._claude_refresh()
    assert editor.preview.suggest == [] and editor.preview.suggest_of is None     # what an answer left goes with its key


def test_an_answer_does_not_outlive_its_key_through_a_second_question(qapp, editor, held):
    """While the second one is on its way – and when it ends in an error – the user's own finds are there."""
    editor.preview.set_suggest([list(b) for b in FINDS])
    _names(qapp, editor, held, [2])
    held.go.clear()
    held.said = {"names": [1]}
    editor.claude_text_names()
    assert _pump(qapp, lambda: len(held.bodies) == 2) and editor.preview.suggest == FINDS
    editor.now["key"] = ""
    held.go.set()
    assert _pump(qapp, lambda: not editor._claude_busy)
    assert editor.preview.suggest == FINDS and editor.preview.suggest_of is None
