"""Score event tracker, step 1 (1.57.52): full-size pictures of the top right of the 16:9 picture to tune on."""
import os
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from fogscout import worker


def _frame_with_events(w=3440, h=1440, words=True, points=True, in_bar=False):
    frame = np.zeros((h, w, 3), np.uint8)
    vw = h * 16 // 9
    vx = (w - vw) // 2
    x = (w - 60) if in_bar else vx + int(0.84 * vw)     # in_bar: the right black bar (FPS counters live there)
    for i, word in enumerate(("CHASED", "PROTECTION", "BOLD")):
        y = int((0.12 + 0.07 * i) * h)
        if words:
            cv2.putText(frame, word, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 3)
        if points:
            cv2.putText(frame, "+209", (x + 150, y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (30, 30, 230), 2)
    return frame


def test_the_score_box_is_cut_from_the_16_9_picture_never_the_black_bars():
    part = worker.score_part(np.zeros((1440, 3440, 3), np.uint8))
    x0, y0, x1, y1 = worker.SCORE_BOX
    assert part.shape[:2] == (int(y1 * 1440) - int(y0 * 1440), int(x1 * 2560) - int(x0 * 2560))
    assert worker.score_part(None) is None
    assert not worker.score_shown(worker.score_part(_frame_with_events(in_bar=True)))


def test_score_events_are_seen_only_with_white_words_and_red_points():
    assert worker.score_shown(worker.score_part(_frame_with_events()))
    assert worker.score_shown(worker.score_part(_frame_with_events(w=2560)))           # 16:9 window, no bars
    assert not worker.score_shown(worker.score_part(_frame_with_events(points=False)))
    assert not worker.score_shown(worker.score_part(_frame_with_events(words=False)))
    assert not worker.score_shown(worker.score_part(np.zeros((1440, 3440, 3), np.uint8)))


def test_score_pictures_go_to_debug_score_full_size_and_only_the_newest_are_kept(tmp_path, monkeypatch):
    clock = iter(range(10_000))
    monkeypatch.setattr(worker.time, "strftime", lambda fmt, *a: f"20261125-{next(clock):06d}")   # one name each
    stub = SimpleNamespace(data_dir=str(tmp_path), _last_score_save=0.0)
    worker.DetectionWorker._save_score_look(stub, np.zeros((1440, 3440, 3), np.uint8), 5.0)
    assert not (tmp_path / "debug" / "score").exists() and stub._last_score_save == 0.0    # nothing shown: nothing kept
    frame = _frame_with_events()
    for i in range(worker.SCORE_KEPT + 3):
        worker.DetectionWorker._save_score_look(stub, frame, 10.0 + i)
    d = tmp_path / "debug" / "score"
    files = sorted(os.listdir(d))
    assert len(files) == worker.SCORE_KEPT and all(f.endswith("-score.webp") for f in files)
    assert np.array_equal(cv2.imread(str(d / files[-1])), worker.score_part(frame))       # lossless, full size
    assert stub._last_score_save == 10.0 + worker.SCORE_KEPT + 2


def test_the_recording_tool_cuts_each_new_sight_once(tmp_path):
    """tools/score_frames.py: the same box and test on the user's own recordings – each new sight once."""
    import subprocess
    import sys
    import pytest
    from fogscout.obsrec import ffmpeg_exe
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
    import score_frames
    ffmpeg = ffmpeg_exe()
    if not ffmpeg:
        pytest.skip("imageio-ffmpeg 0.6.0 missing")
    w, h = 1720, 720
    plain = np.zeros((h, w, 3), np.uint8)
    seen = cv2.resize(_frame_with_events(), (w, h), interpolation=cv2.INTER_AREA)
    shown = [plain, seen, seen, plain, seen]                     # one second each: two separate sights
    video = tmp_path / "Runde 1.mkv"
    proc = subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", f"{w}x{h}", "-r", "4", "-i", "-", "-c:v", "libx264", "-crf", "12",
                             "-pix_fmt", "yuv444p", str(video)], stdin=subprocess.PIPE)
    for pic in shown:
        for _ in range(4):
            proc.stdin.write(pic.tobytes())
    proc.stdin.close()
    assert proc.wait(timeout=60) == 0
    assert score_frames.crop_box(3440, 1440)[:2] == worker.score_part(np.zeros((1440, 3440, 3), np.uint8)).shape[1::-1]
    looks, saved = score_frames.scan(str(video), str(tmp_path / "out"), 4.0, ffmpeg)
    assert (looks, saved) == (20, 2)
    files = sorted(os.listdir(tmp_path / "out" / "Runde_1"))
    assert files == ["000m001.00s.webp", "000m004.00s.webp"]


# --- step 2 (1.57.53): rows found and read (fogscout.scoreevents) ---------------------------------------------------

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCORE_DATA = os.path.join(ROOT, "tests", "data", "score")
# corners cut from own recordings (3440×1440, so the box is 973×634), all but the events blacked out. 1.57.65: cut
# again straight (tools/score_frames.crop_box) – the pictures until 1.57.64 were sheared like the whole corpus
SCORE_PICTURES = {      # name (folded), points, MAX, category from the icon (1.57.54)
    "killer-three-rows.webp": [("CHASE", 115, False, "hunter"), ("HIT", 300, False, "brutality"),
                               ("LETHALBLINK", 250, False, "deviousness")],
    "survivor-two-rows.webp": [("REPAIRS", 1521, False, "objective"), ("COOPACTION", 930, False, "objective")],
    "killer-max.webp": [("SACRIFICE", None, True, "sacrifice")],
}


def _recognizer():
    pytest.importorskip("onnxruntime")
    from fogscout.ocr import Recognizer
    return Recognizer(os.path.join(ROOT, "models", "ch_PP-OCRv4_rec_infer.onnx"))


def _read(rec, part):
    from fogscout import scoreevents
    from fogscout.textnorm import fold
    return [(fold(r.name), r.points, r.capped, r.category) for r in scoreevents.read_rows(rec, part)]


def test_score_events_are_read_from_own_recordings_name_points_max_and_category():
    """Name and points of each row, top to bottom; "+" is never read as a digit (+375, not +4375 or +775); the
    category from the icon beside it."""
    rec = _recognizer()
    for name, want in SCORE_PICTURES.items():
        part = cv2.imread(os.path.join(SCORE_DATA, name))
        assert part.shape[:2] == (634, 973), name
        assert _read(rec, part) == want, name


def test_score_events_are_read_in_smaller_pictures_too():
    """1080p and 720p: the lengths scale with the height of the box."""
    rec = _recognizer()
    for name, want in SCORE_PICTURES.items():
        part = cv2.imread(os.path.join(SCORE_DATA, name))
        for scale in (0.75, 0.5):
            small = cv2.resize(part, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
            assert _read(rec, small) == want, (name, scale)


def test_no_rows_without_white_words_and_red_points():
    from fogscout import scoreevents
    assert scoreevents.find_rows(None) == []
    assert scoreevents.find_rows(np.zeros((634, 973, 3), np.uint8)) == []
    words = np.zeros((634, 973, 3), np.uint8)
    cv2.putText(words, "CHASED", (500, 120), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 3)
    assert scoreevents.find_rows(words) == []                        # a white word alone is no event
    streak = words.copy()
    cv2.line(streak, (420, 150), (640, 140), (20, 20, 230), 3)       # a red light streak below it is no points
    assert scoreevents.find_rows(streak) == []


def test_points_text_is_parsed_strictly():
    from fogscout import scoreevents
    assert scoreevents.parse_points("+250") == (250, False)
    assert scoreevents.parse_points("MAX") == (None, True)
    for text in ("+", "", "250", "+25x", "4250+", "MA"):
        assert scoreevents.parse_points(text) == (None, False), text


def test_the_reading_tool_reads_a_folder_and_writes_its_table(tmp_path, capsys):
    import csv
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import score_read
    table = tmp_path / "rows.csv"
    assert score_read.main([SCORE_DATA, "--csv", str(table), "--sheet", str(tmp_path / "check.png")]) == 0
    assert "3 Bilder, 6 Zeilen, davon lesbar (Name + Punkte/MAX): 6 (100 %)" in capsys.readouterr().out
    with open(table, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert sorted(r["punkte"] for r in rows) == ["", "115", "1521", "250", "300", "930"]
    assert (tmp_path / "check.png").exists()


# --- step 3 (1.57.54): the category from the icon ---------------------------------------------------------------------

def test_the_templates_are_eight_tiles_in_the_order_of_the_categories(tmp_path, monkeypatch):
    from fogscout import scoreevents
    temps = scoreevents.templates()
    assert temps.shape == (8, 26, 34) and scoreevents.CATEGORIES[:4] == scoreevents.KILLER
    assert np.allclose(np.linalg.norm(temps.reshape(8, -1), axis=1), 1.0)
    # written and read back: the same templates (up to the 8-bit steps), each still best for itself
    path = tmp_path / "icons.png"
    scoreevents.save_templates(str(path), temps)
    monkeypatch.setattr(scoreevents, "ICONS_FILE", str(path))
    monkeypatch.setattr(scoreevents, "_TEMPLATES", [])
    again = scoreevents.templates()
    assert (again.reshape(8, -1) * temps.reshape(8, -1)).sum(1).min() > 0.99
    for i, t in enumerate(temps):
        assert int(np.argmax(scoreevents.icon_scores(t, again))) == i


def test_an_icon_that_is_not_to_be_seen_or_not_clear_has_no_category():
    from fogscout import scoreevents
    part = cv2.imread(os.path.join(SCORE_DATA, "killer-max.webp"))
    row = scoreevents.find_rows(part)[0]
    assert scoreevents.icon_category(part, row)[0] == "sacrifice"
    x0, y0, x1, y1 = row.word
    off = scoreevents.Row(word=(part.shape[1] - (x1 - x0), y0, part.shape[1], y1))     # icon right of the box
    assert scoreevents.icon_cut(part, off) is None
    assert scoreevents.icon_category(part, off) == (None, 0.0, 0.0)
    blank = part.copy()
    blank[:, x1:] = 0                                                   # the ring gone: nothing to compare
    assert scoreevents.icon_category(blank, row)[0] is None


def test_the_template_tool_takes_only_seed_names_and_needs_every_category():
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import pytest
    import score_icons
    rows = score_icons.collect([SCORE_DATA], 0)
    assert sorted(c for _r, c, _f in rows) == ["brutality", "deviousness", "hunter", "objective",
                                               "sacrifice"]
    with pytest.raises(SystemExit, match="survival"):                    # the other survivors' categories missing here
        score_icons.make(rows)
    assert not set(score_icons.SEED_OF) & {"HEAL", "GOODSKILLCHECK", "GREATSKILLCHECK", "COOPACTION", "MEDKITHEAL"}


def test_a_debug_name_reads_the_clock_once_so_names_sort_in_time(monkeypatch):
    """1.57.54: seconds and milliseconds from two readings straddled a second (…-12:00:00-000 for 12:00:00.999 →
    12:00:01.000 – a name 1 s early); one reading gives the true order."""
    import time as real
    clock = iter([1795600000.999, 1795600001.0005, 1795600001.2])
    monkeypatch.setattr(worker.time, "time", lambda: next(clock))
    a, b = worker._stamp(), worker._stamp()
    assert a < b and a.endswith("-999") and b.endswith("-000")
    assert a[:15] == real.strftime("%Y%m%d-%H%M%S", real.localtime(1795600000.999))


# --- 1.57.55: the ring shows how full the category is -----------------------------------------------------------------

def _ring_picture(share, h=21, grey=(120, 120, 120)):
    """A row's name and its ring drawn as DBD does: grey all round, red from RING_START for ``share`` of it."""
    from fogscout import scoreevents
    part = np.zeros((634, 973, 3), np.uint8)
    word = (400, 200, 560, 200 + h)
    cx, cy = word[2] + scoreevents.RING_MIDDLE[0] * h, word[1] + scoreevents.RING_MIDDLE[1] * h
    axes = (int(round(scoreevents.RING_AXES[0] * h / 2)), int(round(scoreevents.RING_AXES[1] * h / 2)))
    centre = (int(round(cx)), int(round(cy)))
    cv2.ellipse(part, centre, axes, scoreevents.RING_ANGLE, 0, 360, grey, 3)
    if share > 0:
        cv2.ellipse(part, centre, axes, scoreevents.RING_ANGLE, scoreevents.RING_START,
                    scoreevents.RING_START + 360 * share, (30, 30, 230), 3)
    return part, scoreevents.Row(word=word)


def test_a_drawn_ring_is_read_back_at_its_share():
    from fogscout import scoreevents
    for share in (0.0, 0.05, 0.25, 0.5, 0.73, 0.98, 1.0):
        part, row = _ring_picture(share)
        got = scoreevents.ring_progress(part, row)
        # 3.5 points: near the ends of the long axis a few pixels of stroke span several degrees (0.05 → 0.08)
        assert got is not None and abs(got - share) <= 0.035, (share, got)
    part, row = _ring_picture(0.4, grey=(60, 60, 60))              # the Nurse's dark ring on black (was None)
    assert abs(scoreevents.ring_progress(part, row) - 0.4) <= 0.035


def test_no_ring_no_progress():
    from fogscout import scoreevents
    part, row = _ring_picture(0.5)
    assert scoreevents.ring_progress(np.zeros_like(part), row) is None
    off = scoreevents.Row(word=(900, 600, 973, 621))                 # its ring would be outside the box
    assert scoreevents.ring_progress(part, off) is None


def test_the_rings_of_own_recordings():
    """MAX = full; the others as far as their red arcs reach in the pictures (from 12 o'clock, clockwise)."""
    from fogscout import scoreevents
    rec = _recognizer()
    full = scoreevents.read_rows(rec, cv2.imread(os.path.join(SCORE_DATA, "killer-max.webp")))
    assert full[0].ring == 1.0
    two = scoreevents.read_rows(rec, cv2.imread(os.path.join(SCORE_DATA, "survivor-two-rows.webp")))
    assert 0.25 < two[1].ring <= two[0].ring < 0.6                          # one category: the newer row fuller
    three = scoreevents.read_rows(rec, cv2.imread(os.path.join(SCORE_DATA, "killer-three-rows.webp")))
    assert 0.1 < three[0].ring < 0.3 and 0.05 < three[1].ring < 0.2 and 0.0 <= three[2].ring < 0.12


def test_the_recording_tools_cut_a_yuv420_video_straight(tmp_path):
    """1.57.65 (live the tracker read no category, no ring and "+627" as 62): ffmpeg cropped the 973-px box in the
    video's yuv420p, rounded it to 972 px, and the tools read 973-px rows – every row one pixel further, the corpus
    sheared and everything tuned on it. A vertical line in the box must stay vertical."""
    import subprocess
    import sys
    import pytest
    from fogscout.obsrec import ffmpeg_exe
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import score_frames
    ffmpeg = ffmpeg_exe()
    if not ffmpeg:
        pytest.skip("imageio-ffmpeg 0.6.0 missing")
    frame = _frame_with_events()
    w, h, x, y = score_frames.crop_box(3440, 1440)
    assert w % 2 == 1                                                  # the case that went wrong: an odd width
    frame[y:y + h, x + 300:x + 304] = (255, 255, 255)                  # a vertical line through the whole box
    video = tmp_path / "Runde.mp4"
    proc = subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", "3440x1440", "-r", "2", "-i", "-", "-c:v", "libx264", "-preset", "ultrafast",
                             "-crf", "10", "-pix_fmt", "yuv420p", str(video)], stdin=subprocess.PIPE)
    for _ in range(2):
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    assert proc.wait(timeout=120) == 0
    assert score_frames.scan(str(video), str(tmp_path / "out"), 2.0, ffmpeg)[1] >= 1
    d = tmp_path / "out" / "Runde"
    part = cv2.imread(str(d / sorted(os.listdir(d))[0]))
    assert part.shape[:2] == (h, w)
    cols = [int(np.argmax(part[r, :, :].min(axis=1) > 200)) for r in (5, h // 2, h - 5)]
    assert max(cols) - min(cols) <= 1, cols                             # straight: was 600+ px apart


# --- FSC-0140: the same readings with less work -------------------------------------------------------------------

def _ring_one_at_a_time(part, row):
    """``ring_progress`` as it was before FSC-0140: every middle of the ring tried on its own."""
    from fogscout import scoreevents as se
    x0, y0, x1, y1 = row.word
    h = y1 - y0
    k = max(1, int(se.RING_SEARCH * h))
    pad = int(se.RING_AXES[1] * h * 0.6) + k + 2
    cx0, cy0 = x1 + se.RING_MIDDLE[0] * h, y0 + se.RING_MIDDLE[1] * h
    bx, by = int(cx0) - pad, int(cy0) - pad
    sub = part[max(0, by):by + 2 * pad, max(0, bx):bx + 2 * pad].astype(np.int16)
    if sub.size == 0:
        return None
    ox, oy = cx0 - max(0, bx), cy0 - max(0, by)
    b, g, r = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    red = ((r > 120) & (r - np.maximum(g, b) > 60)).astype(np.float32)
    hi, lo = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    ring = np.maximum(red, ((hi - lo < 40) & (hi > 55)).astype(np.float32))
    best = (-1.0, 0.0, 0.0, 1.0)
    step = 2 if k > 3 else 1
    for sc in se.RING_SCALES:
        for dy in range(-k, k + 1, step):
            for dx in range(-k, k + 1, step):
                v, ok = se._at(ring, *se._ring_points(ox + dx, oy + dy, h, sc))
                if ok.mean() >= 0.95 and v.mean() > best[0]:
                    best = (float(v.mean()), ox + dx, oy + dy, sc)
    fit, cx, cy, sc = best
    if step > 1 and fit >= 0:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                v, ok = se._at(ring, *se._ring_points(cx + dx, cy + dy, h, sc))
                if ok.mean() >= 0.95 and v.mean() > fit:
                    fit, best = float(v.mean()), (float(v.mean()), cx + dx, cy + dy, sc)
        fit, cx, cy, sc = best
    if fit < se.RING_MIN_FIT:
        return None
    prof = np.zeros(360, np.float32)
    for f in (0.95, 0.975, 1.0, 1.025, 1.05):
        prof = np.maximum(prof, se._at(red, *se._ring_points(cx, cy, h, sc * f))[0])
    on = np.roll(prof > 0.5, -(se.RING_START - 6))
    if not on[:20].any():
        return 0.0
    end, gap = 0, 0
    for i in range(360):
        if on[i]:
            end, gap = i, 0
        else:
            gap += 1
            if gap > se.RING_BRIDGE and i > 12:
                break
    else:
        return 1.0
    return max(0.0, min(1.0, (end - 6 + 1) / 360))


def _score_pictures():
    folder = os.path.join(os.path.dirname(__file__), "data", "score")
    return [cv2.imread(os.path.join(folder, n)) for n in sorted(os.listdir(folder))]


def test_the_ring_found_with_all_middles_at_once_is_the_one_found_one_at_a_time():
    """FSC-0140: the search for the ring's middle works on every middle of a scale at once – the reading must be
    the same number, not a near one: on drawn rings of several sizes, rows near the edge, noise and real rows."""
    from fogscout import scoreevents
    cases = []
    for h in (9, 21, 30, 44):                      # 9: every pixel is tried, above that every second one
        for share in (0.0, 0.05, 0.4, 0.73, 1.0):
            cases.append(_ring_picture(share, h=h))
    part, row = _ring_picture(0.4)
    for dx, dy in ((3, 0), (-2, 5), (7, -7), (40, 0)):          # the ring is not where the row says
        x0, y0, x1, y1 = row.word
        cases.append((part, scoreevents.Row(word=(x0 + dx, y0 + dy, x1 + dx, y1 + dy))))
    for word in ((900, 5, 960, 26), (5, 600, 60, 621), (930, 610, 970, 631), (0, 0, 40, 21)):    # cut off
        cases.append((part, scoreevents.Row(word=word)))
    rng = np.random.default_rng(140)
    for _ in range(6):
        noise = rng.integers(0, 256, (634, 973, 3), dtype=np.uint8)
        noisy = np.where(part.any(axis=2, keepdims=True), part, noise // 3).astype(np.uint8)
        cases += [(noise, row), (noisy, row)]
    real = 0
    for pic in _score_pictures():
        for r in scoreevents.find_rows(pic):
            cases.append((pic, r))
            real += 1
    assert real >= 6
    found = 0
    for pic, r in cases:
        want = _ring_one_at_a_time(pic, r)
        assert scoreevents.ring_progress(pic, r) == want
        found += want is not None
    assert found >= 25                              # … and not only "no ring" on both sides


def test_the_masks_of_words_and_points_are_the_ones_of_the_plain_formula():
    """FSC-0140: white and red are found in bytes by OpenCV – pixel for pixel what the formula in int16 gave,
    also right at every threshold."""
    from fogscout import scoreevents

    def plain(part):
        b, g, r = (part[:, :, i].astype(np.int16) for i in range(3))
        white = (b > 170) & (g > 170) & (r > 170) & (np.abs(r - b) < 40)
        red = (r > 140) & (r - np.maximum(g, b) > 80)
        return white.astype(np.uint8), red.astype(np.uint8)

    rng = np.random.default_rng(141)
    edge = np.array([0, 1, 39, 40, 41, 59, 60, 61, 80, 81, 82, 130, 131, 140, 141, 142, 169, 170, 171, 172, 209, 210,
                     211, 221, 222, 254, 255], np.uint8)
    grid = np.stack(np.meshgrid(edge, edge, edge, indexing="ij"), axis=-1).reshape(-1, 27, 3)       # every triple
    pictures = [grid, rng.integers(0, 256, (120, 160, 3), dtype=np.uint8),
                rng.integers(150, 256, (120, 160, 3), dtype=np.uint8)] + _score_pictures()
    pictures.append(np.dstack([pictures[1], pictures[1][:, :, 0]])[:, :, :3])                        # a view of BGRA
    for part in pictures:
        want, got = plain(part), scoreevents._masks(part)
        for w, g in zip(want, got):
            assert g.dtype == np.uint8 and g.shape == w.shape and np.array_equal(w, g)
    assert plain(grid)[0].any() and plain(grid)[1].any()


def test_score_events_are_seen_in_the_same_pictures_as_with_the_plain_count():
    """FSC-0140: the near-white and red pixels are counted by OpenCV – the same counts, so the same answer."""
    def plain(part):
        b, g, r = (part[:, :, i] for i in range(3))
        white = int(np.count_nonzero((b > 200) & (g > 200) & (r > 200)))
        red = int(np.count_nonzero((r > 170) & (g < 70) & (b < 70)))
        n = part.shape[0] * part.shape[1]
        return white >= worker.SCORE_WHITE * n and red >= worker.SCORE_RED * n

    rng = np.random.default_rng(142)
    parts = [worker.score_part(_frame_with_events(**kw)) for kw in
             ({}, {"w": 2560}, {"points": False}, {"words": False}, {"in_bar": True})] + _score_pictures()
    bgra = np.dstack([parts[0], parts[0][:, :, 0]])
    parts.append(bgra[:, :, :3])                                   # a cut of a BGRA grab is no block of its own
    for _ in range(40):                                            # right at the two shares: a pixel more or less
        part = np.zeros((40, 50, 3), np.uint8)
        n = part.shape[0] * part.shape[1]
        flat = part.reshape(-1, 3)
        white = int(np.ceil(worker.SCORE_WHITE * n)) + int(rng.integers(-1, 2))
        red = int(np.ceil(worker.SCORE_RED * n)) + int(rng.integers(-1, 2))
        flat[:white] = rng.choice([(201, 201, 201), (255, 230, 201), (200, 255, 255)])
        flat[white:white + red] = rng.choice([(69, 69, 171), (0, 0, 255), (70, 69, 255), (69, 69, 170)])
        parts.append(part)
    answers = [plain(p) for p in parts]
    assert [worker.score_shown(p) for p in parts] == answers
    assert True in answers and False in answers


@pytest.mark.parametrize("shape", [(0, 0, 3), (0, 5, 3), (5, 0, 3), (1, 1, 3)])
def test_an_empty_picture_shows_no_score_events(shape):
    from fogscout import scoreevents
    part = np.zeros(shape, np.uint8)
    assert worker.score_shown(part) is False and scoreevents.find_rows(part) == []
