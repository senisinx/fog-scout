"""1.27: „Mit Claude bearbeiten“ in the big clip editor (editorclaude) – a wish goes out as numbers only, the
answer becomes a checked proposal, „Übernehmen“ applies it as one undo step, „Verwerfen“ changes nothing, an answer
for an older cut is not applied. No network: askclaude's opener is a fake. Offscreen; skipped without ffmpeg."""
import io
import json
import os
import subprocess
import sys
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import askai, obsrec  # noqa: E402

FF = obsrec.ffmpeg_exe()
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
KEY = "sk-ant-api03-" + "e" * 40


@pytest.fixture(scope="module")
def clip(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("claude") / "2026-11-03 20-15 Coal Tower – Nurse.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", "testsrc=duration=12:size=320x180:rate=30", "-f", "lavfi", "-i", "sine=frequency=440:duration=12",
                    "-c:v", "libx264", "-preset", "veryfast", "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", path], check=True, timeout=120)
    return path


@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


class _Reply(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeOpener:
    def __init__(self, answer):
        self.answer, self.bodies = answer, []

    def open(self, req, timeout=None):
        self.bodies.append(json.loads(req.data.decode("utf-8")))
        return _Reply(json.dumps({"stop_reason": "end_turn",
                                  "content": [{"type": "text", "text": json.dumps(self.answer)}]}).encode())


def _pump(app, until=lambda: False, seconds=30):
    deadline = time.time() + seconds
    while time.time() < deadline and not until():
        app.processEvents()
        time.sleep(0.01)
    return until()


def _window(app, clip, tmp_path):
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, [6.0], str(tmp_path / "Clips"), sound=False)
    win.resize(1400, 860)
    win.show()
    assert _pump(app, lambda: win.preview._img is not None and (win.loading is None or win.loading.finished)
                 and win._pstate != "loading")
    win.set_page("ai")
    return win


def _spans(win):
    return [(round(p.start, 1), round(p.end, 1), p.speed) for p in win.parts]


def test_a_wish_becomes_one_undo_step_and_sends_numbers_only(qapp, clip, tmp_path, monkeypatch):
    fake = FakeOpener({"summary": "Anfang weg, Rest schneller.",
                       "ops": [{"op": "keep", "from": 0, "to": 12}, {"op": "cut", "from": 0, "to": 2},
                               {"op": "speed", "from": 4, "to": 10, "factor": 2},
                               {"op": "fade", "out": 1}, {"op": "explode"}]})
    monkeypatch.setattr(askai, "OPENER", fake)
    win = _window(qapp, clip, tmp_path)
    try:
        assert not win.cl_field.isEnabled()                          # off until the App hands a key
        win.claude_key = lambda: KEY
        win._claude_refresh()
        assert win.cl_field.isEnabled() and win.cl_ask_btn.isEnabled()
        before = _spans(win)
        win.cl_field.setText("erste 2 s weg, ab 0:04 doppelt so schnell, am Ende ausblenden")
        win.claude_ask()
        assert _pump(qapp, lambda: win.cl_take_btn.isVisible())
        sent = fake.bodies[0]["messages"][0]["content"]
        assert "Coal" not in sent and "Nurse" not in sent and "mkv" not in sent and str(tmp_path) not in sent
        assert '"marks": [6.0]' in sent and "erste 2 s weg" in sent
        assert "übersprungen" in win.cl_list.text() and _spans(win) == before        # nothing yet
        win.claude_take()
        assert _spans(win) == [(2.0, 6.0, 1.0), (6.0, 12.0, 2.0)] and win.fade_out_box.currentData() == 1.0
        assert not win.cl_take_btn.isVisible()
        win.undo()                                                       # one step back: all of it
        assert _spans(win) == before and win.fade_out_box.currentData() == 0.0
    finally:
        win.close()


def test_discard_changes_nothing_and_an_answer_for_an_older_cut_is_not_applied(qapp, clip, tmp_path, monkeypatch):
    fake = FakeOpener({"summary": "ok", "ops": [{"op": "cut", "from": 0, "to": 3}]})
    monkeypatch.setattr(askai, "OPENER", fake)
    win = _window(qapp, clip, tmp_path)
    try:
        win.claude_key = lambda: KEY
        win._claude_refresh()
        before = _spans(win)
        win.cl_field.setText("erste 3 s weg")
        win.claude_ask()
        assert _pump(qapp, lambda: win.cl_take_btn.isVisible())
        win.claude_drop()
        assert _spans(win) == before and not win.cl_take_btn.isVisible()
        win.claude_ask()
        assert _pump(qapp, lambda: win.cl_take_btn.isVisible())
        win.goto(5.0)
        win.split_at_playhead()                                          # the user cuts meanwhile
        cut = _spans(win)
        win.claude_take()
        assert _spans(win) == cut and "geändert" in win.cl_status.text()
    finally:
        win.close()


def test_a_shorts_wish_switches_the_export_type_and_sets_the_title(qapp, clip, tmp_path, monkeypatch):
    fake = FakeOpener({"summary": "Als Short.", "ops": [{"op": "mode", "value": "shorts"},
                                                       {"op": "short_title", "text": "4K Nurse"}]})
    monkeypatch.setattr(askai, "OPENER", fake)
    win = _window(qapp, clip, tmp_path)
    try:
        win.claude_key = lambda: KEY
        win._claude_refresh()
        win.cl_field.setText("als Short mit Titel 4K Nurse")
        win.claude_ask()
        assert _pump(qapp, lambda: win.cl_take_btn.isVisible())
        win.claude_take()
        assert win.mode_box.currentData() == "shorts" and win._short is not None and win._short.title == "4K Nurse"
    finally:
        win.close()


def test_claudes_summary_and_steps_are_plain_text_and_never_widen_the_inspector(qapp, clip, tmp_path, monkeypatch):
    """1.28 (audit F5): the summary and a short title from Claude show as typed (no rich text, no link) and a run
    without spaces is broken, so the inspector keeps its width."""
    from PySide6.QtCore import Qt
    fake = FakeOpener({"summary": "<b>fett</b> " + "B" * 300,
                       "ops": [{"op": "mode", "value": "shorts"}, {"op": "short_title", "text": "<i>4K</i>"}]})
    monkeypatch.setattr(askai, "OPENER", fake)
    win = _window(qapp, clip, tmp_path)
    try:
        win.claude_key = lambda: KEY
        win._claude_refresh()
        width = win.sections["claude"].width()
        win.cl_field.setText("als Short")
        win.claude_ask()
        assert _pump(qapp, lambda: win.cl_take_btn.isVisible())
        _pump(qapp, seconds=0.2)
        for label in (win.cl_status, win.cl_list):
            assert label.textFormat() == Qt.PlainText
        assert "<b>fett</b>" in win.cl_status.text() and "<i>4K</i>" in win.cl_list.text()
        # the width a layout must give the labels (a word-wrapped label's sizeHint is only a wish Qt shrinks)
        assert win.sections["claude"].width() <= width + 1
        assert win.cl_status.minimumSizeHint().width() <= width and win.cl_list.minimumSizeHint().width() <= width
    finally:
        win.close()


class SlowOpener(FakeOpener):
    """Holds the answer until ``go`` is set – a request still on its way."""

    def __init__(self, answer):
        import threading
        super().__init__(answer)
        self.go = threading.Event()

    def open(self, req, timeout=None):
        self.go.wait(10)
        return super().open(req, timeout)


def test_a_second_wish_while_one_is_on_its_way_sends_nothing(qapp, clip, tmp_path, monkeypatch):
    """1.28 (audit F3): Enter again (or the button) while Claude still thinks starts no second paid request; after
    the answer asking works again."""
    slow = SlowOpener({"summary": "ok", "ops": [{"op": "cut", "from": 0, "to": 2}]})
    monkeypatch.setattr(askai, "OPENER", slow)
    win = _window(qapp, clip, tmp_path)
    try:
        win.claude_key = lambda: KEY
        win._claude_refresh()
        win.cl_field.setText("erste 2 s weg")
        win.claude_ask()
        assert not win.cl_ask_btn.isEnabled()
        win.claude_ask()
        win.cl_field.returnPressed.emit()
        slow.go.set()
        assert _pump(qapp, lambda: win.cl_take_btn.isVisible())
        _pump(qapp, seconds=0.3)
        assert len(slow.bodies) == 1 and win.cl_ask_btn.isEnabled()
    finally:
        slow.go.set()
        win.close()


def test_apply_keeps_the_export_type_chosen_meanwhile_when_claude_set_none(qapp, clip, tmp_path, monkeypatch):
    """1.28 (audit F4): asked in "exact", switched to GIF while waiting, „Übernehmen“ of a cut without a mode step
    leaves GIF."""
    monkeypatch.setattr(askai, "OPENER", FakeOpener({"summary": "ok", "ops": [{"op": "cut", "from": 0, "to": 2}]}))
    win = _window(qapp, clip, tmp_path)
    try:
        win.claude_key = lambda: KEY
        win._claude_refresh()
        win.mode_box.setCurrentIndex(win.mode_box.findData("exact"))
        win.cl_field.setText("erste 2 s weg")
        win.claude_ask()
        assert _pump(qapp, lambda: win.cl_take_btn.isVisible())
        win.mode_box.setCurrentIndex(win.mode_box.findData("gif"))
        win.claude_take()
        assert win.mode_box.currentData() == "gif" and round(win.parts[0].start, 1) == 2.0
    finally:
        win.close()


def test_an_answer_whose_ops_are_not_a_list_ends_in_a_message_not_in_waiting(qapp, clip, tmp_path, monkeypatch):
    """1.28 (audit B5): "ops": 5 – the status says Claude's answer could not be read, asking works again."""
    monkeypatch.setattr(askai, "OPENER", FakeOpener({"summary": "kaputt", "ops": 5}))
    win = _window(qapp, clip, tmp_path)
    try:
        win.claude_key = lambda: KEY
        win._claude_refresh()
        win.cl_field.setText("irgendwas")
        win.claude_ask()
        assert _pump(qapp, lambda: "unverständlich" in win.cl_status.text())
        assert win.cl_ask_btn.isEnabled() and not win.cl_take_btn.isVisible()
    finally:
        win.close()


# ---- 1.43.1: Claude asks back
class ScriptOpener(FakeOpener):
    """One answer per request, in order (the last one repeats)."""

    def __init__(self, answers):
        super().__init__(answers[0])
        self.answers = list(answers)

    def open(self, req, timeout=None):
        self.answer = self.answers[min(len(self.bodies), len(self.answers) - 1)]
        return super().open(req, timeout)


def test_claude_asks_back_and_the_answer_goes_with_the_talk_then_one_undo_step(qapp, clip, tmp_path, monkeypatch):
    fake = ScriptOpener([{"summary": "", "ops": [], "question": "Welche​ Marke meinst du?\n"},
                         {"summary": "Um die Marke.", "ops": [{"op": "keep", "from": 4, "to": 8, "why": "Marke 6 s"}]}])
    monkeypatch.setattr(askai, "OPENER", fake)
    win = _window(qapp, clip, tmp_path)
    try:
        win.claude_key = lambda: KEY
        win._claude_refresh()
        before = _spans(win)
        win.cl_field.setText("nur um die Marke")
        win.claude_ask()
        assert _pump(qapp, lambda: not win._claude_busy)
        assert win.cl_status.text() == "Claude fragt: Welche Marke meinst du?"
        assert win.cl_field.text() == "" and win.cl_drop_btn.isVisible() and not win.cl_take_btn.isVisible()
        win.cl_field.setText("die bei 6 s")
        win.claude_ask()
        assert _pump(qapp, lambda: win.cl_take_btn.isVisible())
        msgs = fake.bodies[1]["messages"]
        assert [m["role"] for m in msgs] == ["user", "assistant", "user"]
        assert msgs[0]["content"] == fake.bodies[0]["messages"][0]["content"]          # the first wish, unchanged
        assert json.loads(msgs[1]["content"])["question"].startswith("Welche")
        assert msgs[2]["content"] == "Answer to your question: die bei 6 s"
        sent = json.dumps(msgs)
        assert "Coal" not in sent and "Nurse" not in sent and "mkv" not in sent and str(tmp_path) not in sent
        assert "Marke 6 s" in win.cl_list.text() and _spans(win) == before
        win.claude_take()
        assert _spans(win) == [(4.0, 8.0, 1.0)]
        win.undo()
        assert _spans(win) == before
        win.cl_field.setText("noch etwas")                                   # the talk is over: a new wish
        win.claude_ask()
        assert _pump(qapp, lambda: not win._claude_busy)
        assert len(fake.bodies[2]["messages"]) == 1
    finally:
        win.close()


def test_at_most_three_rounds_and_discard_forgets_the_question(qapp, clip, tmp_path, monkeypatch):
    fake = ScriptOpener([{"summary": "", "ops": [], "question": "Wo genau?"}])
    monkeypatch.setattr(askai, "OPENER", fake)
    win = _window(qapp, clip, tmp_path)
    try:
        win.claude_key = lambda: KEY
        win._claude_refresh()
        for n, answer in enumerate(["schneller", "vorne", "ganz vorne"]):
            win.cl_field.setText(answer)
            win.claude_ask()
            assert _pump(qapp, lambda: not win._claude_busy)
            assert len(fake.bodies[n]["messages"]) == 2 * n + 1
        assert "No more questions" in fake.bodies[2]["messages"][-1]["content"]
        assert win._claude_talk is None and win.cl_status.text() == "Wo genau?"       # a fourth is never asked
        win.cl_field.setText("neu")
        win.claude_ask()
        assert _pump(qapp, lambda: not win._claude_busy)
        assert win._claude_talk is not None
        win.claude_drop()
        assert win._claude_talk is None and not win.cl_drop_btn.isVisible()
        win.cl_field.setText("anders")
        win.claude_ask()
        assert _pump(qapp, lambda: not win._claude_busy)
        assert len(fake.bodies[4]["messages"]) == 1                                   # nothing of the old talk
        win.goto(5.0)
        win.split_at_playhead()                                                       # the cut changes meanwhile
        win.cl_field.setText("antwort")
        win.claude_ask()
        assert _pump(qapp, lambda: not win._claude_busy)
        assert len(fake.bodies[5]["messages"]) == 1 and "Wish: antwort" in fake.bodies[5]["messages"][0]["content"]
    finally:
        win.close()
