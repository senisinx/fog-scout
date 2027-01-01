"""FSC-0126 (user, 31.12.2026: "Ist «Hide names» an, lädt Fog Scout nur Clips mit verdeckten Namen hoch"): while „Namen
zensieren“ is on, YouTube only ever gets a copy in which the names are covered – or nothing. The upload thread, ffmpeg and the pages are the real ones; Google is the fake one of
test_ytupload, the videos are made here: a bright picture, so that whatever is black in what arrived was covered."""
import json
import os
import subprocess
import time

import numpy as np
import pytest
from PIL import Image

from fogscout import clipedit, encoders, filekey, hudnames, i18n, imageedit, keptboxes, loadouts, obsrec, uploadcover as uc, ytupload as yt
from fogscout.uploadcover import CoverError, Unsure
from test_ytupload import FF, TONES, _heard, _Sound, _sent, needs_ffmpeg
from test_upload_again import App, CLIP, ROUND
import test_ytupload

fake = test_ytupload.fake
WHOLE = (0.0, 0.0, 1.0, 1.0)
W21 = 3440 / 1440
MINE = [0.60, 0.60, 0.12, 0.14, 1.0]                                          # a box of the user's, made on a 16:9 picture
ON = {"clip_censor_on": True, "clip_censor_style": "black", "clip_hw": ""}


DETECT = encoders.detect


@pytest.fixture(autouse=True)
def _cpu(monkeypatch):
    """No graphics card in the tests: what they find does not hang on the PC."""
    monkeypatch.setattr(encoders, "detect", lambda _exe, *_a, **_k: {"libx264": True, "libx265": True})


def _make(path, size=(640, 360), game=None, seconds=2, tracks=1, lit="0xC8C8C8"):
    """A video of ``size``: a bright moving picture that fills ``game`` (w, h), centred, the rest black."""
    w, h = game or size
    tones = sum((["-f", "lavfi", "-i", f"sine=frequency={hz}:duration={seconds}"] for hz in list(TONES.values())[:tracks]), [])
    maps = sum((["-map", f"{i}:a"] for i in range(1, tracks + 1)), [])
    subprocess.run([FF, "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c={lit}:size={w}x{h}:rate=10:duration={seconds}", *tones,
                    "-filter_complex", f"[0:v]noise=alls=20:allf=t,"
                    f"pad={size[0]}:{size[1]}:(ow-iw)/2:(oh-ih)/2:black[v]", "-map", "[v]", *maps, "-c:v", "mpeg4", "-q:v", "2",
                    "-c:a", "aac", str(path)], check=True)
    return str(path)


@pytest.fixture(scope="module")
def bright(tmp_path_factory):
    return _make(tmp_path_factory.mktemp("cover") / "bright.mkv", tracks=5)


def _picture(path, at=1.0):
    """One picture of a video as grey values."""
    info = clipedit.probe(path)
    raw = subprocess.run([FF, "-loglevel", "error", "-ss", str(at), "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, np.uint8).reshape(info.height, info.width).astype(int)


def _part(pic, box, shrink=2):
    h, w = pic.shape
    x, y, bw, bh = box
    x0, y0, x1, y1 = round(x * w) + shrink, round(y * h) + shrink, round((x + bw) * w) - shrink, round((y + bh) * h) - shrink
    return pic[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]


def _all_boxes(size, kept=()):
    out = [b for kind in hudnames.ZONES for b in hudnames.boxes(kind, size)] + [uc._in_game(b, *size) for b in uc.SMALL_HUD]
    return out + [keptboxes.here(k, clipedit.game_part(*size)) for k in kept]


def _covered(path, boxes) -> bool:
    pic = _picture(path)
    return all(_part(pic, b).size and _part(pic, b).max() < 40 for b in boxes)


def _bare(pic, boxes):
    """The picture without the boxes (and the rim the encoder smears), as one row."""
    keep = np.ones(pic.shape, bool)
    h, w = pic.shape
    for x, y, bw, bh in boxes:
        keep[max(0, int(y * h) - 8):int((y + bh) * h) + 9, max(0, int(x * w) - 8):int((x + bw) * w) + 9] = False
    return pic[keep]


def _up(tmp_path, src, choice=ON, **kw):
    s = _Sound(tmp_path, src, **kw)
    s.values = dict(choice)
    s.up.choice = lambda: s.values
    s.up.latch()
    return s


def _index(s, **kw):
    if kw.get("edited"):
        kw.setdefault("edited_size", os.path.getsize(s.path))
    obsrec.save_clips(obsrec.clips_dir(s.folder), [obsrec.Clip(file=os.path.basename(s.path), t=1.0, mix=True, **kw)])


# ------------------------------------------------------------------ where the names are (pure)
def test_the_switch_counts_unless_it_is_clearly_off():
    assert [uc.wanted(v) for v in ({}, {"clip_censor_on": False}, {"clip_censor_on": True}, {"clip_censor_on": None}, {"clip_censor_on": 0},
                                   {"clip_censor_on": "nein"})] == [False, False, True, True, True, True]


@pytest.mark.parametrize("bad", [{"clip_censor_boxes": [[0.1, 0.1, "x", 0.1]]}, {"clip_censor_boxes": [[0.1, 0.1, 0.1]]},
                                 {"clip_censor_boxes": [[0.1, 0.1, float("nan"), 0.1]]}, {"clip_censor_boxes": "x"},
                                 {"clip_censor_boxes": [[0.1, 0.1, 0.0, 0.1]]}, {"clip_censor_boxes": [[2, 2, 0.1, 0.1]]},
                                 {"clip_censor_formats": [[0.1, 0.1, 0.1, 0.1]]}, {"clip_censor_formats": [[0.1, 0.1, 0.1, 0.1, 9]]},
                                 {"clip_censor_boxes": [[0.1, 0.1, 0.1, True]]}, {"clip_censor_boxes": [None]}])
def test_a_box_that_cannot_be_read_stops_it(bad):
    with pytest.raises(CoverError):
        uc.wish({**ON, **bad})


def test_the_key_names_what_is_hidden_and_nothing_else():
    a, b = [0.1, 0.1, 0.1, 0.1], [0.3, 0.3, 0.1, 0.1]
    key = uc.wish({**ON, "clip_censor_boxes": [a, b]}).key
    assert key == uc.wish({**ON, "clip_censor_boxes": [b, a]}).key == uc.wish({**ON, "clip_censor_boxes": [a, b], "clip_quality": "high"}).key
    assert len({key, uc.wish({**ON, "clip_censor_boxes": [a]}).key, uc.wish({**ON, "clip_censor_boxes": [a, b], "clip_censor_style": "blur"}).key,
                uc.wish(ON).key}) == 4
    assert uc.wish({**ON, "clip_censor_style": "nothing"}).style == "black"


@pytest.mark.parametrize("size, sides, want", [
    ((3440, 1440), ((0, 0), (0, 0)), [WHOLE]),
    ((3440, 1440), ((0, 0), (0.128, 0.128)), [WHOLE]),                        # DBD's own bars beside a 16:9 picture
    ((3440, 1440), ((0, 0), (0.0, 0.128)), [WHOLE]),                          # … another program shows something in one of them
    ((3440, 1440), ((0, 0), (0.05, 0.128)), [WHOLE]),
    ((1920, 1080), ((0, 0), (0, 0)), [WHOLE]),
    ((1920, 1080), ((0.03, 0), (0, 0)), [WHOLE]),                             # a dark ceiling
    ((1440, 1080), ((0.125, 0.125), (0, 0)), [WHOLE]),                        # 4:3 with the game's bars above and below
    ((1920, 1080), ((0.128, 0.128), (0, 0)), [WHOLE, (0, 0.128, 1, 0.744)]),  # ENTSCHEID 5: the 21:9 game in a 16:9 file
    ((1920, 1080), ((0.128, 0.128), (0.128, 0.128)), [WHOLE, (0, 0.128, 1, 0.744)]),        # … with its own bars
    ((1920, 1080), ((0.128, 0.128), (0.01, 0.128)), [WHOLE, (0, 0.128, 1, 0.744)]),         # … and something in one of them
    ((1920, 1080), ((0.2, 0.2), (0.2, 0.2)), [WHOLE, (0, 0.2, 1, 0.6)]),      # a small 16:9 picture: as the middle of a wide one
    ((1920, 1080), ((0.2, 0.2), (0.3, 0.3)), [WHOLE, (0.3, 0.2, 0.4, 0.6)]),
])
def test_where_the_game_is(size, sides, want):
    got = uc.areas(*size, (24, *sides))
    assert len(got) == len(want) and all(a == pytest.approx(b, abs=0.002) for a, b in zip(got, want)), got


@pytest.mark.parametrize("size, sides", [((0, 1080), (24, (0, 0), (0, 0))), ((1920, 1080), None), ((1920, 1080), (2, (0, 0), (0, 0))),
                                         ((1920, 1080), (24, (0.3, 0.0), (0, 0))), ((1920, 1080), (24, (0, 0), (0.1, 0.4))),
                                         ((1920, 1080), (24, (0.45, 0.45), (0.45, 0.45)))])
def test_when_it_is_not_certain_nothing_is_said(size, sides):
    with pytest.raises(Unsure):
        uc.areas(*size, sides)


def _hidden(boxes, want) -> bool:
    return any(want[0] >= b[0] - 1e-3 and want[1] >= b[1] - 1e-3 and want[0] + want[2] <= b[0] + b[2] + 1e-3
               and want[1] + want[3] <= b[1] + b[3] + 1e-3 for b in boxes)


@pytest.mark.parametrize("size", [(3440, 1440), (2560, 1440), (1920, 1080), (1440, 1080), (5120, 1440), (1080, 1920)])
def test_the_fixed_places_and_the_users_are_hidden_in_every_format(size):
    got = uc.places([tuple(MINE)], *size, [WHOLE])
    for box in _all_boxes(size, [MINE]):
        assert _hidden(got, box), box
    assert all(0 <= x and 0 <= y and x + w <= 1 + 1e-6 and y + h <= 1 + 1e-6 for x, y, w, h in got)


@pytest.mark.parametrize("hud", loadouts.HUD_SIZES)
@pytest.mark.parametrize("size", [(3440, 1440), (2560, 1440)])
def test_a_small_hud_has_no_name_beside_the_boxes(size, hud):
    """DBD's own setting: at 70 % the last name was below the box, and a name of five letters („Kevin“) stood whole on its left.
    Every name from its first letter on; of the portraits of the usual size at least the left half stays."""
    got = uc.places([], *size, [WHOLE])
    w, h = size
    x, y, step, side = loadouts.list_grid(w, h, hud)
    for row in range(4):
        x0, y0, x1, y1 = loadouts.hud_name_box((x, y + row * step, side), w, h)
        assert _hidden(got, (x0 / w, y0 / h, (x1 - x0) / w, (y1 - y0) / h)), (row, hud)
    x, y, step, side = loadouts.list_grid(w, h)
    for row in range(4):
        mx, my, r = x * w - side * h * 0.25, (y + row * step) * h, side * h * 0.2
        assert not any(a * w < mx + r and (a + c) * w > mx - r and b * h < my + r and (b + d) * h > my - r for a, b, c, d in got), row


def test_a_kept_box_follows_the_game_between_bars_above_and_below():
    """1440x1080 with the 16:9 picture in its middle: the game's own bars, not measured as a smaller picture."""
    got = uc.places([(0.6, 0.10, 0.1, 0.03, 1.0)], 1440, 1080, [WHOLE])
    assert _hidden(got, (0.6, 0.125 + 0.10 * 0.75, 0.1, 0.03 * 0.75)) and _hidden(got, (0.6, 0.10, 0.1, 0.03))


def test_in_a_smaller_picture_the_places_follow_it():
    inner = (0.0, 0.128, 1.0, 0.744)                                          # 3440x1440 shown in 1920x1080
    got = uc.places([tuple(MINE)], 1920, 1080, [WHOLE, inner])
    for box in _all_boxes((3440, 1440), [MINE]):
        x, y, w, h = box
        assert _hidden(got, (x, 0.128 + y * 0.744, w, h * 0.744)), box
    assert all(_hidden(got, b) for b in _all_boxes((1920, 1080), [MINE]))     # and where they were without borders


def test_a_small_picture_with_borders_all_around():
    """Its places are the same whether the sides are taken for the game's own borders or not."""
    got = uc.places([tuple(MINE)], 1920, 1080, uc.areas(1920, 1080, (24, (0.2, 0.2), (0.2, 0.2))))
    for x, y, w, h in _all_boxes((1920, 1080), [MINE]):
        assert _hidden(got, (0.2 + x * 0.6, 0.2 + y * 0.6, w * 0.6, h * 0.6)), (x, y)


def test_a_box_of_an_older_version_is_hidden_wherever_it_may_have_meant():
    old = (0.6, 0.6, 0.12, 0.14)
    got = uc.places([old], 3440, 1440, [WHOLE])
    wide = clipedit.game_part(3440, 1440)
    assert _hidden(got, old) and _hidden(got, keptboxes.here((*old, 1.0), wide)) and _hidden(got, keptboxes.here((*old, wide), wide))


def test_a_flat_box_is_never_only_blurred():
    """An eye over it reads the name (looked at with made-up ones in 1440 lines)."""
    def graph(*kept):
        want = uc.wish({**ON, "clip_censor_style": "blur", "clip_censor_boxes": [k[:4] for k in kept],
                        "clip_censor_formats": list(kept)})
        return uc.cover(want, 2560, 1440, [WHOLE], {}).graph
    assert graph().count("boxblur") == graph(MINE).count("boxblur") - 1 > 1 and "flags=neighbor" not in graph(MINE)
    flat = graph([0.6, 0.6, 0.1, 0.03, 1.0])
    assert flat.count("boxblur") == graph().count("boxblur") and flat.count("flags=neighbor") == 1


def test_nor_is_it_in_a_picture_or_the_export_of_an_editor():
    """It was: a box drawn tightly around a name, 34 of 1440 lines, left it readable in what the user exported."""
    flat, tall = (0.3, 0.3, 0.1, 0.024), (0.3, 0.5, 0.1, 0.06)
    got = clipedit.censor_graph([flat, tall], "blur", 3440, 1440).split(";")
    assert [("flags=neighbor" in p, "boxblur" in p) for p in got if "crop=" in p] == [(True, False), (False, True)]
    img = Image.effect_noise((1200, 1440), 90).convert("RGB")
    same = [imageedit.censor_area(img, b, "blur").tobytes() == imageedit.censor_area(img, b, "pixel").tobytes() for b in (flat, tall)]
    assert same == [True, False]


def test_a_video_that_cannot_be_covered_is_not_worked_on_every_minute(monkeypatch):
    """Every try is a whole run over the video."""
    now = [1000.0]
    monkeypatch.setattr(yt.time, "time", lambda: now[0])
    up = yt.Uploader(lambda *_a, **_k: None)

    def pauses(job, whys, ok=False):
        out = []
        for why in whys:
            up._hold(job, why, ok)
            out.append(up._waits[up._id(job)][0] - now[0])
        return out
    hides, plain = yt.Job("a.mkv", hide=True), yt.Job("b.mkv")
    assert pauses(hides, ["x"] * 7) == [60, 120, 240, 480, 960, 1800, 1800]
    assert pauses(hides, ["y", "y", "x"]) == [60, 120, 60]
    assert pauses(plain, ["x"] * 3) == [60] * 3 and pauses(yt.Job("c.mkv", hide=True), ["dbd"] * 3, ok=True) == [60] * 3


def test_the_estimate():
    size, minutes = 5_000_000_000, 20 * 60
    qsv = {"h264_qsv": True, "libx264": True}
    assert uc.estimate({"clip_hw": "auto"}, minutes, size, qsv) == ((8, 8), (10.0, 10.0))
    (lo, hi), (small, large) = uc.estimate({"clip_hw": "auto"}, minutes, size, None)
    assert lo == 8 and hi == 29 and (small, round(large, 1)) == (10.0, 16.5)
    assert uc.estimate({"clip_hw": ""}, minutes, size, None)[0] == (29, 29)
    assert uc.estimate({}, 0, 0, {})[0] == (1, 1)


# ------------------------------------------------------------------ the smallest block, the preview as the export
def test_a_block_is_never_too_small_to_hide_a_name():
    """The survivor list and a flat box over one name in 1440 lines: at most as many blocks down as keep letters apart."""
    assert imageedit.pixel_cells(300, 30, 1440) == (12, 1)                    # was 4 px: 75 x 7 blocks
    assert imageedit.pixel_cells(258, 360, 1440) == (8, 11) and imageedit.pixel_cells(2560, 1440, 1440) == (14, 8)
    for h in (360, 720, 1080, 1440, 2160):
        assert imageedit.pixel_cells(0.2 * h, 0.03 * h, h)[1] == 1


@needs_ffmpeg
def test_the_export_and_a_picture_have_the_same_blocks(tmp_path):
    """A flat box over fine stripes: before, the stripes were still there."""
    from PIL import Image
    w, h, box = 1280, 720, (0.25, 0.5, 0.25, 0.04)
    pic = np.zeros((h, w, 3), np.uint8)
    pic[:, (np.arange(w) // 6) % 2 == 0] = 255
    src = str(tmp_path / "s.png")
    Image.fromarray(pic).save(src)
    raw = subprocess.run([FF, "-loglevel", "error", "-i", src, "-filter_complex", clipedit.censor_graph([box], "pixel", w, h),
                          "-map", "[vout]", "-f", "rawvideo", "-pix_fmt", "gray", "-"], check=True, stdout=subprocess.PIPE).stdout
    video = np.frombuffer(raw, np.uint8).reshape(h, w).astype(int)
    still = np.asarray(imageedit.censor_area(Image.fromarray(pic), box, "pixel").convert("L")).astype(int)
    for got in (video, still):
        inside = _part(got, box, 4)
        steps = np.abs(np.diff(inside, axis=1)) > 12
        assert steps.sum(axis=1).max() <= imageedit.pixel_cells(320, 29, h)[0]          # edges of blocks only
        assert np.ptp(inside) < 130 and np.ptp(_part(got, (0.6, 0.5, 0.25, 0.04))) > 200
    assert np.abs(_part(video, box, 4).mean() - _part(still, box, 4).mean()) < 12


@needs_ffmpeg
@pytest.mark.parametrize("box", [(0.25, 0.5, 0.25, 0.04), (0.05, 0.4, 0.1, 0.3), (0.43, 0.0, 0.14, 0.08)])
@pytest.mark.parametrize("high", [270, 360, 720])
def test_the_preview_shows_the_blocks_of_the_export(tmp_path, box, high):
    pytest.importorskip("PySide6.QtGui", exc_type=ImportError)
    from types import SimpleNamespace
    from PIL import Image
    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QImage, QPainter
    from fogscout.qt_clip import PreviewView
    w, h = 1280, 720
    rough = np.random.default_rng(7).integers(0, 255, (45, 80), np.uint8)
    pic = Image.fromarray(rough).resize((w, h), Image.BICUBIC)
    src = str(tmp_path / "s.png")
    pic.convert("RGB").save(src)
    raw = subprocess.run([FF, "-loglevel", "error", "-i", src, "-filter_complex", clipedit.censor_graph([box], "pixel", w, h),
                          "-map", "[vout]", "-f", "rawvideo", "-pix_fmt", "gray", "-"], check=True, stdout=subprocess.PIPE).stdout
    across, down = imageedit.pixel_cells(box[2] * w, box[3] * h, h)
    wide = high * w // h
    export = np.asarray(Image.frombytes("L", (w, h), raw).resize((wide, high), Image.BILINEAR)).astype(int)
    small = pic.resize((wide, high), Image.BILINEAR).convert("RGB")
    scaled = QImage(small.tobytes(), wide, high, wide * 3, QImage.Format_RGB888).convertToFormat(QImage.Format_RGB32)
    shown, whole = scaled.copy(), QRectF(0, 0, wide, high)
    p = QPainter(shown)
    PreviewView._draw_censored(SimpleNamespace(style="pixel", recording_rect=lambda: whole), p, scaled,
                               QRectF(box[0] * wide, box[1] * high, box[2] * wide, box[3] * high), whole)
    p.end()
    shown = shown.convertToFormat(QImage.Format_Grayscale8)
    seen = np.frombuffer(shown.constBits(), np.uint8).reshape(high, shown.bytesPerLine())[:, :wide].astype(int)
    a, b = _part(export, box, 2), _part(seen, box, 2)
    assert np.corrcoef(a.ravel(), b.ravel())[0, 1] > 0.85

    def lines(area, axis):                                                    # where one block ends and the next begins
        steps = np.abs(np.diff(area, axis=axis)).mean(axis=1 - axis)
        return int(((steps[1:-1] > 3) & (steps[1:-1] >= steps[:-2]) & (steps[1:-1] > steps[2:])).sum())
    for axis, n in ((1, across), (0, down)):
        assert abs(lines(a, axis) - (n - 1)) <= 1 and abs(lines(b, axis) - (n - 1)) <= 1, (axis, n, lines(a, axis), lines(b, axis))


# ------------------------------------------------------------------ what arrives (list 1, 8, 9)
@needs_ffmpeg
@pytest.mark.parametrize("entry", [{"kind": "clip"}, {"kind": "clip", "mark": 3.0}, None], ids=["f8", "mark", "adopted"])
def test_only_the_covered_copy_reaches_google(fake, tmp_path, bright, entry, monkeypatch):
    s = _up(tmp_path, bright, {**ON, "clip_censor_boxes": [MINE[:4]], "clip_censor_formats": [MINE]})
    kinds = {f for f in obsrec.Clip.__dataclass_fields__}
    if entry is not None:
        _index(s, **{k: v for k, v in entry.items() if k in kinds})
    before = open(s.path, "rb").read()
    s.add(kind="clip", mix=True)
    made, far = [], []
    keep = yt.write_copy

    def copy(src, dst, *a, tell, **k):
        out = keep(src, dst, *a, tell=lambda pct: (far.append(pct), tell(pct)), **k)
        made.append(open(dst, "rb").read())
        return out
    monkeypatch.setattr(yt, "write_copy", copy)
    s.tick()
    assert [d["id"] for d in s.told("done")] == ["vids1"] and fake.inserts == 1 and len(made) == 1
    assert far and far == sorted(far) and 50 < far[-1] <= 99                  # the window says how far it is
    got, boxes = _sent(fake, tmp_path), _all_boxes((640, 360), [MINE])
    assert open(got, "rb").read() == made[0]                                  # not one byte of anything else
    assert _covered(got, boxes) and not _covered(bright, boxes)
    a, b = _bare(_picture(got), boxes), _bare(_picture(bright), boxes)
    assert np.abs(a - b).mean() < 4 and _picture(got).shape == (360, 640)     # the rest as it was
    assert yt.sound_tracks(got)[0] == 1 and _heard(got) == {"all"}
    assert open(s.path, "rb").read() == before and s.copies() == []           # list 8
    assert [f for f in os.listdir(os.path.dirname(s.path)) if f.endswith(".mkv")] == ["a.mkv"]


@needs_ffmpeg
@pytest.mark.parametrize("size, game", [((640, 360), (640, 268)), ((860, 360), None), ((480, 360), None)], ids=["21:9 in 16:9", "21:9", "4:3"])
def test_the_places_are_right_in_every_picture_format(fake, tmp_path, size, game):
    src = _make(tmp_path / "v.mkv", size, game)
    s = _up(tmp_path, src)
    s.add(kind="clip")
    s.tick()
    assert s.told("done")
    got = _sent(fake, tmp_path)
    if game:
        y, h = (size[1] - game[1]) / 2 / size[1], game[1] / size[1]
        boxes = [(bx, y + by * h, bw, bh * h) for bx, by, bw, bh in _all_boxes((3440, 1440))]
    else:
        boxes = _all_boxes(size)
    assert _covered(got, boxes)
    assert (_picture(got) > 150).mean() > 0.4                                 # and not simply everything


@needs_ffmpeg
def test_many_boxes_go_through_a_file(fake, tmp_path, bright, monkeypatch):
    """A command line ends at 32767 characters."""
    monkeypatch.setattr(uc, "long_graph", lambda graph, _paths: True)
    s = _up(tmp_path, bright)
    s.add(kind="clip")
    s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))


@needs_ffmpeg
def test_mp4_and_hevc(fake, tmp_path, bright):
    """hvc1 is a word of MP4: Matroska refuses it."""
    s = _up(tmp_path, bright, {**ON, "clip_codec": "hevc"})
    s.add(kind="clip")
    s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))


# ------------------------------------------------------------------ exports of the editor (list 2)
@needs_ffmpeg
@pytest.mark.parametrize("restart", [False, True])
def test_an_export_with_proof_is_not_covered_again(fake, tmp_path, bright, restart, monkeypatch):
    s = _up(tmp_path, bright)
    _index(s, edited=True)
    s.add(kind="clip", edited=True)
    if restart:
        s = _up(tmp_path, bright, jobs=json.loads(json.dumps(s.told("queue")[-1])))
        assert not s.up.jobs[0].proved
    monkeypatch.setattr(uc, "cover", lambda *_a: pytest.fail("covered once more"))
    s.tick()
    assert s.told("done") and not _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))
    assert test_ytupload._stream(_sent(fake, tmp_path), "0:v:0") == test_ytupload._stream(bright, "0:v:0")


@needs_ffmpeg
@pytest.mark.parametrize("clip", [{}, None, {"edited": "yes"}], ids=["old entry", "no entry", "damaged"])
def test_the_queue_file_alone_is_no_proof(fake, tmp_path, bright, clip, monkeypatch):
    s = _up(tmp_path, bright, one_sound=False)                                # (with one sound a clip without an entry stays here)
    s.add(kind="clip", edited=True)
    kept = json.loads(json.dumps(s.told("queue")[-1]))
    if clip is None:
        obsrec.save_clips(obsrec.clips_dir(s.folder), [])
    else:
        _index(s)
        path = os.path.join(obsrec.clips_dir(s.folder), obsrec.CLIPS_INDEX)
        with open(path, encoding="utf-8") as fh:
            entry = json.loads(fh.read())
        if "edited" in clip:
            entry["edited"] = clip["edited"]
        else:
            del entry["edited"]                                               # as 1.64 wrote it
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
    s = _up(tmp_path, bright, jobs=kept, one_sound=False)
    s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))


# ------------------------------------------------------------------ the switch at every moment (list 3)
@needs_ffmpeg
@pytest.mark.parametrize("order, hidden", [
    (["off", "add", "tick-off"], False), (["on", "add", "off", "tick-off"], True), (["off", "add", "on", "off", "tick-off"], True),
    (["off", "add", "on", "restart", "off", "tick-off"], True), (["off", "add", "restart", "on", "tick-off"], True)])
def test_whichever_hides_more_counts(fake, tmp_path, bright, order, hidden):
    s = _up(tmp_path, bright, {**ON, "clip_censor_on": False})
    for what in order:
        if what in ("on", "off"):
            s.values["clip_censor_on"] = what == "on"
            s.up.latch()                                                      # the window's tick
        elif what == "add":
            s.add(kind="clip", hide=uc.wanted(s.values))
            _index(s)
        elif what == "restart":
            s.drain()
            s.up._queue_changed()
            s = _up(tmp_path, bright, s.values, jobs=json.loads(json.dumps(s.told("queue")[-1])))
        else:
            s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360))) == hidden


@pytest.mark.parametrize("value, want", [(True, True), (False, False), ("no", True), (None, True), (0, True), (1, True)])
def test_a_damaged_mark_hides(value, want):
    job = yt.Job.from_dict({"rel": CLIP, "kind": "clip", "hide": value, "edited": 1, "copy_cover": 5})
    assert job.hide is want and job.edited is False and job.copy_cover == "" and not job.proved
    assert yt.Job.from_dict({"rel": CLIP}).hide is False                      # 1.64: the switch at the upload counts


# ------------------------------------------------------------------ a session of the uncovered file (list 5)
@needs_ffmpeg
@pytest.mark.parametrize("one_sound", [True, False])
@pytest.mark.parametrize("restart", [False, True])
def test_a_session_of_the_open_file_gets_no_byte_more(fake, tmp_path, bright, monkeypatch, one_sound, restart):
    monkeypatch.setattr(yt, "CHUNK", 16 * 1024)
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)
    s = _up(tmp_path, bright, {**ON, "clip_censor_on": False}, one_sound=one_sound)
    _index(s)
    s.add(kind="clip")
    s.tick(until=lambda: s.told("progress"))
    old = s.up.jobs[0].session
    assert old and not s.told("done")
    before = len(fake.sessions["s1"]["data"])
    assert before
    if restart:
        s = _up(tmp_path, bright, ON, jobs=json.loads(json.dumps(s.told("queue")[-1])), one_sound=one_sound)
    s.values = dict(ON)                                                       # without a tick of the window
    s.tick(n=900)
    assert s.told("done") and fake.inserts == 2 and len(fake.sessions["s1"]["data"]) == before
    assert not fake.sessions["s1"]["done"] and _covered(_sent(fake, tmp_path, "s2"), _all_boxes((640, 360)))


@needs_ffmpeg
def test_switched_on_between_two_chunks(fake, tmp_path, bright, monkeypatch):
    """In the middle of the sending loop, with nobody telling the thread."""
    monkeypatch.setattr(yt, "CHUNK", 16 * 1024)
    s = _up(tmp_path, bright, {**ON, "clip_censor_on": False})
    _index(s)
    s.add(kind="clip")
    real, sent = yt.send_chunk, []

    def chunk(access, session, *a, **k):
        if len(sent) == 2:
            s.values["clip_censor_on"] = True                                 # after the loop looked, before the bytes go
        got = real(access, session, *a, **k)
        sent.append(session)
        return got
    monkeypatch.setattr(yt, "send_chunk", chunk)
    s.tick(n=900)
    assert s.told("done") and fake.inserts == 2 and len(fake.sessions["s1"]["data"]) == 2 * 16 * 1024
    assert _covered(_sent(fake, tmp_path, "s2"), _all_boxes((640, 360)))


@needs_ffmpeg
def test_another_box_makes_another_copy(fake, tmp_path, bright, monkeypatch):
    monkeypatch.setattr(yt, "CHUNK", 8 * 1024)
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)
    s = _up(tmp_path, bright)
    _index(s)
    s.add(kind="clip")
    s.tick(until=lambda: s.told("progress"))
    assert not s.told("done") and s.up.jobs[0].copy_cover
    s.values.update(clip_censor_boxes=[MINE[:4]], clip_censor_formats=[MINE])
    s.tick(n=900)
    assert s.told("done") and fake.inserts == 2 and _covered(_sent(fake, tmp_path, "s2"), _all_boxes((640, 360), [MINE])) and s.copies() == []


@needs_ffmpeg
def test_after_a_restart_the_covered_copy_goes_on(fake, tmp_path, bright, monkeypatch):
    monkeypatch.setattr(yt, "CHUNK", 8 * 1024)
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)
    s = _up(tmp_path, bright)
    _index(s)
    s.add(kind="clip")
    s.tick(until=lambda: s.told("progress"))
    s = _up(tmp_path, bright, jobs=json.loads(json.dumps(s.told("queue")[-1])))
    monkeypatch.setattr(uc, "cover", lambda *_a: pytest.fail("made again"))
    s.tick(n=900)
    assert s.told("done") and fake.inserts == 1 and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))


@needs_ffmpeg
@pytest.mark.parametrize("choice", [ON, {}], ids=["covered", "as it is"])
def test_a_video_that_was_cut_off_is_told_as_that(fake, tmp_path, choice):
    whole = _make(tmp_path / "whole.mkv", (320, 180), seconds=8, tracks=2)
    data, part = open(whole, "rb").read(), str(tmp_path / "part.mkv")
    with open(part, "wb") as fh:
        fh.write(data[:len(data) * 2 // 3])
    assert yt.sound_tracks(part)[:2] == yt.sound_tracks(whole)[:2]            # its head still promises all of it
    s = _up(tmp_path, part, choice)
    _index(s)
    s.add(kind="clip")
    s.tick(until=lambda: "–" in str(s.told("status")[-1:]))                     # the first attempt says why
    said = str(s.told("status")[-1])
    assert "das Video ist unvollständig" in said and "Tonspur" not in said, said
    assert not fake.sessions and not s.told("done") and s.copies() == [] and open(s.path, "rb").read() == data[:len(data) * 2 // 3]


# ------------------------------------------------------------------ whatever goes wrong (list 4)
def _broken(monkeypatch, s, how):
    real = yt._ffmpeg
    if how == "encoder":
        monkeypatch.setattr(yt, "_ffmpeg", lambda args, stop, *a: (1, b"boom") if "[vout]" in args else real(args, stop, *a))
        return "ffmpeg konnte das Bild nicht verdecken"
    if how == "full":
        monkeypatch.setattr(yt, "_ffmpeg", lambda args, stop, *a: (1, b"x: No space left on device") if "[vout]" in args else real(args, stop, *a))
        return "die Festplatte ist voll"
    if how == "hangs":
        def ffmpeg(args, stop, *a):
            if "[vout]" in args:
                raise yt.YouTubeError("ffmpeg konnte das Bild nicht verdecken", "file")
            return real(args, stop, *a)
        monkeypatch.setattr(yt, "_ffmpeg", ffmpeg)
        return "ffmpeg konnte das Bild nicht verdecken"
    if how == "no room":
        usage = type("U", (), {"free": yt.COPY_RESERVE + 2 * os.path.getsize(s.path), "total": 1, "used": 0})
        monkeypatch.setattr(yt.shutil, "disk_usage", lambda _p: usage)        # enough for the copy of one sound, not for this one
        return "die Kopie mit verdeckten Namen"
    if how == "size":
        monkeypatch.setattr(clipedit, "probe", lambda *_a, **_k: clipedit.Info())
        return "die Bildgrösse ist nicht bekannt"
    if how == "dark":
        monkeypatch.setattr(clipedit, "lit_sides", lambda *_a: None)
        return "zu wenig zu sehen"
    if how == "aside":
        monkeypatch.setattr(clipedit, "lit_sides", lambda *_a: (24, (0.3, 0.0), (0.0, 0.0)))
        return "nicht in der Mitte"
    if how == "box":
        s.values["clip_censor_boxes"] = [[0.1, "x", 0.1, 0.1]]
        return "ein gemerkter Kasten ist nicht lesbar"
    if how == "bug":
        monkeypatch.setattr(uc, "places", lambda *_a: 1 / 0)
        return "ZeroDivisionError"
    if how == "smaller":                                                      # ffmpeg says 0, but it is another picture
        monkeypatch.setattr(uc, "size_of", lambda _p: (320, 180))
        return "ffmpeg konnte das Bild nicht verdecken"
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: None)
    return "ffmpeg fehlt"


@needs_ffmpeg
@pytest.mark.parametrize("one_sound", [True, False])
@pytest.mark.parametrize("how", ["encoder", "full", "hangs", "no room", "size", "dark", "aside", "box", "bug", "smaller", "no ffmpeg"])
def test_nothing_goes_up_and_the_reason_is_said(fake, tmp_path, bright, monkeypatch, how, one_sound):
    s = _up(tmp_path, bright, one_sound=one_sound)
    _index(s)
    s.add(kind="clip")
    looked, frame_at = {}, clipedit.frame_at

    def once(path, at, *a, **k):                              # every attempt looks at the same 24 pictures: read from the file once
        if at not in looked:
            looked[at] = frame_at(path, at, *a, **k)
        return looked[at]
    with monkeypatch.context() as m:
        m.setattr(clipedit, "frame_at", once)
        why = _broken(m, s, how)
        s.tick(n=yt.MAX_ATTEMPTS + 4)
        assert fake.inserts == 0 and not fake.sessions and not s.told("done") and not s.told("failed")
        assert [j.rel for j in s.up.jobs] == [CLIP] and s.copies() == []
        assert why in json.dumps(s.told("status")[-1], ensure_ascii=False), s.told("status")
    s.values = dict(ON)
    s.up._unsure.clear()
    s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))        # and it works once it can


@needs_ffmpeg
def test_when_the_graphics_card_gives_up_the_cpu_does_it_once(fake, tmp_path, bright, monkeypatch):
    monkeypatch.setattr(encoders, "detect", lambda _exe, *_a, **_k: {"h264_qsv": True, "libx264": True})
    s = _up(tmp_path, bright, {**ON, "clip_hw": "auto"})
    s.add(kind="clip")
    real, tried = yt._ffmpeg, []

    def ffmpeg(args, stop, *a):
        if "[vout]" in args:
            tried.append(args[args.index("-c:v") + 1])
            if tried[-1] == "h264_qsv":
                return 1, b"[h264_qsv @ 0] Error creating a MFX session: -9\nError while opening encoder"
        return real(args, stop, *a)
    monkeypatch.setattr(yt, "_ffmpeg", ffmpeg)
    s.tick()
    assert tried == ["h264_qsv", "libx264"] and s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))


# ------------------------------------------------------------------ while DBD is open (list 6)
@needs_ffmpeg
def test_no_ffmpeg_while_dbd_is_open(fake, tmp_path, bright, monkeypatch):
    s = _up(tmp_path, bright)
    s.add(kind="clip")
    s.up.game_open = lambda: True
    with monkeypatch.context() as m:
        m.setattr(yt, "_ffmpeg", lambda *_a, **_k: pytest.fail("ffmpeg was started"))
        s.tick(n=5)
    assert fake.inserts == 0 and len(s.up.jobs) == 1
    assert "wartet, bis DBD geschlossen ist (Namen verdecken)" in json.dumps(s.told("status")[-1], ensure_ascii=False)
    s.up.game_open = lambda: False
    s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))


@needs_ffmpeg
def test_one_that_is_to_go_up_at_once_is_covered_beside_dbd(fake, tmp_path, bright):
    s = _up(tmp_path, bright)
    s.add(kind="clip")
    s.up.game_open = s.up.hold_back = lambda: True
    s.up.paused = True
    s.tick(n=3)
    assert fake.inserts == 0
    s.up.hurry(s.up.jobs[0], True)
    s.up._command(*s.up.cmds.get_nowait())
    s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))        # never the file itself


@needs_ffmpeg
@pytest.mark.parametrize("what", ["dbd", "box"])
def test_the_run_ends_when_dbd_starts_or_a_box_moves(fake, tmp_path, monkeypatch, what):
    src = _make(tmp_path / "long.mkv", (1280, 720), seconds=20)
    s = _up(tmp_path, src)
    s.add(kind="clip")
    monkeypatch.setattr(yt, "COPY_POLL_S", 0.02)
    monkeypatch.setattr(uc.Cover, "video_args", lambda self, _ext: ["-c:v", "libx264", "-preset", "veryslow", "-pix_fmt", "yuv420p"])
    opened, real, codes = [False], subprocess.Popen, []
    s.up.game_open = lambda: opened[0]

    class Popen(real):
        def __init__(self, args, *a, **k):
            super().__init__(args, *a, **k)
            if "[vout]" in args:
                codes.append(self)
                if what == "dbd":
                    opened[0] = True
                else:
                    s.values["clip_censor_boxes"] = [[0.5, 0.5, 0.1, 0.1]]
    monkeypatch.setattr(yt.subprocess, "Popen", Popen)
    s._no_wait()
    began = time.monotonic()
    s.up._tick()
    assert len(codes) == 1 and codes[0].poll() not in (None, 0) and time.monotonic() - began < 30
    assert fake.inserts == 0 and s.copies() == [] and len(s.up.jobs) == 1


# ------------------------------------------------------------------ the sound beside it (list 7)
@needs_ffmpeg
def test_with_the_sound_box_off_every_track_goes_along(fake, tmp_path, bright):
    s = _up(tmp_path, bright, one_sound=False)
    s.add(kind="clip")
    s.tick()
    got = _sent(fake, tmp_path)
    assert s.told("done") and yt.sound_tracks(got)[0] == 5 and _covered(got, _all_boxes((640, 360)))
    for i in range(5):
        assert test_ytupload._stream(got, f"0:a:{i}") == test_ytupload._stream(bright, f"0:a:{i}") != b""


@needs_ffmpeg
def test_a_round_is_covered_and_mixed_in_one_run(fake, tmp_path, bright, monkeypatch):
    s = _up(tmp_path, bright, rel=ROUND, sources=("dbd", "mic"))
    s.add(kind="round", tracks=0b11111, hide=True)                            # he said yes to it
    real, runs = yt._ffmpeg, []
    monkeypatch.setattr(yt, "_ffmpeg", lambda args, *a: (runs.append(args), real(args, *a))[1])
    s.tick()
    got = _sent(fake, tmp_path)
    assert s.told("done") and _heard(got) == {"dbd", "mic"} and _covered(got, _all_boxes((640, 360)))
    assert len([a for a in runs if "-map" in a]) == 1


@needs_ffmpeg
@pytest.mark.parametrize("one_sound", [True, False])
def test_a_video_without_sound(fake, tmp_path, one_sound):
    s = _up(tmp_path, _make(tmp_path / "mute.mkv", tracks=0), one_sound=one_sound)
    s.add(kind="clip")
    s.tick()
    got = _sent(fake, tmp_path)
    assert s.told("done") and yt.sound_tracks(got)[0] == 0 and _covered(got, _all_boxes((640, 360)))


@needs_ffmpeg
def test_with_the_switch_off_all_is_as_before(fake, tmp_path, bright, monkeypatch):
    s = _up(tmp_path, bright, {**ON, "clip_censor_on": False}, one_sound=False)
    _index(s)
    s.add(kind="clip")
    s.up.game_open = lambda: True
    monkeypatch.setattr(yt, "write_copy", lambda *_a, **_k: pytest.fail("a copy was made"))
    s.tick()
    assert s.told("done") and open(_sent(fake, tmp_path), "rb").read() == open(s.path, "rb").read()


@needs_ffmpeg
@pytest.mark.parametrize("size", [0, 5])
def test_another_file_in_the_place_of_an_export_is_covered(fake, tmp_path, bright, size):
    """Put there by hand under the same name; or an index that does not say which file it was."""
    s = _up(tmp_path, bright)
    _index(s, edited=True, edited_size=size)
    s.add(kind="clip", edited=True)
    s = _up(tmp_path, bright, jobs=json.loads(json.dumps(s.told("queue")[-1])))
    s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))


def test_switched_on_while_the_queue_cannot_be_read(tmp_path):
    store = tmp_path / yt.QUEUE_FILE
    up = yt.Uploader(lambda *_a, **_k: None, store=str(store))
    store.write_text(json.dumps({"format": yt.QUEUE_FORMAT, "jobs": [{"rel": CLIP, "kind": "clip", "ident": "a"},
                                                                    {"rel": ROUND, "kind": "round", "ident": "b"}]}), encoding="utf-8")
    on = [True]
    up.choice = lambda: {"clip_censor_on": on[0]}
    up.latch()
    on[0] = False
    up.latch()
    up._load()
    assert [(j.hide, j.held) for j in up.jobs] == [(True, mine) for mine in (up.jobs[0].held, True)]


def test_a_round_that_waits_is_asked_about_when_the_switch_goes_on(tmp_path):
    """It was queued without the question; a clip needs none, nor does a round he said yes to."""
    said = []
    up = yt.Uploader(lambda *a, **_k: said.append(a))
    up._jobs_loaded = True
    up.jobs = [yt.Job(CLIP, ident="a"), yt.Job(ROUND, kind="round", ident="b"), yt.Job("c.mkv", kind="round", ident="c", hide=True)]
    up.choice = lambda: dict(ON)
    up.latch()
    up.latch()
    assert [(j.hide, j.held) for j in up.jobs] == [(True, False), (True, True), (True, False)] and not up._fits(up.jobs[1])
    assert len([a for a in said if "held" in a]) == 1
    up.release({}, "")
    up.latch()
    assert not any(j.held for j in up.jobs)


@needs_ffmpeg
def test_looking_for_an_encoder_ends_with_everything_else(fake, tmp_path, bright, monkeypatch):
    s = _up(tmp_path, bright)
    s.add(kind="clip")
    asked = []
    monkeypatch.setattr(encoders, "detect", DETECT)
    monkeypatch.setattr(encoders, "_KNOWN", {})
    plain, real = subprocess.run, yt._ffmpeg
    monkeypatch.setattr(subprocess, "run", lambda args, **k: pytest.fail("not to be stopped") if "-encoders" in args or "null" in args else plain(args, **k))
    monkeypatch.setattr(yt, "_ffmpeg", lambda args, *a: (asked.append(args), real(args, *a))[1])
    s.tick()
    assert any("-encoders" in a for a in asked) and s.told("done")


# ------------------------------------------------------------------ an import (list 9)
def _waits(hide):
    up = yt.Uploader(lambda *_a: None)
    up.jobs = [yt.Job(rel=CLIP, hide=hide)]
    return up


def test_an_import_does_not_show_a_name_in_what_waits():
    mine = {"clip_censor_on": True, "clip_censor_boxes": [MINE[:4]], "clip_censor_formats": [MINE], "clip_censor_style": "black"}
    data = {"clip_censor_on": False, "clip_censor_boxes": [], "clip_censor_formats": [], "clip_censor_style": "blur"}
    hint = yt.keep_sound(data, mine, _waits(True))
    assert data == mine and "Namen zensieren" in hint
    off = {**mine, "clip_censor_on": False}                                   # switched off since it was queued: the boxes still count
    data = {"clip_censor_on": True, "clip_censor_boxes": [], "clip_censor_formats": []}
    yt.keep_sound(data, off, _waits(True))
    assert data["clip_censor_boxes"] == [MINE[:4]] and data["clip_censor_on"] is True         # on: hides more
    data = {"clip_censor_on": False, "clip_censor_boxes": []}
    assert yt.keep_sound(data, off, _waits(False)) == "" and data["clip_censor_boxes"] == []
    assert yt.keep_sound(data, mine, yt.Uploader(lambda *_a: None)) == ""


# ------------------------------------------------------------------ the pages
class Page(App):
    def __init__(self, *a, **k):
        self.asked = []
        super().__init__(*a, **k)

    def _ask(self, title, text, go, **kw):
        self.asked.append((title, text, go, kw))


def _page(tmp_path, src, kind, choice=ON, yt_id="", **kw):
    s = _Sound(tmp_path, src, rel=CLIP if kind == "clip" else ROUND)
    if kind == "clip":
        _index(s, kind="clip", label="Coal Tower", seconds=2.0, yt=yt_id, **kw)
    else:
        obsrec.save_index(s.folder, [obsrec.Recording(t=100.0, file=ROUND, label="Coal Tower", role="killer", killer="The Nurse", end=1300.0,
                                                      yt=yt_id, extra={"tracks": 0b11111})])
    s.app = Page(s.folder, s.up)
    s.app.settings.update(choice)
    s.up.choice = s.app._yt_hidden
    s.app.marked = s.app.entry(kind)
    s.app.marked.size = os.path.getsize(s.path)                               # as list_clips fills it
    return s


@needs_ffmpeg
@pytest.mark.parametrize("again", [False, True])
def test_a_round_asks_first(fake, tmp_path, bright, again):
    s = _page(tmp_path, bright, "round", yt_id="old" if again else "")
    press = (lambda: s.app._rec_youtube_again(s.app.marked)) if again else s.app._rec_youtube
    press()
    assert len(s.app.asked) == 1 and not s.up.jobs and s.up.cmds.empty()      # „Abbrechen“: nothing was queued
    _title, text, go, kw = s.app.asked[0]
    assert kw["ok_text"] == "Verdeckt hochladen" and "no" not in kw and "Ergebnisbildschirm" in text and "bleiben lesbar" in text
    assert "alle Namen" not in text and "ungefähr 29 Minuten" in text        # (the CPU: ON)
    s.app.settings["clip_censor_on"] = False                                  # what he said yes to counts
    go()
    s.drain()
    assert [j.hide for j in s.up.jobs] == [True]
    s.tick()
    assert s.told("done") and _covered(_sent(fake, tmp_path), _all_boxes((640, 360)))


def test_a_round_is_not_asked_about_with_the_switch_off(tmp_path):
    src = tmp_path / "x.mkv"
    src.write_bytes(b"\x1a\x45\xdf\xa3" + b"v" * 5000)
    s = _page(tmp_path, str(src), "round", {**ON, "clip_censor_on": False})
    s.app._rec_youtube()
    s.drain()
    assert not s.app.asked and [j.hide for j in s.up.jobs] == [False]


def test_a_yes_is_for_the_file_that_lay_there(tmp_path):
    src = tmp_path / "x.mkv"
    src.write_bytes(b"\x1a\x45\xdf\xa3" + b"v" * 5000)
    s = _page(tmp_path, str(src), "round")
    s.app._rec_youtube()
    with open(s.path, "wb") as fh:
        fh.write(b"\x1a\x45\xdf\xa3" + b"another one" * 900)
    s.app.asked[0][2]()
    s.drain()
    assert not s.up.jobs and s.app.informed


@pytest.mark.parametrize("edited", [False, True])
def test_a_clip_takes_its_proof_along(tmp_path, edited):
    src = tmp_path / "x.mkv"
    src.write_bytes(b"\x1a\x45\xdf\xa3" + b"v" * 5000)
    s = _page(tmp_path, str(src), "clip", edited=edited)
    s.app._clip_enqueue(s.app.marked)
    s.drain()
    assert [(j.hide, j.edited, j.proved) for j in s.up.jobs] == [(True, edited, True)] and not s.app.asked


def test_an_export_replaced_since_the_list_was_read_is_no_export(tmp_path):
    """The page reads the clips every 20 s: what lies there now counts, not the size the list has."""
    src = tmp_path / "x.mkv"
    src.write_bytes(b"\x1a\x45\xdf\xa3" + b"v" * 5000)
    s = _page(tmp_path, str(src), "clip", edited=True)
    with open(s.path, "wb") as fh:
        fh.write(b"\x1a\x45\xdf\xa3" + b"another one" * 900)
    s.app._clip_enqueue(s.app.marked)
    s.drain()
    assert [(j.hide, j.edited) for j in s.up.jobs] == [(True, False)] and s.up._wish(s.up.jobs[0]) is not None


def test_the_app_tells_the_thread_what_is_chosen_and_whether_dbd_is_open(monkeypatch):
    """The wires of the real start, without its window."""
    from types import SimpleNamespace
    from fogscout import app_youtube
    from fogscout.config import DEFAULTS
    monkeypatch.setattr(app_youtube.ytupload.Uploader, "start", lambda self: None)
    app = app_youtube.YouTubeUpload()
    app.events, app.data_dir, app.settings, app._youtube_setting = None, "", {"youtube_client_id": "x"}, lambda **_k: None
    app.recorder = SimpleNamespace(awaited=lambda *_a: False)
    app._youtube_init()
    up = app.youtube
    assert up.choice() == {k: DEFAULTS[k] for k in uc.KEYS} and not uc.wanted(up.choice()) and up.game_open() is False
    app.settings.update(clip_censor_on=True, clip_censor_boxes=[MINE[:4]])
    app.game = object()
    assert uc.wanted(up.choice()) and up.choice()["clip_censor_boxes"] == [MINE[:4]] and up.game_open() is True


def test_the_windows_tick_marks_what_waits(tmp_path):
    """The thread may be busy: switched on and off again between two of its rounds still counts."""
    src = tmp_path / "x.mkv"
    src.write_bytes(b"\x1a\x45\xdf\xa3" + b"v" * 5000)
    s = _page(tmp_path, str(src), "clip", {**ON, "clip_censor_on": False})
    s.add(kind="clip")
    app = s.app
    app._yt_pause_wanted, app._yt_sent, app._yt_folder, app._yt_folder_at = (lambda: False), None, (s.folder, ""), time.time()
    app._youtube_tick()
    assert [j.hide for j in s.up.jobs] == [False]
    app.settings["clip_censor_on"] = True
    app._youtube_tick()
    app.settings["clip_censor_on"] = False
    app._youtube_tick()
    assert [j.hide for j in s.up.jobs] == [True] and s.up._wish(s.up.jobs[0]) is not None


@pytest.mark.parametrize("name, said, want", [("a.mp4", True, True), ("a.mp4", False, False), ("a.mp4", None, False), ("a.png", True, False)])
def test_only_an_export_of_the_editor_gets_the_proof(tmp_path, name, said, want):
    from types import SimpleNamespace
    from fogscout.app_recordings import RecordingsTab
    added, sent, out = [], [], str(tmp_path / name)
    app = SimpleNamespace(recorder=SimpleNamespace(folder=lambda: str(tmp_path), add_clip=lambda **m: added.append(m)),
                          _in_clips=lambda _p: True, _yt_auto_clip=lambda *a, **k: sent.append(k["edited"]))
    r = SimpleNamespace(t=1.0, map_id="", label="", role="", killer="", farming=False)
    win = SimpleNamespace(saved_mix={}, saved_seconds={out: 3.0}, saved_shared={}, saved_key={out: filekey.FileKey("V", name, "4321-0")},
                          saved_edited={} if said is None else {out: said})
    RecordingsTab._clip_saved(app, r, out, win)
    assert added[0]["edited"] is want and added[0]["edited_size"] == (4321 if want else 0) and sent == ([] if name.endswith("png") else [want])
    assert obsrec.Clip(file=name).edited is False                             # F8, marks, adopted ones: nobody says so


@pytest.mark.parametrize("takes", [True, False])
def test_an_export_with_readable_names_is_not_sent_by_itself(tmp_path, takes):
    """FSC-0131: cut or zoomed the names lie where the upload hides none."""
    from types import SimpleNamespace
    from fogscout.app_recordings import RecordingsTab
    added, sent, told, out = [], [], [], str(tmp_path / "a.mp4")
    app = SimpleNamespace(recorder=SimpleNamespace(add_clip=lambda **m: added.append(m)), _yt_takes_clips=lambda: takes,
                          _yt_auto_clip=lambda *a, **k: sent.append(a), _note=lambda *a: told.append(a))
    r = SimpleNamespace(t=1.0, map_id="", label="", role="", killer="", farming=False)
    win = SimpleNamespace(saved_mix={}, saved_seconds={out: 3.0}, saved_shared={}, saved_key={out: filekey.FileKey("V", "a.mp4", "4321-0")},
                          saved_edited={out: False}, saved_open={out: True}, saved_moved={out: True})
    RecordingsTab._clip_saved(app, r, out, win)
    assert not sent and added[0]["edited"] is False and added[0]["moved"] is True and len(told) == takes and all("a.mp4" in t[1] for t in told)


def test_the_index_says_which_clips_were_cut(tmp_path):
    """FSC-0131: what is made of such a clip has its names where no upload hides them. One of before does not say."""
    from types import SimpleNamespace
    from fogscout.app_recordings import RecordingsTab
    cdir = obsrec.clips_dir(str(tmp_path))
    os.makedirs(cdir)
    kinds = {"f8.mp4": ("instant", None), "old.mp4": ("clip", None), "as.mp4": ("clip", False), "zoom.mp4": ("clip", True)}
    obsrec.save_clips(cdir, [obsrec.Clip(file=f, t=float(k), kind=kind, moved=m) for k, (f, (kind, m)) in enumerate(kinds.items())])
    assert {c.file: c.moved for c in obsrec.load_clips(cdir)} == {f: m for f, (_k, m) in kinds.items()}
    with open(os.path.join(cdir, obsrec.CLIPS_INDEX), encoding="utf-8") as fh:
        assert ["moved" in line for line in fh] == [False, False, True, True]
    rounds = [obsrec.Recording(t=1.0, file="zoom.mkv", pre="zoom (Vorlauf).mkv"), obsrec.Recording(t=2.0, file="Farming/b.mkv")]
    app = SimpleNamespace(recorder=SimpleNamespace(folder=lambda: str(tmp_path)), _rec_index=lambda _folder: (rounds, {}))

    def moved(*path):
        return RecordingsTab._names_moved(app, os.path.join(*path))
    assert [moved(cdir, f) for f in kinds] == [False, True, False, True] and moved(cdir, "not listed.mp4")
    assert not any(moved(str(tmp_path), *f) for f in (("zoom.mkv",), ("zoom (Vorlauf).mkv",), ("Farming", "b.mkv")))
    assert moved(str(tmp_path), "elsewhere", "zoom.mp4") and moved(str(tmp_path), "friend.mp4")       # imported: it may have been cut
    app.recorder.folder = lambda: None
    assert moved(cdir, "zoom.mp4")


def test_the_index_says_which_clips_hid_their_names_themselves(tmp_path):
    """Only the very file that was exported so; every entry of its name has to say it."""
    from types import SimpleNamespace
    from fogscout.app_recordings import RecordingsTab
    cdir = obsrec.clips_dir(str(tmp_path))
    os.makedirs(cdir)
    clips = {"short.mp4": dict(hid=True, edited=True, edited_size=5), "other.mp4": dict(hid=True, edited=True, edited_size=6),
             "before.mp4": dict(edited=True, edited_size=5), "twice.mp4": dict(hid=True, edited=True, edited_size=5)}
    rows = [obsrec.Clip(file=f, t=float(k), moved=False, **v) for k, (f, v) in enumerate(clips.items())]
    obsrec.save_clips(cdir, [*rows, obsrec.Clip(file="twice.mp4", t=9.0)])
    for f in clips:
        with open(os.path.join(cdir, f), "wb") as fh:
            fh.write(b"12345")
    app = SimpleNamespace(recorder=SimpleNamespace(folder=lambda: str(tmp_path)))

    def hid(*path):
        return RecordingsTab._names_hid(app, os.path.join(*path))
    assert [hid(cdir, f) for f in clips] == [True, False, False, False] and not hid(cdir, "gone.mp4") and not hid(str(tmp_path), "short.mp4")
    with open(os.path.join(cdir, obsrec.CLIPS_INDEX), "w", encoding="utf-8") as fh:
        fh.write("{broken")
    assert not hid(cdir, "short.mp4")


@pytest.mark.parametrize("lang", ["de", "en", "it", "ru", "zh", "ja", "ko"])
def test_the_question_in_every_language(tmp_path, lang):
    src = tmp_path / "x.mkv"
    src.write_bytes(b"\x1a\x45\xdf\xa3" + b"v" * 5000)
    s = _page(tmp_path, str(src), "round")
    before = i18n.current()
    try:
        i18n.set_language(lang)
        text = s.app._yt_round_text(1200.0, 5_000_000_000)
    finally:
        i18n.set_language(before)
    assert "{" not in text and text.count("\n\n") == 2 and any(c.isdigit() for c in text)
    assert lang == "de" or "Namen" not in text
