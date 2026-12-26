"""1.57.210: a line with no name over it names no map.

Seen in recordings of real rounds: a thin line in the killer's HUD in the middle of a round, and the lower edge of a
box in a menu, were each taken for the map with the shortest name. The name fit is relative – the name against the
best single labelling of the crop – and over a crop without text that labelling is itself improbable, so a short
name comes as close to it as a read name does to a clean one; a few signs read from texture were all that was
missing. Now a look counts only when its name is probable for the picture itself (detector.reads_name) – for names
read by the main (Latin) model, the only one the limit is measured for.

Every picture in this file is drawn here: lines, shapes, strokes, noise and print in the program's own font. None
is a picture of the game."""
import glob
import json
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import detector, worker  # noqa: E402
from fogscout.detector import ROI, Accumulator, FrameResult  # noqa: E402
from fogscout.textnorm import LANG_MODEL, MAIN, MODEL_FILES, name_chars  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "fogscout", "fonts", "Inter-Bold.otf")
WIDE, FULL_HD = (3440, 1440), (1920, 1080)


# ---------------------------------------------------------------- the pictures (all drawn here)
def _view(fw, fh):
    """The 16:9 picture inside a window of fw × fh: (x, y, width, height)."""
    hn = min(fh, fw * 9 / 16)
    wn = hn * 16 / 9
    return (fw - wn) / 2, (fh - hn) / 2, wn, hn


def _region(frame):
    """What the worker cuts from a frame for the banner."""
    fh, fw = frame.shape[:2]
    return frame[int(ROI[1] * fh):int(ROI[3] * fh), int(ROI[0] * fw):int(ROI[2] * fw)]


def _strokes(frame, box, rng, per_px=0.045):
    """Thin, nearly upright strokes on a dark ground inside ``box`` (x0, y0, x1, y1): a texture without any print."""
    x0, y0, x1, y1 = box
    part = np.full((y1 - y0, x1 - x0, 3), 18, np.uint8)
    h, w = part.shape[:2]
    for _ in range(int(per_px * h * w)):
        x, y = int(rng.integers(0, w)), int(rng.integers(-10, h + 10))
        length, a = int(rng.integers(8, 40)), np.deg2rad(rng.normal(90, 18))
        b = int(rng.integers(30, 110))
        cv2.line(part, (x, y), (int(x + length * np.cos(a)), int(y - length * np.sin(a))),
                 (int(b * 0.55), b, int(b * 0.7)), 1, cv2.LINE_AA)
    frame[y0:y1, x0:x1] = cv2.GaussianBlur(part, (0, 0), 0.7)


def _hud(fw, fh, look):
    """A thin line with symbols right above and below it, over a ground of thin strokes that moves from look to
    look – like the line in the killer's HUD over grass. No letter anywhere."""
    vx, vy, wn, hn = _view(fw, fh)
    u = hn / 1440
    frame = np.zeros((fh, fw, 3), np.uint8)
    frame[:, int(vx):int(vx + wn)] = 14
    x0, x1, y = round(vx + 0.052 * wn), round(vx + 0.234 * wn), round(vy + 0.809 * hn)
    _strokes(frame, (x0 - round(60 * u), y - round(120 * u), x1 + round(60 * u), y + round(120 * u)),
             np.random.default_rng(1000 + look))
    cv2.line(frame, (x0, y), (x1, y), (205, 205, 205), max(1, round(1.4 * u)))
    cx, cy, r = x0 + round(40 * u), y - round(50 * u), round(34 * u)
    cv2.circle(frame, (cx, cy), r, (40, 40, 200), max(2, round(6 * u)), cv2.LINE_AA)        # a ring with a disc
    cv2.circle(frame, (cx, cy), round(r * 0.55), (170, 170, 170), -1, cv2.LINE_AA)
    rng = np.random.default_rng(7)
    tx = x0 + round(150 * u)
    for _ in range(3):                                               # three framed tiles with a few strokes
        w = round(60 * u)
        ty = y - round(16 * u) - w
        cv2.rectangle(frame, (tx, ty), (tx + w, ty + w), (120, 120, 120), max(1, round(2 * u)))
        for _k in range(5):
            a = (tx + int(rng.integers(6, w - 6)), ty + int(rng.integers(6, w - 6)))
            b = (tx + int(rng.integers(6, w - 6)), ty + int(rng.integers(6, w - 6)))
            cv2.line(frame, a, b, (150, 150, 150), max(1, round(3 * u)), cv2.LINE_AA)
        tx += w + round(32 * u)
    bx = x0 + round(4 * u)
    for _ in range(2):                                               # below the line: two filled tiles with rings
        w = round(70 * u)
        by = y + round(36 * u)
        cv2.rectangle(frame, (bx, by), (bx + w, by + w), (120, 90, 120), -1)
        for _k in range(6):
            a = (bx + int(rng.integers(8, w - 8)), by + int(rng.integers(8, w - 8)))
            cv2.circle(frame, a, int(rng.integers(3, 9)), (230, 230, 230), max(1, round(2 * u)), cv2.LINE_AA)
        bx += w + round(44 * u)
    return frame


def _edge(fw, fh, look):
    """The lower edge of a long box in a menu – it begins left of the 16:9 picture – with a picture behind it that
    moves from look to look and a faint remnant of small print right above the edge."""
    from PIL import Image, ImageDraw, ImageFont
    _vx, vy, _wn, hn = _view(fw, fh)
    u = hn / 1440
    frame = np.full((fh, fw, 3), 10, np.uint8)
    x0, x1, y = round(0.0375 * fw), round(0.228 * fw), round(vy + 0.566 * hn)
    top = y - round(86 * u)
    rng = np.random.default_rng(2000 + look)
    px0, cell = x0 + round(0.12 * (x1 - x0)), max(2, round(EDGE_CELL * u))
    small = rng.normal(70, 55, ((y - top) // cell + 1, (x1 - px0) // cell + 1, 1))
    small = np.repeat(small, 3, axis=2).clip(0, 255).astype(np.uint8)
    frame[top:y, px0:x1] = cv2.resize(small, (x1 - px0, y - top), interpolation=cv2.INTER_LINEAR)
    cv2.rectangle(frame, (x0, top), (x1, y), (200, 200, 200), max(1, round(2 * u)))
    cv2.rectangle(frame, (x0 + round(14 * u), top + round(10 * u)), (x0 + round(80 * u), y - round(10 * u)),
                  (60, 50, 160), -1)                                 # a tile at the left
    pil = Image.fromarray(frame[:, :, ::-1])
    d = ImageDraw.Draw(pil)
    font = ImageFont.truetype(FONT, round(18 * u))
    box = d.textbbox((0, 0), EDGE_PRINT, font=font)
    d.text((x0 + round(96 * u) - box[0], y - round(14 * u) - box[3]), EDGE_PRINT, font=font, fill=(120, 120, 120))
    return np.asarray(pil)[:, :, ::-1].copy()


EDGE_CELL, EDGE_PRINT = 16, "#0A1"


def _line_alone(fw, fh, fill, look):
    """A line as long and as thin as the banner's, at the banner's place, with nothing legible around it."""
    vx, vy, wn, hn = _view(fw, fh)
    u = hn / 1440
    rng = np.random.default_rng(4000 + look)
    frame = np.zeros((fh, fw, 3), np.uint8)
    x0, x1, y = round(vx + 0.056 * wn), round(vx + 0.349 * wn), round(vy + 0.861 * hn)
    box = (x0 - round(80 * u), y - round(140 * u), x1 + round(80 * u), y + round(120 * u))
    part = frame[box[1]:box[3], box[0]:box[2]]
    if fill == "grey":
        part[:] = 70
    elif fill == "noise":
        part[:] = rng.normal(45, 25, part.shape).clip(0, 255).astype(np.uint8)
    elif fill == "blocks":
        cell = max(2, round(12 * u))
        small = rng.normal(70, 55, (part.shape[0] // cell + 1, part.shape[1] // cell + 1)).clip(0, 255)
        part[:] = cv2.resize(small.astype(np.uint8), part.shape[1::-1], interpolation=cv2.INTER_LINEAR)[:, :, None]
    elif fill == "strokes":
        _strokes(frame, box, rng)
    cv2.line(frame, (x0, y), (x1, y), (205, 205, 205), max(1, round(2 * u)))
    return frame


def _letterbox(fw, fh, bars, look):
    """A window narrower than 16:9: black bars above and below, a ground of thin strokes where the banner would sit,
    and no line at all."""
    frame = np.zeros((fh, fw, 3), np.uint8)
    top, bottom = bars
    frame[top:fh - bottom] = 14
    _strokes(frame, (0, top + int(0.55 * (fh - top - bottom)), fw // 2, fh - bottom),
             np.random.default_rng(3000 + look))
    return frame


def _banner(name, realm, fw, fh, fade=1.0):
    """A map banner laid out as the game does – name, line, realm at the lower left of the 16:9 picture – printed in
    the program's own font on a dark ground. ``fade``: how far it has faded in."""
    from PIL import Image, ImageDraw, ImageFont
    vx, vy, wn, hn = _view(fw, fh)
    u = hn / 1440
    rng = np.random.default_rng(3)
    small = rng.normal(26, 9, (fh // 8 + 1, fw // 8 + 1)).clip(0, 255).astype(np.uint8)
    g = cv2.resize(small, (fw, fh), interpolation=cv2.INTER_NEAREST)
    frame = cv2.merge([g, g, g])
    frame[:, :int(vx)] = 0
    frame[:, int(vx + wn):] = 0
    pil = Image.fromarray(frame[:, :, ::-1])
    d = ImageDraw.Draw(pil)
    x0, y = round(vx + 0.056 * wn), round(vy + 0.861 * hn)
    name_font, realm_font = ImageFont.truetype(FONT, round(54 * u)), ImageFont.truetype(FONT, round(36 * u))
    white, grey = round(26 + fade * 229), round(26 + fade * 150)
    box = d.textbbox((0, 0), name, font=name_font)
    d.text((x0 + round(5 * u) - box[0], y - round(13 * u) - box[3]), name, font=name_font, fill=(white,) * 3)
    d.rectangle((x0, y, x0 + round(0.293 * wn), y + max(1, round(2 * u)) - 1), fill=(white,) * 3)
    box = d.textbbox((0, 0), realm, font=realm_font)
    d.text((x0 + round(5 * u) - box[0], y + round(14 * u) - box[1]), realm, font=realm_font, fill=(grey,) * 3)
    return np.asarray(pil)[:, :, ::-1].copy()


# ---------------------------------------------------------------- reading them
@pytest.fixture(scope="module")
def reader():
    pytest.importorskip("onnxruntime")
    from fogscout.catalog import Catalog
    from fogscout.ocr import Recognizer
    return detector.BannerReader(Recognizer(os.path.join(ROOT, "models", MODEL_FILES[MAIN])),
                                 Catalog(ROOT, ["en", "de"]))


def _looks(reader, frames):
    """Every frame through the reader: the results of the looks that found a line and read something."""
    out = []
    for frame in frames:
        fh, fw = frame.shape[:2]
        sep, res = reader.read(_region(frame), fw, fh)
        assert sep is not None, "the picture is meant to show a line"
        if res is not None:
            out.append(res)
    return out


def _sighting(results, strict):
    """The looks of one sighting through an Accumulator, as the worker feeds them: (accumulator, decisions)."""
    acc = Accumulator()
    made = [d for d in (acc.add(res, strict=strict) for res in results) if d is not None]
    return acc, made


def _fitting(results):
    """The looks whose best name fits and that read a few signs – all the rule asked for before 1.57.210."""
    return [r for r in results if r.name_fit >= Accumulator.fit_ok and name_chars(r.name_text) >= detector.MIN_NAME_CHARS]


def _said(made):
    return [(d.map_id, round(d.probability, 4), d.frames, round(d.name_fit, 2)) for d in made]


# ---------------------------------------------------------------- the rule itself (no OCR)
def _look(fit, logp, text="SIGNS", best="the-game", model=MAIN):
    return FrameResult(scores={(best, 1): -20.0, ("coal-tower", 1): -70.0}, best=(best, 1), name_text=text,
                       realm_text="", name_fit=fit, name_logp=logp, name_model=model)


def test_a_look_counts_only_when_its_name_is_probable_for_the_picture():
    """The measured values: the worst real look that counted read its name at -1.39 a letter, the best look
    without a banner at -3.39. The limit lies between them; a result built by hand (no value) counts as before."""
    assert detector.MIN_NAME_LOGP == -2.0
    assert detector.reads_name(_look(-0.02, -1.39)) and detector.reads_name(_look(-0.02, -2.0))
    assert not detector.reads_name(_look(-0.02, -2.01)) and not detector.reads_name(_look(-0.02, -3.39))
    assert detector.reads_name(FrameResult(scores={}, best=("the-game", 1), name_text="THE GAME", name_fit=-0.2))
    for strict in (False, True):
        acc = Accumulator()
        # fits as well as a clean banner, reads signs enough – and is no read: never evidence, never the fast way
        assert [acc.add(_look(-0.02, -5.8), strict=strict) for _ in range(12)] == [None] * 12
        assert acc.frames == 12 and acc.good_frames == 0 and acc.decided is None and acc.best() is None
        d = [acc.add(_look(-0.02, -0.01, "THE GAME"), strict=strict) for _ in range(4)]
        assert [x.map_id for x in d if x is not None] == ["the-game"] and acc.good_frames == 4
    # the rules that stood before stay: a bad fit and an (almost) empty read are no evidence however probable
    acc = Accumulator()
    assert acc.add(_look(-9.5, -0.5)) is None and acc.add(_look(-0.02, -0.5, text="AB")) is None
    assert acc.good_frames == 0


def test_a_name_of_the_main_model_far_below_the_limit_never_counts():
    """The limit stands for the model it was measured with: a Latin name that is improbable for the picture is no
    evidence – whatever its fit, however often, at a round's start and in the middle of a round – and no read
    for the probe of the other scripts."""
    for logp in (-2.01, -2.67, -5.5):
        look = _look(0.3, logp)
        assert look.name_model == MAIN and not detector.reads_name(look)
        assert worker.unread(look, Accumulator.fit_ok)
        for strict in (False, True):
            acc = Accumulator()
            assert [acc.add(look, strict=strict) for _ in range(8)] == [None] * 8 and acc.good_frames == 0


@pytest.mark.parametrize("model", sorted(set(LANG_MODEL.values())))
def test_a_name_read_by_the_model_of_another_script_counts_as_before(model):
    """The models for Cyrillic, Chinese/Japanese and Korean are far less sure of faint print: in rendered banners
    fading in, real names that fitted fell to -2.1 … -5.5 a sign (Russian 50 of 958 looks that counted, Chinese
    20 of 938 and 9 of 907, Korean 10 of 889, Japanese 4 of 866), and a name of two signs was never named. No
    real banner in those scripts sets a limit, so none is made up: their names count as before 1.57.210."""
    assert model != MAIN
    for logp in (-2.01, -2.67, -5.5):
        look = _look(0.3, logp, "ИГРА", model=model)
        assert detector.reads_name(look) and not worker.unread(look, Accumulator.fit_ok)
        acc = Accumulator()                                # a round's start: the second look names the map
        made = [d for d in (acc.add(look) for _ in range(2)) if d is not None]
        assert [d.map_id for d in made] == ["the-game"] and acc.good_frames >= 1
        acc = Accumulator()                                # the middle of a round: strict_frames looks
        made = [d for d in (acc.add(look, strict=True) for _ in range(acc.strict_frames)) if d is not None]
        assert [d.map_id for d in made] == ["the-game"] and acc.good_frames == acc.strict_frames
    # the rules that stood before 1.57.210 hold for them as ever: a bad fit, an (almost) empty read
    acc = Accumulator()
    assert acc.add(_look(-9.5, -5.5, "ИГРА", model=model)) is None
    assert acc.add(_look(0.3, -5.5, "И", model=model)) is None and acc.good_frames == 0
    assert worker.unread(_look(-9.5, -0.1, "ИГРА", model=model), Accumulator.fit_ok)


def test_a_look_that_is_no_evidence_is_not_read_by_the_ticked_languages_either():
    """worker: the models of the scripts not in use are asked about a banner nothing ticked reads. Until 1.57.210
    that was a look whose best name fitted badly; a look the new rule throws out was "read" there – a banner in
    another script that happened to fit a short Latin name was never passed on."""
    fit_ok = Accumulator.fit_ok
    assert worker.unread(_look(-30.0, -0.5), fit_ok) and worker.unread(_look(-0.5, -5.0), fit_ok)
    assert not worker.unread(_look(-0.5, -0.5), fit_ok) and not worker.unread(_look(-8.9, -1.9), fit_ok)
    # text that fits no name is still text: the sighting's end says "unknown" / "ignored" for it as before
    assert worker.named_frames([("SIGNS", "", -4.0), ("", "", -5.0), ("AB", "", -3.0)]) == [("SIGNS", "", -4.0)]


# ---------------------------------------------------------------- pictures without a banner
@pytest.mark.parametrize("fill", ["black", "grey", "noise", "blocks", "strokes"])
@pytest.mark.parametrize("size", [WIDE, FULL_HD], ids=["3440x1440", "1920x1080"])
def test_a_line_with_nothing_legible_around_it_names_no_map(fill, size, reader):
    """Empty, grey, noisy and textured ground at a line of the banner's length: no look is evidence, however many
    there are, at a round's start and in the middle of a round."""
    results = _looks(reader, (_line_alone(*size, fill, look) for look in range(24)))
    assert results, "the looks are meant to be read"
    for strict in (False, True):
        acc, made = _sighting(results, strict)
        assert made == [] and acc.good_frames == 0 and acc.decided is None, (fill, strict, _said(made))
    assert max(r.name_logp for r in results) < detector.MIN_NAME_LOGP - 1.0      # far from the limit, not just under


HUD_LOOKS = (0, 2, 55, 88, 180, 204, 412, 507, 518, 548, 688)


def test_the_line_in_the_hud_with_symbols_around_it_names_no_map(reader, monkeypatch):
    """Rebuilt: 42 s into a round's middle the line in the killer's HUD stood over grass, symbols above and below.
    Six of 210 looks fitted "The Game" (its short form, four letters) and read three to seven signs; the fourth
    of them switched the map. Here: a line with drawn symbols over moving strokes, the looks that fooled the old
    rule among them."""
    results = _looks(reader, (_hud(*WIDE, look) for look in HUD_LOOKS))
    acc, made = _sighting(results, strict=True)
    assert made == [], f"switched the map in the middle of a round: {_said(made)}"
    assert acc.good_frames == 0 and acc.decided is None and _sighting(results, strict=False)[1] == []
    # what made it a decision before: looks that fit and read a few signs – none of them reads its name
    fooled = _fitting(results)
    assert len(fooled) >= 6 and {r.best[0] for r in fooled} == {"the-game"}, len(fooled)
    assert max(r.name_logp for r in fooled) < detector.MIN_NAME_LOGP - 1.0
    monkeypatch.setattr(detector, "MIN_NAME_LOGP", float("-inf"))               # the rule off: as before 1.57.210
    acc, made = _sighting(results, strict=True)
    assert [d.map_id for d in made] == ["the-game"] and not made[0].unsure and acc.good_frames >= 4


EDGE_LOOKS = (1, 0, 5, 27, 51, 141, 146, 149, 154, 223, 271, 275)


def test_the_edge_of_a_box_with_remnants_of_print_names_no_map(reader, monkeypatch):
    """Rebuilt: in a menu the lower edge of a long box was the "line", a picture and remnants of print stood right
    above it. Two looks in a row fitted "The Game" and read three and nine signs – a map at once, as at a round's
    start. Here: the edge of a drawn box over a moving picture with a faint remnant of small print."""
    results = _looks(reader, (_edge(*WIDE, look) for look in EDGE_LOOKS))
    acc, made = _sighting(results, strict=False)
    assert made == [], f"named a map in a menu: {_said(made)}"
    assert acc.good_frames == 0 and acc.decided is None
    fooled = _fitting(results)
    assert len(fooled) >= 3 and {r.best[0] for r in fooled} == {"the-game"}, len(fooled)
    assert max(r.name_logp for r in fooled) < detector.MIN_NAME_LOGP - 1.0
    monkeypatch.setattr(detector, "MIN_NAME_LOGP", float("-inf"))               # the rule off: as before 1.57.210
    acc, made = _sighting(results, strict=False)
    assert [d.map_id for d in made][:1] == ["the-game"] and acc.good_frames >= 2


LETTERBOX, LETTERBOX_BARS = (1714, 1360), (251, 250)
ANCHOR_LOOKS = (0, 1, 9, 45, 48, 56)


def test_nothing_is_read_at_the_banners_spot_in_a_letterboxed_window_without_a_banner(reader, monkeypatch):
    """Without a line the name is read where the banner sits in a letterboxed small picture (1.8.62) and counts
    when it fits a name cleanly – the same relative fit: strokes without any print fitted "The Game" better than
    ANCHOR_FIT. The same check stands there now."""
    frames = [_letterbox(*LETTERBOX, LETTERBOX_BARS, look) for look in ANCHOR_LOOKS]
    for frame in frames:
        img = _region(frame)
        assert detector.find_separator(img, *LETTERBOX, letterboxed=True) is None          # no line: the anchor
        assert reader.read(img, *LETTERBOX, letterboxed=True, bars=LETTERBOX_BARS) == (None, None)
    monkeypatch.setattr(detector, "MIN_NAME_LOGP", float("-inf"))               # the rule off: as before 1.57.210
    read = [reader.read(_region(f), *LETTERBOX, letterboxed=True, bars=LETTERBOX_BARS)[1] for f in frames]
    assert sum(r is not None for r in read) >= 3 and {r.best[0] for r in read if r is not None} == {"the-game"}


# ---------------------------------------------------------------- real names still count
@pytest.mark.parametrize("lang", ["en", "de"])
@pytest.mark.parametrize("size", [WIDE, (2560, 1440), FULL_HD, (1280, 720)],
                         ids=["3440x1440", "2560x1440", "1920x1080", "1280x720"])
def test_a_banner_of_the_map_with_the_shortest_name_is_still_read(lang, size, reader):
    """The Game / Das Spiel, printed: named with the first look at a round's start, with the fourth in the middle of
    a round, also while the banner fades in – and its name is as probable as print is (≈ 0 a letter)."""
    m = reader.catalog.maps["the-game"]
    for fade in (1.0, 0.6, 0.4):
        frame = _banner(m.names[lang].upper(), m.realm_names[lang].upper(), *size, fade=fade)
        res = _looks(reader, [frame])[0]
        assert res.best == ("the-game", 1), fade
        acc, made = _sighting([res], strict=False)
        assert [(d.map_id, d.unsure) for d in made] == [("the-game", False)]
        acc, made = _sighting([res] * 4, strict=True)
        assert [(d.map_id, d.frames, d.unsure) for d in made] == [("the-game", 4, False)]
        assert detector.reads_name(res) and res.name_logp > -0.2, (fade, res.name_logp)


def test_the_stored_banners_read_their_names_far_above_the_limit():
    """The real banners of the repository (tests/data/corpus, English) and the rendered ones in other scripts
    (tests/data/banner_synth – Russian, Chinese, Japanese, Korean, names of two to sixteen signs): every look
    reads its name, with room to the limit."""
    pytest.importorskip("onnxruntime")
    from fogscout.catalog import Catalog
    from fogscout.ocr import ModelPool, Recognizer
    models = os.path.join(ROOT, "models")
    rec, pool = Recognizer(os.path.join(models, MODEL_FILES[MAIN])), ModelPool(models)
    seen = {}
    for folder in ("corpus", "banner_synth"):
        for path in sorted(glob.glob(os.path.join(ROOT, "tests", "data", folder, "*.json"))):
            with open(path, encoding="utf-8") as fh:
                meta = json.load(fh)
            lang = meta.get("lang", "en")
            crop = cv2.imdecode(np.fromfile(path[:-5] + ".jpg", dtype=np.uint8), cv2.IMREAD_COLOR)
            canvas = np.zeros((meta["roi"][1], meta["roi"][0], 3), np.uint8)
            x0, y0 = meta["offset"]
            canvas[y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]] = crop
            bars = meta.get("bars")
            rd = detector.BannerReader(rec, Catalog(ROOT, list(dict.fromkeys(["en", "de", lang]))), pool)
            sep, res = rd.read(canvas, *meta["frame"], letterboxed=bool(meta.get("letterboxed")),
                               bars=tuple(bars) if bars else None)
            assert sep is not None and res is not None and res.best[0] == meta["map_id"], path
            assert res.name_model == LANG_MODEL.get(lang, MAIN), path      # the model that read the name is told
            seen[os.path.basename(path)[:-5]] = (folder, res.name_logp)
    assert sum(f == "corpus" for f, _ in seen.values()) >= 10 and sum(f != "corpus" for f, _ in seen.values()) == 17
    low = {k: round(v, 2) for k, (_, v) in seen.items() if v < -0.5}
    assert low == {}, low
