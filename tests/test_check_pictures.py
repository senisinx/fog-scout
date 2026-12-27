"""FSC-0037: „Export prüfen“ in a montage of different picture formats – what is looked at is what the export shows (each
recording fitted into the first one's picture, then the crop), and a finding comes back onto the recording's own picture.
Generated pictures and real exports with ffmpeg; nothing is sent (a fake transport)."""
import os
import subprocess
import sys
import threading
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
TALL = (1280, 720)                                                           # higher than a still of the check
COLOURS = {"a": (150, 60, 150), "b": (50, 130, 130)}                         # which recording a picture is of
EDGES = {"left": (230, 30, 30), "right": (30, 200, 30), "top": (40, 60, 230), "bottom": (230, 220, 30)}


def _picture(size, colour):
    """A picture in the recording's colour with a coloured stripe along every edge and a white block right of the middle."""
    w, h = size
    img = Image.new("RGB", size, colour)
    d, t = ImageDraw.Draw(img), 24
    d.rectangle((0, 0, w, t), fill=EDGES["top"])
    d.rectangle((0, h - t, w, h), fill=EDGES["bottom"])
    d.rectangle((0, 0, t, h), fill=EDGES["left"])
    d.rectangle((w - t, 0, w, h), fill=EDGES["right"])
    d.rectangle((w * 6 // 10, h * 4 // 10, w * 7 // 10, h * 6 // 10), fill=(250, 250, 250))
    return img


def _recording(tmp_path, name, size, seconds=4):
    png, out = str(tmp_path / (name + ".png")), str(tmp_path / (name + ".mp4"))
    _picture(size, COLOURS[name]).save(png)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "15", "-i", png,
                    "-t", str(seconds), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-pix_fmt", "yuv420p", out],
                   check=True, timeout=120)
    return out


@pytest.fixture(params=[(WIDE, NORMAL), (NORMAL, WIDE), (TALL, WIDE)],
                ids=["16:9 in 21:9", "21:9 in 16:9", "21:9 in high 16:9"])
def two(request, tmp_path):
    assert WIDE[1] < highlights.CHECK_H < TALL[1]
    paths = [_recording(tmp_path, n, size) for n, size in zip("ab", request.param)]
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
    """The mean difference of two pictures (0–255), and that of their worst column and row – of two side by side the better
    one: in a still smaller than the export an edge may lie up to one of its pixels beside."""
    d = ImageChops.difference(a.convert("RGB"), b.convert("RGB").resize(a.size, Image.BILINEAR)).convert("L")
    lines = [d.resize((d.width, 1), Image.BOX), d.resize((1, d.height), Image.BOX)]
    worst = [max(min(pair) for pair in zip(v, v[1:])) for v in (list(x.getdata()) for x in lines)]
    return ImageStat.Stat(d).mean[0], max(worst)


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
    beside = infos[0].width / infos[0].height > infos[1].width / infos[1].height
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


def _on_still(infos, crop, box):
    """A box on the second recording's own picture → on the still of the montage."""
    first, own = ((i.width, i.height) for i in infos)
    x, y, w, h = _fitted_px(first, own)
    cx, cy, cw, ch = crop or (0.0, 0.0, 1.0, 1.0)
    return [((x + box[0] * w) / first[0] - cx) / cw, ((y + box[1] * h) / first[1] - cy) / ch, box[2] * w / first[0] / cw,
            box[3] * h / first[1] / ch]


def _which(img):
    """The recording a still is of, by the colour of the most of it."""
    w, h = img.size
    middle = img.convert("RGB").crop((w * 4 // 10, h * 45 // 100, w // 2, h * 55 // 100))
    pixel = middle.resize((1, 1), Image.BOX).getpixel((0, 0))
    return min(COLOURS, key=lambda n: sum(abs(p - c) for p, c in zip(pixel, COLOURS[n])))


def _sent(fake):
    """[(second in its label, recording)] of the stills in the last request."""
    content = fake.bodies[-1]["messages"][0]["content"]
    labels = [b["text"].split(" at ")[1].split()[0] for b in content
              if b["type"] == "text" and b["text"].startswith("Still")]
    pictures = [_decoded(b) for b in content if b["type"] == "image"]
    assert len(labels) == len(pictures)
    return [(float(t), _which(p)) for t, p in zip(labels, pictures)]


@pytest.fixture
def montage(qapp, reg, tmp_path, monkeypatch):
    """The window with both recordings (4 s each) one behind the other; the provider answers what ``ask`` is given."""
    fake, windows = FakeOpener({}), []
    monkeypatch.setattr(askai, "OPENER", fake)

    def make(paths, crop=None):
        win = test_montage._window(qapp, paths[0], tmp_path, reg)
        windows.append(win)
        for n, path in enumerate(paths[1:], 2):
            win.timeline.dropped.emit(path)
            assert _pump(qapp, lambda n=n: len(win.parts) == n)
        if crop:
            win.crop_box.setCurrentIndex(win.crop_box.findData("free"))
            win.preview.set_crop(crop)
        win._commit()
        assert win._state().crop == crop
        win.claude_key, win.claude_frame = (lambda: KEY), (lambda: True)
        win._claude_refresh()

        def ask(call="claude_check", **answer):
            fake.answer = {"summary": "", "findings": [], **answer}
            before = len(fake.bodies)
            getattr(win, call)()
            assert _pump(qapp, lambda: not win._claude_busy, 60)
            return _sent(fake) if len(fake.bodies) > before else None
        return win, ask
    yield make
    for win in windows:
        win.close()


ALL = [(0.5, "a"), (1.5, "a"), (2.5, "a"), (3.5, "a"), (4.5, "b"), (5.5, "b"), (6.5, "b"), (7.5, "b")]


def _fails(monkeypatch, path, *seconds):
    """No picture can be read there (every one of the recording without ``seconds``)."""
    real = clipedit.frame_at

    def frame_at(p, t, height, *a, **k):
        broken = os.path.normcase(p) == os.path.normcase(path) and height == highlights.CHECK_H and (
            not seconds or any(abs(t - x) < 0.1 for x in seconds))
        return None if broken else real(p, t, height, *a, **k)
    monkeypatch.setattr(clipedit, "frame_at", frame_at)


@pytest.mark.parametrize("crop", [None, CROP], ids=["whole", "crop"])
def test_a_finding_lands_on_the_right_recording(two, montage, tmp_path, monkeypatch, qapp, crop):
    """The model sees the white block in a still of the second recording: the suggested box is the block there."""
    paths, infos = two
    first, own = ((i.width, i.height) for i in infos)
    x, y, _w, _h = _fitted_px(first, own)
    cx, cy, cw, ch = crop or (0.0, 0.0, 1.0, 1.0)
    in_border = [0.0, 0.3, x / first[0] * 0.6, 0.2] if x else [0.3, 0.0, 0.2, y / first[1] * 0.6]
    over_border = [0.0, 0.3, x / first[0] + 0.2, 0.2] if x else [0.3, 0.0, 0.2, y / first[1] + 0.2]
    win, ask = montage(paths, crop)
    assert sequence.duration(win.parts) == pytest.approx(8.0, abs=0.2)
    here = threading.current_thread()
    measured, real = [], clipedit.fitted

    def fitted(*a):
        measured.append(threading.current_thread())
        return real(*a)
    monkeypatch.setattr(clipedit, "fitted", fitted)
    assert ask(findings=[{"at": 4.5, "kind": "name", "why": "block", "box": _on_still(infos, crop, (0.6, 0.4, 0.1, 0.2))},
                         {"at": 5.5, "kind": "name", "why": "border", "box": in_border},
                         {"at": 6.5, "kind": "chat", "why": "over", "box": over_border},
                         {"at": 7.5, "kind": "other", "why": "menu", "box": []},
                         {"at": 0.5, "kind": "name", "why": "first", "box": [0.2, 0.2, 0.1, 0.1]}]) == ALL
    assert measured and here not in measured                                  # Codex 7: never the window's thread
    want = first[0] * cw / (first[1] * ch)
    stills = [_decoded(b) for b in montage_pictures()]
    assert [s.width / s.height for s in stills] == pytest.approx([want] * len(ALL), rel=0.02)               # all the same
    assert "Standbildern geprüft" not in win.cl_status.text()                 # all of them were
    win.finding_pick(1)
    (sx, sy, sw, sh, t0, t1), = win.preview.suggest
    assert (sx, sy, sw, sh) == pytest.approx((0.6, 0.4, 0.1, 0.2), abs=0.01)
    assert (t0, t1) == pytest.approx((0, 2.5), abs=0.05)
    win.finding_pick(2)                                                       # Codex 9: its own one before is gone
    assert win.preview.suggest == [] and win.preview.suggest_of is None and win.pos == pytest.approx(5.5)
    assert "4" not in win.status.text()                                       # … and what was said about it
    win.finding_pick(3)
    (sx, sy, sw, sh, _t, _u), = win.preview.suggest                           # only what is picture
    assert min(sx, sy) >= 0 and min(sx, sy) < 0.05 and sx + sw <= 1 and sy + sh <= 1
    win.finding_pick(4)
    assert win.preview.suggest == [] and win.pos == pytest.approx(7.5)
    win.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])                          # „Text finden“: not a finding's
    win.finding_pick(2)
    assert win.preview.suggest == [[0.1, 0.1, 0.2, 0.05]]
    win.finding_pick(0)
    box, = win.preview.suggest
    assert box[:4] == pytest.approx([cx + 0.2 * cw, cy + 0.2 * ch, 0.1 * cw, 0.1 * ch], abs=0.01)


def montage_pictures():
    return [b for b in askai.OPENER.bodies[-1]["messages"][0]["content"] if b["type"] == "image"]


def test_a_finding_belongs_to_a_still_that_was_sent(two, montage, monkeypatch):
    """Codex 6: the last still of the first recording is missing. A finding right before the cut is one of the still behind
    it – the nearest there is."""
    paths, infos = two
    win, ask = montage(paths)
    _fails(monkeypatch, paths[0], 3.5)
    box = _on_still(infos, None, (0.6, 0.4, 0.1, 0.2))
    assert ask(findings=[{"at": 3.9, "kind": "name", "why": "", "box": box}]) == [s for s in ALL if s[0] != 3.5]
    assert "7 von 8 Standbildern geprüft" in win.cl_status.text()
    win.finding_pick(0)
    (sx, sy, sw, sh, t0, t1), = win.preview.suggest
    assert win.pos == pytest.approx(4.5) and (sx, sy, sw, sh) == pytest.approx((0.6, 0.4, 0.1, 0.2), abs=0.01)
    assert (t0, t1) == pytest.approx((0, 2.5), abs=0.05)


def test_a_recording_that_cannot_be_fitted_is_not_measured_again_in_the_window(two, montage, monkeypatch):
    """Codex 7: ffmpeg does not say where it lies – its stills are missing, a finding there belongs to one that was sent."""
    paths, _infos = two
    win, ask = montage(paths)
    asked = []
    monkeypatch.setattr(clipedit, "_FITTED", {})
    real = clipedit.fitted

    def fitted(info, first, ffmpeg=None):
        asked.append(threading.current_thread())
        return None if (info.width, info.height) != (first.width, first.height) else real(info, first, ffmpeg)
    monkeypatch.setattr(clipedit, "fitted", fitted)
    assert ask(findings=[{"at": 5.0, "kind": "name", "why": "", "box": [0.2, 0.3, 0.1, 0.1]}]) == ALL[:4]
    assert threading.current_thread() not in asked and "4 von 8 Standbildern geprüft" in win.cl_status.text()
    win.finding_pick(0)
    assert win.pos == pytest.approx(3.5) and win.preview.suggest[0][:4] == pytest.approx([0.2, 0.3, 0.1, 0.1], abs=0.001)


def test_nothing_found_in_some_of_the_stills_says_so(two, montage, monkeypatch):
    paths, _infos = two
    win, ask = montage(paths)
    _fails(monkeypatch, paths[1])
    assert ask() == ALL[:4] and "4 von 8 Standbildern geprüft" in win.cl_status.text()
    assert ask(summary="Alles gut.") == ALL[:4]
    assert "4 von 8 Standbildern geprüft" in win.cl_status.text() and "Alles gut." in win.cl_status.text()


def test_two_clips_of_one_recording_are_told_apart(two, montage, monkeypatch):
    """Codex 6: not only by the recording – the box would be hidden at another moment of it."""
    paths, _infos = two
    win, ask = montage(paths[:1])
    win.parts = [Part(2.0, 4.0), Part(0.0, 2.0)]
    win.timeline.set_parts(win.parts)
    win._commit()
    _fails(monkeypatch, paths[0], 3.8)                                        # the still at 1.8
    assert [t for t, _n in ask(findings=[{"at": 1.9, "kind": "name", "why": "", "box": [0.2, 0.2, 0.1, 0.1]}])] == [
        0.2, 0.8, 1.2, 2.2, 2.8, 3.2, 3.8]
    win.finding_pick(0)
    assert win.pos == pytest.approx(2.2) and win.preview.suggest == [[0.2, 0.2, 0.1, 0.1, 0.0, 2.2]]


@pytest.mark.parametrize("at,missing", [(14.0, [15.0]), (11.0, [])], ids=["the nearest is missing", "all there"])
def test_r3_4_a_finding_far_from_every_still_is_at_the_nearest(tmp_path, montage, monkeypatch, at, missing):
    """One long recording, a still every 10 s: the box is hidden around a picture the service has seen, whatever second it
    said."""
    path = _recording(tmp_path, "a", NORMAL, 80)
    win, ask = montage([path])
    if missing:
        _fails(monkeypatch, path, *missing)
    sent = [t for t, _n in ask(findings=[{"at": at, "kind": "name", "why": "", "box": [0.2, 0.2, 0.1, 0.1]}])]
    assert sent == pytest.approx([t for t in range(5, 80, 10) if t not in missing], abs=0.2)
    win.finding_pick(0)
    near = min(sent, key=lambda t: abs(t - at))
    (_x, _y, _w, _h, t0, t1), = win.preview.suggest
    assert t0 <= near <= t1 and win.pos == pytest.approx(near, abs=0.1)


def test_r3_4_near_a_still_it_stays_where_it_was_said(tmp_path, montage):
    path = _recording(tmp_path, "a", NORMAL, 80)
    win, ask = montage([path])
    ask(findings=[{"at": 14.0, "kind": "name", "why": "", "box": [0.2, 0.2, 0.1, 0.1]}])
    win.finding_pick(0)
    assert win.pos == pytest.approx(14.0, abs=0.05) and win.preview.suggest[0][4:] == pytest.approx([12.0, 16.0], abs=0.05)


def test_r3_5_only_names_is_not_for_the_box_of_a_finding(two, montage):
    """„Nur Namen“ would make another suggestion of it, which stays when the pictures are no longer allowed."""
    paths, _infos = two
    win, ask = montage(paths[:1])
    allowed = [True]
    win.claude_frame = lambda: allowed[0]
    ask(findings=[{"at": 1.0, "kind": "name", "why": "", "box": [0.2, 0.2, 0.1, 0.1]}])
    win.finding_pick(0)
    owner, box = win.preview.suggest_of, [list(b) for b in win.preview.suggest]
    asked = len(askai.OPENER.bodies)
    assert owner is not None and box and win.cl_names_btn.isHidden()
    win.claude_text_names()
    assert not win._claude_busy and len(askai.OPENER.bodies) == asked
    assert win.preview.suggest_of is owner and win.preview.suggest == box
    allowed[0] = False
    askai.recheck()
    win._claude_refresh()
    assert win.preview.suggest == []
    allowed[0] = True
    win.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])                          # „Text finden“: there it is as before
    win._censor_hint()
    assert not win.cl_names_btn.isHidden()


@pytest.mark.parametrize("call,answer", [("claude_check", {}), ("claude_thumb", {"title": "", "still": 1})],
                         ids=["check", "thumbnail"])
def test_r3_17_what_is_sent_of_a_montage_has_the_boxes_in_it(two, montage, call, answer):
    """The real way, in the pictures of the request itself: the white block of both recordings is hidden."""
    paths, _infos = two
    win, ask = montage(paths)
    win.preview.clear_boxes()

    def brightest():
        assert ask(call, **answer) == ALL
        return [_decoded(b).convert("L").getextrema()[1] for b in montage_pictures()]
    assert min(brightest()) > 235
    win.preview.add_box([0.55, 0.35, 0.2, 0.3])
    win._censor_style = "black"
    win._commit()
    assert max(brightest()) < 235


@pytest.mark.parametrize("crop", [None, CROP], ids=["whole", "crop"])
def test_the_thumbnail_is_the_picture_of_the_export(two, montage, tmp_path, qapp, crop):
    """The real way: asked, picked by the answer, saved – and compared with a real export at that moment."""
    paths, infos = two
    win, ask = montage(paths, crop)
    win.preview.clear_boxes()
    win.preview.add_box([0.55, 0.35, 0.2, 0.3])                               # over the white block
    win._censor_style = "black"
    win._commit()
    assert ask("claude_thumb", title="", still=6) == ALL
    saved = []
    win.on_saved = saved.append
    win.thumb_save()
    assert _pump(qapp, lambda: saved, 30)
    base = win._state()
    out = str(tmp_path / "export.mp4")
    ok, why = clipedit.export(base.sources[0], clipedit.Edit(base.parts, crop=base.crop, sources=base.sources), out, "exact",
                              FF, censor=[b[:4] for b in base.boxes], censor_style="black")
    assert ok, why
    info = clipedit.probe(out, FF)
    real = clipedit.frame_at(out, 5.5, info.height, info, FF)
    with Image.open(saved[0]) as img:
        assert img.size == pytest.approx((infos[0].width * crop[2] if crop else infos[0].width,
                                          infos[0].height * crop[3] if crop else infos[0].height), abs=2)
        assert _which(img) == "b" and img.convert("L").getextrema()[1] < 235
        mean, line = _off(img, real)
    assert mean < 4 and line < 60, (mean, line)


def test_a_small_finding_survives_the_way_back():
    """Codex 11: how small it may be is asked once, of the answer. After that only what is not on the picture goes."""
    _said, found = highlights.check_parse({"summary": "", "findings": [
        {"at": 1, "kind": "name", "why": "", "box": [0.3, 0.4, 0.2, 0.008]},
        {"at": 2, "kind": "name", "why": "", "box": [0.3, 0.4, 0.2, 0.004]}]}, 8)
    assert [f[3] for f in found] == [[0.3, 0.4, 0.2, 0.008], None]
    box = highlights.uncrop(found[0][3], (0.0, 0.0, 1.0, 0.5))
    assert highlights.unfit(box, (0.0, 0.0, 1.0, 1.0)) == [0.3, 0.2, 0.2, 0.004]
    assert highlights.unfit([0.0, 0.2, 0.101, 0.1], (0.1, 0.0, 0.8, 1.0)) == pytest.approx([0.0, 0.2, 0.0013, 0.1], abs=1e-4)
    for outside in ([0.0, 0.2, 0.1, 0.1], [0.95, 0.2, 0.05, 0.1], [0.0, 0.2, 0.05, 0.1]):
        assert highlights.unfit(outside, (0.1, 0.0, 0.8, 1.0)) is None
