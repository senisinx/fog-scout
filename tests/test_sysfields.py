"""FSC-0074: the system values without HWiNFO – what Windows tells instead, and no field for a value nobody measures."""
import ast
import ctypes
import os
import pathlib
import sys
from types import SimpleNamespace

import pytest

from fogscout import app_charts, charts, preview, sysinfo, sysview
from fogscout.config import DEFAULTS
from fogscout.overlay_render import text_length
from fogscout.sysinfo import HOLD_PLACE_S, HOLD_VALUE_S, Places, Snapshot

BARE = dict(cpu_load=38, ram_used=12, ram_total=32)
NVIDIA = dict(BARE, gpu_temp=71, gpu_load=92, vram_used=7.1, vram_total=12)
HWINFO = dict(NVIDIA, hwinfo=True, cpu_temp=64, cpu_power=88, core_max=81, gpu_hot=84, gpu_mem=80, fps=144)
EXTRAS = {"core": True, "power": True}


def texts(rows):
    return ["".join(t for t, _c in r) for r in rows]


def drawn(monkeypatch, view, snap, fields=None):
    """The texts a view draws."""
    seen = []
    monkeypatch.setattr(sysview, "draw_text", lambda d, xy, text, *a, **k: seen.append(text))
    pic = sysview.draw(view, snap, None, 240, fields=fields)
    monkeypatch.undo()
    return seen, pic


# ------------------------------------------------------------------ which fields there are
def test_the_fields_are_those_with_a_value():
    assert sysinfo.fields_of(Snapshot()) == set()
    assert sysinfo.fields_of(Snapshot(**BARE)) == {"cpu_load", "ram"}
    assert sysinfo.fields_of(Snapshot(vram_used=3)) == set()                   # half a value is none
    assert sysinfo.fields_of(Snapshot(**HWINFO)) == set(sysinfo.FIELDS)


def test_a_value_missing_for_a_moment_stays_then_only_its_place_then_nothing():
    p = Places()
    p.view(Snapshot(t=100, fps=140, **BARE), 1)
    for after, value, there in ((1, 140, True), (HOLD_VALUE_S, 140, True), (HOLD_VALUE_S + 1, None, True),
                                (HOLD_PLACE_S, None, True), (HOLD_PLACE_S + 1, None, False)):
        snap, fields = p.view(Snapshot(t=100 + after, **BARE), 1)
        assert (snap.fps, "fps" in fields) == (value, there), after
        assert {"cpu_load", "ram"} <= fields
    snap, fields = p.view(Snapshot(t=200, fps=99, **BARE), 1)                  # back: at once
    assert snap.fps == 99 and "fps" in fields


def test_a_new_round_drops_the_places_of_missing_values_but_no_short_gap():
    p = Places()
    p.view(Snapshot(t=100, fps=140, **BARE), 1)
    assert "fps" in p.view(Snapshot(t=120, **BARE), 1)[1]
    assert "fps" in p.view(Snapshot(t=121, **BARE), None)[1]                   # between rounds nothing happens
    assert "fps" not in p.view(Snapshot(t=121, **BARE), 2)[1]                  # also without a new reading
    p.view(Snapshot(t=130, fps=140, **BARE), 2)
    snap, fields = p.view(Snapshot(t=132, **BARE), 3)
    assert snap.fps == 140 and "fps" in fields


def test_two_askers_a_second_and_a_clock_set_back_change_nothing():
    p = Places()
    snap = Snapshot(t=100, fps=140, **BARE)
    assert p.view(snap, 1) == p.view(snap, 1) == (snap, sysinfo.fields_of(snap))
    snap, fields = p.view(Snapshot(t=40, **BARE), 1)
    assert snap.fps is None and fields == {"cpu_load", "ram"}


def test_the_readings_themselves_are_never_changed():
    """The statistics of the round get what was read, not what is still shown."""
    p, gap = Places(), Snapshot(t=101, **BARE)
    p.view(Snapshot(t=100, fps=140, **BARE), 1)
    assert p.view(gap, 1)[0].fps == 140 and gap.fps is None


# ------------------------------------------------------------------ the text rows
def test_rows_without_hwinfo_with_it_and_with_the_bare_pc():
    assert texts(sysinfo.hud_rows(Snapshot(**BARE))) == ["CPU 38 %", "RAM 12.0 / 32 GB"]
    assert texts(sysinfo.hud_rows(Snapshot(**NVIDIA))) == ["CPU 38 %", "GPU 71°C · 92 %", "VRAM 7.1 / 12 GB",
                                                           "RAM 12.0 / 32 GB"]
    full = Snapshot(**HWINFO)
    off = texts(sysinfo.hud_rows(full))
    assert off[0] == "CPU 64°C · 38 %" and not any("KERN" in t or " W" in t for t in off)      # new: off by default
    on = texts(sysinfo.hud_rows(full, EXTRAS))
    assert on[0] == off[0] and {"CPU 88 W", "KERN MAX 81 %"} == set(on) - set(off)
    own = texts(sysinfo.hud_rows(full, dict(EXTRAS, cpu=False)))               # each its own box
    assert "CPU 88 W" in own and off[0] not in own


def test_a_row_waiting_for_its_value_keeps_its_name_and_height():
    from fogscout.overlay_render import render_hud
    shown = dict(EXTRAS, fps=True)
    full, bare = Snapshot(**HWINFO), Snapshot()
    rows = sysinfo.hud_rows(bare, shown, sysinfo.fields_of(full))
    assert [r[0][0] for r in rows] == [r[0][0] for r in sysinfo.hud_rows(full, shown)]
    assert not any("–" in t for t in texts(rows))
    assert render_hud(rows, 1440).height == render_hud(sysinfo.hud_rows(full, shown), 1440).height
    from fogscout import skin
    ram = Snapshot(cpu_load=38, ram_used=12, ram_total=32)                    # these two never go missing
    for gone in (ram, Snapshot(**dict(HWINFO, gpu_mem=None)), Snapshot(**dict(HWINFO, gpu_hot=None))):
        rows = sysinfo.hud_rows(gone, shown, sysinfo.fields_of(full))
        for style in ("glass", "chips", "line"):
            assert skin.card(rows, 1440, style, None, "SYSTEM").size \
                == skin.card(sysinfo.hud_rows(full, shown), 1440, style, None, "SYSTEM").size, (style, gone)
    assert sysinfo.hud_rows(bare, dict.fromkeys(sysinfo.HUD_ROW_KEYS, False), sysinfo.fields_of(full)) == []


# ------------------------------------------------------------------ the pictures
@pytest.mark.parametrize("view", sysview.VIEWS)
def test_a_view_has_no_field_for_a_value_nobody_measures(monkeypatch, view):
    heights = []
    for snap, names in ((BARE, {"CPU"}), (NVIDIA, {"CPU", "GPU"}), (HWINFO, {"CPU", "GPU", "FPS"})):
        seen, pic = drawn(monkeypatch, view, Snapshot(**snap))
        assert "–" not in seen and "" not in seen or view == "compact"          # compact: a blank in its column
        assert {t.split()[0] for t in seen if t.split() and t.split()[0] in ("CPU", "GPU", "FPS")} == names
        assert pic.size == sysview.size(view, 240, sysview.shown(sysinfo.fields_of(Snapshot(**snap))))
        heights.append(pic.width if view == "bar" else pic.height)               # the bar grows to the side
    assert heights == sorted(heights) and heights[0] < heights[2]
    assert sysview.size(view, 240, ())[1] == 0
    assert drawn(monkeypatch, view, Snapshot())[0] == []


@pytest.mark.parametrize("view", sysview.VIEWS)
def test_a_view_keeps_its_size_while_a_value_is_missing(monkeypatch, view):
    fields = sysinfo.fields_of(Snapshot(**HWINFO))
    size = sysview.size(view, 240, fields)
    for snap in (HWINFO, NVIDIA, BARE, {}):
        seen, pic = drawn(monkeypatch, view, Snapshot(**snap), fields)
        assert pic.size == size and "–" not in seen and "FPS" in seen, snap


@pytest.mark.parametrize("view", sysview.VIEWS)
def test_the_two_extras_are_in_every_view_only_when_switched_on(monkeypatch, view):
    snap = Snapshot(**HWINFO)
    off = sysview.shown(sysinfo.fields_of(snap), DEFAULTS["overlay"]["hud_rows"])
    on = sysview.shown(sysinfo.fields_of(snap), EXTRAS)
    assert on - off == {"core_max", "cpu_power"}
    assert "88 W" not in drawn(monkeypatch, view, snap, off)[0]
    seen, pic = drawn(monkeypatch, view, snap, on)
    assert {"KERN MAX", "81 %", "88 W"} <= set(seen)
    assert pic.width * pic.height > sysview.size(view, 240, off)[0] * sysview.size(view, 240, off)[1]


def test_the_meters_show_the_cpus_load_where_no_temperature_is_measured(monkeypatch):
    seen, bare = drawn(monkeypatch, "meters", Snapshot(**NVIDIA))
    assert "CPU" in seen and "38 %" in seen and "CPU °C" not in seen
    seen, hot = drawn(monkeypatch, "meters", Snapshot(**NVIDIA, cpu_temp=64))
    assert "CPU °C" in seen and "38 %" not in seen and hot.size == bare.size


@pytest.mark.parametrize("view", sysview.VIEWS)
@pytest.mark.parametrize("width", (150, 240, 480))
def test_everything_a_view_draws_is_inside_it(monkeypatch, view, width):
    """With any set of fields: the last line ends inside the picture (its height is counted apart from the drawing)."""
    import itertools
    names = ("fps", "gpu_temp", "cpu_load", "ram", "core_max", "cpu_power")
    low = []
    monkeypatch.setattr(sysview, "draw_text", lambda d, xy, text, *a, **k: low.append(xy[1]))
    for n in range(1, len(names) + 1):
        for fields in itertools.combinations(names, n):
            low.clear()
            h = sysview.draw(view, Snapshot(**HWINFO), None, width, fields=fields).height
            assert low and max(low) <= h - 4 * width / 240 and max(low) >= h - 44 * width / 240 - 8, fields


# ------------------------------------------------------------------ the charts
def test_a_chart_waiting_for_its_value_keeps_the_curve_without_a_figure():
    c = charts.system_chart("fps", [140, 141, 142], missing=True)
    assert c.value == "" and len(c.data) == 3
    assert charts.system_chart("fps", [140]).value == "140" and charts.system_chart("gpu", []).value == ""
    assert charts.draw([c], 240).size == charts.draw([charts.system_chart("fps", [140, 141])], 240).size


def _charts_app(snap, picked):
    app = SimpleNamespace(settings={"overlay": {"charts": picked, "hud_view": "meters"}}, _hist=None,
                          sysmon=SimpleNamespace(snapshot=snap), _charts_sys=charts.SystemHistory(), _sys_places=Places())
    app._sys_now = lambda: app._sys_places.view(app.sysmon.snapshot, (app._hist or {}).get("t"))
    return app


def test_no_chart_of_a_value_nobody_measures_and_no_card_without_a_chart():
    items = app_charts.ChartsCard._charts_items
    app = _charts_app(Snapshot(t=100, **BARE), ["fps", "gpu", "cpu"])
    assert [(c.id, c.value) for c in items(app, 100)] == [("cpu", "38 %")]
    app.sysmon.snapshot = Snapshot(t=101, **HWINFO)                            # HWiNFO and the card's driver start
    assert [c.id for c in items(app, 101)] == ["fps", "gpu", "cpu"]
    app.sysmon.snapshot = Snapshot(t=120, **NVIDIA)                            # HWiNFO ends
    assert [(c.id, c.value) for c in items(app, 120)][0] == ("fps", "")
    app.sysmon.snapshot = Snapshot(t=101 + HOLD_PLACE_S + 1, **NVIDIA)
    assert [c.id for c in items(app, 170)] == ["gpu", "cpu"]
    assert items(_charts_app(Snapshot(t=100, **BARE), ["fps"]), 100) == []


def test_the_made_up_charts_follow_the_same_choice():
    o = {"charts": ["score", "fps", "cpu"]}
    assert [c.id for c in app_charts.samples(o)] == ["score", "fps", "cpu"]
    assert [c.id for c in app_charts.samples(o, {"cpu_load"})] == ["score", "cpu"]


# ------------------------------------------------------------------ card and preview
def _card_app(view="rows", boxes=None, **snap):
    from fogscout.app_sysinfo import SysInfo
    app = SimpleNamespace(settings={"overlay": {"hud_view": view, "hud_rows": boxes or {}}}, _hist={"t": 1},
                          sysmon=SimpleNamespace(snapshot=Snapshot(**snap), hwinfo_seen=False), _sys_places=Places())
    for name in ("_sys_now", "_sys_show", "_hud_content", "_hud_view"):
        setattr(app, name, getattr(SysInfo, name).__get__(app))
    return app


@pytest.mark.parametrize("view", ("rows",) + sysview.VIEWS)
def test_the_card_is_gone_when_nothing_is_left(view):
    app = _card_app(view, t=100, gpu_name="GPU")
    assert app._hud_content(*app._sys_now()) == ([], frozenset())
    app.sysmon.snapshot = Snapshot(t=101, **BARE)
    rows, fields = app._hud_content(*app._sys_now())
    assert rows and fields == {"cpu_load", "ram"}


def test_the_boxes_of_the_rows_never_empty_another_view():
    boxes = dict.fromkeys(sysinfo.HUD_ROW_KEYS, False)
    assert _card_app("rows", boxes)._hud_content(Snapshot(**NVIDIA), sysinfo.fields_of(Snapshot(**NVIDIA)))[0] == []
    assert _card_app("meters", boxes)._hud_content(Snapshot(**NVIDIA), sysinfo.fields_of(Snapshot(**NVIDIA)))[0]


def test_the_preview_shows_the_overlays_fields_else_made_up_ones_without_hwinfo(monkeypatch):
    import time
    now = time.time()
    app = _card_app(t=now, **BARE)
    assert app._sys_show() == app._sys_now() == (app.sysmon.snapshot, {"cpu_load", "ram"})
    app.sysmon.snapshot = Snapshot()
    for runs in (False, True):
        monkeypatch.setattr(sysinfo, "hwinfo_shares", lambda runs=runs: runs)
        snap, fields = app._sys_show()
        assert ({"fps", "cpu_temp", "cpu_power"} <= fields) == runs and {"gpu_temp", "cpu_load", "core_max"} <= fields
    app.sysmon.hwinfo_seen = True
    monkeypatch.setattr(sysinfo, "hwinfo_shares", lambda: False)
    assert "fps" in app._sys_show()[1]
    assert set(preview.HWINFO_ONLY) <= set(preview.SAMPLE_SNAPSHOT)


@pytest.mark.parametrize("view", sysview.VIEWS)
def test_the_preview_keeps_the_picture_of_a_view_until_its_fields_change(view):
    """The preview of the overlay page stopped with an error for every view that is a picture: its key held a list."""
    o, drawn_with = dict(DEFAULTS["overlay"]), []

    def shown(snap):
        fields = sysview.shown(sysinfo.fields_of(snap))

        def pic(h, mw):
            drawn_with.append(fields)
            return sysview.draw(view, snap, None, max(int(h * sysview.WIDTH), int(mw)), fields=fields)
        out, _rect = preview.layers(1720, 720, o, "right", [[("SYSTEM", sysinfo.DIM)]], None, None, "", {}, 0.36,
                                    hud_pic=(pic, sysview.look_key(view, snap, fields, None, 0)))
        return next(img for name, img, _x, _y in out if name == "hud")

    preview._CACHE.pop("hud", None)
    small = shown(Snapshot(t=1, **BARE))
    times = len(drawn_with)
    assert times and shown(Snapshot(t=1, **BARE)).size == small.size and len(drawn_with) == times      # kept
    assert shown(Snapshot(t=1, **NVIDIA)).size != small.size and len(drawn_with) > times                # other fields


# ------------------------------------------------------------------ what Windows tells
class FakeGdi:
    """gdi32 with made-up cards: {handle: (name, own memory, adapter type, temperature, power) or None (asked: error)}."""

    def __init__(self, cards):
        self.cards, self.closed, self.asked = cards, [], []

    def D3DKMTEnumAdapters(self, p):
        p._obj.count = len(self.cards)
        for a, handle in zip(p._obj.list, self.cards):
            a.handle = handle
        return 0

    def D3DKMTCloseAdapter(self, p):
        self.closed.append(p._obj.handle)
        return 0

    def D3DKMTQueryAdapterInfo(self, p):
        q = p._obj
        self.asked.append((q.handle, q.type))
        card = self.cards[q.handle]
        if card is None:
            return -1073741811
        name, own, kind, temp, power = card
        kinds = {sysinfo.CARD_NAME: sysinfo._CardName, sysinfo.CARD_MEMORY: sysinfo._CardMemory,
                 sysinfo.CARD_TYPE: ctypes.c_uint32, sysinfo.CARD_VALUES: sysinfo._CardValues}
        assert q.size == ctypes.sizeof(kinds[q.type])
        into = ctypes.cast(q.data, ctypes.POINTER(kinds[q.type])).contents
        if q.type == sysinfo.CARD_NAME:
            into.name = name
        elif q.type == sysinfo.CARD_MEMORY:
            into.own = own
        elif q.type == sysinfo.CARD_TYPE:
            into.value = kind
        else:
            into.temperature, into.power = temp, power
        return 0


def _card(cards, **snap):
    dll = FakeGdi(cards)
    gpu, s = sysinfo.WindowsGpu(dll), Snapshot(**snap)
    gpu.read(s)
    return dll, gpu, s


def test_the_values_of_a_card_come_from_windows_in_tenths():
    dll, gpu, s = _card({7: ("Radeon", 16 << 30, 0b1011, 563, 280), 8: ("Basic Render", 0, 0b101, 0, 0)})
    assert (s.gpu_temp, s.gpu_share, s.gpu_power, s.gpu_name) == (56.3, 28.0, None, "Radeon")
    assert dll.closed == [8] and (8, sysinfo.CARD_VALUES) not in dll.asked      # Windows' own software card is none
    gpu.close()
    assert dll.closed == [8, 7]


def test_zero_with_success_is_no_reading():
    _dll, _gpu, s = _card({7: ("Arc 140V", 128 << 20, 0b1011, 0, 0)})
    assert (s.gpu_temp, s.gpu_share, s.gpu_name) == (None, None, "Arc 140V")
    assert _card({7: ("Odd", 1, 0b1011, 9999, 10)})[2].gpu_temp is None


def test_hwinfo_and_a_value_in_watts_go_first():
    s = _card({7: ("Radeon", 1, 0b1011, 563, 280)}, gpu_temp=61.0, gpu_power=120.0)[2]
    assert (s.gpu_temp, s.gpu_power, s.gpu_share) == (61.0, 120.0, None)


def test_two_cards_the_one_with_values_and_never_back_to_the_small_one():
    cards = {1: ("Small", 128 << 20, 0b1011, 450, 100), 2: ("Big", 16 << 30, 0b1011, 700, 500)}
    dll, gpu, s = _card(cards)
    assert (s.gpu_name, s.gpu_temp) == ("Big", 70.0)
    cards[2] = ("Big", 16 << 30, 0b1011, 0, 0)                                 # asleep for a moment
    s = Snapshot()
    gpu.read(s)
    assert (s.gpu_name, s.gpu_temp) == ("Big", None)
    assert _card({1: ("Small", 1, 0b1011, 450, 100), 2: ("Big", 9, 0b1011, 0, 0)})[2].gpu_temp == 45.0


def test_a_driver_that_started_anew_is_looked_up_again():
    cards = {1: ("Card", 1 << 30, 0b1011, 700, 500)}
    dll, gpu, _s = _card(cards)
    old, cards[1] = cards[1], None
    gpu.read(Snapshot())
    assert gpu.cards is None and dll.closed == [1]
    cards[1] = old
    s = Snapshot()
    gpu.read(s)
    assert s.gpu_temp == 70.0


def test_the_busiest_core_between_two_readings():
    a = ((100, 200, 100), (0, 0, 0), (50, 60, 40))
    b = ((150, 300, 100), (10, 60, 40), (50, 60, 40))                          # 50 %, 90 %, no time passed
    assert sysinfo.busiest_core(a, b) == 90.0
    assert sysinfo.busiest_core(None, b) is None and sysinfo.busiest_core(a, None) is None
    assert sysinfo.busiest_core(a, b[:2]) is None and sysinfo.busiest_core(a, a) is None


def _monitor(monkeypatch, hw=None, nvidia=False, card=None):
    clock = iter(range(1, 99))
    monkeypatch.setattr(sysinfo, "_system_times", lambda: (0, next(clock) * 100, 0))
    cores = iter(range(1, 99))
    monkeypatch.setattr(sysinfo, "_core_times", lambda: ((0, 0, 0), (0, next(cores) * 100, 0)))
    monkeypatch.setattr(sysinfo, "_memory", lambda: (12, 32))
    monkeypatch.setattr(sysinfo, "read_hwinfo", lambda: b"")
    monkeypatch.setattr(sysinfo, "parse_hwinfo", lambda buf: hw)
    mon = sysinfo.SysMonitor()
    mon._nvml = SimpleNamespace(lib=1 if nvidia else None, error="", read=lambda s: None, close=lambda: None)
    mon._card = sysinfo.WindowsGpu(FakeGdi(card or {1: ("Radeon", 1, 0b1011, 563, 280)}))
    return mon


def test_the_monitor_takes_from_windows_only_what_is_missing(monkeypatch):
    mon = _monitor(monkeypatch)
    assert mon._begin()
    s = mon._reading(5.0)
    assert (s.cpu_load, s.core_max, s.gpu_temp, s.gpu_share, s.hwinfo) == (100.0, 100.0, 56.3, 28.0, False)
    hw = dict(cpu_temp=60, gpu_temp=62.0, gpu_hot=80, gpu_mem=None, cpu_power=90, core_max=77, cpu_throttle="", fps=120,
              fps_rows=())
    mon = _monitor(monkeypatch, hw)
    mon._begin()
    s = mon._reading(5.0)
    assert (s.core_max, s.gpu_temp, s.cpu_power, s.fps, s.hwinfo) == (77, 62.0, 90, 120, True)
    mon = _monitor(monkeypatch, nvidia=True)                                   # its driver tells more: nobody else asked
    s = mon._reading(5.0)
    assert s.gpu_temp is None and mon._card.dll.asked == []


def test_a_source_that_fails_takes_nothing_else_with_it(monkeypatch):
    mon = _monitor(monkeypatch)

    def broken():
        raise OSError("no")
    monkeypatch.setattr(sysinfo, "_core_times", broken)
    mon._begin()
    s = mon._reading(5.0)
    assert s.ram_used == 12 and s.gpu_temp == 56.3 and s.core_max is None and mon.windows_error == "OSError: no"
    assert "Windows=OSError: no" in mon.diag_line()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_the_real_calls_answer():
    a = sysinfo._core_times()
    assert a and len(a) == os.cpu_count() and all(len(c) == 3 and min(c) >= 0 for c in a)
    gpu = sysinfo.WindowsGpu()
    gpu.read(Snapshot())
    assert gpu.error == ""
    gpu.close()
    assert sysinfo.hwinfo_shares() in (True, False)


# ------------------------------------------------------------------ the hard rule
def test_windows_is_asked_for_values_of_the_device_only():
    """CLAUDE.md: no process list, no process ids. NtQuerySystemInformation can list them: it is called in one place,
    with the times per processor; of the graphics calls none that knows processes."""
    pkg = pathlib.Path(sysinfo.__file__).parent
    calls, gdi = [], set()
    for path in pkg.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        if "NtQuerySystemInformation" not in text and "D3DKMT" not in text:
            continue
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Attribute) and node.attr.startswith("D3DKMT"):
                gdi.add((path.name, node.attr))
            if isinstance(node, ast.Attribute) and node.attr == "NtQuerySystemInformation":
                calls.append(path.name)
            if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "NtQuerySystemInformation":
                calls.append(ast.unparse(node.args[0]))
    assert calls in (["sysinfo.py", "CORE_TIMES"], ["CORE_TIMES", "sysinfo.py"]) and sysinfo.CORE_TIMES == 8
    assert gdi == {("sysinfo.py", n) for n in ("D3DKMTEnumAdapters", "D3DKMTQueryAdapterInfo", "D3DKMTCloseAdapter")}


# ------------------------------------------------------------------ settings and words
def test_the_new_boxes_are_off_and_say_what_needs_hwinfo():
    from fogscout.appconst import HUD_ROW_LABELS
    from fogscout.tooltip import TIPS
    boxes = DEFAULTS["overlay"]["hud_rows"]
    assert set(boxes) == set(sysinfo.HUD_ROW_KEYS) == {k for k, _t in HUD_ROW_LABELS}
    assert {k for k, on in boxes.items() if not on} == set(sysinfo.HUD_ROWS_OFF) == {"fps", "core", "power"}
    assert {k for k, t in HUD_ROW_LABELS if "HWiNFO" in t} == {"spot", "fps", "power"}
    assert all(t in TIPS for _k, t in HUD_ROW_LABELS)


def test_the_overview_names_the_share_of_the_cards_power():
    import time
    from fogscout import overview
    app = SimpleNamespace(settings={"sysinfo": "left"},
                          sysmon=SimpleNamespace(active=True, hwinfo_seen=False,
                                                 snapshot=Snapshot(t=time.time(), gpu_temp=56, gpu_share=28, **BARE)))
    rows, note = overview._system_rows(app, time.time(), True)
    assert ("GPU", "56 °C · 28 % Leistung") in [r[:2] for r in rows]
    assert "HWiNFO" in note and "Kerne" not in note


# ------------------------------------------------------------------ FSC-0089: the flat bar
@pytest.mark.parametrize("width", (150, 237, 356))
def test_the_bar_has_room_for_every_reading_and_nothing_touches(monkeypatch, width):
    """One size for every reading (100 %, three digits), each text right of the one before it and inside the bar."""
    fields = frozenset(sysinfo.FIELDS)
    top = Snapshot(fps=888, gpu_load=100, gpu_temp=108, gpu_hot=110, vram_used=23.9, vram_total=24, cpu_load=100,
                   cpu_temp=105, cpu_power=253, core_max=100, ram_used=127.4, ram_total=128)
    size = sysview.size("bar", width, fields)
    for snap in (top, Snapshot(**HWINFO), Snapshot()):
        spans = []

        def note(d, xy, text, font, *a, anchor="lm", **k):
            long = text_length(d, text, font)
            if text:
                spans.append((xy[0], xy[0] + long) if anchor == "lm" else (xy[0] - long, xy[0]))
        monkeypatch.setattr(sysview, "draw_text", note)
        assert sysview.draw("bar", snap, None, width, fields=fields).size == size
        assert spans == sorted(spans) and spans[0][0] > 0 and spans[-1][1] < size[0]
        assert all(a[1] < b[0] for a, b in zip(spans, spans[1:]))


@pytest.mark.parametrize("screen", ((2560, 1440), (1920, 1080), (3440, 1440)))
def test_the_preview_puts_the_bar_at_the_top_and_no_card_below_it(screen):
    from PIL import Image
    snap = Snapshot(t=1, **HWINFO)
    fields = sysinfo.fields_of(snap)
    o = dict(DEFAULTS["overlay"], hud_view="bar", today_pos="below")
    gw, gh = screen
    out, _rect = preview.layers(gw, gh, o, "top", [[("SYSTEM", sysinfo.DIM)]], None, Image.new("RGBA", (400, 400), (90, 90, 90, 255)),
                                "", {}, 0.36, today=[[("HEUTE", sysinfo.DIM)]],
                                hud_pic=(lambda h, mw: sysview.draw("bar", snap, None, int(h * sysview.WIDTH), fields=fields),
                                         sysview.look_key("bar", snap, fields, gw)))
    boxes = {n: (x, y, img.width, img.height) for n, img, x, y in out}
    x, y, w, h = boxes["hud"]
    assert abs(x + w / 2 - gw / 2) <= 1 and 0 <= y < gh * 0.05 and h < gh * 0.03 and w < gw * 0.6
    if gw == 3440:                                           # "today" stands in its black bar, not under the flat one
        assert boxes["today"][0] >= 3440 - (3440 - 2560) / 2


def test_the_bar_at_its_biggest_ends_above_what_is_read_from_the_picture():
    """The score events and the result's heading start at 0.06 of the height (worker.SCORE_BOX, detector.HEADING_BOX)."""
    from fogscout.detector import HEADING_BOX
    from fogscout.worker import SCORE_BOX
    for gh in (1080, 1440, 2160):
        high = sysview.size("bar", int(2 * gh * sysview.WIDTH), sysinfo.FIELDS)[1]
        assert gh * DEFAULTS["overlay"]["margin"] + high < gh * min(SCORE_BOX[1], HEADING_BOX[1]), gh
