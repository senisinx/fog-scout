"""FSC-0037: „Export prüfen“ in a montage of different picture formats – what is looked at is what the export shows (each
recording fitted into the first one's picture, then the crop), and a finding comes back onto the recording's own picture.
Generated pictures and real exports with ffmpeg; nothing is sent (a fake transport)."""
import os
import subprocess
import sys
import types

import pytest
from PIL import Image, ImageChops, ImageDraw, ImageStat

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import askai, clipedit, highlights, imageedit, obsrec, sequence  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402
from fogscout.editorclaude import ClaudeMixin  # noqa: E402

import test_montage  # noqa: E402
from test_claude_pictures import KEY, FakeOpener, _decoded, _pump  # noqa: E402

FF = obsrec.ffmpeg_exe()
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
qapp, reg = test_montage.qapp, test_montage.reg                              # the fixtures
WIDE, NORMAL = (840, 360), (480, 270)                                        # 21:9 and 16:9
EDGES = {"left": (230, 30, 30), "right": (30, 200, 30), "top": (40, 60, 230), "bottom": (230, 220, 30)}


def _picture(size, light):
    """A grey picture with a coloured stripe along every edge and a white block right of the middle."""
    w, h = size
    img = Image.new("RGB", size, (light, light, light))
    d, t = ImageDraw.Draw(img), 24
    d.rectangle((0, 0, w, t), fill=EDGES["top"])
    d.rectangle((0, h - t, w, h), fill=EDGES["bottom"])
    d.rectangle((0, 0, t, h), fill=EDGES["left"])
    d.rectangle((w - t, 0, w, h), fill=EDGES["right"])
    d.rectangle((w * 6 // 10, h * 4 // 10, w * 7 // 10, h * 6 // 10), fill=(250, 250, 250))
    return img


def _recording(tmp_path, name, size, light):
    png, out = str(tmp_path / (name + ".png")), str(tmp_path / (name + ".mp4"))
    _picture(size, light).save(png)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "15", "-i", png, "-t", "4",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-pix_fmt", "yuv420p", out],
                   check=True, timeout=120)
    return out


@pytest.fixture(params=[(WIDE, NORMAL), (NORMAL, WIDE)], ids=["16:9 in 21:9", "21:9 in 16:9"])
def two(request, tmp_path):
    paths = [_recording(tmp_path, n, size, light) for n, size, light in zip("ab", request.param, (90, 150))]
    return paths, [clipedit.probe(p, FF) for p in paths]


def _state(paths, crop=None, boxes=(), parts=None):
    return sequence.EditState(parts or [Part(0, 2), Part(1, 3, src=1)], crop=crop, boxes=[list(b) for b in boxes],
                              censor_on=bool(boxes), censor_style="black", sources=list(paths))


def _check(base, infos, s, height=highlights.CHECK_H):
    editor = types.SimpleNamespace(ffmpeg=FF, info=infos[0])
    return ClaudeMixin._cut_picture(editor, base)(base.sources[s], infos[s], 1.5, height)


def _export(base, tmp_path, t):
    out = str(tmp_path / "export.mp4")
    edit = clipedit.Edit(base.parts, crop=base.crop, sources=base.sources)
    ok, why = clipedit.export(base.sources[0], edit, out, "exact", FF, censor=base.boxes, censor_style=base.censor_style)
    assert ok, why
    info = clipedit.probe(out, FF)
    return clipedit.frame_at(out, t, info.height, info, FF)


def _off(a, b):
    """The mean difference of two pictures (0–255), and that of their worst column and row."""
    d = ImageChops.difference(a.convert("RGB"), b.convert("RGB").resize(a.size, Image.BILINEAR)).convert("L")
    lines = [d.resize((d.width, 1), Image.BOX), d.resize((1, d.height), Image.BOX)]
    return ImageStat.Stat(d).mean[0], max(x.getextrema()[1] for x in lines)


# the crop in fractions of the first recording's picture: through the borders, along an edge of the fitted picture, none
CROPS = [None, (0.0, 0.0, 0.5, 1.0), (0.1, 0.0, 0.35, 1.0), (0.0, 0.1, 1.0, 0.5), (0.55, 0.3, 0.45, 0.7)]


@pytest.mark.parametrize("crop", CROPS, ids=["whole", "left half", "over the edge", "upper part", "corner"])
@pytest.mark.parametrize("s", [0, 1], ids=["first", "second"])
def test_the_check_looks_at_the_picture_of_a_real_export(two, tmp_path, crop, s):
    paths, infos = two
    base = _state(paths, crop, boxes=[(0.6, 0.4, 0.1, 0.2)])                  # the white block, on each own picture
    seen, real = _check(base, infos, s), _export(base, tmp_path, 1.0 + 2 * s)
    assert seen.width / seen.height == pytest.approx(real.width / real.height, rel=0.02)
    mean, line = _off(seen, real)
    assert mean < 4 and line < 60, (mean, line)


def test_what_is_at_the_edge_of_the_export_is_in_the_check_and_only_that(two):
    """Without an export, by the colours: with the crop through the middle one of the side stripes is left."""
    paths, infos = two
    for crop, there, gone in (((0.0, 0.0, 0.5, 1.0), "left", "right"), ((0.5, 0.0, 0.5, 1.0), "right", "left")):
        img = _check(_state(paths, crop), infos, 1)

        def shown(name):
            r, g, b = EDGES[name]
            return sum(abs(p[0] - r) + abs(p[1] - g) + abs(p[2] - b) < 90 for p in img.getdata())
        assert shown(there) > 200 and shown(gone) == 0 and shown("top") > 200 and shown("bottom") > 200
    whole = _check(_state(paths), infos, 1)                                   # with the export's black borders
    beside = infos[0].width > infos[1].width
    assert max(whole.getpixel((2, whole.height // 2) if beside else (whole.width // 2, 2))) < 30


def test_the_boxes_are_hidden_before_anything_is_fitted_or_cut(two):
    paths, infos = two
    for crop in (None, (0.0, 0.0, 0.9, 1.0)):
        for s in (0, 1):
            open_, hidden = (_check(_state(paths, crop, b), infos, s).convert("L") for b in ((), [(0.55, 0.35, 0.2, 0.3)]))
            assert open_.getextrema()[1] > 235 and hidden.getextrema()[1] < 220


@pytest.mark.parametrize("crop", [None, (0.21, 0.13, 0.37, 0.61)])
def test_a_single_recording_looks_as_before(two, crop):
    paths, infos = two
    base = _state(paths[:1], crop, [(0.6, 0.4, 0.1, 0.2)], parts=[Part(0, 2)])
    old = clipedit.frame_at(paths[0], 1.5, highlights.CHECK_H, infos[0], FF)
    old = imageedit.censor_area(old, base.boxes[0], "black")
    if crop:
        old = old.crop(imageedit.box_px(crop, old.size))
    new = _check(base, infos, 0)
    assert new.size == old.size and new.tobytes() == old.tobytes()


# ------------------------------------------------------------------ the way back
def _fitted_px(first, own):
    """Where the second recording's picture lies in the first one's (this test's own sum, for the expected values)."""
    k = min(first[0] / own[0], first[1] / own[1])
    w, h = own[0] * k, own[1] * k
    return (first[0] - w) / 2, (first[1] - h) / 2, w, h


CROP = (0.05, 0.05, 0.9, 0.9)


@pytest.mark.parametrize("crop", [None, CROP], ids=["whole", "crop"])
def test_a_finding_lands_on_the_right_recording(qapp, reg, two, tmp_path, monkeypatch, crop):
    """The model sees the white block in a still of the second recording: the suggested box is the block there."""
    paths, infos = two
    first, own = ((i.width, i.height) for i in infos)
    x, y, w, h = _fitted_px(first, own)
    cx, cy, cw, ch = crop or (0.0, 0.0, 1.0, 1.0)

    def on_still(bx, by, bw, bh):
        """A box on the recording's own picture → on the still."""
        return [((x + bx * w) / first[0] - cx) / cw, ((y + by * h) / first[1] - cy) / ch, bw * w / first[0] / cw,
                bh * h / first[1] / ch]
    in_border = [0.0, 0.3, x / first[0] * 0.6, 0.2] if x else [0.3, 0.0, 0.2, y / first[1] * 0.6]
    over_border = [0.0, 0.3, x / first[0] + 0.2, 0.2] if x else [0.3, 0.0, 0.2, y / first[1] + 0.2]
    findings = [{"at": 4.5, "kind": "name", "why": "block", "box": on_still(0.6, 0.4, 0.1, 0.2)},
                {"at": 5.5, "kind": "name", "why": "border", "box": in_border},
                {"at": 6.5, "kind": "chat", "why": "over", "box": over_border},
                {"at": 0.5, "kind": "name", "why": "first", "box": [0.2, 0.2, 0.1, 0.1]}]
    fake = FakeOpener({"summary": "x", "findings": findings})
    monkeypatch.setattr(askai, "OPENER", fake)
    win = test_montage._window(qapp, paths[0], tmp_path, reg)
    try:
        win.timeline.dropped.emit(paths[1])
        assert _pump(qapp, lambda: len(win.parts) == 2)
        assert sequence.duration(win.parts) == pytest.approx(8.0, abs=0.2)
        if crop:
            win.crop_box.setCurrentIndex(win.crop_box.findData("free"))
            win.preview.set_crop(crop)
        win._commit()
        assert win._state().crop == crop
        win.claude_key, win.claude_frame = (lambda: KEY), (lambda: True)
        win._claude_refresh()
        win.claude_check()
        assert _pump(qapp, lambda: not win._claude_busy, 60)
        stills = [_decoded(b) for b in fake.bodies[0]["messages"][0]["content"] if b["type"] == "image"]
        want = first[0] * cw / (first[1] * ch)
        assert [s.width / s.height for s in stills] == pytest.approx([want] * len(stills), rel=0.02)      # all the same
        win.finding_pick(1)
        (sx, sy, sw, sh, t0, t1), = win.preview.suggest
        assert (sx, sy, sw, sh) == pytest.approx((0.6, 0.4, 0.1, 0.2), abs=0.01) and t0 <= 0.5 <= t1
        win.preview.set_suggest([])                       # a finding without a box leaves an earlier suggestion as it is
        win.finding_pick(2)
        assert win.preview.suggest == [] and win.pos == pytest.approx(5.5)                          # only the jump
        win.finding_pick(3)
        (sx, sy, sw, sh, _t, _u), = win.preview.suggest                                             # only what is picture
        assert min(sx, sy) >= 0 and min(sx, sy) < 0.05 and sx + sw <= 1 and sy + sh <= 1
        win.finding_pick(0)
        box, = win.preview.suggest
        assert box[:4] == pytest.approx([cx + 0.2 * cw, cy + 0.2 * ch, 0.1 * cw, 0.1 * ch], abs=0.01)
        # the thumbnail of a moment in the second recording: the size and the cut of the finished clip
        saved = []
        win.on_saved = saved.append
        win._thumb = ("", (5.5, paths[1], infos[1], 1.5), win._state())
        win.thumb_save()
        assert _pump(qapp, lambda: saved, 30)
        with Image.open(saved[0]) as img:
            assert img.size == pytest.approx((first[0] * cw, first[1] * ch), abs=2)
    finally:
        win.close()
