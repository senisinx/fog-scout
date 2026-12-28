"""FSC-0040: from the click to the question that goes out, in the windows of the editors – what the user hides meanwhile, the
key while the pictures are made, and a second look at the same finds. No network, made-up keys only."""
import sys
import threading

import pytest
from PIL import Image

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

import test_ai_review_ui  # noqa: E402
from fogscout import askai, clipedit  # noqa: E402
from test_ai_review_ui import BUTTONS, CLAUDE, _pump  # noqa: E402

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


def test_what_hides_no_more_than_before_lets_it_go_out(qapp, editor, held, monkeypatch):
    held.said, reading = ASKS["claude_thumb"], _Reading(monkeypatch)
    _hide(editor, [BOX, OTHER])
    editor.claude_thumb()
    assert _pump(qapp, reading.asked.is_set)
    _hide(editor, [BOX])                                                         # one is hidden in it that need not be
    _end(qapp, editor, reading)
    assert len(held.bodies) == 1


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


@pytest.mark.parametrize("change", ["box", "look", "none"])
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
        win.canvas.boxes[:] = [list(BOX)]
        win._canvas_changed()
        win._claude_refresh()
        win.cl_field.setText("Namen")
        win.claude_ask()
        assert _pump(qapp, waits.is_set)
        if change == "box":
            win.canvas.boxes.append(list(OTHER))
            win._canvas_changed()
        elif change == "look":
            win.censor_style.setCurrentIndex(win.censor_style.findData("black"))
        go.set()
        assert _pump(qapp, lambda: not win._claude_busy)
        assert len(held.bodies) == (change == "none")
        assert ("Das Bild hat sich inzwischen geändert" in win.cl_status.text()) is (change != "none")
    finally:
        go.set()
        win.close()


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
