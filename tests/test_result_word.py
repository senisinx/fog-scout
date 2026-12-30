"""FSC-0097: the red word below "MATCH RESULT" – read for survivors, kept as Round.end, never as text."""
import json
import logging
import os
import types

import cv2
import numpy as np
import pytest

from fogscout import app_stats, detector, history, resultword
from fogscout.ticktime import LookTimes
from fogscout.worker import DetectionWorker

pytest.importorskip("onnxruntime")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tests", "data", "end")
SIZES = [(1280, 720), (1600, 900), (1920, 1080), (1920, 1200), (2560, 1440), (3840, 2160),
         (2560, 1080), (3440, 1440), (5120, 1440), (1718, 1360), (1024, 768)]        # as in test_endscreen
ESCAPED, KILLER = "result_heading_escaped.webp", "result_heading_killer.webp"
DEAD, SACRIFICED = "result_heading_dead.webp", "result_heading_sacrificed.webp"
E, D, S = ("ESCAPED", "escaped"), ("DEAD", "dead"), ("SACRIFICED", "dead")


@pytest.fixture(scope="module")
def rec():
    from fogscout.ocr import Recognizer
    return Recognizer(os.path.join(ROOT, "models", "ch_PP-OCRv4_rec_infer.onnx"))


def _screen(cut, size=(2560, 1440), left=0, up=0):
    """The result screen's corner ``cut`` (a file, or a picture of its size) in a window of ``size``."""
    w, h = size
    unit = min(h, w * 9 / 16)
    cut = cv2.imread(os.path.join(DATA, cut)) if isinstance(cut, str) else cut
    cut = cv2.resize(cut, None, fx=unit / 1440, fy=unit / 1440, interpolation=cv2.INTER_AREA if unit < 1440 else cv2.INTER_CUBIC)
    frame = np.zeros((h, w, 3), np.uint8)
    y = up + int(60 * unit / 1440)
    frame[y:y + cut.shape[0], left:left + cut.shape[1]] = cut
    return frame


def _says(text):
    """The real heading with another red line below it."""
    cut = np.zeros((280, 1400, 3), np.uint8)
    cut[:, :640] = cv2.imread(os.path.join(DATA, ESCAPED))
    cut[115:170, 120:] = 0
    cv2.putText(cut, text, (128, 159), cv2.FONT_HERSHEY_SIMPLEX, 1.65, (0, 0, 255), 6, cv2.LINE_AA)
    return cut


def _read(rec, frame, words=None):
    at = detector.heading_place(frame)
    assert at is not None
    box = resultword.word_box(frame, at)
    return box and resultword.Reader(rec, words).read(frame, box)


# ------------------------------------------------------------------ the word
@pytest.mark.parametrize("name, said", [(ESCAPED, E), (DEAD, D), (SACRIFICED, S), (KILLER, None)])
@pytest.mark.parametrize("size", SIZES)
def test_the_word_is_read_in_every_window_shape(rec, name, said, size):
    w, h = size
    unit = min(h, w * 9 / 16)
    for left, up in {(0, 0), (int(detector.viewport(w, h)[0]), int((h - unit) / 2))}:
        frame = _screen(name, size, left, up)
        assert _read(rec, frame) == said, (left, up)
        assert detector.heading_place(frame)[0] >= left and detector.result_heading(frame) is True


@pytest.mark.parametrize("text, said", [
    ("ESCAPED", E), ("ESCAPE", None), ("ESCAPES", None), ("ESCAPED ALONE", None), ("UNESCAPED", None), ("ENTKOMMEN", None),
    ("SACRIFICED", S), ("DEAD", D), ("SACRIFICE", None), ("SACR", None), ("DEA", None), ("KILLED", None), ("DISCONNECTED", None), ("MERCILESS KILLER", None), ("THE ENTITY HUNGERS", None)])
def test_only_a_word_of_the_list_counts(rec, text, said):
    assert _read(rec, _screen(_says(text))) == said


def test_the_list_has_nothing_but_what_was_seen_on_a_real_screen():
    assert resultword.WORDS == {"ESCAPED": "escaped", "SACRIFICED": "dead", "DEAD": "dead"} and set(resultword.WORDS.values()) <= set(history.ENDS)


def test_a_line_that_leaves_the_picture_is_not_read(rec):
    frame = _screen(ESCAPED)
    at = detector.heading_place(frame)
    x0, _y0, x1, _y1 = resultword.word_box(frame, at)
    assert at[0] - x0 < at[2] and x1 - at[0] < 7 * at[2]
    assert resultword.word_box(frame[:, :x1 - 20], at) is None              # cut off at the edge
    frame[at[1]:at[1] + at[2], at[0]:] = (0, 0, 230)                        # a red bar over the whole width
    assert resultword.word_box(frame, at) is None


# ------------------------------------------------------------------ two looks
@pytest.mark.parametrize("looks, end", [
    ([], None), ([(1, E)], None), ([(1, E), (2, E)], "escaped"), ([(1, D), (2, D)], "dead"),
    ([(1, E), (2, None), (3, E)], None), ([(1, E), (9, E)], None),          # not in a row, too far apart
    ([(1, E), (2, E), (3, None)], "escaped"),                               # CONTINUE, the lobby
    ([(1, E), (2, D)], None), ([(1, E), (2, D), (3, D)], None), ([(1, E), (2, E), (3, D)], None)])
def test_two_equal_looks_and_no_other_word(looks, end):
    votes = resultword.Votes()
    for t, word in looks:
        votes.feed(float(t), word)
    assert votes.end() == end


# ------------------------------------------------------------------ the worker's look
def _worker(rec, **settings):
    said = []
    w = types.SimpleNamespace(settings=settings, times=LookTimes(), grab_rects=(), _report=lambda *a: said.append(a), said=said,
                              _word_reader=resultword.Reader(rec), _result_words=resultword.Votes(), guide_rects=(), fade_rects=())
    for name in ("overlay", "info", "hud", "media", "today", "inputs", "loadouts", "charts", "timers", "duel", "toast"):
        setattr(w, name + "_rect", None)
    for name in ("_result_word_look", "_own_over", "_own_rects"):
        setattr(w, name, types.MethodType(getattr(DetectionWorker, name), w))
    return w


def _looks(w, frame, from_screen=True, origin=(0, 0), armed=True, n=2):
    ob = detector.EndObservation(heading_at=detector.heading_place(frame))
    for t in range(n):
        w._result_word_look(frame, ob, from_screen, origin, float(t), armed)
    return w._result_words.end()


def test_the_worker_reads_it_from_the_picture_it_has_and_says_it_nowhere(rec, caplog):
    caplog.set_level(logging.DEBUG)
    frame = _screen(ESCAPED)
    assert _looks(_worker(rec), frame) == "escaped"
    assert _looks(_worker(rec), frame, n=1) is None
    assert _looks(_worker(rec), _screen(KILLER)) is None
    assert _looks(_worker(rec), np.zeros_like(frame)) is None
    assert _looks(_worker(rec, hud_result=False), frame) is None            # "Rundenergebnis … mitschreiben" is off
    assert _looks(_worker(rec), frame, armed=False) is None                 # the screen of the round before
    ob = detector.EndObservation(heading=True, heading_at=detector.heading_place(frame))
    assert "ESCAPED" not in ob.describe() and "ESCAPED" not in caplog.text.upper()


@pytest.mark.parametrize("window", ["hud_rect", "toast_rect", "grab_rects", "guide_rects"])
def test_nothing_is_read_with_an_own_window_over_the_word(rec, window):
    """``grab_rects``: it stood there when the picture was taken. The picture itself is not touched here, so it is the
    window's place that counts."""
    frame, origin = _screen(ESCAPED), (100, 50)
    x0, y0, x1, y1 = resultword.word_box(frame, detector.heading_place(frame))
    for rect, end in (((x1 + 90, y0 + 50, 300, 20), None), ((x1 + 110, y0 + 50, 300, 90), "escaped"),
                      ((x0 + 90, y1 + 60, 300, 90), "escaped")):
        w = _worker(rec)
        setattr(w, window, rect if window.endswith("_rect") else (rect,))
        assert _looks(w, frame, origin=origin) == end, rect
        w._result_words = resultword.Votes()
        assert _looks(w, frame, from_screen=False, origin=origin) == "escaped"       # the window's own picture has none


def test_an_error_while_reading_leaves_the_round_end_look_alone(rec):
    w = _worker(rec)
    w._word_reader = types.SimpleNamespace(read=lambda *_a: 1 / 0)
    assert _looks(w, _screen(ESCAPED)) is None
    assert [a[0] for a in w.said] == ["Ergebniswort"] * 2 and "ESCAPED" not in str(w.said)


# ------------------------------------------------------------------ kept with the round
@pytest.mark.parametrize("lobby, screen, end, kept", [
    ("survivor", None, "escaped", "escaped"), ("survivor", None, "dead", "dead"), ("", None, "escaped", "escaped"),
    ("killer", None, "escaped", None), ("survivor", "killer", "escaped", None), ("killer", "survivor", "escaped", "escaped"),
    ("survivor", None, None, None), ("survivor", None, "ESCAPED", None)])
def test_the_round_keeps_it_for_a_survivor_only(tmp_path, lobby, screen, end, kept):
    path = str(tmp_path / history.FILE)
    nothing = types.SimpleNamespace(round_ended=lambda *a, **k: None, round_recorded=lambda: None, stop_round=lambda **k: None)
    app = types.SimpleNamespace(
        _hist={"t": 1000.0, "map_id": "coal", "map": "Coal Tower", "role": lobby}, _sysrec=None, settings={}, recorder=nothing,
        bloodpoints=nothing, _off_open=nothing, _session_end=nothing, _off_remind=nothing, _inputs_round_end=lambda: None,
        _game_round_end=lambda _r: None, _hist_path=lambda: path, _hist_write=lambda t, lost, write: write() or True,
        nb=types.SimpleNamespace(select=lambda: ""), tab_stats="stats")
    app_stats.StatsTab._hist_close(app, 1600.0, screen, end)
    [r] = history.load(path)
    assert r.end == kept
    with open(path, encoding="utf-8") as fh:
        assert "ESCAPED" not in fh.read()


def test_a_round_without_it_or_with_a_broken_value_loads_as_not_read(tmp_path):
    path = str(tmp_path / history.FILE)
    with open(path, "w", encoding="utf-8") as fh:
        for i, more in enumerate(({}, {"end": None}, {"end": "ESCAPED"}, {"end": "W"}, {"end": True}, {"end": ["dead"]},
                                  {"end": {}}, {"end": "dead"}, {"end": "escaped"})):
            fh.write(json.dumps({"t": 1.0 + i, "seconds": 300, "map_id": "x", **more}) + "\n")
    assert [r.end for r in history.load(path)] == [None] * 7 + ["dead", "escaped"]
    history.set_role(path, 9.0, "survivor")                                 # a rewrite keeps it
    assert history.load(path)[-1].end == "escaped"


def test_nothing_counts_with_it_yet():
    from fogscout import records
    r = history.Round(1.0, 600, "coal", "Coal Tower", role="survivor", end="escaped")
    assert records.result(r, None) is None


# ------------------------------------------------------------------ the round's end is seen as before
@pytest.mark.parametrize("size", [(3440, 1440), (1920, 1080)])
@pytest.mark.parametrize("name, seen", [
    ("loading.jpg", ("Ladebildschirm", False, True, True, False)), ("spectate.jpg", (None, False, False, False, False)),
    (ESCAPED, (None, False, False, False, True)), (KILLER, (None, False, False, False, True))])
def test_the_round_end_look_sees_what_it_saw(rec, name, seen, size):
    frame = _screen(name, size) if name in (ESCAPED, KILLER) else cv2.resize(cv2.imread(os.path.join(DATA, name)), size)
    w = detector.OutOfMatchWatcher(rec)
    w.observe(frame)
    ob = w.observe(frame)
    assert (ob.reason, ob.sure, ob.loading, ob.dark, ob.heading) == seen and bool(ob.heading_at) is ob.heading
