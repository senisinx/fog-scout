"""1.57.149 (test round on the user's own logs, debug pictures and stored banners): lines in menus are no banner,
text that fits no map stays out of the log, and a realm line read badly no longer outvotes a name read cleanly."""
import os
import queue
import sys
import time

import cv2
import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from fogscout import corpus, detector, worker  # noqa: E402

RIFT = os.path.join(ROOT, "tests", "data", "banner", "menu_rift.jpg")    # ROI of a 3440×1440 frame: the Rift's paths
REAL = os.path.join(ROOT, "tests", "data")
WRETCHED = "20261201-173713-561"                # the user's banner whose pale realm line reads as "OHA"


def _reader(langs=("en", "de")):
    pytest.importorskip("onnxruntime")
    from fogscout.catalog import Catalog
    from fogscout.ocr import ModelPool, Recognizer
    from fogscout.textnorm import MAIN, MODEL_FILES
    models = os.path.join(ROOT, "models")
    return detector.BannerReader(Recognizer(os.path.join(models, MODEL_FILES[MAIN])), Catalog(ROOT, langs),
                                 ModelPool(models))


def _strip(stamp):
    (e,) = [x for x in corpus.entries(REAL) if x.stamp == stamp]
    m = e.meta
    crop = cv2.imread(e.picture)
    canvas = np.zeros((m["roi"][1], m["roi"][0], 3), np.uint8)
    x0, y0 = m["offset"]
    canvas[y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]] = crop
    return canvas, m


def test_only_looks_that_read_a_name_speak_for_a_sighting():
    """The best look of a sighting that matched no map was the one with the best fit – an empty read fits "The
    Game" at about -8, a real unknown name at about -100, so the text was lost behind "?"."""
    frames = [("", "", -4.7), ("DEVOUT RAVEN WREATH", "OFFERING", -111.3), ("a", "", -2.0)]
    assert worker.named_frames(frames) == [("DEVOUT RAVEN WREATH", "OFFERING", -111.3)]
    assert worker.named_frames([("", "", -4.7), ("?", "x", -1.0)]) == []


def test_the_rift_menu_has_a_line_but_is_announced_as_no_banner(tmp_path, monkeypatch):
    """The user's log of two evenings: 31 times "Map-Banner gefunden, lese …" / "keine bekannte Map: „?“" for 10
    maps – the bright paths of the Rift pass as the banner's line, with nothing readable above them. The real
    worker loop on that picture, then on a black one: the sighting is noted for the diagnosis, the app hears
    neither "banner" nor "unknown"."""
    pytest.importorskip("onnxruntime")
    from fogscout import config
    from fogscout.catalog import Catalog
    w, h = 3440, 1440
    menu = np.zeros((h, w, 3), np.uint8)
    crop = cv2.imread(RIFT)
    y0, x0 = int(detector.ROI[1] * h), int(detector.ROI[0] * w)
    menu[y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]] = crop
    sep, res = _reader().read(crop, w, h)
    assert sep is not None and res is not None and res.name_text == ""          # the picture does fool the line search
    shown = {"frame": menu}

    class Source:
        def __init__(self, *_a, **_k):
            pass

        def current(self):
            return shown["frame"]

    monkeypatch.setattr(worker, "ImageSource", Source)
    events = queue.Queue()
    wk = worker.DetectionWorker(ROOT, config.Settings(str(tmp_path / "settings.json")), Catalog(ROOT, ["en"]),
                                events, simulate=str(tmp_path), data_dir=str(tmp_path))
    wk.start()
    kinds = []
    try:
        deadline = time.time() + 90                                # generous: shared CI runners
        while time.time() < deadline and not wk.banner_history:
            if wk.times.ticks and len(wk.times.ticks) >= 3 and shown["frame"] is menu:
                shown["frame"] = np.zeros((h, w, 3), np.uint8)       # the menu is left: the sighting ends
            try:
                kinds.append(events.get(timeout=0.2).kind)
            except queue.Empty:
                pass
    finally:
        wk.stop()
        wk.join(timeout=10)
    while not events.empty():
        kinds.append(events.get().kind)
    assert wk.banner_history and "→ unbekannt" in wk.banner_history[-1], list(wk.banner_history)
    assert "banner" not in kinds and "unknown" not in kinds, kinds


def test_a_cleanly_read_name_is_not_outvoted_by_a_badly_read_realm_line():
    """4 of the user's 300 stored banners: "WRETCHED SHOP" read letter for letter, the pale realm line as "OHA" – a
    map with a short realm name then scored higher in name + realm, and the look named Ormond with a name fit of
    -116 (thrown away by the Accumulator)."""
    reader = _reader()
    canvas, m = _strip(WRETCHED)
    sep, res = reader.read(canvas, *m["frame"])
    assert res.best == ("wretched-shop", 1) and res.name_text == "WRETCHED SHOP"
    assert res.name_fit > detector.CLEAN_NAME_FIT and res.realm_fit is None      # the realm had no say


def test_a_good_fit_alone_never_lets_the_name_decide(monkeypatch):
    """The other side, seen on a stored picture of the Steam overlay: letters that are no map name ("ARe dsraed
    Thing") fitted DEAD SANDS at -0.9. The name decides alone only when the letters read are the map's name – the
    same strip with other letters read stays the unreadable look it was."""
    reader = _reader()
    canvas, m = _strip(WRETCHED)
    rec = reader.views[0].rec
    real = rec.text
    monkeypatch.setattr(rec, "text", lambda probs: "WRETCHED SH0B" if real(probs) == "WRETCHED SHOP" else real(probs))
    sep, res = reader.read(canvas, *m["frame"])
    assert res.best != ("wretched-shop", 1) and res.name_fit < detector.REALM_VETO_FIT
    assert detector.Accumulator().add(res) is None


def test_the_log_names_only_the_length_of_text_that_fits_no_map():
    """Text that fits no map is whatever stood on the screen – a tooltip, a search field, a player's name. The log
    is passed on for help, so it shows dots; "Zuordnen …" keeps the text. (Read from the source: the App's tests
    do not run under Windows.)"""
    src = open(os.path.join(ROOT, "fogscout", "app.py"), encoding="utf-8").read()
    start = src.index('elif k == "unknown":')
    branch = src[start:src.index("elif k ==", start + 10)]
    assert 'text="•" * min(len(txt), 24)' in branch and "text=txt" not in branch
    assert "self._unknown = (txt," in branch                                    # the dialog still gets the text


def _loop_on(frames, tmp_path, monkeypatch, source="manual", seconds=6.0):
    """The real worker loop with a map picked by hand (``source``) on display, fed ``frames`` one after the other
    (the last one stays); returns the events posted and the round-end state text."""
    from fogscout import config
    from fogscout.catalog import Catalog
    shown = {"i": 0}

    class Source:
        def __init__(self, *_a, **_k):
            pass

        def current(self):
            return frames[min(shown["i"], len(frames) - 1)]

    monkeypatch.setattr(worker, "ImageSource", Source)
    events = queue.Queue()
    wk = worker.DetectionWorker(ROOT, config.Settings(str(tmp_path / "settings.json")), Catalog(ROOT, ["en"]),
                                events, simulate=str(tmp_path), data_dir=str(tmp_path))
    wk.map_on_screen, wk.watch_gen = True, (1, source)
    wk.start()
    got = []
    try:
        deadline = time.time() + 90                                # generous: shared CI runners
        while time.time() < deadline and (len(wk.times.ticks) if wk.times.ticks else 0) < 4 * len(frames):
            shown["i"] = (len(wk.times.ticks) if wk.times.ticks else 0) // 4
            try:
                got.append(events.get(timeout=0.2))
            except queue.Empty:
                pass
        end = time.time() + seconds
        while time.time() < end:
            try:
                got.append(events.get(timeout=0.2))
            except queue.Empty:
                pass
        status = wk.watch_status
    finally:
        wk.stop()
        wk.join(timeout=10)
    return got, status


def _frame(crop, w=3440, h=1440):
    frame = np.zeros((h, w, 3), np.uint8)
    y0, x0 = int(detector.ROI[1] * h), int(detector.ROI[0] * w)
    frame[y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]] = crop
    return frame


def test_a_line_without_a_name_does_not_arm_a_map_picked_by_hand(tmp_path, monkeypatch):
    """1.57.192: for up to NO_BANNER_S a line with nothing readable above it (the Rift's paths) counted as the map
    banner – a map picked by hand in the menu was armed at once and the next lobby look hid it again. Only a
    sighting that read a name is a banner now."""
    pytest.importorskip("onnxruntime")
    got, status = _loop_on([_frame(cv2.imread(RIFT))], tmp_path, monkeypatch)
    infos = [e.data.get("text", "") for e in got if e.kind == "watch_info"]
    assert not any("jetzt aktiv" in t for t in infos), infos
    assert "wartet, bis du im Match bist" in status, status
    assert "match_end" not in [e.kind for e in got]


def test_a_real_banner_still_arms_a_map_picked_by_hand(tmp_path, monkeypatch):
    pytest.importorskip("onnxruntime")
    canvas, m = _strip(WRETCHED)
    frame = np.zeros((m["frame"][1], m["frame"][0], 3), np.uint8)
    y0, x0 = int(detector.ROI[1] * m["frame"][1]), int(detector.ROI[0] * m["frame"][0])
    frame[y0:y0 + canvas.shape[0], x0:x0 + canvas.shape[1]] = canvas
    got, status = _loop_on([frame], tmp_path, monkeypatch, seconds=2.0)
    infos = [e.data.get("text", "") for e in got if e.kind == "watch_info"]
    assert any("jetzt aktiv" in t for t in infos), (infos, status)
