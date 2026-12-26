"""FSC-0028 (8): what an answer left on the windows of the editors goes with the service, the key, the permission and the
cut (or picture) it was given for. No network, made-up keys only."""
import types

import pytest
from PIL import Image

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtWidgets import QApplication  # noqa: E402

import test_ai_review_ui  # noqa: E402
from fogscout import askai, sequence  # noqa: E402
from test_ai_review_ui import BUTTONS, CLAUDE, OPENAI, _pump, _switch  # noqa: E402

qapp, held, editor = test_ai_review_ui.qapp, test_ai_review_ui.held, test_ai_review_ui.editor      # the fixtures
card = test_ai_review_ui.card

OTHER = askai.Key("claude", str(CLAUDE)[:-1] + "z")
CUT = {"summary": "S", "ops": [{"op": "cut", "from": 0, "to": 2}], "question": ""}
BLUR = {"summary": "S", "ops": [{"op": "censor", "x": 0.5, "y": 0.5, "w": 0.2, "h": 0.2}], "question": ""}
NAME = {"summary": "S", "findings": [{"at": 2, "kind": "name", "why": "W", "box": [0.5, 0.5, 0.2, 0.2]}]}
CLEAN = {"summary": "", "findings": []}
CHANGES = {"service": {"key": OPENAI}, "key": {"key": OTHER}, "erased": {"key": ""}, "pictures": {"frame": False}}


def _two_seconds_less(editor):
    return sequence.duration(editor.parts) == pytest.approx(12.0, abs=0.1)      # the editor opens 14 s around the mark


def _get(qapp, editor, held, button, said):
    held.said = said
    if button == "claude_ask":
        editor.cl_field.setText("schneller")
    if button == "claude_text_names":
        editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05], [0.5, 0.5, 0.2, 0.05]])
    n = len(held.bodies)
    getattr(editor, button)()
    assert _pump(qapp, lambda: len(held.bodies) == n + 1 and not editor._claude_busy)


def _rows(editor):
    QApplication.processEvents()                                     # a layout shows its new buttons with the next events
    return [w for w in (editor.cl_hl_rows.itemAt(i).widget() for i in range(editor.cl_hl_rows.count())) if w.isVisible()]


def _shorter(editor):
    editor.parts = [sequence.Part(1.0, 8.0)]
    editor.timeline.set_parts(editor.parts)
    editor._commit()


def _over(editor):
    return "geändert" in editor.cl_status.text() or "Aus –" in editor.cl_status.text()


# ------------------------------------------------------------------ the service, the key, the permission
@pytest.mark.parametrize("seen", [True, False], ids=["window told", "window not told"])
@pytest.mark.parametrize("button, change", [("claude_ask", "service"), ("claude_ask", "key"), ("claude_ask", "erased"),
                                            ("claude_short", "service"), ("claude_short", "pictures")])
def test_08_a_proposal_goes_with_what_it_was_asked_with(qapp, editor, held, button, change, seen):
    _get(qapp, editor, held, button, CUT)
    assert editor.cl_take_btn.isVisible() and editor.cl_list.isVisible()
    before = editor._state()
    editor.now.update(CHANGES[change])
    if seen:
        editor._claude_refresh()
        assert not editor.cl_take_btn.isVisible() and not editor.cl_drop_btn.isVisible() and not editor.cl_list.isVisible()
        assert _over(editor)
    editor.claude_take()
    assert editor._state() == before and _over(editor) and not editor.cl_take_btn.isVisible()
    editor.now.update(key=CLAUDE, frame=True)
    editor._claude_refresh()
    editor.claude_take()                                             # there and back does not bring it back
    assert editor._state() == before


def test_08_a_proposal_without_a_picture_stays_when_pictures_are_switched_off(qapp, editor, held):
    """Not red before: that permission was not needed."""
    _get(qapp, editor, held, "claude_ask", CUT)
    editor.now["frame"] = False
    editor._claude_refresh()
    editor.claude_take()
    assert _two_seconds_less(editor) and "Übernommen" in editor.cl_status.text()


def test_08_a_template_needs_no_service(qapp, editor, held):
    """Not red before: its steps are the user's own, also with the results of a service beside them."""
    editor.templates_from = lambda: [{"name": "V", "ops": [{"op": "cut", "from": ["s", 0.0], "to": ["s", 2.0]}]}]
    editor._templates_refresh()
    _get(qapp, editor, held, "claude_check", BUTTONS["claude_check"])
    editor.template_apply()
    editor.now["key"] = ""
    editor._claude_refresh()
    assert editor.cl_take_btn.isVisible() and _rows(editor) == []
    editor.claude_take()
    assert _two_seconds_less(editor)


@pytest.mark.parametrize("change", CHANGES)
@pytest.mark.parametrize("button", ["claude_highlights", "claude_check", "claude_thumb"])
def test_08_the_results_go_with_what_they_were_asked_with(qapp, editor, held, button, change):
    _get(qapp, editor, held, button, NAME if button == "claude_check" else BUTTONS[button])
    assert _rows(editor)
    before, pos, picks = editor._state(), editor.pos, {
        "claude_highlights": [lambda: editor.highlight_pick(0)], "claude_check": [lambda: editor.finding_pick(0)],
        "claude_thumb": [editor.thumb_take_title, editor.thumb_save]}[button]
    editor.goto(pos + 1.5)
    pos = editor.pos
    editor.now.update(CHANGES[change])
    for pick in picks:                                               # a click before the window was told
        pick()
    assert (editor._state(), editor.pos, editor._claude_result, editor.preview.suggest) == (before, pos, None, [])
    editor._claude_refresh()
    assert _rows(editor) == [] and _over(editor)


@pytest.mark.parametrize("change", CHANGES)
@pytest.mark.parametrize("button", ["claude_check", "claude_text_names"])
def test_08_suggested_boxes_go_too_and_the_users_own_finds_stay(qapp, editor, held, button, change):
    _get(qapp, editor, held, button, NAME if button == "claude_check" else {"names": [2]})
    if button == "claude_check":
        editor.finding_pick(0)
    assert len(editor.preview.suggest) == 1
    editor.now.update(CHANGES[change])
    editor.take_text()
    assert editor.preview.boxes == [] and editor.preview.suggest == [] and "geändert" in editor.status.text()
    editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])              # „Text finden“ itself asks nobody
    editor._claude_refresh()
    editor.take_text()
    assert len(editor.preview.boxes) == 1


def test_08_a_finding_that_was_not_taken_does_not_hold_back_the_users_own_finds(qapp, editor, held):
    _get(qapp, editor, held, "claude_check", NAME)
    editor.finding_pick(0)
    editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])
    editor.now["key"] = ""
    editor.take_text()
    assert len(editor.preview.boxes) == 1


# ------------------------------------------------------------------ the cut
def test_08_no_all_clear_for_a_cut_that_changed_meanwhile(qapp, editor, held):
    held.go.clear()
    held.said = CLEAN
    editor.claude_check()
    assert _pump(qapp, lambda: held.bodies)
    _shorter(editor)
    held.go.set()
    assert _pump(qapp, lambda: not editor._claude_busy)
    assert "nichts gefunden" not in editor.cl_status.text() and "Der Schnitt hat sich" in editor.cl_status.text()


def test_08_the_all_clear_of_one_service_is_not_said_in_the_name_of_another(qapp, editor, held):
    _get(qapp, editor, held, "claude_check", CLEAN)
    assert "nichts gefunden" in editor.cl_status.text()
    editor.now["key"] = OPENAI
    _switch(askai.service("openai").api)
    try:
        assert "nichts gefunden" not in editor.cl_status.text() and _over(editor)
    finally:
        _switch(askai.service("claude").api)


def test_08_the_all_clear_goes_when_the_cut_changes_and_comes_back_with_it(qapp, editor, held):
    editor.preview.add_box([0.1, 0.1, 0.2, 0.2])
    _get(qapp, editor, held, "claude_check", CLEAN)
    assert "nichts gefunden" in editor.cl_status.text()
    editor.preview.add_box([0.5, 0.5, 0.2, 0.2])                     # hides more: still true
    assert "nichts gefunden" in editor.cl_status.text()
    editor.preview.clear_boxes()
    assert "nichts gefunden" not in editor.cl_status.text() and "Der Schnitt hat sich" in editor.cl_status.text()
    editor.undo()
    assert "nichts gefunden" in editor.cl_status.text()
    editor.censor_box.setChecked(not editor.censor_box.isChecked())
    editor.censor_box.setChecked(True)
    _get(qapp, editor, held, "claude_check", CLEAN)
    editor.censor_box.setChecked(False)                              # the export shows again what the stills hid
    assert "nichts gefunden" not in editor.cl_status.text()


@pytest.mark.parametrize("button", ["claude_highlights", "claude_check", "claude_thumb"])
def test_08_results_for_another_cut_are_not_offered(qapp, editor, held, button):
    held.go.clear()
    held.said = BUTTONS[button]
    getattr(editor, button)()
    assert _pump(qapp, lambda: held.bodies)
    editor.goto(5.0)
    _shorter(editor)
    pos = editor.pos
    held.go.set()
    assert _pump(qapp, lambda: not editor._claude_busy)
    assert _rows(editor) == [] and editor.pos == pos and "Der Schnitt hat sich" in editor.cl_status.text()
    state = editor._state()
    editor.highlight_pick(0)
    editor.finding_pick(0)
    editor.thumb_take_title()
    assert (editor._state(), editor.pos, editor._claude_result) == (state, pos, None)
    editor.undo()                                                    # they were for this cut
    assert _rows(editor) and "S" == editor.cl_status.text()


def test_08_a_proposal_for_another_cut_is_not_offered(qapp, editor, held):
    _get(qapp, editor, held, "claude_ask", CUT)
    _shorter(editor)
    assert not editor.cl_take_btn.isVisible() and not editor.cl_list.isVisible()
    assert "bitte neu vorschlagen" in editor.cl_status.text()
    editor.undo()
    assert editor.cl_take_btn.isVisible() and editor.cl_list.isVisible() and editor.cl_status.text() == "S"
    editor.claude_take()
    assert _two_seconds_less(editor) and "Übernommen" in editor.cl_status.text()


def test_08_the_findings_stay_while_they_are_worked_off(qapp, editor, held):
    """Not red before: a box over the first finding is no reason to pay for another check."""
    two = {"summary": "S", "findings": [dict(NAME["findings"][0], at=t) for t in (2, 9)]}
    _get(qapp, editor, held, "claude_check", two)
    for n in (0, 1):
        editor.finding_pick(n)
        editor.take_text()
    assert len(editor.preview.boxes) == 2 and len(_rows(editor)) == 2 and editor.cl_status.text() == "S"


# ------------------------------------------------------------------ the App tells its windows; the image editor
@pytest.fixture
def picture(qapp, tmp_path, held):
    from fogscout.qt_image import ImageWindow
    Image.new("RGB", (320, 180), (40, 90, 160)).save(tmp_path / "a.png")
    win = ImageWindow(str(tmp_path / "a.png"), str(tmp_path / "out"))
    win.now = {"key": CLAUDE}
    now = win.now
    win.claude_key = lambda: now["key"]
    win.show()
    win.tools.setCurrentIndex(4)
    win._claude_refresh()
    held.said = BLUR
    win.cl_field.setText("Namen")
    win.claude_ask()
    assert _pump(qapp, lambda: win._claude_result is not None)
    yield win
    win.close()


@pytest.mark.parametrize("seen", [True, False], ids=["window told", "window not told"])
@pytest.mark.parametrize("change", ["service", "key", "erased"])
def test_08_the_image_editor_forgets_its_proposal_too(picture, change, seen):
    picture.now.update(CHANGES[change])
    if seen:
        picture._claude_refresh()
        assert not picture.cl_take_btn.isVisible() and not picture.cl_list.isVisible() and _over(picture)
    picture.claude_take()
    assert picture.edit.censor == [] and not picture.cl_take_btn.isVisible() and _over(picture)


def test_08_a_proposal_for_another_picture_is_not_offered(picture):
    picture.canvas.add_box([0.1, 0.1, 0.2, 0.2])
    assert len(picture.edit.censor) == 1
    assert not picture.cl_take_btn.isVisible() and not picture.cl_list.isVisible()
    assert "Das Bild hat sich" in picture.cl_status.text()
    picture.undo()
    assert picture.cl_take_btn.isVisible() and picture.cl_list.isVisible() and picture.cl_status.text() == "S"
    picture.claude_take()
    assert len(picture.edit.censor) == 1 and "Übernommen" in picture.cl_status.text()


@pytest.mark.parametrize("change", ["service", "key", "erased", "box"])
def test_08_the_card_tells_the_open_windows_at_once(card, picture, change):
    c = card(claude_image=True, openai_told=True)
    c.cl_key_var.set(str(CLAUDE))
    c.qt = types.SimpleNamespace(palette_entries=lambda *_a, **_k: None, _palette_entries=[])
    c._qt_refresh = lambda **_k: None
    picture.claude_key = c._claude_image_key
    picture.claude_ask()
    assert _pump(QApplication.instance(), lambda: picture._claude_result is not None)
    if change == "service":
        c.pick("ChatGPT (OpenAI)")
    elif change == "key":
        c.cl_key_var.set(str(OTHER))
    elif change == "erased":
        c._claude_clear()
        c.ok()
    else:
        c.cl_image_var.set(False)
        c._claude_box()
    assert picture._claude_result is None and not picture.cl_take_btn.isVisible() and _over(picture)
