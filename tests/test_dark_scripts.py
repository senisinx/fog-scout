"""FSC-0105: the banner of a dark picture in the scripts the main model does not read (Russian, Chinese, Japanese, Korean).
The banners are the rendered ones of tests/data/banner_synth with a gamma laid over them, no game pictures."""
import json
import os

import numpy as np
import pytest

from fogscout import detector
from fogscout.textnorm import MAIN, name_chars

import test_dark_picture as dark
import test_scripts as scripts

ROOT, OTHERS = scripts.ROOT, scripts.OTHERS
readers = scripts.readers                                                                     # the fixture
IDS = [os.path.basename(p)[:-5] for p in scripts.SAMPLES]
SHORT = [p for p in scripts.SAMPLES if name_chars(json.load(open(p, encoding="utf-8"))["name"]) < detector.DIM_NAME_CHARS]


def _faint(path, gamma):
    """(what is known of the banner, its picture so dark that only the faint line is left)."""
    meta, roi = scripts._roi(path)
    roi = dark._dark(roi, gamma)
    assert detector.find_separator(roi, *meta["frame"]) is None and detector.dim_separator(roi, *meta["frame"]) is not None
    return meta, roi


@pytest.mark.parametrize("gamma", [2.0, 2.4])
@pytest.mark.parametrize("path", scripts.SAMPLES, ids=IDS)
def test_a_banner_in_another_script_is_read_in_a_dark_picture(path, gamma, readers):
    meta, roi = _faint(path, gamma)
    sep, res = readers(["en", "de", meta["lang"]]).read(roi, *meta["frame"], dim=True)
    assert sep is not None and res.best[0] == meta["map_id"] and res.name_model != MAIN
    acc = detector.Accumulator()
    assert res.faint and acc.add(res) is None                                                 # one look decides nothing
    d = acc.add(res)
    assert d.map_id == meta["map_id"] and not d.unsure


@pytest.mark.parametrize("path", SHORT, ids=[os.path.basename(p)[:-5] for p in SHORT])
def test_a_short_name_at_a_faint_line_needs_its_realm(path, readers):
    """"ИГРА" and "血屋" are whole names – and words that stand in menus."""
    meta, roi = _faint(path, 2.0)
    reader = readers(["en", "de", meta["lang"]])
    y = int(detector.dim_separator(roi, *meta["frame"]).y)
    roi[y + 6:] = roi[:40].mean()
    assert detector.dim_separator(roi, *meta["frame"]) is not None
    assert reader.read(roi, *meta["frame"], dim=True) == (None, None)


def test_there_are_short_names():
    assert len(SHORT) >= 4


@pytest.mark.parametrize("path", scripts.SAMPLES[::4], ids=IDS[::4])
def test_a_script_that_is_not_ticked_is_not_asked_at_a_faint_line(path, readers, monkeypatch):
    """English and German alone: no other model is loaded or asked, and nothing is there for the language vote."""
    meta, roi = _faint(path, 2.0)
    reader = readers(["en", "de"])
    monkeypatch.setattr(reader.pool, "get", lambda model: pytest.fail(model))
    n, score = [], reader.score_lines
    monkeypatch.setattr(reader, "score_lines", lambda lines, main_only=False: n.append(main_only) or score(lines, main_only))
    assert reader.read(roi, *meta["frame"], dim=True) == (None, None)
    assert n == [True, True] and reader.probe() == []


def test_a_dark_latin_banner_is_read_by_the_main_model_alone_whatever_is_ticked(readers, monkeypatch):
    alone, more = readers(["en", "de"]), readers(["en", "de", *OTHERS])
    asked = [(v, v.rec) for v in more.views if v.model != MAIN]
    assert len(asked) == 3
    for view, _rec in asked:
        monkeypatch.setattr(view, "rec", None)                                                # asking it would raise
    n = 0
    for m, roi in dark._banners():
        a, b = (r.read(dark._dark(roi, 2.0), *m["frame"], dim=True)[1] for r in (alone, more))
        assert (a.best, a.name_text, a.name_fit) == (b.best, b.name_text, b.name_fit) and a.best[0] == m["map_id"]
        n += 1
    assert n >= 10


@pytest.mark.parametrize("fit, logp, realm, counts", [(-0.1, -0.1, None, True), (-3.1, -0.1, 0.0, False), (-0.1, -2.1, 0.0, False)])
def test_another_script_is_held_to_the_limits_of_the_main_model(readers, monkeypatch, fit, logp, realm, counts):
    meta, roi = _faint(scripts.SAMPLES[IDS.index("ru-coal-tower")], 2.0)
    reader = readers(["en", "de", "ru"])
    res = detector.FrameResult(scores={("coal-tower", 1): -1.0}, best=("coal-tower", 1), name_text=meta["name"], realm_text="",
                               name_fit=fit, name_logp=logp, realm_fit=realm, name_model="cyrillic")
    monkeypatch.setattr(reader, "score_lines", lambda lines, main_only=False: None if main_only else res)
    assert (reader.read(roi, *meta["frame"], dim=True)[1] is res) == counts


@pytest.mark.parametrize("lang", OTHERS)
def test_a_faint_line_over_texture_is_no_banner(lang, readers):
    rng, reader, looks = np.random.default_rng(5), readers(["en", "de", lang]), 0
    for _look in range(6):
        roi = rng.normal(14, 5, (676, 2752, 3))
        for _spot in range(220):
            x, y = int(rng.integers(540, 1500)), int(rng.integers(440, 640))
            roi[y:y + int(rng.integers(3, 30)), x:x + int(rng.integers(2, 7))] = int(rng.integers(40, 100))
        roi[558:561, 560:1300] = 60
        roi = np.clip(roi, 0, 255).astype(np.uint8)
        if detector.find_separator(roi, 3440, 1440) is None and detector.dim_separator(roi, 3440, 1440) is not None:
            assert reader.read(roi, 3440, 1440, dim=True) == (None, None)
            looks += 1
    assert looks >= 4
