"""Overlay layout memory (1.65): snapping, undo, one layout per window size – pure logic."""
from fogscout import layoutmem


def _data():
    return {"overlay": {"anchor": "custom", "pos_x": 0.1, "pos_y": 0.2, "height": 0.36, "map_heights": {"a": 0.5},
                        "hud_scale": 1.0, "media_scale": 1.0, "media_pos": "custom", "media_xy": [1.0, 1.0],
                        "opacity": 0.85},
            "sysinfo": "right", "sysinfo_pos": [1.0, 0.0], "today_side": "right", "dark_mode": True}


def test_snapshot_and_apply_touch_only_the_layout():
    d = _data()
    snap = layoutmem.snapshot(d)
    assert "opacity" not in snap["overlay"] and "dark_mode" not in snap
    d["overlay"]["pos_x"], d["overlay"]["opacity"], d["sysinfo_pos"][0] = 0.9, 0.5, 0.3
    d["overlay"]["map_heights"]["a"] = 0.7
    layoutmem.apply(d, snap)
    assert d["overlay"]["pos_x"] == 0.1 and d["overlay"]["opacity"] == 0.5          # opacity is no layout
    assert d["sysinfo_pos"] == [1.0, 0.0] and d["overlay"]["map_heights"] == {"a": 0.5}
    d["overlay"]["media_xy"][0] = 0.0
    assert snap["overlay"]["media_xy"] == [1.0, 1.0]                                  # a copy, not shared


def test_undo_takes_one_gesture_back_at_a_time():
    u = layoutmem.UndoStack()
    a, b, c = {"x": 1}, {"x": 2}, {"x": 3}
    u.mark(a, 0.0)                      # drag starts at a …
    u.mark({"x": 1.5}, 0.2)             # … and goes on: the same step
    u.mark(b, 5.0)                      # a new change later: its own step
    assert len(u) == 2
    assert u.undo(c) == b and u.undo(b) == a and u.undo(a) is None
    u.mark(a, 10.0)
    assert u.undo(a) is None            # a state equal to now is skipped


def test_undo_keeps_a_bounded_history():
    u = layoutmem.UndoStack()
    for i in range(layoutmem.UNDO_KEPT + 20):
        u.mark({"x": i}, i * 10.0)
    assert len(u) == layoutmem.UNDO_KEPT


def test_snapping_to_the_closest_line():
    xs, ys = layoutmem.snap_lines((3440, 1440), 440, [("map", 20, 20, 400, 600), ("hud", 3100, 20, 300, 200)], "music")
    assert 440 in xs and 3000 in xs and 1720 in xs and 620 in ys
    x, y, lx, ly = layoutmem.snap_rect(1615, 700, 200, 100, xs, ys, 8)      # centre 1715 is 5 px from 1720
    assert (x, lx) == (1620, 1720) and y == 700 and ly is None
    x, y, lx, ly = layoutmem.snap_rect(3005, 225, 300, 100, xs, ys, 8)      # left edge near 3000, top near 220
    assert (x, lx, y, ly) == (3000, 3000, 220, 220)
    assert layoutmem.snap_rect(2000, 900, 50, 50, xs, ys, 8)[2:] == (None, None)    # nothing close: free


def test_layout_presets_only_touch_layout_keys_and_apply():
    """1.2.9 (user's pick 23): ready-made arrangements as partial layouts."""
    from fogscout import layoutmem
    for name, preset in layoutmem.PRESETS.items():
        assert set(preset["overlay"]) <= set(layoutmem.OVERLAY_KEYS), name
        assert set(preset) - {"overlay"} <= set(layoutmem.TOP_KEYS), name
    data = {"overlay": {"anchor": "custom", "pos_x": 0.3, "height": 0.4, "media_pos": "custom"}, "sysinfo": "off"}
    layoutmem.apply(data, layoutmem.PRESETS["right"])
    assert data["overlay"]["anchor"] == "top-right" and data["sysinfo"] == "right"
    assert data["overlay"]["pos_x"] == 0.3 and data["overlay"]["height"] == 0.4      # untouched: size, own place
    assert data["overlay"]["media_pos"] == "under_today"


def test_the_standard_preset_is_the_delivered_layout():
    """1.2.17: "Standard (wie ausgeliefert)" puts every layout key back to the defaults, map sizes included."""
    from fogscout import layoutmem
    from fogscout.config import DEFAULTS
    snap = layoutmem.standard_layout(DEFAULTS)
    assert set(snap["overlay"]) >= set(layoutmem.OVERLAY_KEYS) and snap["overlay"]["map_heights"] == {}
    assert snap["sysinfo"] == DEFAULTS["sysinfo"] and snap["overlay"]["anchor"] == DEFAULTS["overlay"]["anchor"]
    data = {"overlay": {"anchor": "custom", "pos_x": 0.3, "map_heights": {"coal": 0.5}, "height": 0.6},
            "sysinfo": "custom", "sysinfo_pos": [0.2, 0.2]}
    layoutmem.apply(data, snap)
    assert data["overlay"]["anchor"] == DEFAULTS["overlay"]["anchor"] and data["overlay"]["map_heights"] == {}
    assert data["sysinfo"] == DEFAULTS["sysinfo"] and data["overlay"]["height"] == DEFAULTS["overlay"]["height"]
    assert layoutmem.STANDARD not in layoutmem.PRESETS                      # built from the defaults, not stored


# ------------------------------------------------------------------ 1.57.166: a preset per resolution
def test_a_window_size_is_one_of_four_kinds():
    """User: "Resolution-Voreinstellungen für 1080, 2k, meine Resolution, 4k" – black bars beside the 16:9 picture
    make it ultrawide, else the height decides."""
    kinds = {"1920x1080": "res_1080", "1600x900": "res_1080", "1280x720": "res_1080", "2560x1440": "res_1440",
             "3440x1440": "res_uw", "2560x1080": "res_uw", "5120x1440": "res_uw", "3840x2160": "res_2160",
             "1920x1200": "res_1080", "2560x1600": "res_1440"}
    for key, kind in kinds.items():
        assert layoutmem.class_of_key(key) == kind, key
    assert layoutmem.class_of_key("") is None and layoutmem.class_of_key("axb") is None
    assert layoutmem.resolution_class(0, 0) is None


def test_a_resolution_preset_is_a_whole_layout_of_valid_values():
    from fogscout.appconst import INFO_SPOTS, LOADOUT_SPOTS, PRESET_LABELS
    from fogscout.config import DEFAULTS
    std = layoutmem.standard_layout(DEFAULTS)
    assert set(layoutmem.RES_PRESETS) <= {k for k, _t in PRESET_LABELS}          # each one can be picked by hand
    assert layoutmem.resolution_layout("res_uw", DEFAULTS) == std                # ultrawide: as delivered
    for key in layoutmem.RES_PRESETS:
        snap = layoutmem.resolution_layout(key, DEFAULTS)
        assert set(snap) == set(std) and set(snap["overlay"]) == set(std["overlay"]), key
        assert snap["overlay"]["info_pos"] in dict(INFO_SPOTS) and snap["overlay"]["loadouts_pos"] in dict(LOADOUT_SPOTS)
    for key in ("res_1080", "res_1440", "res_2160"):                              # no bars: nothing that stands in one
        snap = layoutmem.resolution_layout(key, DEFAULTS)
        assert snap["sysinfo"] == "off" and snap["overlay"]["anchor"] == "top-left" and snap["overlay"]["same_size"]
    data = {"overlay": {"anchor": "custom", "pos_x": 0.4, "today_xy": [0.2, 0.2], "today_pos": "custom",
                        "opacity": 0.5}, "sysinfo": "custom", "sysinfo_pos": [0.3, 0.3]}
    layoutmem.apply(data, layoutmem.resolution_layout("res_1080", DEFAULTS))
    assert data["overlay"]["today_pos"] == "below" and data["overlay"]["opacity"] == 0.5   # own places do not come along


def test_without_bars_the_preset_map_ends_above_the_survivor_list():
    """Measured on the user's HUD looks (2560×1440): DBD's survivor list begins at 39 % of the height – the map with
    its name and lines inside must end above it at every 16:9 size."""
    import copy
    from PIL import Image
    from fogscout import preview
    from fogscout.config import DEFAULTS
    pic = Image.new("RGBA", (1280, 1280), (120, 120, 200, 255))                   # a square map: the tallest there is
    info = {"timer": "12:34", "server": "Frankfurt", "ping": 32}
    for (w, h), key in (((1920, 1080), "res_1080"), ((2560, 1440), "res_1440"), ((3840, 2160), "res_2160")):
        data = copy.deepcopy(DEFAULTS)
        layoutmem.apply(data, layoutmem.resolution_layout(key, DEFAULTS))
        o = data["overlay"]
        layers, _r = preview.layers(w, h, o, "", [], None, pic, "Coal Tower II", info, o["height"])
        (name, shown, x, y), = [lay for lay in layers if lay[0] == "map"]
        assert [lay[0] for lay in layers] == ["map"], key                         # the lines are inside the map
        assert x < 0.02 * w and y < 0.02 * h and y + shown.height < 0.385 * h, (key, y + shown.height, h)


# ---- 1.57.173: the layout functions of the App, without its window
class _Var:
    def __init__(self, value=""):
        self.value = value

    def set(self, value):
        self.value = value

    def get(self):
        return self.value


def _app(data):
    from types import SimpleNamespace
    from fogscout.app_layout import LayoutMemory
    from fogscout.app_loadouts import LoadoutsCard

    class Settings:
        def __init__(self):
            self.data = data

        def get(self, key, default=None):
            return data.get(key, default)

        def __getitem__(self, key):
            return data[key]

    class App:
        _layout_apply, _layout_auto_preset = LayoutMemory._layout_apply, LayoutMemory._layout_auto_preset
        _loadouts_style_sync = LoadoutsCard._loadouts_style_sync

        def __init__(self):
            self.settings, self._undo, self.logs = Settings(), layoutmem.UndoStack(), []
            for name in ("anchor", "size", "media_size", "media_pos", "today_pos", "info_pos", "bar_align", "gap",
                         "limits", "limits_same", "sysinfo", "inputs_pos", "loadouts_pos", "charts_pos", "timers_pos",
                         "duel_pos", "loadouts_style"):
                setattr(self, name + "_var", _Var())
            self.size_label = SimpleNamespace(configure=lambda **k: None)
            self.loadouts_style_cb = SimpleNamespace(state=lambda s: None)

        def _anchor_text(self, anchor):
            return anchor

        def _log(self, text, *a):
            self.logs.append(text)

        def _nothing(self, *a, **k):
            pass
        _set_pos_sliders = _pos_hint = _show_map_size = _sel_sync = _save_soon = _tick_overlay = _undo_btn_state = _nothing
    return App()


def test_system_values_at_an_own_place_are_a_layout_arranged_by_hand():
    """1.57.173 (code review, reproduced): with no window size seen yet the preset of the resolution replaced the
    place of the system values – only the overlay's own keys were compared with the delivered layout."""
    import copy
    from fogscout.config import DEFAULTS, no_bar_defaults
    data = copy.deepcopy(DEFAULTS)
    data["sysinfo"], data["sysinfo_pos"] = "custom", [0.3, 0.4]
    before = layoutmem.snapshot(data)
    assert not _app(data)._layout_auto_preset("", "1920x1080") and layoutmem.snapshot(data) == before
    data = copy.deepcopy(DEFAULTS)                                      # as delivered: the preset comes
    assert _app(data)._layout_auto_preset("", "1920x1080") and data["overlay"]["anchor"] == "top-left"
    data = no_bar_defaults(copy.deepcopy(DEFAULTS))                     # … also on a screen without bars
    assert _app(data)._layout_auto_preset("", "1920x1080") and data["overlay"]["anchor"] == "top-left"
    data = no_bar_defaults(copy.deepcopy(DEFAULTS))                     # switched off stays switched off
    assert _app(data)._layout_auto_preset("", "3440x1440") and data["sysinfo"] == "off"


def test_every_place_box_shows_the_layout_applied():
    """1.57.173 (code review): after a preset, an undo or another window size the boxes for loadouts, inputs, charts,
    timers and 1v1 still showed the place before."""
    import copy
    from fogscout import duel
    from fogscout.appconst import CHART_SPOTS, INPUT_SPOTS, LOADOUT_SPOTS, LOADOUT_STYLES, TIMER_SPOTS
    from fogscout.config import DEFAULTS
    from fogscout.i18n import _
    data = copy.deepcopy(DEFAULTS)
    app = _app(data)
    app._layout_apply(layoutmem.resolution_layout("res_1080", DEFAULTS))
    assert app.loadouts_pos_var.get() == _(dict(LOADOUT_SPOTS)["name"])
    assert app.loadouts_style_var.get() == _(dict(LOADOUT_STYLES)["row"])        # below the name: one row
    snap = layoutmem.snapshot(data)
    for key in ("inputs_pos", "loadouts_pos", "charts_pos", "timers_pos", "duel_pos"):
        snap["overlay"][key] = "custom"
    app._layout_apply(snap)
    for key, spots in (("inputs_pos", INPUT_SPOTS), ("loadouts_pos", LOADOUT_SPOTS), ("charts_pos", CHART_SPOTS),
                       ("timers_pos", TIMER_SPOTS), ("duel_pos", duel.SPOTS)):
        assert getattr(app, key + "_var").get() == _(dict(spots)["custom"]), key
