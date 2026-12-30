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


def _screen(text):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(os.path.join(ROOT, "fogscout", "fonts", "Inter-Bold.otf"), 58)
    img = Image.new("RGB", (2752, 676))
    ImageDraw.Draw(img).text((560, 470), text, font=font, fill=(255, 255, 255))
    roi = np.array(img)[:, :, ::-1].copy()
    cv2.line(roi, (560, 560), (1300, 560), (60, 60, 60), 3)
    return roi


def test_a_faint_line_without_a_map_name_is_no_banner(reader):
    """Codex review: "GAME" and "THE GAME" over a faint line in a menu fitted the map The Game at once."""
    for text in ("", "ACCOUNT", "PRESTIGE REWARDS", "GAME", "THE GAME"):
        roi = _screen(text)
        assert detector.dim_separator(roi, 3440, 1440) is not None
        assert reader.read(roi, 3440, 1440, dim=True) == (None, None), text


def test_one_look_at_a_faint_line_decides_nothing(reader):
    m, roi = next(_banners())
    for img, looks in ((roi, 1), (_dark(roi, 2.0), 2)):
        acc = detector.Accumulator()
        got = [acc.add(reader.read(img, *m["frame"], dim=True)[1]) for _ in range(looks)]
        assert got[:-1] == [None] * (looks - 1) and got[-1].map_id == m["map_id"]


def test_the_faint_line_costs_no_second_grey_picture_and_no_other_model(reader, monkeypatch):
    m, roi = next(_banners())
    n, only = [], []
    ridge, read = detector._ridge, reader._read_lines
    monkeypatch.setattr(detector, "_ridge", lambda g, k=3: n.append(1) or ridge(g, k))
    monkeypatch.setattr(reader, "_read_lines", lambda lines, views: only.extend(v.model == detector.MAIN for v in views) or read(lines, views))
    assert reader.read(_dark(roi, 2.0), *m["frame"], dim=True)[1].best[0] == m["map_id"]
    assert len(n) == 1 and only and all(only)


@pytest.mark.parametrize("gamma", [1.6, 2.0])
def test_the_quit_of_a_dark_ultrawide_menu_is_found_without_ending_the_round(gamma):
    """Codex review: with a controller (no pointer) the pause menu is known by "QUIT" – in a dark picture the bars
    count as black, and the look stopped at the edge of the 16:9 picture."""
    pytest.importorskip("onnxruntime")
    from fogscout.ocr import Recognizer
    menu = cv2.imread(os.path.join(DATA, "loadouts", "menu_3440_survivor.jpg"))       # its own grey "QUIT"
    watcher = detector.OutOfMatchWatcher(Recognizer(os.path.join(ROOT, "models", "ch_PP-OCRv4_rec_infer.onnx")))
    dark = _dark(menu, gamma)
    lift = loadouts.dim_gamma(dark)
    assert lift > 1.0
    ob = watcher.observe(dark)
    assert not ob.full_width and "QUIT" not in (ob.continue_text or "") and ob.reason is None
    assert watcher.dark_menu_quit(dark, lift)
    gone = dark.copy()
    h, w = gone.shape[:2]
    gone[int(.86 * h):, int(.8 * w):] = gone[int(.5 * h), int(.9 * w)]
    assert not watcher.dark_menu_quit(gone, lift)
    assert not watcher.dark_menu_quit(dark[:, :int(h * 16 / 9)], lift)    # a 16:9 window: observe reads the corner itself


def test_the_anchor_does_not_let_a_refused_short_name_in(reader, monkeypatch):
    """Codex review, second round: refused at the faint line, "GAME" was read again at a letterboxed picture's anchor."""
    roi = _screen("GAME")
    sep = detector.dim_separator(roi, 3440, 1440)
    monkeypatch.setattr(detector, "anchored_separator", lambda *a: sep)
    assert reader.read(roi, 3440, 1440, letterboxed=True, bars=(1, 1), dim=True) == (None, None)
    assert reader.read(roi, 3440, 1440, letterboxed=True, bars=(1, 1))[1] is not None         # as before without dim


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


def test_a_bright_menu_in_dark_surroundings_is_still_read():
    """Codex review: nearly black all around, the menu itself as usual – lifted it lost its colours and was unread."""
    menu = cv2.imread(os.path.join(DATA, "loadouts", "menu_3440_survivor.jpg"))
    h, w = menu.shape[:2]
    around = np.full_like(menu, 4)
    part = np.s_[:int(.8 * h), int(.1 * w):int(.6 * w)]       # all of the rows, up to the offering
    around[part] = menu[part]
    assert loadouts.dim_gamma(around) > 1.5
    board = loadouts.Reader().read(around)
    assert board is not None and _slots(board) == _slots(loadouts.Reader().read(menu))


@pytest.mark.parametrize("perks,counts", [((None, "Leader", None, None), False), (("Head On", "Leader", None, None), True)])
def test_one_perk_in_a_dark_picture_is_no_menu(monkeypatch, perks, counts):
    row = loadouts.Row(perks=perks)
    board = loadouts.Board(rows=(row,), size=37.0, pitch=42.0)
    dark = np.full((720, 1280, 3), 5, np.uint8)
    reader = loadouts.Reader()
    before = dict(vars(reader), last="")

    def search(self, frame, text):
        if frame is not dark:
            return None
        self._known, self._grid = 99, "wrong"
        return board
    monkeypatch.setattr(loadouts.Reader, "_search", search)
    assert (reader.read(dark) is board) == counts
    if not counts:                                      # its size and grid are not remembered either
        assert not hasattr(reader, "_grid") or reader._grid == before.get("_grid")
        assert reader.read(dark) is None and getattr(reader, "_known", None) != 99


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
    assert 1.2 < loadouts.dim_gamma(frame) < 1.35
    assert loadouts.dim_gamma(np.zeros((400, 600, 3), np.uint8)) == 1.0
    assert loadouts.dim_gamma(np.full((400, 600, 3), 2, np.uint8)) == 1.0      # too dark: left alone
