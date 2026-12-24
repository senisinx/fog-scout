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
