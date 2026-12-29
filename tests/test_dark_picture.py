"""1.63.13 (user, low gamma: neither the map nor the loadouts were recognised): banner and pause menu in a dark
picture. The dark pictures are the real ones of tests/data with a gamma laid over them (white stays white)."""
import glob
import json
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import detector, loadouts  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tests", "data")


def _dark(img, gamma):
    return cv2.LUT(img, (255 * (np.arange(256) / 255) ** gamma).astype(np.uint8))


@pytest.fixture(scope="module")
def reader():
    pytest.importorskip("onnxruntime")
    from fogscout.catalog import Catalog
    from fogscout.ocr import Recognizer
    return detector.BannerReader(Recognizer(os.path.join(ROOT, "models", "ch_PP-OCRv4_rec_infer.onnx")), Catalog(ROOT))


def _banners():
    for side in sorted(glob.glob(os.path.join(DATA, "corpus", "*.json"))):
        with open(side, encoding="utf-8") as f:
            m = json.load(f)
        crop = cv2.imread(side[:-5] + ".jpg")
        w, h = m["roi"]
        x, y = m["offset"]
        roi = np.zeros((h, w, 3), np.uint8)
        roi[y:y + crop.shape[0], x:x + crop.shape[1]] = crop[:h - y, :w - x]
        yield m, roi


@pytest.mark.parametrize("gamma", [1.3, 1.6, 2.0])
def test_a_banner_in_a_dark_picture_is_read(reader, gamma):
    n = 0
    for m, roi in _banners():
        sep, res = reader.read(_dark(roi, gamma), *m["frame"], dim=True)
        assert sep is not None and res.best[0] == m["map_id"], m["map_id"]
        n += 1
    assert n >= 10


def test_the_faint_line_is_looked_for_only_when_asked(reader):
    """Well into a round the worker does not ask (``dim=not mid``): a line of the game world is no banner."""
    m, roi = next(_banners())
    assert reader.read(_dark(roi, 2.0), *m["frame"]) == (None, None)


def test_a_faint_line_without_a_map_name_is_no_banner(reader):
    for text in ("", "ACCOUNT", "PRESTIGE REWARDS"):
        roi = np.zeros((676, 2752, 3), np.uint8)
        cv2.line(roi, (560, 560), (1300, 560), (60, 60, 60), 3)
        cv2.putText(roi, text, (560, 535), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 4)
        assert detector.dim_separator(roi, 3440, 1440) is not None
        assert reader.read(roi, 3440, 1440, dim=True) == (None, None), text


def _menu_1080():
    crop = cv2.imread(os.path.join(DATA, "loadouts", "real_menu_1080.webp"))
    frame = np.zeros((1080, 1152, 3), np.uint8)
    frame[150:150 + crop.shape[0], 150:150 + crop.shape[1]] = crop
    return frame


def _slots(board):
    return [(r.own, r.perks, r.item, r.addons, r.offering) for r in board.rows]


@pytest.mark.parametrize("gamma", [1.6, 2.2])
def test_a_dark_pause_menu_is_read_like_a_bright_one(monkeypatch, gamma):
    menu = _menu_1080()
    dark = _dark(menu, gamma)
    kept = dark.copy()
    assert _slots(loadouts.Reader().read(dark)) == _slots(loadouts.Reader().read(menu))
    assert (dark == kept).all()                       # the look itself is not changed: others read it as well
    monkeypatch.setattr(loadouts, "_lift_dim", lambda frame: frame)       # as before: nothing
    assert loadouts.Reader().read(dark) is None


def test_a_usual_menu_is_not_touched():
    seen = 0
    for path in glob.glob(os.path.join(DATA, "loadouts", "*menu*")):
        frame = cv2.imread(path)
        assert loadouts._lift_dim(frame) is frame, os.path.basename(path)
        seen += 1
    assert seen >= 15


def test_black_pixels_and_an_all_black_picture_do_not_count():
    frame = np.full((400, 600, 3), 26, np.uint8)
    frame[:, :350] = 0                                # bars, own windows blacked out
    assert 1.2 < loadouts._dim_gamma(frame) < 1.35
    assert loadouts._dim_gamma(np.zeros((400, 600, 3), np.uint8)) == 1.0
    assert loadouts._dim_gamma(np.full((400, 600, 3), 2, np.uint8)) == 1.0      # too dark: left alone
