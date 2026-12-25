"""Ultrawide: result screen, lobby and menus use the full window width, a trial only 16:9."""
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout.detector import _right_region, fills_bars  # noqa: E402

W, H, VX = 3440, 1440, 440          # the user's monitor; 16:9 picture from x=440 to x=3000


def trial_frame(scene=60):
    """16:9 picture with black bars left and right."""
    f = np.zeros((H, W, 3), np.uint8)
    f[:, VX:W - VX] = scene
    return f


def menu_frame(scene=60):
    return np.full((H, W, 3), scene, np.uint8)


def test_trial_bars_are_not_picture():
    assert not fills_bars(trial_frame())


def test_trial_with_fps_counter_notification_and_overlay_is_not_picture():
    f = trial_frame()
    f[0:60, 0:200] = 200                         # FPS counter top left
    f[1200:1420, W - 440:W] = 180                # notification bottom right (whole bar width)
    f[300:700, W - 400:W - 40] = 120             # even a big popup in the right bar
    f[17:650, 17:423] = 150                      # our own map overlay (if not masked)
    assert not fills_bars(f)


def test_result_screen_and_menus_fill_the_bars():
    assert fills_bars(menu_frame())
    assert fills_bars(menu_frame(scene=14))      # dark lobby / fog still counts


def test_overlay_masked_in_left_bar_still_full_width():
    f = menu_frame()
    f[17:800, 17:423] = 0                        # worker blacks out our overlay before looking
    assert fills_bars(f)


def test_no_bars_on_16_9():
    assert not fills_bars(np.full((1440, 2560, 3), 60, np.uint8))


def test_region_reaches_window_edge_only_on_full_width_screens():
    f = menu_frame()
    part = _right_region(f, 0.78, 0.86, 0.99)
    full = _right_region(f, 0.78, 0.86, 0.99, full_width=True)
    # 16:9 region ends at the right edge of the 16:9 picture (+1 %), before the black bar
    assert part.shape[1] == int(VX + 1.01 * 2560) - int(VX + 0.78 * 2560)
    # full width: up to the window edge, covering the CONTINUE button at x≈3150..3290
    x_start = min(int(VX + 0.78 * 2560), int(W - 0.22 * 2560))
    assert full.shape[1] == W - x_start and x_start <= 3150
    cur = _right_region(f, 0.62, 0.0, 0.12, full_width=True)
    assert W - cur.shape[1] <= 2795                              # currency counters from x≈2795


def test_our_big_overlay_in_the_left_bar_does_not_hide_a_full_width_screen():
    f = menu_frame()
    f[17:1000, 17:423] = 0                       # a tall map (keep-in-bar off) blacked out before looking
    assert not fills_bars(f)                     # without knowing it, the left bar looks empty …
    assert fills_bars(f, ignore=(17, 17, 423, 1000))   # … its area simply does not count
    t = trial_frame()
    t[17:1000, 17:423] = 0
    assert not fills_bars(t, ignore=(17, 17, 423, 1000))   # trial: the other bar is black too


def test_the_black_after_a_full_width_screen_still_counts_as_wide():
    """1.57.204: result screen -> black -> loading screen -> lobby; the map must not come back in between."""
    from fogscout.detector import OutOfMatchWatcher
    w = OutOfMatchWatcher.__new__(OutOfMatchWatcher)
    w._thumb = None
    w._continue_fit = lambda img, h: (None, "")
    w._currency = lambda img, h: (0, 0, "")
    black = np.zeros((H, W, 3), np.uint8)
    assert not w.observe(black).wide                         # a dark moment of a trial is no such screen
    assert w.observe(menu_frame()).wide and w.observe(black).wide and w.observe(black).wide
    assert not w.observe(trial_frame()).wide and not w.observe(black).wide


def test_no_currency_ocr_in_a_trial_on_ultrawide():
    from fogscout.detector import OutOfMatchWatcher, has_bars
    calls = []
    w = OutOfMatchWatcher.__new__(OutOfMatchWatcher)
    w._thumb = None
    w._continue_fit = lambda img, h: (None, "")
    w._currency = lambda img, h: calls.append(img.shape) or (0, 0, "")
    w.observe(trial_frame())
    assert calls == [] and has_bars(trial_frame())         # black bars: score events are not read
    w.observe(menu_frame())
    assert len(calls) == 1                                  # lobby/menus: counters are read
    w.observe(np.full((1440, 2560, 3), 60, np.uint8))
    assert len(calls) == 2                                  # 16:9 monitor: no bars to tell, always read


@pytest.mark.parametrize("H9", [720, 1080, 1440])
def test_numbers_of_an_fps_overlay_do_not_end_a_round_on_16_9(H9):
    """1.57.190 (review CORE-1, reproduced): two plain numbers top right in a real trial picture counted as the
    currency bar – "Lobby/Menü" in the middle of the match. The real bar with its bloodpoint drop still counts."""
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    from fogscout.detector import has_bars
    root = os.path.dirname(os.path.abspath(__file__))
    trial = cv2.imread(os.path.join(root, "data", "loadouts", "real_hud_red_locker.webp"))
    h, w = trial.shape[:2]
    x0 = (w - h * 16 // 9) // 2
    trial = cv2.resize(trial[:, x0:x0 + h * 16 // 9], (H9 * 16 // 9, H9))
    font = ImageFont.truetype(os.path.join(os.path.dirname(root), "fogscout", "fonts", "Inter-Medium.otf"), round(H9 / 55))
    im = Image.fromarray(trial[..., ::-1].copy())
    d = ImageDraw.Draw(im)
    for i, text in enumerate(("118", "104")):
        d.text((im.width - round(H9 / 8), round(H9 / 90) + i * round(H9 / 40)), text, font=font, fill="white")
    look = _watcher()
    ob = look.observe(np.asarray(im)[..., ::-1].copy())
    assert not has_bars(trial) and ob.reason is None and not (ob.currency_groups >= 2 and ob.currency_icon)
    if H9 == 1440:
        assert ob.currency_groups >= 2                          # the numbers were read – the drop decides
    bar = cv2.imread(os.path.join(root, "data", "lobby", "currency_killer.png"))
    bar = cv2.resize(bar, None, fx=H9 / 837, fy=H9 / 837, interpolation=cv2.INTER_AREA)
    lobby = np.full((H9, H9 * 16 // 9, 3), 60, np.uint8)
    lobby[:bar.shape[0], -min(bar.shape[1], lobby.shape[1]):] = bar[:, -lobby.shape[1]:]
    assert look.observe(lobby).reason == "Lobby/Menü"


@pytest.mark.parametrize("H9", [720, 1080, 1440])
def test_a_foreign_continue_is_no_proof_on_16_9_without_the_currency_bar(H9):
    """1.57.204 (deep review STAB-04, reproduced): a notification's "Continue" bottom right in a trial ended the round
    at the first look. With the currency bar (every real result screen has it) one look is still enough."""
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    root = os.path.dirname(os.path.abspath(__file__))
    trial = cv2.imread(os.path.join(root, "data", "loadouts", "real_hud_red_locker.webp"))
    h, w = trial.shape[:2]
    x0 = (w - h * 16 // 9) // 2
    trial = cv2.resize(trial[:, x0:x0 + h * 16 // 9], (H9 * 16 // 9, H9))
    font = ImageFont.truetype(os.path.join(os.path.dirname(root), "fogscout", "fonts", "Inter-Medium.otf"), round(H9 / 45))
    im = Image.fromarray(trial[..., ::-1].copy())
    d = ImageDraw.Draw(im)
    d.rectangle((round(0.79 * im.width), round(0.87 * H9), im.width - 1, round(0.985 * H9)), fill=(32, 32, 32))
    d.text((round(0.85 * im.width), round(0.915 * H9)), "Continue", font=font, fill="white")
    shot = np.asarray(im)[..., ::-1].copy()
    look = _watcher()
    ob = look.observe(shot)
    assert (ob.reason, ob.sure, ob.alone) == ("Ergebnisbildschirm", False, True)
    bar = cv2.imread(os.path.join(root, "data", "lobby", "currency_killer.png"))
    bar = cv2.resize(bar, None, fx=H9 / 837, fy=H9 / 837, interpolation=cv2.INTER_AREA)
    shot[:bar.shape[0], -min(bar.shape[1], shot.shape[1]):] = bar[:, -shot.shape[1]:]
    ob = look.observe(shot)
    assert (ob.reason, ob.sure, ob.alone) == ("Ergebnisbildschirm", True, False)


# ------------------------------------------------------------------ loading screen vs. lying on the ground
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "end")


def _full(name):
    import cv2
    return cv2.resize(cv2.imread(os.path.join(DATA, name)), (W, H))


def _watcher():
    from fogscout.detector import OutOfMatchWatcher
    from fogscout.ocr import Recognizer
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return OutOfMatchWatcher(Recognizer(os.path.join(root, "models", "ch_PP-OCRv4_rec_infer.onnx")))


def test_real_loading_screen_counts():
    from fogscout.detector import has_loading_bar, is_dark
    f = _full("loading.jpg")                    # user screenshot: black, white logo, tip, filled bar
    assert has_loading_bar(f) and is_dark(f)
    w = _watcher()
    w.observe(f)
    ob = w.observe(f)                           # second look: still
    assert (ob.loading, ob.static, ob.dark, ob.reason) == (True, True, True, "Ladebildschirm")


def test_lying_on_the_ground_is_no_loading_screen():
    """Slugged (Ironworks of Misery, 1.31.2): a progress bar, the camera barely moves – but the game
    world is lit. Upper picture from a real match, bottom quarter with the loading bar."""
    from fogscout.detector import is_dark
    f = _full("loading.jpg")
    f[:int(0.72 * H)] = _full("spectate.jpg")[:int(0.72 * H)]
    assert not is_dark(f)
    w = _watcher()
    w.observe(f)
    ob = w.observe(f)
    assert ob.loading and ob.static and ob.reason is None
    assert not is_dark(_full("spectate.jpg"))


def _dark_share_frame(share):
    """Trial picture whose upper 70 % of the 16:9 viewport is near black on ``share`` of its columns."""
    f = trial_frame(scene=40)
    f[:, VX:VX + round(share * (W - 2 * VX))] = 3
    return f


def test_the_darkest_game_picture_measured_stays_clear_of_the_loading_screen_line():
    """Test review: the one dark game picture in tests/data (spectate.jpg) is bright, so no test held the margin
    of DARK_SHARE – lowered to 0.70, every test still passed. Measured (detector.DARK_SHARE): darkest game
    picture 0.75, loading screen 0.95. A game picture that dark must never count as a loading screen (the overlay
    would vanish mid-match); the black bars never count."""
    from fogscout.detector import is_dark
    assert not is_dark(_dark_share_frame(0.75))
    assert not is_dark(_dark_share_frame(0.80))
    assert is_dark(_dark_share_frame(0.95))
    assert not is_dark(trial_frame(scene=40))                  # black bars, lit picture


def test_the_dark_share_from_every_4th_pixel_is_the_whole_regions_share():
    """1.34.1 (review P7): is_dark reads every 4th pixel each way – on pictures of dark and lit areas, noise and
    fine stripes the share stays within 2 points of the full region's, and the real pictures keep their answer."""
    import cv2
    import numpy as np
    from fogscout import detector
    rng = np.random.default_rng(1341)
    for _ in range(40):
        frame = rng.integers(0, 40, (1440, 3440, 3), dtype=np.uint8)
        y, x = rng.integers(0, 1000), rng.integers(0, 3000)
        frame[y:y + rng.integers(50, 600), x:x + rng.integers(50, 1500)] = rng.integers(60, 255)
        if rng.random() < 0.5:
            frame[:, ::3] = 200                                       # thin bright stripes
        g = cv2.cvtColor(detector._region(frame, 0.0, 0.0, 1.0, 0.70), cv2.COLOR_BGR2GRAY)
        full = float((g < 12).mean())
        part = float((np.ascontiguousarray(g[::4, ::4]) < 12).mean())
        assert abs(full - part) <= 0.02
    for name, dark in (("loading.jpg", True), ("spectate.jpg", False)):
        img = cv2.resize(cv2.imread(os.path.join(DATA, name)), (3440, 1440))
        assert detector.is_dark(img) is dark


def test_every_own_window_is_left_out_of_the_bar_share():
    """1.57.61 (user's lobby: map card left, system/today/music cards over most of the right bar – all blacked out):
    with only the map's box left out, the right bar looked dark and the lobby was no full-width screen. A list of
    boxes leaves every own window out; a trial with the same cards stays a trial."""
    cards = [(0, 520, 440, 1150), (3050, 260, 3440, 1220)]          # as measured in the lobby: map left, cards right
    lobby = menu_frame()
    trial = trial_frame()
    for x0, y0, x1, y1 in cards:
        lobby[y0:y1, x0:x1] = 0
        trial[y0:y1, x0:x1] = 0
    assert not fills_bars(lobby, cards[0])                    # the old way: right bar mostly black
    assert fills_bars(lobby, cards)
    assert not fills_bars(trial, cards)
    assert fills_bars(menu_frame(), [])                       # an empty list: nothing left out


@pytest.mark.parametrize("name", ["result_heading_escaped.webp", "result_heading_killer.webp"])
@pytest.mark.parametrize("size", [(1280, 720), (1600, 900), (1920, 1080), (1920, 1200), (2560, 1440), (3840, 2160),
                                  (2560, 1080), (3440, 1440), (5120, 1440), (1718, 1360), (1024, 768)])
def test_the_result_heading_is_seen_in_every_window_shape(name, size):
    """1.57.204 (user: "Beachte noch verschiedene Bildschirmgrössen"): "MATCH RESULT" over the red result (two of the
    user's rounds) at the left edge of the 16:9 picture or of the window – by its shape, so in every game language."""
    from fogscout.detector import result_heading, viewport
    w, h = size
    unit = min(h, w * 9 / 16)
    cut = cv2.imread(os.path.join(os.path.dirname(__file__), "data", "end", name))
    cut = cv2.resize(cut, None, fx=unit / 1440, fy=unit / 1440,
                     interpolation=cv2.INTER_AREA if unit < 1440 else cv2.INTER_CUBIC)
    for left, up in {(0, 0), (int(viewport(w, h)[0]), int((h - unit) / 2))}:
        y = up + int(60 * unit / 1440)
        frame = np.zeros((h, w, 3), np.uint8)
        frame[y:y + cut.shape[0], left:left + cut.shape[1]] = cut
        assert result_heading(frame), (size, left)
        grey = cv2.cvtColor(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        assert not result_heading(grey)                                  # no red line: any other text
        below = frame.copy()
        below[:y + int(115 * unit / 1440)] = 0
        assert not result_heading(below)                                 # red letters alone, nothing above them


def test_no_result_heading_in_a_trial_or_a_red_corner():
    from fogscout.detector import result_heading
    for frame in (trial_frame(), menu_frame()):
        assert not result_heading(frame)
    red = np.zeros((1080, 1920, 3), np.uint8)
    red[:300, :600] = (10, 10, 230)                                      # blood at the edge of a hurt survivor's view
    assert not result_heading(red)


# ------------------------------------------------------------------ no picture makes the round-end look raise
RED = (0, 0, 230)                               # BGR: the pure red of the result below the heading
SHAPES = ((1280, 720), (1920, 1080),            # 16:9
          (1720, 720), (3440, 1440),            # ultrawide: a trial shows black bars left and right
          (1024, 768), (859, 680))              # narrower than 16:9: the bars are above and below


def _heading_boxes(frame):
    """Where ``result_heading`` looks, as views of ``frame`` – first at the left edge of the 16:9 picture, then at the
    window's (one and the same place in a 16:9 window) – and the height of the 16:9 picture they are measured in."""
    from fogscout.detector import HEADING_BOX, viewport
    h, w = frame.shape[:2]
    vx, vw = viewport(w, h)
    unit = vw * 9 / 16
    x0, y0, x1, y1 = (int(v * unit) for v in HEADING_BOX)
    places = dict.fromkeys(((int(vx), int((h - unit) / 2)), (0, 0)))
    return [frame[up + y0:up + y1, left + x0:left + x1] for left, up in places], unit


@pytest.mark.parametrize("size", [(1280, 720), (1920, 1080), (2560, 1440),          # 16:9
                                  (2560, 1080), (3440, 1440), (5120, 1440),         # ultrawide
                                  (1718, 1360), (1024, 768)])                        # narrower than 16:9
def test_red_from_the_first_row_of_the_heading_box_is_no_heading_and_no_error(size):
    """1.57.209 (tracebacks of a measuring run over recordings; reproduced with this picture): a line of red letters
    whose first row is the first row of the box the heading is looked for in has nothing above it – the cut for the
    light line was empty, cv2.inRange raised ("!_src.empty()") and the round-end look of that second was lost. It is
    what it is: no heading – in both places the heading can stand, and one or more rows further down as before."""
    from fogscout.detector import result_heading
    w, h = size
    places = len(_heading_boxes(np.zeros((h, w, 3), np.uint8))[0])
    assert places == (1 if w * 9 == h * 16 else 2)
    for place in range(places):
        for row in (0, 1, 2, 10):                                        # the red line's first row inside the box
            frame = np.zeros((h, w, 3), np.uint8)
            boxes, unit = _heading_boxes(frame)
            boxes[place][row:row + int(0.025 * unit), 40:40 + int(0.2 * unit)] = RED
            assert result_heading(frame) is False, (size, place, row)


def test_red_in_the_first_row_at_one_place_does_not_hide_the_heading_at_the_other():
    """… and the look still goes on to the second place: in a 32:9 window the result screen has its heading at the
    window's edge while something red stands in the first row of the box at the 16:9 picture's edge, which is looked
    at first (the user's heading as in the test of the window shapes above)."""
    from fogscout.detector import result_heading
    frame = np.zeros((1440, 5120, 3), np.uint8)
    cut = cv2.imread(os.path.join(DATA, "result_heading_escaped.webp"))
    frame[60:60 + cut.shape[0], :cut.shape[1]] = cut
    assert result_heading(frame)
    boxes, unit = _heading_boxes(frame)
    boxes[0][:int(0.025 * unit), 40:40 + int(0.2 * unit)] = RED
    assert result_heading(frame)


def test_the_round_end_look_is_not_lost_to_red_in_the_first_row_of_the_heading_box():
    """… so the whole look comes back with what it saw – here a trial on the user's ultrawide window, with nothing
    else on it: no heading, no reason, black bars."""
    from fogscout.detector import OutOfMatchWatcher
    w = OutOfMatchWatcher.__new__(OutOfMatchWatcher)
    w._thumb = None
    w._continue_fit = lambda img, h: (None, "")
    w._currency = lambda img, h: (0, 0, "")
    frame = trial_frame()
    boxes, unit = _heading_boxes(frame)
    boxes[0][:int(0.025 * unit), 40:40 + int(0.2 * unit)] = RED
    ob = w.observe(frame)
    assert (ob.heading, ob.reason, bool(ob.full_width)) == (False, None, False)


def test_a_picture_of_a_few_pixels_has_no_heading():
    """1.57.209: under 8 pixels wide or 5 high the box itself is empty – cv2.inRange raised on that as well. (No DBD
    window is that small, the detection only looks at windows above 100×100; a picture file can be.)"""
    from fogscout.detector import result_heading
    for w, h in [(w, h) for w in range(1, 13) for h in range(1, 13)] + [(7, 400), (400, 4), (3440, 4), (4, 1440)]:
        for colour in (0, 255, RED):
            frame = np.zeros((h, w, 3), np.uint8)
            frame[:] = colour
            assert result_heading(frame) is False, (w, h, colour)


def _stamp(view, patch, x, y):
    """``patch`` into ``view`` at x, y – cut off where it leaves the view (half a word outside a search field)."""
    H, W = view.shape[:2]
    h, w = patch.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        view[y0:y1, x0:x1] = patch[y0 - y:y1 - y, x0 - x:x1 - x]


def _word(text, high, colour=(255, 255, 255)):
    """``text`` as a small picture, its capitals about ``high`` pixels high (OpenCV's own font: no file needed)."""
    scale, thick = max(0.1, high / 22), max(1, round(high / 12))
    (w, h), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thick)
    img = np.zeros((h + base + 2, w + 2, 3), np.uint8)
    cv2.putText(img, text, (1, h + 1), cv2.FONT_HERSHEY_SIMPLEX, scale, colour, thick, cv2.LINE_AA)
    return img


def _at_edge(rng, room, size):
    """Where something ``size`` long starts in a field ``room`` long: in its first or last row, one off it, half
    outside it – or anywhere."""
    spots = (0, 0, 1, -(size // 2), 1 - size, room - size, room - size - 1, room - size // 2, room - 1)
    return int(spots[rng.integers(len(spots))]) if rng.random() < 0.7 else int(rng.integers(-size, room + 1))


def _random_look(rng):
    """One synthetic picture, the ``ignore`` to look at it with, and whether a red line was put into the first row of
    a heading box. Red and light areas stand on purpose at the edges of what the looks cut out: the heading's box,
    the button's corner, the currency strip, the loading bar's field, the side bars."""
    from fogscout.detector import _region, viewport
    w, h = SHAPES[rng.integers(len(SHAPES))]
    vx, vw = viewport(w, h)
    frame = np.zeros((h, w, 3), np.uint8)
    kind = rng.integers(7)
    if kind == 1:
        frame[:] = int(rng.integers(256))
    elif kind in (2, 3):                                               # a dark scene / noise of every colour
        cell = 8 if kind == 2 or w > 1280 else int(rng.choice((1, 2, 8)))
        small = rng.integers(0, 40 if kind == 2 else 256, (h // cell + 1, w // cell + 1, 3), dtype=np.uint8)
        frame = np.repeat(np.repeat(small, cell, 0), cell, 1)[:h, :w].copy()
    elif kind == 4:
        frame[:] = RED if rng.random() < 0.5 else 255
    elif kind > 4:                                                     # a trial: the 16:9 picture between black bars
        up = int((h - vw * 9 / 16) / 2)
        frame[up:h - up, int(vx):int(vx + vw)] = int(rng.integers(20, 200))
    if rng.random() < 0.4 and vx >= 1:                                 # menus and the result fill the side bars
        frame[:, :int(vx)] = frame[:, int(vx + vw):] = int(rng.integers(5, 220))
    first_row = False
    boxes, unit = _heading_boxes(frame)
    for box in boxes:                                                  # ---- the heading's box
        if rng.random() < 0.25:
            continue
        bh, bw = box.shape[:2]
        if rng.random() < 0.1:
            box[:] = rng.integers(0, 256, box.shape, dtype=np.uint8)
        for _ in range(int(rng.choice((1, 1, 1, 2)))):
            high = max(1, int(rng.choice((0.012, 0.018, 0.025, 0.034, 0.045, 0.1)) * unit))
            wide = max(1, int(rng.choice((0.02, 0.1, 0.25, 0.6)) * unit))
            x, y = _at_edge(rng, bw, wide), _at_edge(rng, bh, high)
            _stamp(box, np.full((high, wide, 3), RED, np.uint8), x, y)
            first_row = first_row or (y <= 0 < y + high and x < bw and x + wide > 0)
            if rng.random() < 0.6:                                     # a light line above it, as the real heading has
                line = _word(str(rng.choice(("MATCH RESULT", "IIIIII", "ERGEBNIS", "O"))), max(3, int(0.6 * high)),
                             (int(rng.integers(100, 256)),) * 3)
                _stamp(box, line, x + int(rng.choice((0, 0, -3, high))),
                       y - int(rng.choice((0, 1, 0.3 * high, high))) - line.shape[0])
    for full in (False, True):
        if rng.random() < 0.25:                                        # ---- CONTINUE bottom right
            corner = _right_region(frame, 0.78, 0.86, 0.99, full)
            text = _word(str(rng.choice(("CONTINUE", "FORTFAHREN", "QUIT", "IIIII"))),
                         max(2, int(rng.choice((0.004, 0.008, 0.02, 0.034, 0.05)) * h)))
            _stamp(corner, text, _at_edge(rng, corner.shape[1], text.shape[1]), _at_edge(rng, corner.shape[0], text.shape[0]))
        if rng.random() < 0.25:                                        # ---- the currency strip top right
            strip = _right_region(frame, 0.62, 0.0, 0.12, full)
            high = max(2, int(rng.choice((0.005, 0.012, 0.022, 0.038, 0.05)) * h))
            x, y = _at_edge(rng, strip.shape[1], 6 * high), _at_edge(rng, strip.shape[0], high)
            for number in rng.choice(("1 381", "11 340", "662 887", "118", "7"), int(rng.integers(1, 4))):
                if rng.random() < 0.7:                                 # the drop, the shard or the auric cell left of it
                    icon = np.zeros((high, high, 3), np.uint8)
                    cv2.circle(icon, (high // 2, high // 2), high // 2,
                               ((20, 20, 230), (220, 60, 150), (40, 180, 240))[rng.integers(3)], -1)
                    _stamp(strip, icon, x, y)
                text = _word(str(number), high)
                _stamp(strip, text, x + int(1.3 * high), y)
                x += int(1.3 * high) + text.shape[1] + int(rng.choice((0.5, 1.5, 3)) * high)
    if rng.random() < 0.5:                                             # ---- the loading bar
        field = _region(frame, 0.15, 0.75, 0.85, 1.0)
        high, wide = max(1, int(rng.choice((0.002, 0.006, 0.01, 0.03)) * h)), int(rng.choice((0.1, 0.3, 0.5, 0.9)) * field.shape[1])
        _stamp(field, np.full((high, wide, 3), int(rng.integers(60, 256)), np.uint8),
               _at_edge(rng, field.shape[1], wide), _at_edge(rng, field.shape[0], high))
        if rng.random() < 0.5:
            _region(frame, 0.0, 0.0, 1.0, 0.70)[:] = int(rng.integers(0, 12))          # black above it
    box = [(int(rng.integers(-50, w)), int(rng.integers(-50, h)), int(rng.integers(0, w + 50)), int(rng.integers(0, h + 50)))
           for _ in range(2)]                                          # ---- our own windows, blacked out before the look
    return frame, (None, (), box[0], box, [(0, 0, int(vx), h), None])[rng.integers(5)], first_row


def test_no_synthetic_picture_makes_the_round_end_look_raise():
    """1.57.209: the look at the result's heading raised on red in the first row of its box (above). Pictures made of
    flat areas, noise, text, red and light bars – placed on purpose at the edges of what the looks cut out – go
    through the whole look in windows with bars at the sides, above and below, and without any: nothing raises.
    A fixed seed (the same pictures in every run), no time limit."""
    from fogscout.detector import EndObservation
    rng = np.random.default_rng(1057209)
    look = _watcher()
    read, probs = [], look.rec.probs

    def counted(crop):
        read.append(crop.shape)
        return probs(crop)
    look.rec.probs = counted
    seen, first_rows = [], 0
    for i in range(200):
        frame, ignore, first_row = _random_look(rng)
        first_rows += first_row
        for _ in range(2 if i % 4 == 0 else 1):                        # twice: a still picture, as a loading screen is
            try:
                seen.append(look.observe(frame, ignore))
            except Exception as e:
                raise AssertionError(f"picture {i} ({frame.shape[1]}×{frame.shape[0]}) made the look raise") from e
    assert len(seen) == 250 and all(isinstance(ob, EndObservation) for ob in seen)
    # the pictures do reach the looks: red in the first row of the heading's box, text for the OCR, each kind of screen
    assert first_rows >= 20 and len(read) >= 30
    assert any(ob.heading for ob in seen) and any(ob.full_width for ob in seen) and any(ob.loading for ob in seen)
