"""FSC-0139: a wide text does not leave a model with the memory it took for good."""
import os

import numpy as np
import pytest

from fogscout import fullscan, ocr
from fogscout.textnorm import MAIN, MODEL_FILES

MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
KEY = "memory.enable_memory_arena_shrinkage"


class Session:
    """The real session, noting with which options it is run."""

    def __init__(self, real):
        self.real, self.seen = real, []

    def run(self, names, feed, options=None):
        self.seen.append((next(iter(feed.values())).shape[-1], options and options.get_run_config_entry(KEY)))
        return self.real.run(names, feed, options)


def picture(height, width):
    return np.random.default_rng(3).integers(0, 255, (height, width, 3), np.uint8)


@pytest.fixture(scope="module")
def reader():
    pytest.importorskip("onnxruntime")
    return ocr.Recognizer(os.path.join(MODELS, MODEL_FILES[MAIN]))


def test_only_wide_texts_give_their_memory_back(reader, monkeypatch):
    """The narrow ones, nearly every look, keep it: taking it again costs time."""
    session = Session(reader.session)
    monkeypatch.setattr(reader, "session", session)
    for width in (40, ocr.WIDE_REC, ocr.WIDE_REC + 1, 9000):
        reader.probs(picture(ocr.REC_HEIGHT, width))
    assert session.seen == [(320, None), (ocr.WIDE_REC, None), (ocr.WIDE_REC + 1, "cpu:0"), (ocr.MAX_REC_WIDTH, "cpu:0")]


def test_what_is_read_stays_the_same(reader, monkeypatch):
    wide = picture(ocr.REC_HEIGHT, 900)
    given = reader.probs(wide)
    monkeypatch.setattr(reader, "_giving_back", None)
    assert np.array_equal(given, reader.probs(wide))


def test_the_search_for_text_gives_it_back(monkeypatch):
    pytest.importorskip("onnxruntime")
    finder = fullscan.TextDetector(os.path.join(MODELS, "ch_PP-OCRv4_det_infer.onnx"), threads=1)
    session = Session(finder.session)
    monkeypatch.setattr(finder, "session", session)
    finder.boxes(picture(120, 320))
    assert [given for _, given in session.seen] == ["cpu:0"]
