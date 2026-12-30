"""FSC-0028 (8): what an answer left on the windows of the editors goes with the service, the key, the permission and the
cut (or picture) it was given for. No network, made-up keys only."""
import collections
import types

import pytest
from PIL import Image

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtWidgets import QApplication  # noqa: E402

import test_ai_exact  # noqa: E402
import test_ai_review_ui  # noqa: E402
from fogscout import askai, sequence  # noqa: E402
from test_ai_review_ui import BUTTONS, CLAUDE, OPENAI, _pump, _switch  # noqa: E402

qapp, held, editor = test_ai_review_ui.qapp, test_ai_review_ui.held, test_ai_review_ui.editor      # the fixtures
card, search = test_ai_review_ui.card, test_ai_exact.search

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
        assert editor.page == "censor"                               # FSC-0080: where it is taken …
        editor.back_btn.click()                                      # … and back to the other findings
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


# ------------------------------------------------------------------ first review: requests that overlap, boxes, wrapped words
SPLIT = {"summary": "T", "ops": [{"op": "split", "at": 999}], "question": ""}       # nothing that can be done
LONG = "Donaudampfschifffahrtsgesellschaftskapitaensmuetzenabzeichenverordnung"      # shown with places to break in it


def _start(qapp, editor, held, button, said, wish="x"):
    """A question on its way: its answer comes with ``_finish``."""
    held.go.clear()
    held.said = said
    if button == "claude_ask":
        editor.cl_field.setText(wish)
    n = len(held.bodies)
    getattr(editor, button)()
    assert _pump(qapp, lambda: len(held.bodies) == n + 1)


def _finish(qapp, editor, held):
    held.go.set()
    assert _pump(qapp, lambda: not editor._claude_busy)


def _said(label):
    return label.text().replace("\u200b", "")


@pytest.mark.parametrize("button, said", [("claude_highlights", BUTTONS["claude_highlights"]), ("claude_check", NAME)])
def test_r1_01_no_result_becomes_a_proposal_while_another_question_is_on_its_way(qapp, editor, held, button, said):
    _get(qapp, editor, held, button, said)
    before, pos = editor._state(), editor.pos
    editor.goto(pos + 1.0)
    pos = editor.pos
    _start(qapp, editor, held, "claude_ask", SPLIT)
    assert _rows(editor) and not any(w.isEnabled() for w in _rows(editor))
    editor.highlight_pick(0)
    editor.finding_pick(0)
    assert (editor.pos, editor.preview.suggest, editor.cl_take_btn.isVisible()) == (pos, [], False)
    _finish(qapp, editor, held)
    assert "übersprungen" in editor.cl_list.text() and all(w.isEnabled() for w in _rows(editor))
    _shorter(editor)
    editor.undo()
    assert not editor.cl_take_btn.isVisible()                        # shown: one step that is left out
    editor.claude_take()
    assert editor._state() == before


def test_r1_01_a_later_answer_leaves_nothing_of_the_proposal_before(qapp, editor, held):
    """Whatever the second one says: what can be taken is what is shown."""
    _get(qapp, editor, held, "claude_highlights", BUTTONS["claude_highlights"])
    editor.highlight_pick(0)
    before = editor._state()
    assert editor.cl_take_btn.isVisible()
    editor._claude_show(before, "copy", SPLIT, None)
    assert "übersprungen" in editor.cl_list.text() and not editor.cl_take_btn.isVisible()
    editor.claude_take()
    assert editor._state() == before


@pytest.mark.parametrize("button", ["claude_check", "claude_text_names"])
def test_r1_02_suggested_boxes_are_only_for_the_cut_they_were_made_for(qapp, editor, held, button):
    _get(qapp, editor, held, button, NAME if button == "claude_check" else {"names": [2]})
    editor.finding_pick(0)
    assert len(editor.preview.suggest) == 1
    _shorter(editor)
    assert editor.preview.suggest == [] and "Der Schnitt hat sich" in editor.status.text()
    editor.take_text()
    assert editor.preview.boxes == []


def test_r1_02_names_picked_for_another_cut_are_not_used(qapp, editor, held):
    editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05], [0.5, 0.5, 0.2, 0.05]])
    _start(qapp, editor, held, "claude_text_names", {"names": [2]})
    _shorter(editor)
    _finish(qapp, editor, held)
    assert len(editor.preview.suggest) == 2 and "Der Schnitt hat sich" in editor.status.text()      # the user's own finds


def test_r1_03_another_look_of_the_boxes_ends_the_all_clear(qapp, editor, held):
    def other_look():
        i = next(i for i in range(editor.style_box.count()) if editor.style_box.itemData(i) != editor._censor_style)
        editor.style_box.setCurrentIndex(i)
    _get(qapp, editor, held, "claude_check", CLEAN)
    other_look()
    assert "nichts gefunden" in editor.cl_status.text()              # no box, no look
    editor.preview.add_box([0.1, 0.1, 0.2, 0.2])
    _get(qapp, editor, held, "claude_check", CLEAN)
    other_look()
    assert "nichts gefunden" not in editor.cl_status.text() and "Der Schnitt hat sich" in editor.cl_status.text()


def test_r1_07_the_users_own_finds_stay_also_at_the_same_places(qapp, editor, held):
    _get(qapp, editor, held, "claude_text_names", {"names": [2]})
    same = [list(b) for b in editor.preview.suggest]
    editor._text_arrived(same)                                       # „Text finden“ again
    editor.now["key"] = ""
    editor._claude_refresh()
    assert editor.preview.suggest == same
    editor.take_text()
    assert len(editor.preview.boxes) == 1


def test_r1_07_a_name_question_is_answered_only_for_the_finds_it_was_about(qapp, editor, held):
    finds = [[0.1, 0.1, 0.2, 0.05], [0.5, 0.5, 0.2, 0.05]]
    editor.preview.set_suggest(finds)
    _start(qapp, editor, held, "claude_text_names", {"names": [2]})
    editor._text_arrived([list(b) for b in finds])                   # found anew, at another moment perhaps
    _finish(qapp, editor, held)
    assert editor.preview.suggest == finds


def test_r1_07_no_name_found_is_said_only_while_it_may_be(qapp, editor, held):
    _get(qapp, editor, held, "claude_text_names", {"names": []})
    assert "keine Fundstelle" in editor.status.text() and editor.preview.suggest == []
    editor.now["key"] = ""
    editor._claude_refresh()
    assert "keine Fundstelle" not in editor.status.text()


@pytest.mark.parametrize("button, said", [("claude_check", dict(CLEAN, summary=LONG)),
                                          ("claude_ask", {"summary": LONG, "ops": [], "question": ""}),
                                          ("claude_ask", {"summary": "Geht nicht", "ops": [], "question": ""})],
                         ids=["check", "no steps", "short"])
def test_r1_08_a_summary_goes_at_every_change_and_comes_back_each_time(qapp, editor, held, button, said):
    _get(qapp, editor, held, button, said)
    first = editor.cl_status.text()
    for _i in range(3):
        _shorter(editor)
        assert "Der Schnitt hat sich" in editor.cl_status.text()
        editor.undo()
        assert editor.cl_status.text() == first and _said(editor.cl_status) == said["summary"]
    editor.now["key"] = OTHER
    editor._claude_refresh()
    assert _over(editor)


def test_r1_08_what_the_status_says_since_is_left_alone(qapp, editor, held):
    """Not red before: the same words from somewhere else are not the answer's."""
    editor.templates_from = lambda: [{"name": "V", "ops": [{"op": "cut", "from": ["s", 0.0], "to": ["s", 2.0]}]}]
    editor._templates_refresh()
    _get(qapp, editor, held, "claude_check", CLEAN)
    editor.template_delete()
    _shorter(editor)
    assert "gelöscht" in editor.cl_status.text()


@pytest.mark.parametrize("what", ["template", "proposal"])
def test_r1_09_a_name_question_that_ends_takes_no_other_proposal_with_it(qapp, editor, held, what):
    if what == "template":
        editor.templates_from = lambda: [{"name": "V", "ops": [{"op": "cut", "from": ["s", 0.0], "to": ["s", 2.0]}]}]
        editor._templates_refresh()
        editor.template_apply()
    else:
        _get(qapp, editor, held, "claude_ask", CUT)
    editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])
    _start(qapp, editor, held, "claude_text_names", {"names": [1]})
    editor.now["frame"] = False                                      # the proposal needed no picture
    editor._claude_refresh()
    assert not editor._claude_busy and editor.cl_take_btn.isVisible() and editor.cl_list.isVisible()
    held.go.set()
    editor.claude_take()
    assert _two_seconds_less(editor)


def test_r1_22_another_look_of_the_boxes_hides_the_pictures_proposal_at_once(picture):
    i = next(i for i in range(picture.censor_style.count()) if picture.censor_style.itemData(i) != picture.edit.censor_style)
    picture.censor_style.setCurrentIndex(i)
    assert not picture.cl_take_btn.isVisible() and "Das Bild hat sich" in picture.cl_status.text()


def test_r1_08_the_pictures_summary_goes_at_every_change_too(picture, held):
    held.said = {"summary": LONG, "ops": [], "question": ""}
    picture.claude_ask()
    assert _pump(QApplication.instance(), lambda: not picture._claude_busy)
    for _i in range(3):
        picture.canvas.add_box([0.1, 0.1, 0.2, 0.2])
        assert "Das Bild hat sich" in picture.cl_status.text()
        picture.undo()
        assert _said(picture.cl_status) == LONG


@pytest.mark.parametrize("changed", [False, True], ids=["as it was", "changed"])
@pytest.mark.parametrize("button", ["title", "picture"])
def test_r1_24_each_button_of_the_thumbnail_asks_for_itself(qapp, editor, held, monkeypatch, button, changed):
    """Not red before: the first of the two had always thrown the result away for the other."""
    class Saves(Exception):
        """Stands for the save that would begin now."""

    def save(*_a):
        raise Saves
    monkeypatch.setattr("fogscout.qt_clip._SaveJob", save)
    saves = False
    base = editor._state()
    editor._claude_permit = askai.Permit(editor.claude_key, editor.claude_frame)
    editor._thumb_answer(0, base, editor._cut_jobs(base), BUTTONS["claude_thumb"], None)
    assert editor._thumb and editor._thumb[0] and editor._thumb[1]
    if changed:
        editor.now["key"] = OTHER                                    # and nobody told the window
    try:
        (editor.thumb_take_title if button == "title" else editor.thumb_save)()
    except Saves:
        saves = True
    assert (editor._state() != base, saves) == ((False, False) if changed else (button == "title", button == "picture"))


# ------------------------------------------------------------------ first review: the search with its real window and one queue
class _Search:
    """The App of ``search`` with the real window of the search. Clicks and answers wait in one queue, as in App.events."""

    def __init__(self, c, parent):
        from fogscout import palette, qt_palette, qt_window
        self.c, self.queue = c, collections.deque()
        self.p = qt_palette.CommandPalette(parent, lambda action, arg=None: self.queue.append(("ui", action, arg)))
        c.events = types.SimpleNamespace(put=self.queue.append)
        entries = [palette.Entry("setting", f"s:{i}", f"Antwort {i}", action="found") for i in range(1, 9)]
        c.qt = types.SimpleNamespace(palette=self.p, _palette_entries=entries)
        c.qt.palette_entries = types.MethodType(qt_window.MainWindow.palette_entries, c.qt)
        self.p.permit_of = c._palette_permit_of    # as App does with its window
        self.p.open(entries, [], claude=True, text="wo")
        self.p._stats = True

    def click(self, kind="ask"):
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QListWidgetItem
        from fogscout.qt_palette import ROLE
        it = QListWidgetItem()                                       # the row „… fragen“ ("wo" is too short for one)
        it.setData(ROLE, (kind, "wo"))
        assert it.flags() & Qt.ItemIsSelectable
        self.p._run(it, alt=False)

    def pick(self, kind="ask"):
        """A click on the real row „… fragen“ (it needs a question of three letters)."""
        from fogscout.qt_palette import ROLE
        items = [self.p.rows.item(i) for i in range(self.p.rows.count())]
        self.p._run(next(i for i in items if i.data(ROLE)[0] == kind), alt=False)

    def drain(self):
        while self.queue:
            self.step()

    def step(self):
        """The App's loop takes the next event."""
        what, *event = self.queue.popleft()
        (self.c._palette_event if what == "ui" else self.c._claude_event)(*event)

    def job(self):
        while self.queue:
            self.step()
        return self.c.asker._jobs.get_nowait()

    def rows(self):
        from fogscout.qt_palette import ROLE
        items = [self.p.rows.item(i).data(ROLE) for i in range(self.p.rows.count())]
        return [v[1].id for v in items if v[0] == "entry"]


@pytest.fixture
def window(qapp, search, monkeypatch):
    from PySide6.QtWidgets import QWidget
    from fogscout import app_palette
    parent = QWidget()
    parent.resize(900, 600)
    parent.show()
    c = search()
    monkeypatch.setattr(app_palette.PaletteMixin, "_joined", lambda self: types.SimpleNamespace(rounds=[], off=[]), raising=False)
    monkeypatch.setattr("fogscout.statsclaude.summary", lambda *_a: {"rounds": 99})
    monkeypatch.setattr("fogscout.statsclaude.enough", lambda _d: True)
    yield _Search(c, parent)
    parent.close()


@pytest.mark.parametrize("kind", ["ask", "ask_stats"])
@pytest.mark.parametrize("order", ["answer first", "click first"])
@pytest.mark.parametrize("was", ["waiting", "shown"])
def test_r1_04_an_answer_from_before_the_click_is_not_shown_after_it(window, order, was, kind):
    w, c = window, window.c
    w.click(kind)
    first = w.job()
    if was == "shown":
        c.asker._do(*first)
        w.step()
        assert w.p.answer.text() == "alt" and w.rows() == (["s:1"] if kind == "ask" else [])
    if order == "answer first":
        c.asker._do(*first)                                          # in the queue, not yet looked at
        w.click(kind)
        w.step()
    else:
        w.click(kind)
        c.asker._do(*first)
        w.step()
        assert len(w.queue) == 1
        w.step()
    assert "denkt nach" in w.p.answer.text() and w.rows() != ["s:1"]
    second = w.job()
    c.said = "neu"
    c.asker._do(*second)
    w.step()
    assert w.p.answer.text() == "neu" and w.rows() == (["s:2"] if kind == "ask" else [])


def test_r1_04_an_error_leaves_no_rows_of_the_answer_before(window, monkeypatch):
    def fail(*_a):
        raise askai.AskError("busy")
    w, c = window, window.c
    w.click()
    c.asker._do(*w.job())
    w.step()
    assert w.rows() == ["s:1"]
    monkeypatch.setattr(askai, "ask", fail)
    w.click()
    c.asker._do(*w.job())
    w.step()
    assert "überlastet" in w.p.answer.text() and w.rows() != ["s:1"]


@pytest.mark.parametrize("was", ["waiting", "shown"])
@pytest.mark.parametrize("change", ["the box", "the service", "the key", "erased"])
def test_r1_11_the_search_drops_what_it_shows_with_the_permission(window, change, was):
    """The window „Einrichten“ can be used while the search is open."""
    w, c = window, window.c
    w.click()
    job = w.job()
    if was == "shown":
        c.asker._do(*job)
        w.step()
        assert w.rows() == ["s:1"]
    if change == "the box":
        c.cl_on_var.set(False)
        c._claude_box()
    elif change == "the service":
        c.pick("ChatGPT (OpenAI)")
    else:
        c.cl_key_var.set(str(OTHER) if change == "the key" else "")
    assert "geändert" in w.p.answer.text() and w.rows() != ["s:1"]
    c.cl_on_var.set(True)
    c._claude_box()
    if was == "waiting":
        c.asker._do(*job)
        w.step()
    assert w.p.answer.text() != "alt" and w.rows() != ["s:1"]


def test_r1_11_nothing_changed_nothing_dropped(window):
    """Not red before."""
    w, c = window, window.c
    w.click()
    c.asker._do(*w.job())
    w.step()
    c.cl_image_var.set(True)
    c._claude_box()
    assert w.p.answer.text() == "alt" and w.rows() == ["s:1"]


def test_r1_23_a_waiting_question_whose_key_is_gone_is_taken_out_and_said(window):
    """Not red before."""
    w, c = window, window.c
    w.click()
    while w.queue:
        w.step()
    permit = c._palette_permit
    assert c.asker._jobs.qsize() == 1
    c.asker.drop(CLAUDE)
    assert c.asker._jobs.qsize() == 0
    (event,) = w.queue
    assert event[:2] == ("claude", "error") and event[2]["permit"] is permit and event[2]["error"] == "nokey"
    w.step()
    assert "Kein API-Key" in w.p.answer.text()


# ------------------------------------------------------------------ second review: clicks that wait together
@pytest.fixture
def asking(window):
    """The search with a question that has rows of its own: „… fragen“ is clicked where the user clicks it."""
    window.p.field.setText("woher")
    return window


def _asked(w):
    """The questions the App handed on – what would be sent."""
    jobs = []
    while w.c.asker._jobs.qsize():
        jobs.append(w.c.asker._jobs.get_nowait())
    return jobs


@pytest.mark.parametrize("why", ["no rounds", "too few", "broken", "goes well"])
@pytest.mark.parametrize("first, then", [("ask", "ask_stats"), ("ask_stats", "ask"), ("ask", "ask")])
def test_r2_04_of_two_clicks_that_wait_together_only_the_last_is_asked(asking, monkeypatch, first, then, why):
    w, c = asking, asking.c

    def summary(*_a):
        if why == "broken":
            raise ValueError
        return {"rounds": 0 if why == "no rounds" else 1}
    monkeypatch.setattr("fogscout.statsclaude.summary", summary)
    monkeypatch.setattr("fogscout.statsclaude.enough", lambda _d: why != "too few")
    w.pick(first)
    w.pick(then)
    assert [e[1] for e in w.queue] == ["palette_ask" if k == "ask" else "palette_ask_stats" for k in (first, then)]
    w.drain()
    jobs = _asked(w)
    fails = {"no rounds": "Noch keine Runden", "too few": "Zu wenige Runden", "broken": "nicht zusammenfassen"}.get(why)
    if then == "ask_stats" and fails:
        assert jobs == [] and fails in w.p.answer.text()
        return
    (job,) = jobs                                                    # the click before it sent nothing
    c.asker._do(*job)
    w.drain()
    assert w.p.answer.text() == "alt" and len(w.rows()) == (1 if then == "ask" else 0)


@pytest.mark.parametrize("why", ["no rounds", "switched off", "no key"])
def test_r2_04_an_answer_on_its_way_does_not_replace_why_the_later_question_was_not_asked(asking, monkeypatch, why):
    w, c = asking, asking.c
    monkeypatch.setattr("fogscout.statsclaude.summary", lambda *_a: {"rounds": 0})
    w.pick("ask")
    w.drain()
    (job,) = _asked(w)
    w.pick("ask_stats")
    if why == "switched off":
        c.settings.set("claude_stats", False)
    elif why == "no key":
        c.settings.set("claude_key", "")
    w.drain()
    said = w.p.answer.text()
    assert {"no rounds": "Noch keine Runden", "switched off": "geändert", "no key": "Kein API-Key"}[why] in said
    c.asker._do(*job)
    w.drain()
    c._claude_setting(save=False)                                    # nothing waits: no change says anything about it
    assert w.p.answer.text() == said and w.rows() == [] and _asked(w) == []


@pytest.mark.parametrize("kind", ["ask", "ask_stats"])
def test_r2_04_words_typed_and_taken_back_are_another_question(asking, kind):
    w = asking
    w.pick(kind)
    w.p.field.setText("woher?")
    w.p.field.setText("woher")
    w.drain()
    assert _asked(w) == [] and w.p.answer.isHidden()


@pytest.mark.parametrize("change", ["the key", "the service", "there and back"])
@pytest.mark.parametrize("kind", ["ask", "ask_stats"])
def test_r2_04_the_key_is_the_one_of_the_click(asking, kind, change):
    w, c = asking, asking.c
    w.pick(kind)
    if change == "the service":
        c.pick("ChatGPT (OpenAI)")
    else:
        c.cl_key_var.set(str(OTHER))
        if change == "there and back":
            c.cl_key_var.set(str(CLAUDE))
    w.drain()
    assert _asked(w) == [] and "geändert" in w.p.answer.text()


@pytest.mark.parametrize("kind", ["ask", "ask_stats"])
def test_r2_04_a_box_switched_off_before_the_click_is_looked_at_ends_the_waiting(asking, kind):
    w, c = asking, asking.c
    w.pick(kind)
    c.settings.set("claude_on" if kind == "ask" else "claude_stats", False)     # and nobody told the search
    w.drain()
    assert _asked(w) == [] and "denkt nach" not in w.p.answer.text() and not w.p.answer.isHidden()


def test_r2_04_a_fixed_question_has_the_key_of_its_click_too(asking, monkeypatch):
    from fogscout import palette, statsclaude
    w, c = asking, asking.c
    monkeypatch.setattr(statsclaude, "week", lambda *_a: {"this_week": {"rounds": 5}, "last_week": {"rounds": 5}})
    c._save_soon, c.qt._palette_recent, c.qt._palette_claude = (lambda: None), [], True
    run = c._palette_run
    monkeypatch.setattr(c, "_palette_run", lambda e, alt, *a: run(e, alt, *a) if e.action != "found" else None)
    c.qt.show_page = c.qt.show_setup = c.qt.go = lambda *_a: None
    for name in ("scan_now", "rotate_map", "toggle_overlay", "toggle_overlay_master", "reject_detection", "_confirm_unsure",
                 "next_variant", "next_floor", "test_overlay", "toggle_edit", "record_toggle", "mark_clip", "show_diagnose"):
        monkeypatch.setattr(c, name, None, raising=False)
    e = palette.Entry("action", "a:claude_week", "Woche zusammenfassen", action="claude_week")
    c._palette_by_id = {e.id: e}
    for change in (False, True):
        w.p.open([e], [], claude=True, text="zusammenfassen")
        items = [w.p.rows.item(i) for i in range(w.p.rows.count())]
        from fogscout.qt_palette import ROLE
        w.p._run(next(i for i in items if i.data(ROLE)[0] == "entry"), alt=False)
        if change:
            c.cl_key_var.set(str(OTHER))
        w.drain()
        assert len(_asked(w)) == (0 if change else 1) and ("geändert" in w.p.answer.text()) == change


# ------------------------------------------------------------------ second review: the search while Fog Scout is hidden
def test_r2_11_an_answer_that_comes_while_the_window_is_hidden_is_there_when_it_is_back(asking):
    w, c = asking, asking.c
    w.pick()
    w.drain()
    (job,) = _asked(w)
    w.p.parentWidget().hide()
    c.asker._do(*job)
    w.drain()
    w.p.parentWidget().show()
    assert w.p.isVisible() and w.p.answer.text() == "alt" and len(w.rows()) == 1


@pytest.mark.parametrize("was", ["waiting", "shown"])
def test_r2_11_what_is_over_goes_also_while_the_window_is_hidden(asking, was):
    w, c = asking, asking.c
    w.pick()
    w.drain()
    (job,) = _asked(w)
    if was == "shown":
        c.asker._do(*job)
        w.drain()
        assert len(w.rows()) == 1
    w.p.parentWidget().hide()
    c.cl_key_var.set(str(OTHER))
    if was == "waiting":
        c.asker._do(*job)
        w.drain()
    w.p.parentWidget().show()
    # FSC-0069: the thread asks the permit itself and says what a real request says with a key that was replaced
    assert ("geändert" if was == "shown" else "Kein API-Key") in w.p.answer.text() and w.rows() == []


@pytest.mark.parametrize("closed", ["Esc", "a pick"])
def test_r2_11_a_closed_search_is_left_alone(asking, closed):
    """Not red before for Esc."""
    w, c = asking, asking.c
    w.pick()
    w.drain()
    (job,) = _asked(w)
    if closed == "Esc":
        w.p.close_palette()
    else:
        c._palette_by_id, c._palette_run = {}, lambda *_a: None
        w.p.update_entries([type(e)("setting", "s:1", "woher") for e in c.qt._palette_entries[:1]])
        w.pick("entry")
    said = w.p.answer.text()
    c.asker._do(*job)
    w.drain()
    c.cl_key_var.set(str(OTHER))
    assert not w.p.isVisible() and w.p.answer.text() == said and w.rows() == ([] if closed == "Esc" else ["s:1"])


# ------------------------------------------------------------------ second review: the names of one picture
FINDS = [[0.1, 0.1, 0.2, 0.05], [0.5, 0.5, 0.2, 0.05]]
ELSE = "anderes Bild"


@pytest.mark.parametrize("names", [[], [2]])
def test_r2_02_an_answer_about_another_picture_changes_nothing(qapp, editor, held, names):
    editor.preview.set_suggest(FINDS)
    was = editor.pos
    _start(qapp, editor, held, "claude_text_names", {"names": names})
    editor.goto(was + 5.0)
    _finish(qapp, editor, held)
    assert editor.preview.suggest == FINDS and ELSE in editor.status.text() and "Fundstelle für" not in editor.status.text()
    editor.goto(was)                                                 # the picture that was asked about
    assert editor.preview.suggest == [FINDS[n - 1] for n in names] and ELSE not in editor.status.text()


@pytest.mark.parametrize("names", [[], [2]])
@pytest.mark.parametrize("way", ["seek", "play"])
def test_r2_02_what_was_said_about_a_picture_goes_with_it(qapp, editor, held, names, way):
    was = editor.pos
    _get(qapp, editor, held, "claude_text_names", {"names": names})
    said, kept = editor.status.text(), [FINDS[n - 1] for n in names]
    assert editor.preview.suggest == kept and "laut" in said or "keine Fundstelle" in said
    if way == "seek":
        editor.goto(was + 5.0)
    else:
        editor._seg = (0.0, 7.0, 1.0, 0.0)                           # what the player says while it plays the first clip
        editor._played_at(6.0)
    assert editor.preview.suggest == FINDS and ELSE in editor.status.text()          # the user's own finds are all there
    editor.goto(was)
    assert editor.preview.suggest == kept and editor.status.text() == said
    editor.goto(was + 5.0)
    editor.now["key"] = ""                                           # over while it is not shown: the finds stay
    editor._claude_refresh()
    assert editor.preview.suggest == FINDS
    editor.take_text()
    assert editor.preview.boxes == FINDS


def test_r2_02_taken_is_only_what_fits_the_picture_at_that_moment(qapp, editor, held):
    _get(qapp, editor, held, "claude_text_names", {"names": [2]})
    editor.pos += 5.0                                                # and nobody told the window
    editor.take_text()
    assert editor.preview.boxes == [] and editor.preview.suggest == FINDS and ELSE in editor.status.text()
    editor.take_text()                                               # the user's own, seen as such
    assert editor.preview.boxes == FINDS


def test_r2_02_taken_is_nothing_when_the_cut_is_another(qapp, editor, held):
    _get(qapp, editor, held, "claude_text_names", {"names": [2]})
    editor.parts = [sequence.Part(1.0, 8.0)]                         # and nobody told the window
    editor.take_text()
    assert editor.preview.boxes == []


def test_r2_02_the_same_second_of_another_recording_is_another_picture(qapp, editor, held, tmp_path):
    import shutil
    other = str(tmp_path / "b.mkv")
    shutil.copy(editor.path, other)
    editor.sources, editor.infos, editor._montage = [editor.path, other], [editor.info, editor.info], True
    editor.parts = [sequence.Part(0.0, 7.0), sequence.Part(0.0, 7.0, src=1)]
    editor.timeline.set_parts(editor.parts)
    editor._commit()
    editor.goto(2.0)
    editor.preview.set_suggest(FINDS)
    _start(qapp, editor, held, "claude_text_names", {"names": []})
    editor.goto(9.0)
    _finish(qapp, editor, held)
    assert editor.preview.suggest == FINDS and ELSE in editor.status.text()


# ------------------------------------------------------------------ second review: whose words the status shows
def test_r2_07_a_question_whose_finds_were_dropped_leaves_no_waiting(qapp, editor, held):
    editor.preview.set_suggest(FINDS)
    _start(qapp, editor, held, "claude_text_names", {"names": [1]})
    assert "Fundstellen an" in editor.status.text()
    editor.drop_text()
    assert editor.status.text() == ""
    editor.status.setText("Rückgängig.")                             # another one's
    _finish(qapp, editor, held)
    assert editor.status.text() == "Rückgängig." and editor.preview.suggest == []


@pytest.mark.parametrize("error", [False, True])
@pytest.mark.parametrize("since", ["dropped", "found again"])
def test_r2_07_an_answer_nobody_waits_for_clears_only_its_own_waiting(qapp, editor, held, monkeypatch, since, error):
    editor.preview.set_suggest(FINDS)
    if error:
        def fail(*_a, **_k):
            held.bodies.append({})
            assert held.go.wait(60)
            raise askai.AskError("busy")
        monkeypatch.setattr(askai, "request", fail)
    _start(qapp, editor, held, "claude_text_names", {"names": [1]})
    if since == "dropped":
        editor.preview.set_suggest([])
    else:
        editor._text_arrived([[0.3, 0.3, 0.1, 0.1]])
    _finish(qapp, editor, held)
    assert editor.status.text() == "" if since == "dropped" else "1 Textstellen gefunden" in editor.status.text()
    assert editor.preview.suggest == ([] if since == "dropped" else [[0.3, 0.3, 0.1, 0.1]])


@pytest.mark.parametrize("names", [[], [2]])
def test_r2_07_dropped_finds_take_what_was_said_about_them_along(qapp, editor, held, names):
    _get(qapp, editor, held, "claude_text_names", {"names": names})
    assert "Fundstelle" in editor.status.text()
    editor.drop_text()
    assert editor.status.text() == "" and editor.preview.suggest == []


@pytest.mark.parametrize("button, words", [("claude_text_names", "status"), ("claude_check", "cl_status")])
def test_r2_09_a_question_that_lapses_leaves_the_words_of_others(qapp, editor, held, button, words):
    editor.preview.set_suggest(FINDS)
    _start(qapp, editor, held, button, CLEAN)
    getattr(editor, words).setText("Gespeichert.")
    editor.now["key"] = OTHER
    editor._claude_refresh()
    assert not editor._claude_busy and getattr(editor, words).text() == "Gespeichert."


def test_r2_09_results_that_are_over_leave_the_words_of_the_template(qapp, editor, held):
    editor.templates_from = lambda: [{"name": "V", "ops": [{"op": "cut", "from": ["s", 0.0], "to": ["s", 2.0]}]}]
    editor._templates_refresh()
    _get(qapp, editor, held, "claude_check", NAME)
    editor.template_apply()
    said = editor.cl_status.text()
    assert "V" in said and _rows(editor)
    editor.now["key"] = ""
    editor._claude_refresh()
    assert editor.cl_status.text() == said and _rows(editor) == [] and editor.cl_take_btn.isVisible()
    editor.claude_take()
    assert _two_seconds_less(editor)


def test_r2_09_a_suggested_box_that_is_over_leaves_the_words_of_others(qapp, editor, held):
    _get(qapp, editor, held, "claude_check", NAME)
    editor.finding_pick(0)
    editor.status.setText("Gespeichert.")
    editor.now["key"] = ""
    editor._claude_refresh()
    assert editor.preview.suggest == [] and editor.status.text() == "Gespeichert."


# ------------------------------------------------------------------ „Export prüfen“: what the export shows although it was hidden here
OFF, PARTLY = "Beim Speichern anwenden", "nicht den ganzen Schnitt"


@pytest.mark.parametrize("said", [CLEAN, NAME], ids=["nothing found", "a finding"])
def test_r2_b_the_check_says_that_the_export_hides_nothing(qapp, editor, held, said):
    editor.preview.add_box([0.1, 0.1, 0.2, 0.2])
    editor.censor_box.setChecked(False)
    _get(qapp, editor, held, "claude_check", said)
    first = editor.cl_status.text()
    assert OFF in first and ("nichts gefunden" in first or _rows(editor) and first.startswith("S"))
    editor.censor_box.setChecked(True)                               # now it does
    assert OFF not in editor.cl_status.text() and ("nichts gefunden" in editor.cl_status.text() or _rows(editor))
    editor.censor_box.setChecked(False)
    assert editor.cl_status.text() == first
    _shorter(editor)
    assert "Der Schnitt hat sich" in editor.cl_status.text()
    editor.undo()
    assert editor.cl_status.text() == first


@pytest.mark.parametrize("said", [CLEAN, NAME], ids=["nothing found", "a finding"])
def test_r2_b_the_check_says_that_a_box_is_not_there_all_along(qapp, editor, held, said):
    editor.censor_box.setChecked(True)
    editor.preview.add_box([0.1, 0.1, 0.2, 0.2])
    editor._set_box_window(0, (0.0, 3.0))
    _get(qapp, editor, held, "claude_check", said)
    assert PARTLY in editor.cl_status.text() and ("nichts gefunden" in editor.cl_status.text() or _rows(editor))
    editor.box_always()                                              # another box now: checked again, or not said
    assert "nichts gefunden" not in editor.cl_status.text() and PARTLY not in editor.cl_status.text()
    _get(qapp, editor, held, "claude_check", said)
    assert PARTLY not in editor.cl_status.text() and OFF not in editor.cl_status.text()


def test_r2_b_changed_while_the_check_was_on_its_way(qapp, editor, held):
    editor.preview.add_box([0.1, 0.1, 0.2, 0.2])
    editor.censor_box.setChecked(False)
    _start(qapp, editor, held, "claude_check", CLEAN)
    editor.censor_box.setChecked(True)
    _finish(qapp, editor, held)
    assert "nichts gefunden" in editor.cl_status.text() and OFF not in editor.cl_status.text()


def test_r2_b_nothing_is_said_without_a_reason(qapp, editor, held):
    """Not red before: no box at all, or one that is there for all the cut; and what is sent stays as it was."""
    editor.censor_box.setChecked(False)
    _get(qapp, editor, held, "claude_check", CLEAN)
    assert OFF not in editor.cl_status.text() and editor.cl_status.text().endswith("sollte.")
    editor.preview.add_box([0.1, 0.1, 0.2, 0.2])
    editor.censor_box.setChecked(True)
    editor._set_box_window(0, (0.0, 20.0))
    bodies = []
    for on in (True, False):
        editor.censor_box.setChecked(on)
        _get(qapp, editor, held, "claude_check", CLEAN)
        bodies.append(held.bodies[-1])
        assert (OFF in editor.cl_status.text()) == (not on) and PARTLY not in editor.cl_status.text()
    assert bodies[0] == bodies[1]
