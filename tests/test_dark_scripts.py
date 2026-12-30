"""FSC-0105: the banner of a dark picture in the scripts the main model does not read (Russian, Chinese, Japanese, Korean).
The banners are the rendered ones of tests/data/banner_synth with a gamma laid over them, no game pictures."""
import json
import os
import queue
import sys
import time

import numpy as np
import pytest

from fogscout import config, detector, worker
from fogscout.catalog import Catalog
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
    assert res.faint and acc.add(res) is None and acc.good_frames == 0                        # one look decides nothing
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


FONTS = {"ru": "segoeuib.ttf", "ja": "YuGothB.ttc", "ko": "malgunbd.ttf", "zh-Hans": "msyhbd.ttc", "zh-Hant": "msjhbd.ttc"}
HEADINGS = [("ru", "Игра", "the-game"), ("zh-Hans", "游戏篇", "the-game"), ("zh-Hant", "遊戲方式", "the-game"),
            ("ja", "ゲームについて", "the-game"), ("ko", "희생제", "the-game"), ("ja", "地下施設", "underground-complex"),
            ("zh-Hans", "精神病房", "disturbed-ward")]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("lang, text, map_id", HEADINGS, ids=[f"{a}-{c}" for a, _b, c in HEADINGS])
def test_a_heading_that_is_also_the_name_of_a_map_needs_the_realm(lang, text, map_id, readers):
    """"ゲームについて" is a map and a heading of many menus: alone over a faint line it is no banner, with its realm it is."""
    from PIL import Image, ImageDraw, ImageFont
    path = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Fonts", FONTS[lang])
    if not os.path.isfile(path):
        pytest.skip(FONTS[lang])
    reader = readers(["en", "de", lang])
    m = reader.catalog.maps[map_id]
    assert m.names[lang] == text
    for realm in ("", m.realm_names[lang]):
        img = Image.new("RGB", (2752, 676), (16, 16, 18))
        d = ImageDraw.Draw(img)
        d.text((560, 470), text, font=ImageFont.truetype(path, 58), fill=(225, 225, 225))
        d.text((562, 574), realm, font=ImageFont.truetype(path, 34), fill=(215, 215, 215))
        roi = np.array(img).astype(np.int16)
        roi[558:561, 560:1311] = 125                                                           # as long as the game draws it
        noise = np.random.default_rng(5).normal(0, 6, roi.shape)                               # as a game's picture has it
        roi = dark._dark(np.clip(roi + noise, 0, 255).astype(np.uint8), 2.0)
        assert detector.find_separator(roi, 3440, 1440) is None and detector.dim_separator(roi, 3440, 1440) is not None
        res = reader.read(roi, 3440, 1440, dim=True)[1]
        assert (res and res.best[0]) == (map_id if realm else None)


def _res(map_id, model="cyrillic", faint=True, second=None, **k):
    """A look that reads ``map_id`` far better than ``second``."""
    scores = {(map_id, 1): -1.0, (second or "midwich", 1): -61.0, ("coal-tower", 1): -90.0, ("the-game", 1): -90.0}
    scores[map_id, 1] = -1.0
    return detector.FrameResult(**{**dict(scores=scores, best=(map_id, 1), name_text="Угольная Башня", name_key="УГОЛЬНАЯБАШНЯ",
                                          name_fit=-0.1, name_logp=-0.1, name_model=model, faint=faint), **k})


@pytest.mark.parametrize("key, text, map_id, counts", [
    ("游戏篇", "游戏篇章", "the-game", False), ("ФЕРМА", "ФЕРМА НОМЕР", "coal-tower", False), ("УГОЛЬНАЯБАШНЯ", "Угольная", "coal-tower", True),
    ("ゲームについて", "ゲームについて", "the-game", False), ("地下施設", "地下施設", "underground-complex", False)])
def test_the_known_name_is_measured_in_another_script_not_the_text(key, text, map_id, counts):
    res = _res(map_id, name_key=key, name_text=text)
    assert detector.faint_name(res) == counts
    res.realm_fit = 0.0
    assert detector.faint_name(res)
    res.realm_fit = -3.1
    assert detector.faint_name(res) == counts


def test_the_main_model_is_measured_as_before():
    for text, counts in (("THE GAME", False), ("COAL TOWER", True)):
        assert detector.faint_name(_res("the-game", MAIN, name_key="THEGAME", name_text=text)) == counts


def test_the_everyday_names_are_maps(readers):
    assert detector.EVERYDAY_NAMES <= set(readers(["en", "de"]).catalog.maps)


@pytest.mark.parametrize("bright", ["cyrillic", MAIN])
def test_one_faint_look_does_not_outvote_the_clean_banner_after_it(bright):
    alone, acc = detector.Accumulator(), detector.Accumulator()
    clean = _res("midwich", bright, faint=False, second="coal-tower", scores={("midwich", 1): -1.0, ("coal-tower", 1): -31.0, ("the-game", 1): -61.0})
    wrong = _res("coal-tower", scores={("coal-tower", 1): -1.0, ("midwich", 1): -61.0, ("the-game", 1): -61.0})
    assert acc.add(wrong) is None and not acc.maps
    d = acc.add(clean)
    assert d is not None and d.map_id == "midwich" and d == alone.add(clean)


def test_two_faint_looks_must_read_the_same_map():
    acc = detector.Accumulator()
    looks = ["coal-tower", "midwich", "the-game", "midwich", "coal-tower"]
    assert [acc.add(_res(m, second="midwich" if m != "midwich" else "coal-tower")) for m in looks] == [None] * 5 and acc.good_frames == 0
    d = acc.add(_res("coal-tower"))
    assert d.map_id == "coal-tower" and d.frames == 2
    acc.reset()
    assert acc.add(_res("coal-tower")) is None and acc.good_frames == 0                        # nothing is left of the banner before


def test_a_faint_look_of_the_main_model_counts_as_before():
    acc = detector.Accumulator()
    assert acc.add(_res("coal-tower", MAIN)) is None and acc.good_frames == 1
    assert acc.add(_res("coal-tower", MAIN)).map_id == "coal-tower"


@pytest.mark.parametrize("path", scripts.SAMPLES[::4], ids=IDS[::4])
def test_a_script_that_is_not_ticked_is_not_asked_at_a_faint_line(path, readers, monkeypatch):
    """English and German alone: no other model is loaded or asked, and nothing is there for the language vote."""
    meta, roi = _faint(path, 2.0)
    reader = readers(["en", "de"])
    monkeypatch.setattr(reader.pool, "get", lambda model: pytest.fail(model))
    asked = _asked(reader, monkeypatch)
    assert reader.read(roi, *meta["frame"], dim=True) == (None, None)
    assert asked == [MAIN, MAIN] and reader._seen is reader._wide is None and reader.probe() == []


def _asked(reader, monkeypatch) -> list:
    """The models asked from now on, one entry per picture read."""
    asked, read = [], reader._read_lines
    monkeypatch.setattr(reader, "_read_lines", lambda lines, views: asked.extend(v.model for v in views) or read(lines, views))
    return asked


@pytest.mark.parametrize("langs, more", [(["en", "de"], []), (["en", "de", "ko"], ["korean"])])
def test_an_assignment_in_a_script_that_is_not_ticked_asks_no_further_model(langs, more, readers, monkeypatch):
    base = readers(["en", "de"])
    meta, roi = _faint(scripts.SAMPLES[IDS.index("ru-coal-tower")], 2.0)
    reader = detector.BannerReader(base.rec, Catalog(ROOT, langs, aliases={"coal-tower": ["Угольная Башня"]}), base.pool)
    assert "cyrillic" in reader.catalog.models
    asked = _asked(reader, monkeypatch)
    assert reader.read(roi, *meta["frame"], dim=True) == (None, None)
    assert asked == [MAIN, MAIN] + 2 * more


def test_the_other_scripts_rest_after_a_look_without_a_name(readers, monkeypatch):
    """A line that stays: every look asks the main model, the others about once a second – and the main model never twice for
    one picture. A name that is found makes nobody rest."""
    meta, roi = _faint(scripts.SAMPLES[IDS.index("ru-coal-tower")], 2.0)
    base = readers(["en", "de", "ru"])
    reader = detector.BannerReader(base.rec, base.catalog, base.pool)
    empty = roi.copy()
    y = int(detector.dim_separator(roi, *meta["frame"]).y)
    empty[:y - 6], empty[y + 6:] = roi[:40].mean(), roi[:40].mean()
    assert detector.dim_separator(empty, *meta["frame"]) is not None
    asked, looks = _asked(reader, monkeypatch), []
    for k in range(12):                                                                        # five looks a second
        n = len(asked)
        assert reader.read(empty, *meta["frame"], dim=True, now=1000 + k / 5) == (None, None)
        looks.append(asked[n:])
    assert [len(a) for a in looks] == [4, 2, 2, 2, 2] * 2 + [4, 2]
    assert all(a[:2] == [MAIN, MAIN] and MAIN not in a[2:] for a in looks)
    t = 1000 + 11 / 5
    assert reader.read(roi, *meta["frame"], dim=True, now=t) == (None, None)                   # still resting
    acc = detector.Accumulator()
    got = [acc.add(reader.read(roi, *meta["frame"], dim=True, now=t + dt)[1]) for dt in (1.0, 1.2)]
    assert got[0] is None and got[1].map_id == "coal-tower"
    assert reader.read(empty, *meta["frame"], dim=True, now=t + 2) == (None, None)
    assert reader._seen is reader._wide is None and reader.probe() == []                       # nothing of it is kept
    n = len(asked)
    reader.read(empty, *meta["frame"], dim=True, now=t - 500)                                  # the clock was set back
    assert len(asked) == n + 4


@pytest.mark.parametrize("path", scripts.SAMPLES, ids=IDS)
def test_a_dark_banner_is_named_when_there_is_one_look_a_second(path, readers):
    meta, roi = _faint(path, 2.0)
    base = readers(["en", "de", meta["lang"]])
    reader, acc = detector.BannerReader(base.rec, base.catalog, base.pool), detector.Accumulator()
    got = [acc.add(reader.read(roi, *meta["frame"], dim=True, now=50.0 + k)[1]) for k in range(2)]
    assert got[0] is None and got[1].map_id == meta["map_id"]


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
    res = _res("coal-tower", faint=False, name_fit=fit, name_logp=logp, realm_fit=realm)
    monkeypatch.setattr(reader, "_ranked", lambda read, t0: res if "cyrillic" in read else None)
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


def test_the_worker_passes_its_clock_and_one_faint_look_is_no_proof_of_a_trial(readers, tmp_path, monkeypatch):
    """The real loop with a reader that finds a faint banner in every look: the round's tracker hears of a name from the
    second one on."""
    class Source:
        def __init__(self, *_a, **_k):
            pass

        def current(self):
            return np.zeros((720, 1280, 3), np.uint8)

    clocks, heard = [], []
    look = _res("coal-tower", MAIN, name_text="COAL TOWER", name_key="COALTOWER")

    def read(self, img, fw, fh, now=None, **_k):
        clocks.append(now)
        return detector.Separator(y=100, x0=100, x1=500, frac=0.3, thickness=1.0), look

    banner = worker.tracker_banner
    monkeypatch.setattr(worker, "ImageSource", Source)
    monkeypatch.setattr(detector.BannerReader, "read", read)
    monkeypatch.setattr(worker, "tracker_banner", lambda *a: heard.append((len(clocks), a[2])) or banner(*a))
    wk = worker.DetectionWorker(ROOT, config.Settings(str(tmp_path / "settings.json")), Catalog(ROOT, ["en", "de"]),
                                queue.Queue(), simulate=str(tmp_path), data_dir=str(tmp_path))
    wk.start()
    try:
        end = time.time() + 90                                                                 # generous: shared CI runners
        while time.time() < end and not any(n >= 3 for n, _named in heard):
            time.sleep(0.02)
    finally:
        wk.stop()
        wk.join(timeout=30)
    named = dict(heard)
    assert (named[1], named[2]) == (False, True), heard
    assert all(isinstance(c, float) for c in clocks) and clocks == sorted(clocks)
