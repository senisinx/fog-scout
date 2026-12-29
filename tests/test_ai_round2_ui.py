"""FSC-0022, second round (TRIAGE-002): the talk and the stills in the clip editor. The number in a test's name is the
finding's. No network, made-up keys only."""
import json

import pytest

import test_ai_review_ui
from test_ai_review_ui import ASKS_BACK, BUTTONS, _pump

qapp, held, editor = test_ai_review_ui.qapp, test_ai_review_ui.held, test_ai_review_ui.editor      # the fixtures
CENSOR = {"summary": "x", "ops": [{"op": "censor", "x": 0, "y": 0, "w": 0.2, "h": 0.2}], "question": ""}


def _ask(editor, text):
    editor.cl_field.setText(text)
    editor.claude_ask()


def _talk(qapp, editor, held, picture):
    held.said = ASKS_BACK
    editor.cl_frame_box.setChecked(picture)
    _ask(editor, "der alte Wunsch")
    assert _pump(qapp, lambda: editor._claude_talk is not None)


@pytest.mark.parametrize("button", BUTTONS)
def test_04_every_other_button_ends_the_talk(qapp, editor, held, button):
    before = editor.cl_field.placeholderText()
    _talk(qapp, editor, held, picture=True)
    assert editor.cl_field.placeholderText() != before
    if button == "claude_text_names":
        editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])
    held.said = BUTTONS[button]
    getattr(editor, button)()
    assert _pump(qapp, lambda: len(held.bodies) == 2 and not editor._claude_busy)
    assert editor.cl_field.placeholderText() == before
    editor.cl_frame_box.setChecked(False)
    held.said = ASKS_BACK
    _ask(editor, "der neue Wunsch")
    assert _pump(qapp, lambda: len(held.bodies) == 3 and not editor._claude_busy)
    sent = json.dumps(held.bodies[2])
    assert "der neue Wunsch" in sent and "der alte Wunsch" not in sent and "Welcher Name?" not in sent and '"image"' not in sent


@pytest.mark.parametrize("button", ["claude_ask", *BUTTONS])
def test_04_the_box_of_the_still_waits_while_a_request_is_under_way(qapp, editor, held, button):
    """It decides about the question that is being sent – a tick set meanwhile changed nothing and was not refused."""
    if button == "claude_text_names":
        editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])
    held.said = BUTTONS.get(button, CENSOR)
    editor.cl_field.setText("schneller")
    assert editor.cl_frame_box.isEnabled()
    held.go.clear()
    getattr(editor, button)()
    assert _pump(qapp, lambda: held.bodies)
    editor.set_page("ai")
    assert editor.cl_frame_box.isVisible() and not editor.cl_frame_box.isEnabled()
    held.go.set()
    assert _pump(qapp, lambda: not editor._claude_busy)
    assert editor.cl_frame_box.isEnabled()


def test_04_a_tick_set_during_the_talk_sends_the_still(qapp, editor, held):
    _talk(qapp, editor, held, picture=False)
    assert '"image"' not in json.dumps(held.bodies[0])
    editor.cl_frame_box.setChecked(True)
    held.said = CENSOR
    _ask(editor, "links oben")
    assert _pump(qapp, lambda: len(held.bodies) == 2 and not editor._claude_busy)
    last = json.dumps(held.bodies[1]["messages"][-1])
    assert '"image"' in last and "Attached: a still" in last and "links oben" in last
    editor.claude_take()
    assert editor._state().boxes == [[0.0, 0.0, 0.2, 0.2]]           # a box can be placed: it has seen the picture


def test_04_a_still_that_went_along_is_not_sent_twice(qapp, editor, held):
    """Not red before: the talk keeps its one picture."""
    _talk(qapp, editor, held, picture=True)
    held.said = CENSOR
    _ask(editor, "links oben")
    assert _pump(qapp, lambda: len(held.bodies) == 2 and not editor._claude_busy)
    assert json.dumps(held.bodies[1]).count('"image"') == json.dumps(held.bodies[0]).count('"image"')


def test_23_a_short_does_not_say_that_no_picture_goes_along(qapp, editor, held):
    held.said = BUTTONS["claude_short"]
    editor.claude_short()
    assert _pump(qapp, lambda: held.bodies and not editor._claude_busy)
    sent = json.dumps(held.bodies[0])
    assert '"image"' in sent and "No picture is attached" not in sent
