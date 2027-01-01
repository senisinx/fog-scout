"""1.57.73: the overlay element "Diagramme" – the catalogue, the series, the drawing (never breathes), the preview and
the App placing it like "Heute" (in a bar, on nothing else)."""
import os
import sys
import time
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import charts, layout  # noqa: E402
from fogscout.config import DEFAULTS  # noqa: E402

WHOLE_APP = pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")


def test_the_picked_charts_are_known_in_catalogue_order_and_limited():
    assert charts.picked({}) == charts.DEFAULT == DEFAULTS["overlay"]["charts"]
    assert charts.picked({"charts": ["kills", "nonsense", 3, "score"]}) == ["score", "kills"]
    assert charts.picked({"charts": ["ping", "score"]}) == ["score"]      # 1.57.196: a saved ping chart is dropped
    assert charts.picked({"charts": "score"}) == charts.DEFAULT           # a broken value: the defaults
    assert len(charts.picked({"charts": list(charts.IDS)})) == charts.MAX_PICKED
    assert charts.picked({"charts": []}) == []


def test_only_a_system_chart_switched_on_needs_the_monitor():
    assert not charts.needs_system({"show_charts": True, "charts": ["score"]})
    assert not charts.needs_system({"show_charts": False, "charts": ["fps"]})
    assert charts.needs_system({"show_charts": True, "charts": ["score", "gpu"]})


def test_the_chart_caps_match_the_readers():
    from fogscout import bloodpoints, scorecount, scoreevents
    assert charts.BP_CAP == bloodpoints.CAP and charts.SCORE_CAP == scorecount.CAP
    assert charts.KILLER_CATS == scoreevents.KILLER and charts.SURVIVOR_CATS == scoreevents.SURVIVOR


def test_a_card_never_breathes_whatever_its_values():
    """The same charts are the same size with values, without and with other values (a round fills them)."""
    for cid in charts.IDS:
        full = charts.sample(cid)
        empty = {"score": charts.score_chart({}, ""), "time": charts.time_chart(None, None),
                 "kills": charts.kills_chart(()), "form": charts.form_chart(()), "map": charts.map_chart("killer", ()),
                 "wait": charts.wait_chart(()), "bp": charts.bp_chart(None), "fps": charts.system_chart("fps", ()),
                 "gpu": charts.system_chart("gpu", ()), "cpu": charts.system_chart("cpu", ())}[cid]
        assert full.kind == empty.kind and empty.value == ("" if cid in charts.SYSTEM else "–"), cid
        assert charts.draw([full], 240).size == charts.draw([empty], 240).size == charts.card_size([full.kind], 240)


def test_the_series_say_what_the_round_and_the_day_hold():
    assert charts.buckets(range(100), 10) == tuple(i * 10 + 4.5 for i in range(10))
    assert charts.buckets([1, None, float("nan"), 2]) == (1.0, 2.0)
    k = charts.kills_chart([3, 4, None, 2])
    assert k.data == (3, 4, 2) and k.value == "Ø 3,0"
    s = charts.score_chart({"objective": 4000, "boldness": 12000, "x": True}, "")
    assert s.data == (4000, 0, 0, 10000) and s.labels[0] == "Ziel"        # survivor side, capped at a full one
    assert charts.score_chart({"objective": 1}, "killer").labels[0] == "Brutalität"   # the role decides
    assert [charts.outcome("killer", k) for k in (4, 3, 2, 1)] == ["W", "W", "D", "L"]
    assert (charts.outcome("survivor", escaped=True), charts.outcome("survivor", escaped=False),
            charts.outcome("killer")) == ("W", "L", "?")
    f = charts.form_chart("WWLWD?WWWWLW")
    assert f.data == tuple("LWD?WWWWLW") and f.value == "6 von 9"
    m = charts.map_chart("killer", [0, 4, 4, 3, None])
    assert m.data == (1, 0, 0, 1, 2) and m.value == "4 Runden"
    assert charts.map_chart("survivor", [True, False, True]).data == (1, 2)
    assert charts.bp_chart(6_000_000).data == (5_000_000.0,) and charts.bp_chart(6_000_000).value == "6 000 000"
    assert charts.time_chart(134, 612).value == "2:14" and charts.time_chart(134, 612).data == (134, 612)


def test_the_figures_beside_a_plot_stay_out_of_the_title_above(monkeypatch):
    """The topmost one stuck to "KILLS TODAY": it was centred on the first line, which is right under the title."""
    texts, draw_text = [], charts.draw_text
    monkeypatch.setattr(charts, "draw_text", lambda d, xy, text, font, *a, **k: (
        texts.append((text, d.textbbox(xy, text, font, anchor=k.get("anchor")))), draw_text(d, xy, text, font, *a, **k)))
    for width in (200, 460, 900):
        texts.clear()
        cs = [charts.sample(k) for k in ("kills", "wait", "fps")]
        charts.draw(cs, width)
        titles = [b for t, b in texts if t in {c.title for c in cs} | {c.value for c in cs}]
        ticks = [(t, b) for t, b in texts if t in {charts.clock(v) if c.id == "wait" else charts._tick(v) for c in cs for v in c.ticks}]
        assert len(titles) == 6 and len(ticks) == sum(len(c.ticks) for c in cs)
        for t, b in ticks:
            over = [o[3] for o in titles if b[0] < o[2] and o[0] < b[2] and o[1] < b[1]]
            assert not over or b[1] - max(over) >= width * 0.015, (width, t)


def test_a_figure_has_the_decimal_sign_of_the_language():
    from fogscout import i18n, sysview
    before = i18n.current()
    try:
        for code, sign in (("de", ","), ("it", ","), ("ru", ","), ("en", "."), ("zh", "."), ("ja", "."), ("ko", ".")):
            i18n.set_language(code)
            assert f"2{sign}5" in charts.kills_chart([2, 3]).value, code
            assert sysview._num(7.14, " GB", 1) == f"7{sign}1 GB", code
    finally:
        i18n.set_language(before)


def test_the_system_history_keeps_ten_minutes_of_new_readings():
    h = charts.SystemHistory(keep_s=60)
    snap = SimpleNamespace(t=100.0, fps=140.0, gpu_temp=60.0, cpu_load=None)
    assert h.add(snap) and not h.add(snap)                                # the same reading once
    for t in range(101, 200):
        h.add(SimpleNamespace(t=float(t), fps=float(t), gpu_temp=60.0, cpu_load=30.0))
    assert len(h.rows) == 61 and h.values("fps")[0] == 139.0 and len(h.values("cpu")) == 61
    h.clear()
    assert h.rows == []


def test_today_outcomes_are_normal_rounds_of_today_with_their_match():
    from fogscout import history
    now = time.time()
    day = history.period_start("day", now)

    def rnd(t, role, **kw):
        return history.Round(t=t, seconds=600, map_id="m", map="M", role=role, **kw)
    a, b, c, d = rnd(day + 10, "killer"), rnd(day + 20, "survivor"), rnd(day - 100, "killer"), \
        rnd(day + 30, "killer", farming=True)
    killer = SimpleNamespace(role="killer")
    import fogscout.official as official
    old_kills, old_esc = official.kills, official.escaped
    official.kills = lambda m: 3 if m is killer else None
    official.escaped = lambda m: None
    try:
        out = charts.today_outcomes([b, a, c, d], {id(a): killer}, now)
    finally:
        official.kills, official.escaped = old_kills, old_esc
    assert out == [("killer", 3, None), ("survivor", None, None)]


def test_the_preview_stacks_the_charts_in_a_bar_on_nothing_else():
    from fogscout import app_charts, preview
    o = dict(DEFAULTS["overlay"], show_charts=True, charts=["score", "kills", "fps"])
    items = app_charts.samples(o)
    assert [c.id for c in items] == ["score", "kills", "fps"]
    out, map_rect = preview.layers(1720, 720, o, "right", [[("CPU ", (150, 156, 170, 255)), ("50 %", (255,) * 4)]],
                                   None, None, "", {}, 0.36, None, [[("HEUTE ", (150, 156, 170, 255))]],
                                   charts=lambda gh, avail: app_charts.picture(o, items, gh, avail, None))
    boxes = {n: (x, y, img.width, img.height) for n, img, x, y in out}
    assert "charts" in boxes
    bar = layout.bar_width(1720, 720)
    x, y, w, h = boxes["charts"]
    assert x + w <= bar or x >= 1720 - bar
    for n, b in boxes.items():
        if n != "charts":
            assert not layout.boxes_overlap(boxes["charts"], b), n


@WHOLE_APP
def test_the_app_shows_the_charts_in_a_bar_and_hides_them_with_the_switch(tmp_path):
    """The App with real drawing windows: switched on, "Overlay testen" shows the card in a black bar, on no other
    element; the list's switch hides it again and the worker no longer blacks it out."""
    import json
    from fogscout import sysinfo
    from fogscout.app import App
    from test_info_apart import _DrawWin
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "sysinfo": "right", "overlay": {
        "show_charts": True, "charts": ["score", "kills", "gpu"], "fade": False}}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win, app.hud = _DrawWin("INFOS"), _DrawWin("SYSTEM")
        app.today_win, app.media_win, app.charts_win = _DrawWin("HEUTE"), _DrawWin("MUSIK"), _DrawWin("DIAGRAMME")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app._forced = True
        app.sysmon.snapshot = sysinfo.Snapshot(t=time.time(), cpu_load=40, gpu_temp=60, gpu_load=50)
        app.show_map("shattered-square", 1, "auto")
        for _ in range(3):
            app._place_overlay()
        win = app.charts_win
        assert win.shown and win.size[0] > 0 and app.worker.charts_rect is not None
        x, y, w, h = (*win.at, *win.size)
        bar = layout.bar_width(3440, 1440)
        assert x + w <= bar or x >= 3440 - bar
        assert 0 <= y and y + h <= 1440
        for other in (app.hud, app.today_win, app.media_win, app.info_win):
            if other.shown:
                assert not layout.boxes_overlap((x, y, w, h), (*other.at, *other.size))
        assert not layout.boxes_overlap((x, y, w, h), app._last_place)
        # live values (no test mode): the counted points, the GPU readings so far
        app._hist = {"t": time.time() - 90, "map_id": "shattered-square", "role": "killer"}
        app._score_now = {"brutality": 2500}
        items = {c.id: c for c in app._charts_items(time.time())}
        assert list(items) == ["score", "kills", "gpu"]
        assert items["score"].data[0] == 2500 and items["gpu"].value == "60 °C"
        app._hist = None
        app._el_show_switch("charts", False)
        assert app.settings["overlay"]["show_charts"] is False
        app._place_overlay()
        assert not win.shown and app.worker.charts_rect is None
    finally:
        app.quit()


def test_every_look_and_density_keeps_one_size_and_the_dense_columns_hold_their_texts():
    """1.57.74: four looks, two densities – a look never changes the size, a density has its own (one row per
    chart); in a dense row the name and the figure of every chart fit their columns (German, the longest texts)."""
    cs = [charts.sample(c) for c in charts.IDS]
    kinds = [c.kind for c in cs]
    for dense in (False, True):
        sizes = {charts.draw(cs, 245, charts.Look(style=s, dense=dense)).size for s in charts.LOOKS}
        assert sizes == {charts.card_size(kinds, 245, dense)}
    assert charts.card_size(kinds, 245, True)[1] < charts.card_size(kinds, 245)[1] / 2
    w = 245
    pad = max(3, int(w * charts.PAD))
    name_f, value_f = charts._font(int(w * 0.047), True), charts._font(int(w * 0.054), True)
    for c in cs:
        assert name_f.getlength(c.title) <= int(w * charts.DENSE_NAME), c.id
        assert value_f.getlength(c.value) <= int(w * charts.DENSE_VALUE), c.id
    assert w - 2 * pad - int(w * charts.DENSE_NAME) - int(w * charts.DENSE_VALUE) >= 30      # room for the small plot


def test_the_look_comes_from_the_settings_and_a_broken_one_is_classic():
    from fogscout import app_charts
    acc = (1, 2, 3, 255)
    assert app_charts.look_of({}, acc) == charts.Look(acc, True, "classic", False)
    assert app_charts.look_of({"charts_look": "glass", "charts_dense": True}, acc) == charts.Look(acc, True, "glass", True)
    assert app_charts.look_of({"charts_look": "nonsense"}, acc).style == "classic"
    assert charts.palette(charts.Look(style="map")).back is None and charts.palette(charts.Look(style="line")).hollow
    assert charts.palette(charts.Look(backdrop=False)).back is None


# ------------------------------------------------------------------ 1.57.75: views of the system values (sysview)
def _snaps():
    from fogscout import sysinfo
    return (sysinfo.Snapshot(t=1, fps=141, cpu_temp=75, cpu_load=63, gpu_temp=77, gpu_load=89, gpu_hot=98,
                             vram_used=5.8, vram_total=12, ram_used=21.2, ram_total=32),
            sysinfo.Snapshot(t=2, fps=96, cpu_temp=92, cpu_load=91, gpu_temp=86, gpu_load=99, gpu_hot=104,
                             vram_used=11.4, vram_total=12, ram_used=29.1, ram_total=32, throttle="thermal"),
            sysinfo.Snapshot(t=3, cpu_load=40, ram_used=10, ram_total=32))        # no NVIDIA card, no HWiNFO


def test_a_view_of_the_system_values_has_one_size_for_any_readings():
    """… of the same fields (FSC-0074: a value nobody measures has none – tests/test_sysfields.py)."""
    from fogscout import sysview
    for view in sysview.VIEWS:
        sizes = {sysview.draw(view, s, h, 240, fields=sysview.ALL).size
                 for s, h in zip(_snaps(), (sysview.sample_history(), sysview.sample_history(), None))}
        assert sizes == {sysview.size(view, 240)}, view
    assert sysview.size("compact", 240)[1] < sysview.size("meters", 240)[1] < sysview.size("curves", 240)[1]
    assert sysview.size("curves", 480) == (480, 2 * sysview.size("curves", 240)[1])


def test_two_lines_without_fps_have_even_columns():
    """The user, 29.12.2026: without HWiNFO the view kept a hole beside "CPU" and an empty half. The loads stand in one
    column in the middle, whatever their digits and whether a temperature is there; with the FPS nothing changed."""
    import numpy as np
    from fogscout import sysinfo, sysview

    def columns(w=480, **values):
        """[(left, right), …] of what is written, per line – gaps wider than a space of the text part them."""
        snap = sysinfo.Snapshot(**{**dict(t=1, gpu_temp=80, gpu_load=96, vram_used=5.4, vram_total=12, cpu_load=62, ram_used=24.7,
                                          ram_total=32), **values})
        ink = np.asarray(sysview.draw("compact", snap, None, w))[..., :3].max(axis=2) > 90
        out = []
        for y in (22, 42):
            xs = np.flatnonzero(ink[int((y - 7) * w / 240):int((y + 7) * w / 240)].any(axis=0))
            cuts = np.flatnonzero(np.diff(xs) > 8 * w / 240)
            out.append(list(zip(xs[np.r_[0, cuts + 1]], xs[np.r_[cuts, len(xs) - 1]])))
        return out
    gpu, cpu = columns()
    assert len(gpu) == 3 or len(gpu) == 4                       # the temperature stands close to its name
    assert len(cpu) == 3                                        # name, load, memory: no place for a temperature
    assert abs(gpu[-2][1] - cpu[-2][1]) <= 2 and abs(sum(cpu[-2]) / 2 - 240) < 24    # one column, in the middle
    few, _cpu = columns(gpu_load=5, cpu_load=9)
    assert abs(few[-2][1] - gpu[-2][1]) <= 2                    # fewer digits: the same edge
    full = columns(gpu_temp=100, gpu_load=100, vram_used=88.8, vram_total=96, cpu_load=100, ram_used=127.9, ram_total=128)
    assert [len(line) for line in full] == [len(gpu), 3]         # the widest readings do not touch
    assert sysview.size("compact", 240, {"gpu_temp", "gpu_load", "vram", "cpu_load", "ram"}) == (240, 64)


def test_the_warning_colours_follow_the_rows_thresholds():
    from fogscout import sysinfo, sysview
    assert [sysview.level("gpu", t) for t in (sysinfo.GPU_WARM - 1, sysinfo.GPU_WARM, sysinfo.GPU_HOT)] == [0, 1, 2]
    assert [sysview.level("cpu", t) for t in (sysinfo.CPU_WARM - 1, sysinfo.CPU_WARM, sysinfo.CPU_HOT)] == [0, 1, 2]
    assert [sysview.level("fps", v) for v in (141, 100, 60)] == [0, 1, 2]
    assert sysview.level("gpu", None) == 0 and sysview.colour("full", 0.95) == sysview.BAD
    ok, hot, bare = _snaps()
    a, b = sysview.draw("compact", ok, None, 240), sysview.draw("compact", hot, None, 240)
    assert a.tobytes() != b.tobytes()


@WHOLE_APP
def test_the_app_draws_the_system_values_as_the_view_picked(tmp_path):
    """The view replaces the text rows in the same window: shown in the bar at the view's size for the fields that have
    a value (FSC-0074), and back to the rows."""
    import json
    from fogscout import sysinfo, sysview
    from fogscout.app import App
    from test_info_apart import _DrawWin
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "sysinfo": "right", "overlay": {
        "hud_view": "meters", "fade": False, "show_today": False, "show_media": False}}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win, app.hud = _DrawWin("INFOS"), _DrawWin("SYSTEM")
        app.today_win, app.media_win, app.charts_win = _DrawWin("HEUTE"), _DrawWin("MUSIK"), _DrawWin("DIAGRAMME")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app._forced = True
        app.sysmon.snapshot = sysinfo.Snapshot(t=time.time(), cpu_load=40, gpu_temp=60, gpu_load=50)
        fields = sysview.shown(sysinfo.fields_of(app.sysmon.snapshot))
        assert fields == {"cpu_load", "gpu_temp", "gpu_load"}
        app.show_map("shattered-square", 1, "auto")
        for view in ("meters", "curves", "compact"):
            app.settings["overlay"]["hud_view"] = view
            app._hud_steady = None
            for _ in range(2):
                app._place_overlay()
            assert app.hud.shown and app.hud.size == sysview.size(view, int(1440 * sysview.WIDTH), fields), view
            x, y = app.hud.at
            assert x >= 3440 - layout.bar_width(3440, 1440) and x + app.hud.size[0] <= 3440
            assert any(n == "hud" and (w, h) == app.hud.size for n, _x, _y, w, h in app._preview_data()["layers"])
        app.settings["overlay"]["hud_view"] = "rows"
        app._hud_steady = None
        app._place_overlay()
        assert app.hud.shown and app.hud.size != sysview.size("compact", int(1440 * sysview.WIDTH), fields)
    finally:
        app.quit()


# ------------------------------------------------------------------ 1.57.76: the overview follows the game
def _ov_app(**kw):
    from fogscout import sysinfo
    base = dict(game=None, simulate="", _queue={"state": "idle"}, hidden_after_match=False, round_over=False,
                settings={"auto_detect": True, "languages": ["en", "de"], "rec_on": False},
                overlay=SimpleNamespace(has_map=lambda: False),
                sysmon=SimpleNamespace(snapshot=sysinfo.Snapshot(), active=False),
                recorder=SimpleNamespace(recording=False))
    base.update(kw)
    return SimpleNamespace(**base)


def test_the_overviews_big_line_follows_the_game():
    from fogscout import overview
    assert overview.headline(_ov_app(), "Coal Tower") == "Coal Tower"
    assert overview.headline(_ov_app(), "") == "Dead by Daylight läuft nicht"
    game = SimpleNamespace(width=3440, height=1440)
    assert overview.headline(_ov_app(game=game), "") == "Wartet auf das Map-Banner"
    assert overview.headline(_ov_app(game=game, _queue={"state": "search"}), "") == "Suche läuft"
    assert overview.headline(_ov_app(game=game, _queue={"state": "lobby"}), "") == "In der Lobby"
    assert overview.headline(_ov_app(game=game, hidden_after_match=True), "") == "Runde beendet"


def test_the_three_columns_say_how_detection_recording_and_the_pc_are():
    from fogscout import overview, sysinfo
    det, rec, pc = overview.ops(_ov_app(), 100.0, True)
    assert (det.title, det.state, det.level) == ("Erkennung", "wartet auf DBD", "") and not det.action
    assert det.rows == (("Fenster", "–"), ("Spielsprachen", "EN, DE"))
    assert (rec.state, rec.level, rec.action) == ("aus", "off", "rec_setup")
    assert pc.state == "keine Werte ohne Spiel" and pc.rows[-1] == ("Regionen", "–")
    hot = sysinfo.Snapshot(t=100.0, fps=96.0, gpu_temp=float(sysinfo.GPU_HOT), cpu_temp=60.0)
    game = SimpleNamespace(width=3440, height=1440)
    app = _ov_app(game=game, sysmon=SimpleNamespace(snapshot=hot, active=True),
                  overlay=SimpleNamespace(has_map=lambda: True))
    det, rec, pc = overview.ops(app, 101.0, True)
    assert (det.state, det.level, det.rows[0]) == ("Map erkannt", "ok", ("Fenster", "3440 × 1440"))
    assert (pc.state, pc.level) == ("heiss", "err") and pc.rows[0] == ("FPS", "96")
    assert overview.ops(app, 101.0, False)[2].state == "keine Werte ohne Spiel"      # not on Windows
    app.settings["auto_detect"] = False
    assert overview.ops(app, 101.0, True)[0].level == "off"

def test_the_waiting_times_beside_their_bars_are_minutes(monkeypatch):
    """"180" stood beside "avg. 1:42"."""
    said, real = [], charts.draw_text
    monkeypatch.setattr(charts, "draw_text", lambda d, xy, text, *a, **k: said.append(text) or real(d, xy, text, *a, **k))
    charts.draw([charts.wait_chart([95, 170, 41])], 220)
    assert "3:00" in said and "0:00" in said and "180" not in said


@pytest.mark.parametrize("width", [200, 460, 900])
def test_ten_minutes_of_waiting_fit_beside_the_bars(monkeypatch, width):
    left, real = [], charts.draw_text
    monkeypatch.setattr(charts, "draw_text", lambda d, xy, text, font, *a, **k: (
        left.append((text, d.textbbox(xy, text, font, anchor=k.get("anchor"))[0])), real(d, xy, text, font, *a, **k)))
    charts.draw([charts.wait_chart([95, 655, 41])], width)
    edge = next(x for t, x in left if ":" not in t)                 # the title's
    assert min(x for t, x in left if ":" in t) >= edge - width * 0.01, left
