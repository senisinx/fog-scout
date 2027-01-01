"""FSC-0081 (M1): "Minimal / Alles" – one list says what belongs to which (scope.py), the values of "Alles" are never lost,
and with "Minimal" nothing of the rest runs."""
import copy
import json
import os
import queue
import random
import re
import sys
import threading
import time
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from fogscout import app_scope, backups, config, layoutmem, scope  # noqa: E402
from fogscout.config import DEFAULTS, Settings  # noqa: E402
import test_upload_queue  # noqa: E402

fake, small = test_upload_queue.fake, test_upload_queue.small             # the fixtures
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def names(kind):
    return [n for f in scope.FEATURES for n in getattr(f, kind)]


# ------------------------------------------------------------------ the list
def bools():
    return {k for k, v in DEFAULTS.items() if isinstance(v, bool)} | {
        "overlay." + k for k, v in DEFAULTS["overlay"].items() if isinstance(v, bool)}


def test_every_tick_box_and_every_element_belongs_to_a_scope_once():
    """A new setting that is a tick box stands in scope.FEATURES: among the ``keys`` of what it belongs to, or as what
    switches a function off."""
    named = names("keys") + [p for f in scope.FEATURES for p, _off in f.off] + [f.choice for f in scope.FEATURES if f.choice]
    assert sorted(named) == sorted(set(named)) and sorted(f.id for f in scope.FEATURES) == sorted({f.id for f in scope.FEATURES})
    assert set(named) - {"sysinfo"} == bools()
    from fogscout import app_sysinfo
    shown = {"overlay.show_" + k for k in ("map", "info", "today", "media", "inputs", "loadouts", "charts", "timers", "duel")}
    assert len(app_sysinfo.SysInfo.ELEMENT_WINDOWS) == len(shown) and shown <= set(named)        # (sysinfo is no tick box)
    for f in scope.FEATURES:
        assert not (f.minimal and (f.off or f.choice)), f.id
        assert not f.choice or [off for _p, off in f.off] == [False] and DEFAULTS[f.choice] is False, f.id
    for path, off in scope.OFF.items():
        assert type(scope.now(DEFAULTS, path)) is type(off) and off in (False, "off"), path


def test_every_page_hotkey_row_command_place_and_chapter_belongs_to_a_scope_once():
    from fogscout import app_palette, settingspec, tour, whatsnew
    from fogscout.appconst import HOTKEY_LABELS
    from fogscout.qt_window import PAGES
    import inspect
    chapters = [c.id for c in tour.CHAPTERS + (tour.EDITOR,)]
    source = inspect.getsource(app_palette.PaletteMixin._palette_actions)
    commands = set(re.findall(r'\("(\w+)", (?:_\(|self\.)', source)) | set(re.findall(r'"(\w+)"', source.split("for key in (")[1].split(")")[0]))
    assert {"scan", "test", "record", "update", "claude_week", "back"} <= commands
    hotkeys = [k for k, _label in HOTKEY_LABELS]
    rows = [settingspec.row_id(item) for _area, item in settingspec.rows(settingspec.SPEC)]
    for kind, there in (("pages", [k for k, _l in PAGES]), ("hotkeys", hotkeys), ("places", whatsnew.PLACES),
                        ("chapters", chapters), ("commands", commands), ("rows", {r for r in rows if not r.startswith("st.hk.")})):
        assert sorted(names(kind)) == sorted(there), kind
    assert scope.HIDDEN_SETTINGS <= set(rows) and scope.HIDDEN_PAGES <= {k for k, _l in PAGES}
    assert scope.HIDDEN_HOTKEYS <= set(hotkeys) and scope.HIDDEN_PLACES <= set(whatsnew.PLACES)
    assert scope.HIDDEN_CHAPTERS <= set(chapters)
    assert scope.HIDDEN_COMMANDS <= commands | {"tour." + c for c in chapters}


def test_what_minimal_shows():
    from fogscout import settingspec
    from fogscout.qt_window import PAGES
    minimal, full = copy.deepcopy(DEFAULTS), copy.deepcopy(DEFAULTS)
    scope.minimise(minimal)
    pages = [k for k, _l in PAGES]
    assert scope.visible(full, pages, scope.HIDDEN_PAGES) == tuple(pages)
    assert scope.visible(minimal, pages, scope.HIDDEN_PAGES) == ("overview", "maps", "settings", "log")
    assert "server" in scope.visible(minimal, pages, scope.HIDDEN_PAGES, region=True)
    rows = [(area, settingspec.row_id(item)) for area, item in settingspec.rows(settingspec.SPEC)]
    there = set(scope.visible(minimal, [r for _a, r in rows], scope.HIDDEN_SETTINGS))
    left = {str(a) for a, r in rows if r in there}
    assert len(left) == 5 and len({str(a) for a, _r in rows}) == 8              # recordings, match data and connections are empty
    codes = ("a", "b", "c")
    assert [scope.region_set({"regions_selected": v}, codes) for v in (None, [], ["a"], ["a", "b", "c"], 5)] == [
        False, False, True, False, False]


# ------------------------------------------------------------------ the values
def other(v, rng):
    if isinstance(v, bool):
        return rng.random() < 0.5
    if isinstance(v, str):
        return v
    return copy.deepcopy(v)


def own_settings(seed=1, missing=()):
    rng = random.Random(seed)
    data = {k: other(v, rng) for k, v in DEFAULTS.items()}
    data["overlay"] = {k: other(v, rng) for k, v in DEFAULTS["overlay"].items()}
    data.update(scope="all", sysinfo=rng.choice(["left", "right", "custom", "off"]), welcome_seen=True, minimal_loadouts=False)
    data["hotkeys"]["mark_clip"] = "ctrl+alt+9"
    for path in missing:
        place, key = scope._place(data, path)
        place.pop(key, None)
    return data


def settings_of(tmp_path, data, name="settings.json"):
    path = tmp_path / name
    path.write_text(json.dumps(data), encoding="utf-8")
    return Settings(str(path))


@pytest.mark.parametrize("seed", range(12))
def test_there_and_back_is_the_same_file(tmp_path, seed):
    s = settings_of(tmp_path, own_settings(seed))
    missing = random.Random(seed).sample(sorted(scope.OFF), 4)
    for path in missing:                                          # a key that is not there is not there afterwards
        place, key = scope._place(s.data, path)
        del place[key]
    assert s.save()
    before = (tmp_path / "settings.json").read_bytes()
    for _ in range(3):
        scope.minimise(s.data)
        assert all(scope.now(s.data, p) == off for p, off in scope.OFF.items())
        scope.minimise(s.data)                                    # twice: what is remembered stays
        assert s.save()
        there = json.loads((tmp_path / "settings.json").read_bytes())
        assert dict(there, scope="all") == json.loads(before) and there["scope"] == "minimal" and scope.KEPT not in there
        scope.restore(s.data)
        assert s.save() and sorted(json.loads((tmp_path / "settings.json").read_bytes())) == sorted(json.loads(before))
        assert json.loads((tmp_path / "settings.json").read_bytes()) == json.loads(before)


def test_there_and_back_is_the_same_file_byte_for_byte(tmp_path):
    s = settings_of(tmp_path, own_settings(3))
    assert s.save()
    before = (tmp_path / "settings.json").read_bytes()
    scope.minimise(s.data)
    assert s.save()
    scope.restore(s.data)
    assert s.save() and (tmp_path / "settings.json").read_bytes() == before


def test_a_crash_at_any_moment_loses_nothing(tmp_path, monkeypatch):
    s = settings_of(tmp_path, own_settings(4))
    assert s.save()
    want = json.loads((tmp_path / "settings.json").read_bytes())
    scope.minimise(s.data)                                        # dead before the save: as it was
    again = Settings(s.path)
    assert again.data == want and not scope.minimal(again)
    writes = []
    real = config.fsops.write_atomic
    monkeypatch.setattr(config.fsops, "write_atomic", lambda p, b: writes.append(b) or real(p, b))
    assert s.save() and len(writes) == 1                          # scope and values in one write
    again = Settings(s.path)                                      # dead after it: "Minimal", and every value is there
    assert scope.minimal(again)
    assert all(scope.now(again.data, p) == off for p, off in scope.OFF.items())
    scope.restore(again.data)
    assert again.data == want


def test_what_an_update_brings_switched_on_is_off_and_remembered(tmp_path, monkeypatch):
    data = own_settings(5)
    data["scope"] = "minimal"
    s = settings_of(tmp_path, data)
    assert s.save()
    monkeypatch.setitem(DEFAULTS, "brand_new", True)
    monkeypatch.setitem(scope.OFF, "brand_new", False)
    s = Settings(s.path)
    assert s["brand_new"] is False and scope.get(s.data, "brand_new") is True
    scope.restore(s.data)
    assert s["brand_new"] is True


def test_what_is_changed_in_minimal_stays(tmp_path):
    s = settings_of(tmp_path, own_settings(6))
    scope.minimise(s.data)
    s["overlay"]["height"], s.data["ui_language"] = 777, "ja"
    s.set("rec_on", True)                                         # somebody's late handler: "Minimal" keeps it off
    assert s["rec_on"] is False
    scope.restore(s.data)
    assert s["overlay"]["height"] == 777 and s["ui_language"] == "ja" and s["rec_on"] == own_settings(6)["rec_on"]


def test_never_chosen_is_not_alles(tmp_path):
    fresh = Settings(str(tmp_path / "new.json"))
    assert scope.named(fresh) == "" and scope.wanted(fresh) == "all" and not scope.minimal(fresh)
    assert fresh.save() and scope.named(Settings(fresh.path)) == ""          # the setup was left before the choice
    old = own_settings(7)
    for bad in ({}, {"scope": 5}, {"scope": ["minimal"]}, {"scope": "MINIMAL"}):           # who had Fog Scout before
        assert scope.named(settings_of(tmp_path, {**{k: v for k, v in old.items() if k != "scope"}, **bad})) == "all"
    (tmp_path / "broken.json").write_text("{", encoding="utf-8")
    assert scope.named(Settings(str(tmp_path / "broken.json"))) == "all"


# ------------------------------------------------------------------ layouts, export, import, reset
def test_a_layout_keeps_the_system_values_of_alles(tmp_path):
    s = settings_of(tmp_path, {**own_settings(8), "sysinfo": "left"})
    scope.minimise(s.data)
    snap = layoutmem.snapshot(s.data)
    assert snap["sysinfo"] == "left"
    layoutmem.apply(s.data, {"overlay": {"anchor": "top-right"}, "sysinfo": "right"})       # the window got another size
    assert s["sysinfo"] == "off" and s["overlay"]["anchor"] == "top-right"
    assert layoutmem.snapshot(s.data)["sysinfo"] == "right"
    layoutmem.apply(s.data, snap)                                 # undone
    for preset in layoutmem.PRESETS.values():
        layoutmem.apply(s.data, preset)
        assert all(scope.now(s.data, p) == off for p, off in scope.OFF.items())
    layoutmem.apply(s.data, snap)
    scope.restore(s.data)
    assert s["sysinfo"] == "left"


def test_an_export_holds_the_values_of_alles_and_no_secrets(tmp_path):
    data = own_settings(9)
    data.update({k: "GEHEIM" for k in config.SECRET_KEYS}, rec_folder="D:/GEHEIM", rec_on=True)
    s = settings_of(tmp_path, data)
    scope.minimise(s.data)
    config.export_settings(s.data, str(tmp_path / "out.json"))
    text = (tmp_path / "out.json").read_text(encoding="utf-8")
    out = json.loads(text)
    assert "GEHEIM" not in text and scope.KEPT not in text and out["scope"] == "minimal"
    assert not set(out) & (set(config.SECRET_KEYS) | set(config.LOCAL_KEYS) | set(config.EXPORT_SKIP))
    for path in scope.OFF:
        head = path.split(".")[0]
        if head not in config.LOCAL_KEYS:
            assert scope.now(out, path) == scope.now(data, path), path
    (tmp_path / "d").mkdir()
    backups.archive(str(tmp_path / "d"), str(tmp_path / "a.zip"), dict(s.data))
    import zipfile
    with zipfile.ZipFile(tmp_path / "a.zip") as z:
        packed = z.read(backups.SETTINGS_NAME).decode("utf-8")
    assert json.loads(packed) == out


def test_import_and_reset_keep_the_scope_and_the_choice(tmp_path):
    data = {**own_settings(10), "rec_on": True}
    s = settings_of(tmp_path, {**data, "scope": "minimal", "minimal_loadouts": True})
    old = {k: v for k, v in own_settings(11).items() if k not in ("scope", "minimal_loadouts")}
    (tmp_path / "old.json").write_text(json.dumps(old), encoding="utf-8")
    got = config.read_backup(str(tmp_path / "old.json"), s.data)  # from before there was a scope: nothing of it changes
    assert got["scope"] == "minimal" and got["minimal_loadouts"] is True and scope.KEPT not in got
    assert got["rec_on"] is True or "rec_on" not in config.LOCAL_KEYS        # this PC's own value is the one of "Alles"
    assert got["overlay"]["show_media"] == old["overlay"]["show_media"]
    (tmp_path / "other.json").write_text(json.dumps({**old, "scope": "all", "minimal_loadouts": False}), encoding="utf-8")
    got = config.read_backup(str(tmp_path / "other.json"), s.data)
    assert got["scope"] == "all" and got["minimal_loadouts"] is False
    own = settings_of(tmp_path, {**data, "rec_source": "own", "scope": "minimal"}, "own.json").data
    got = {"rec_on": True}
    config.keep_local(got, own)                                   # "Minimal" is not "switched off here" (FSC-0099)
    assert own["rec_on"] is False and got["rec_on"] is True
    fresh = Settings(str(tmp_path / "none.json"))
    assert config.read_backup(str(tmp_path / "old.json"), fresh.data)["scope"] == "all"      # had it on another PC
    reset = config.reset_data(s.data)
    assert reset["scope"] == "minimal" and reset["minimal_loadouts"] is True and scope.KEPT not in reset
    assert all(scope.now(reset, p) == scope.now(DEFAULTS, p) for p in scope.OFF)             # the values of "Alles": the defaults


# ------------------------------------------------------------------ something added to "Minimal"
def test_the_loadouts_of_minimal_are_a_switch_of_their_own(tmp_path):
    data = own_settings(12)
    data["overlay"]["show_loadouts"] = True
    s = settings_of(tmp_path, data)
    scope.minimise(s.data)
    assert s["overlay"]["show_loadouts"] is False and not scope.has(s, "loadouts")          # on in "Alles": off all the same
    s.data["minimal_loadouts"] = True
    scope.hold(s.data)
    assert s["overlay"]["show_loadouts"] is True and scope.has(s, "loadouts")
    assert not any(scope.has(s, f.id) for f in scope.FEATURES if not f.minimal and f.id != "loadouts")
    assert s.save()
    s = Settings(s.path)                                          # the next start
    assert s["overlay"]["show_loadouts"] is True and scope.minimal(s)
    s.data["minimal_loadouts"] = False
    scope.hold(s.data)
    scope.restore(s.data)
    assert s["overlay"]["show_loadouts"] is True                  # "Alles" has kept its own …
    s["overlay"]["show_loadouts"], s.data["minimal_loadouts"] = False, True
    scope.minimise(s.data)
    assert s["overlay"]["show_loadouts"] is True
    scope.restore(s.data)
    assert s["overlay"]["show_loadouts"] is False and s["minimal_loadouts"] is True          # … and "Minimal" too


# ------------------------------------------------------------------ App.set_scope: when
class Desk(app_scope.ScopeMixin):
    """Only the decision; what each step does is the whole program's (below)."""

    def __init__(self, tmp_path, **data):
        self.settings = settings_of(tmp_path, {**own_settings(13), **data})
        self.recorder = SimpleNamespace(recording=False, held=False, starting=False)
        self._hist, self.steps, self.told, self.logs = None, 0, [], []
        self.scope_changed = (self.told.append,)
        self._log = lambda text, *a: self.logs.append(text)

    def _step(self, *_a, **_k):
        self.steps += 1
    _scope_boxes = _scope_lines = _scope_recorder = _scope_sources = _scope_windows = _scope_links = _step
    _hk_restart = _tick_overlay = _step

    def _scope_game(self):
        pass

    def stored(self):
        with open(self.settings.path, encoding="utf-8") as fh:
            return json.load(fh)["scope"]


def test_a_change_waits_for_round_and_recording(tmp_path):
    d = Desk(tmp_path)
    d._hist, d.recorder.recording = {"t": 1}, True
    assert d.set_scope("minimal") == d.WAITS and d.scope_waits() == ("round", "recording") and d.stored() == "minimal"
    d._scope_tick()
    assert not d._minimal() and d.steps == 0
    d._hist = None
    d._scope_tick()
    assert not d._minimal() and d.scope_waits() == ("recording",)
    d.recorder.recording, d.recorder.held = False, True           # a trial recording
    d._scope_tick()
    assert not d._minimal()
    d.recorder.held, d.recorder.starting = False, True            # one that was asked for just now
    d._scope_tick()
    assert not d._minimal() and d.scope_waits() == ("recording",)
    d.recorder.starting = False
    d._scope_tick()
    assert d._minimal() and d.steps == 8 and d.told == ["minimal"] and d.scope_waits() == ()
    d._scope_tick()
    assert d.steps == 8
    d._hist = {"t": 2}
    assert d.set_scope("all") == d.WAITS and d._minimal()
    assert d.set_scope("minimal") == d.DONE and d.scope_waits() == () and d.stored() == "minimal"       # taken back
    d._hist = None
    d._scope_tick()
    assert d._minimal() and d.steps == 8
    assert d.set_scope("all") == d.DONE and not d._minimal() and d.told == ["minimal", "all"]


def test_a_change_that_cannot_be_saved_changes_nothing(tmp_path, monkeypatch):
    d = Desk(tmp_path, scope="")
    d.settings.data["scope"] = ""
    before = copy.deepcopy(d.settings.data)
    monkeypatch.setattr(d.settings, "save", lambda: False)
    assert d.set_scope("minimal") == d.FAILED and d.settings.data == before and d.steps == 0 and len(d.logs) == 1
    d._hist = {"t": 1}
    assert d.set_scope("minimal") == d.FAILED and d.settings.data == before and d.scope_waits() == ()
    assert d.set_scope_extra("loadouts", True) == d.FAILED and d.settings.data == before
    monkeypatch.undo()
    d._hist = None
    scope.minimise(d.settings.data)
    before = copy.deepcopy(d.settings.data)
    monkeypatch.setattr(d.settings, "save", lambda: False)
    assert d.set_scope("all") == d.FAILED and d.settings.data == before and d.told == []
    with pytest.raises(ValueError):
        d.set_scope("half")


def test_a_wish_that_could_not_be_saved_is_tried_again_later(tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d._hist = {"t": 1}
    assert d.set_scope("minimal") == d.WAITS
    tries = []
    monkeypatch.setattr(d.settings, "save", lambda: tries.append(1) and False)
    d._hist = None
    for _ in range(5):
        d._scope_tick()
    assert len(tries) == 1 and not d._minimal()                   # not four times a second
    monkeypatch.undo()
    d._scope_next = 0.0
    d._scope_tick()
    assert d._minimal()


def test_what_somebody_switches_on_in_minimal_is_off_with_the_next_tick(tmp_path):
    d = Desk(tmp_path)
    d.set_scope("minimal")
    d.settings["overlay"]["show_media"] = d.settings.data["youtube_on"] = True
    d._scope_tick()
    assert d.settings["overlay"]["show_media"] is False and d.settings["youtube_on"] is False


def test_a_step_that_fails_does_not_keep_the_others_running(tmp_path):
    d = Desk(tmp_path)
    d._scope_lines = lambda: 1 / 0
    assert d.set_scope("minimal") == d.DONE and d.steps == 7 and d.told == ["minimal"]


# ------------------------------------------------------------------ the ways in from elsewhere
def _part(tmp_path, *parts, **data):
    """Some of App's parts with real settings in "Minimal"; what they would need to do anything is not there."""
    app = type("Part", (*parts, app_scope.ScopeMixin), {})()
    app.settings = settings_of(tmp_path, {**own_settings(14), "scope": "minimal", **data})
    return app


def test_no_quick_way_switches_something_on_in_minimal(tmp_path):
    from fogscout.app_layout import LayoutMemory
    from fogscout.app_settings import SettingsTab
    app = _part(tmp_path, SettingsTab, LayoutMemory)
    app._overview_switches = lambda: [SimpleNamespace(key=k, on=False, enabled=True, label=k)
                                      for k in ("rec", "notify", "sysinfo", "today", "media", "inputs", "timers", "duel", "spotify", "youtube")]
    app._el_shown = lambda _name: False
    stops = []
    app.recorder = SimpleNamespace(recording=False, record_stop=lambda: stops.append(1))
    app._clip_toast = lambda *_a: None
    for sw in app._overview_switches():                           # (without the question each of them fails here)
        app.quick_switch(sw.key, True)
    for name in ("hud", "today", "music", "inputs", "loadouts", "charts", "timers", "duel"):
        app._el_show_switch(name, True)
    app.record_toggle()
    app.mark_clip()
    assert stops == []
    app.recorder.recording = True                                 # one that runs all the same can be ended
    app.record_toggle()
    assert stops == [1]


def test_default_hotkeys_are_those_that_are_seen(tmp_path):
    from fogscout.app_hotkeys import Hotkeys
    app = _part(tmp_path, Hotkeys)
    default = DEFAULTS["hotkeys"]
    app.settings["hotkeys"].update(mark_clip="ctrl+alt+9", scan_now="f13", next_map="f14", timer_1=default["next_map"])
    app._hk_rec = None
    app._save_soon = app._hk_show_all = app._hk_restart = lambda: None
    app.hk_status = SimpleNamespace(set=lambda _text: None)
    app._log = lambda *_a: None
    app._hk_defaults()
    now = app.settings["hotkeys"]
    assert now["mark_clip"] == "ctrl+alt+9" and now["scan_now"] == default["scan_now"]
    assert now["next_map"] == "f14" and now["timer_1"] == default["next_map"]      # never the same keys twice, unseen


def test_settings_replaced_before_the_restart_stay_minimal(tmp_path, monkeypatch):
    from fogscout import askai
    from fogscout.app_settings import SettingsTab
    monkeypatch.setattr(askai, "block", lambda: None)
    app = _part(tmp_path, SettingsTab)
    old, app.settings.data = app.settings.data, config.reset_data(app.settings.data)
    assert app._settings_replaced(old, "") and scope.minimal(app.settings) and app.settings["sysinfo"] == "off"
    stored = json.loads((tmp_path / "settings.json").read_text(encoding="utf-8"))
    assert stored["scope"] == "minimal" and stored["sysinfo"] == DEFAULTS["sysinfo"]


def test_the_uploader_rests(tmp_path, monkeypatch):
    from fogscout import ytupload
    up = ytupload.Uploader(lambda *_a: None, store=str(tmp_path / "q.json"))
    ticks = []
    monkeypatch.setattr(up, "_tick", lambda: ticks.append(1))
    up._busy = SimpleNamespace(now=True)                          # one that was to go up at once
    assert not up._must_stop()
    up.rest(True)
    up.cmds.get()
    assert up._must_stop()
    up.start()
    try:
        time.sleep(1.2)
        assert ticks == []
        up.rest(False)
        deadline = time.time() + 20
        while not ticks and time.time() < deadline:
            time.sleep(0.05)
        assert ticks
    finally:
        up._busy = None
        up.quit()
        up.join(timeout=10)


# ------------------------------------------------------------------ the settings are replaced, and no restart comes
@pytest.mark.parametrize("was, now", [("all", "minimal"), ("minimal", "all"), ("minimal", "minimal"), ("all", "all")])
def test_what_runs_follows_settings_that_were_replaced(tmp_path, monkeypatch, was, now):
    from fogscout import askai
    from fogscout.app_settings import SettingsTab
    monkeypatch.setattr(askai, "block", lambda: None)
    d = type("Both", (Desk, SettingsTab), {})(tmp_path, scope=was)
    d._scope_tick()
    assert d.steps == 0
    old, d.settings.data = d.settings.data, {**own_settings(15), "scope": now}
    assert d._settings_replaced(old, "") and d.settings.frozen
    kept = (tmp_path / "settings.json").read_bytes()
    d._hist = {"t": 1}
    d._scope_tick()
    assert d.steps == 0                                           # never in a round
    d._hist = None
    for _ in range(3):
        d._scope_tick()
    assert d.told == ([] if was == now else [now]) and d.steps == (0 if was == now else 8) and d._minimal() == (now == "minimal")
    assert (tmp_path / "settings.json").read_bytes() == kept and json.loads(kept)["scope"] == now


def test_a_backup_holds_the_settings_of_the_click(tmp_path, monkeypatch):
    from fogscout import app_settings
    later, given = [], []
    monkeypatch.setattr(app_settings.threading, "Thread", lambda target, **_k: SimpleNamespace(start=lambda: later.append(target)))
    monkeypatch.setattr(backups, "archive", lambda _dir, _path, data: given.append(copy.deepcopy(data)) or 1)
    app = _part(tmp_path, app_settings.SettingsTab)
    app.data_dir, app.events = str(tmp_path), queue.Queue()
    app._log = lambda *_a: None
    now = copy.deepcopy(scope.full(app.settings.data))
    app._archive_all(str(tmp_path / "x.zip"))
    scope.restore(app.settings.data)                              # the scope changes, and something in it, before the thread gets to it
    app.settings["overlay"]["show_media"] = not now["overlay"]["show_media"]
    app.settings["hotkeys"]["scan_now"] = "f20"
    later[0]()
    assert given == [now]


# ------------------------------------------------------------------ names that are hidden in what waits
def _waiting(tmp_path, **data):
    from fogscout import ytupload
    from fogscout.app_recordings import RecordingsTab
    from fogscout.app_youtube import YouTubeUpload
    app, said = _part(tmp_path, RecordingsTab, YouTubeUpload, **data), []
    app.youtube = up = ytupload.Uploader(lambda *a: said.append(a), store=str(tmp_path / "q.json"))
    up._jobs_loaded, up.choice = True, app._yt_hidden
    up.jobs = [ytupload.Job("Clips/a.mp4", ident="a"), ytupload.Job("b.mkv", kind="round", ident="b")]
    up.rest(True)
    return app, up, said


def test_the_switch_for_names_counts_at_once_for_what_waits(tmp_path, monkeypatch):
    """Its window is open while the uploads rest; on and off again between two looks counts too."""
    from fogscout import qt_clip

    class Stop(Exception):
        pass
    got = {}

    def window(*_a, **kw):
        got.update(kw)
        raise Stop
    monkeypatch.setattr(qt_clip, "ClipWindow", window)
    app, up, said = _waiting(tmp_path, clip_censor_on=False)
    app.recorder, app.data_dir, app.qt = SimpleNamespace(folder=lambda: str(tmp_path)), str(tmp_path), None
    app._rec_protect = lambda *_a: False
    app._log = app._sound_known = lambda *_a: None
    with pytest.raises(Stop):
        app._clip_window(SimpleNamespace(marks=[], extra={}), str(tmp_path / "a.mkv"), compact=True)
    got["on_setting"]("clip_sound", False)
    assert not any(j.hide for j in up.jobs) and app.settings["clip_sound"] is False
    got["on_setting"]("clip_censor_on", True)
    assert all(j.hide for j in up.jobs)
    got["on_setting"]("clip_censor_on", False)
    assert [(j.hide, j.held) for j in up.jobs] == [(True, False), (True, True)] and ("held", None) in said
    with open(tmp_path / "q.json", encoding="utf-8") as fh:
        assert [j["hide"] for j in json.load(fh)["jobs"]] == [True, True]


def test_names_that_were_hidden_until_now_stay_so(tmp_path):
    app, up, _said = _waiting(tmp_path, clip_censor_on=True)
    app._clip_setting("clip_censor_on", False)
    assert all(j.hide for j in up.jobs)


def test_an_import_that_hides_names_counts_for_what_waits(tmp_path, monkeypatch):
    from fogscout import askai
    from fogscout.app_settings import SettingsTab
    monkeypatch.setattr(askai, "block", lambda: None)
    app, up, _said = _waiting(tmp_path, clip_censor_on=False)
    old, app.settings.data = app.settings.data, {**own_settings(16), "scope": "minimal", "clip_censor_on": True}
    assert SettingsTab._settings_replaced(app, old, "") and all(j.hide for j in up.jobs)


# ------------------------------------------------------------------ the uploads rest
def _looks(up, seconds=0.6):
    """How often the thread looks for a command in that time."""
    n, get = [0], up.cmds.get

    def counted(*a, **k):
        n[0] += 1
        return get(*a, **k)
    up.cmds.get = counted
    up.start()
    time.sleep(seconds)
    return n[0]


def test_resting_uploads_wait_for_a_command(tmp_path):
    from fogscout import ytupload
    up = ytupload.Uploader(lambda *_a: None, store=str(tmp_path / "q.json"))
    up._active = True                                             # it stopped between two parts of a video
    up.rest(True)
    try:
        assert _looks(up) == 2                                    # the command itself, and the one it waits for
    finally:
        up.quit()
        up.join(timeout=10)
    assert not up.is_alive()


def _resting_at(monkeypatch, up, name):
    """ytupload.``name`` (a request) is the last one before the uploads rest."""
    from fogscout import ytupload
    real = getattr(ytupload, name)

    def then(*a, **k):
        out = real(*a, **k)
        if name != "send_chunk" or out[0] == "done":
            up.rest(True)
        return out
    monkeypatch.setattr(ytupload, name, then)
    return lambda: monkeypatch.setattr(ytupload, name, real)


@pytest.mark.parametrize("last", ["send_chunk", "start_upload", "refresh"])
def test_a_video_goes_up_once_and_gets_its_playlist_later(small, tmp_path, monkeypatch, last):
    from fogscout import ytupload
    small.scope = ytupload.SCOPE_MANAGE
    d = test_upload_queue.Desk(tmp_path, playlist=True)
    assert d.up.add(d.job())
    again = _resting_at(monkeypatch, d.up, last)
    d.tick(4 if last == "send_chunk" else 1)
    with open(d.store, encoding="utf-8") as fh:
        kept = json.load(fh)
    assert small.playlist_items == [] and len(d.up.jobs) == 1 and d.up._resting
    assert kept["jobs"][0]["video"] == ("vids1" if last == "send_chunk" else "") and small.inserts == (0 if last == "refresh" else 1)
    assert bool(d.told("done")) == (last == "send_chunk")
    units = d.up.quota.used
    again()
    asked = len(small.grants), small.inserts, {k: bytes(s["data"]) for k, s in small.sessions.items()}
    d.up.list_playlists()
    d.up.login()
    d.tick(3)                                                     # whatever comes: nothing goes out
    assert asked == (len(small.grants), small.inserts, {k: bytes(s["data"]) for k, s in small.sessions.items()})
    assert d.up._login is None and not d.told("playlists") and d.up.quota.used == units and small.playlist_items == []
    d.up.rest(False)
    d.run()
    assert small.playlist_items == [("PL1", "vids1")] and small.inserts == 1 and not d.up.jobs
    assert [p["ok"] for p in d.told("playlists")] == [True]       # the list that was asked for meanwhile


def test_nothing_is_asked_of_an_earlier_upload_at_rest(small, tmp_path, monkeypatch):
    """The session of an earlier start, the login's first answer, and a playlist that was counted already."""
    from fogscout import ytupload
    small.scope = ytupload.SCOPE_MANAGE
    d = test_upload_queue.Desk(tmp_path, playlist=True)
    d.up._resting = True
    d.tick()                                                      # nothing waits: what the login allows is not asked either
    assert small.grants == [] and d.up.state != "error"
    d.up._resting = False
    d.up._access()
    job = d.job(size=600)
    job.session, job.size = small.base + "/upload/youtube/v3/videos?upload_id=s9", 600
    assert d.up.add(job)
    monkeypatch.setattr(ytupload, "resume_point", lambda *_a: pytest.fail("asked"))
    d.up._resting = True
    d.tick()
    assert d.up.jobs[0].session
    d.up.jobs[0].video, d.up._resting = "v", False
    count, before = d.up._count, d.up.quota.used
    monkeypatch.setattr(d.up, "_count", lambda *a: (count(*a), d.up.rest(True)))
    d.tick()
    assert small.playlist_items == [] and d.up.jobs and d.up.quota.used == before


# ------------------------------------------------------------------ the recorder rests
def _drive(r):
    while r.cmds.qsize():
        r._command(*r.cmds.get())


def test_once_per_dbd_start_stays_once(tmp_path, monkeypatch):
    """OBS opens a window for every start of its buffer that fails, and OBS itself is started once (docs/regeln/obs.md)."""
    from fogscout import obsrec
    from test_obsrec import FakeObs, _drain, _recorder
    obs = FakeObs(record_dir=str(tmp_path))
    obs.start()
    try:
        obs.replay, obs.replay_fails = False, True
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, buffer_auto=True, audio=False, obs_start=True)
        monkeypatch.setattr(obsrec, "obs_exe", lambda: "obs64.exe")
        monkeypatch.setattr(obsrec, "_top_windows", list)
        started = []
        r.start_obs = started.append

        def asked():
            return [k for k, _d in obs.requests].count("StartReplayBuffer")
        port, r.cfg.port = r.cfg.port, 1
        r.set_game(True)
        _drive(r)
        r.cfg.port, r._next_check = port, 0
        r._recheck()
        assert (len(started), asked()) == (1, 1)
        for _ in range(3):
            for on in (True, True):                               # every tick
                r.set_game(on, rest=True)
                _drive(r)
            assert r._game is False and r.cmds.empty() and r.obs_ready is None
            n = len(obs.requests)
            r._next_check = 0
            r._recheck()
            assert len(obs.requests) == n                         # nothing is asked of OBS
            r.set_game(True)
            _drive(r)
            assert r._game and r._ready and (len(started), asked()) == (1, 1)
        r._hinted.add("x")
        r.set_game(True, rest=True)
        _drive(r)
        r.cfg.port = 1                                            # OBS is closed meanwhile: not started a second time
        r.set_game(True)
        _drive(r)
        assert len(started) == 1 and "x" in r._hinted
        r.set_game(True, rest=True)
        r.set_game(False, rest=True)
        _drive(r)
        r.set_game(False, rest=True)                              # DBD was really closed
        _drive(r)
        assert r._rested is None and r.cmds.empty()
        r.set_game(True, rest=True)
        _drive(r)
        r.set_game(True)
        _drive(r)
        r.cfg.port, r._next_check = port, 0
        r._recheck()
        assert (len(started), asked()) == (2, 2) and "x" not in r._hinted
        r.set_game(True, rest=True)
        _drive(r)
        r.set_game(False)                                         # "Alles" again, and DBD closed in the same tick
        r.set_game(True)
        _drive(r)
        r._ready, r._next_check = False, 0
        r._recheck()
        assert asked() == 3
        _drain(posted)
    finally:
        obs.stop()


@pytest.mark.parametrize("seen", [True, False])
@pytest.mark.parametrize("fails_later", [False, True])
def test_a_buffer_that_ran_starts_again_after_minimal(tmp_path, fails_later, seen):
    """Only Fog Scout ended it, so OBS has shown no error: F8 and the lead-in are there again. A start that fails is the last.
    Not ``seen`` (test round 2.0): "Minimal" came before the recorder had looked whether it runs."""
    from test_obsrec import FakeObs, _drain, _recorder
    obs = FakeObs(record_dir=str(tmp_path))
    obs.start()
    try:
        obs.replay = False
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, buffer_auto=True, audio=False)

        def asked(what="StartReplayBuffer"):
            return [k for k, _d in obs.requests].count(what)

        def look():
            r._next_check = 0
            r._recheck()

        def there_and_back():
            r.set_game(True, rest=True)
            _drive(r)
            r.set_game(True)
            _drive(r)
            if seen:
                look()
        r.set_game(True)
        _drive(r)
        if seen:
            look()
        assert obs.replay and asked() == 1 and r._buffer_check is not seen
        there_and_back()
        assert obs.replay and (asked(), asked("StopReplayBuffer")) == (2, 1)
        obs.replay_fails = fails_later
        there_and_back()
        assert asked() == 3 and obs.replay is not fails_later
        there_and_back()
        there_and_back()
        assert asked() == (3 if fails_later else 5)
        if not fails_later:                                       # ended in OBS by hand, or never seen to run: as before
            obs.replay, n = False, asked()
            look()
            there_and_back()
            assert asked() == n
        _drain(posted)
    finally:
        obs.stop()


def test_the_resting_recorder_hears_of_dbd(tmp_path):
    d, told = Desk(tmp_path), []
    d.__class__ = type("Real", (Desk,), {"_scope_game": app_scope.ScopeMixin._scope_game})
    d.recorder.set_game = lambda on, rest=False: told.append((on, rest))
    d.simulate, d.game = False, object()
    d._scope_tick()
    assert told == []
    assert d.set_scope("minimal") == d.DONE
    d._scope_tick()
    d.game = None
    d._scope_tick()
    assert told == [(True, True), (False, True)]


@pytest.mark.parametrize("how", ["started", "refused", "raises"])
def test_a_recording_that_was_asked_for_counts_until_it_is_known(tmp_path, monkeypatch, how):
    from fogscout import obsrec
    r, go, here = obsrec.Recorder(lambda *_a, **_k: None), threading.Event(), threading.Event()

    def manual(_meta):
        here.set()
        go.wait(20)
        if how == "raises":
            raise KeyError("x")
        r.active = {"t": 1.0, "label": "x"} if how == "started" else None
    monkeypatch.setattr(r, "_manual_start", manual)
    monkeypatch.setattr(r, "_idle_work", lambda: None)
    monkeypatch.setattr(r, "_on_air", lambda: None)
    monkeypatch.setattr(r, "_finish", lambda _meta: setattr(r, "active", None))
    assert not r.starting
    r.record_start(t=1.0)
    assert r.starting and not r.recording
    r.start()
    try:
        assert here.wait(20) and r.starting
        go.set()
        deadline = time.time() + 20
        while r.starting and time.time() < deadline:
            time.sleep(0.02)
        assert not r.starting and r.recording == (how == "started")
    finally:
        go.set()
        r.quit()
        r.join(timeout=10)


# ------------------------------------------------------------------ Spotify's pause
@pytest.mark.parametrize("same", [True, False])
def test_a_pause_spotify_asked_for_outlives_the_change(tmp_path, monkeypatch, same):
    from fogscout import spotify
    from fogscout.app_spotify import SpotifyUpNext
    monkeypatch.setattr(spotify.SpotifyLink, "start", lambda self: None)
    ids = ["0123456789abcdef0123456789abcdef", "f" * 32]
    app = _part(tmp_path, SpotifyUpNext, scope="all", spotify_on=True)
    app.events = queue.Queue()
    app.sp_on_var, app.sp_id_var = SimpleNamespace(get=lambda: True), SimpleNamespace(get=lambda: ids[0])

    def configured():
        cmds = []
        while not app.spotify.cmds.empty():
            cmds.append(app.spotify.cmds.get())
        for c in [*cmds, ("quit", None)]:
            app.spotify.cmds.put(c)
        app.spotify.run()
    monkeypatch.setattr(spotify.SpotifyLink, "_tick", lambda self: None)
    app._spotify_init()
    configured()
    until = time.time() + 900
    app.spotify._retry_at, app.spotify._rate_wait = until, 60.0
    app._spotify_init()                                           # twice: the one between never got to its settings
    if not same:
        ids.pop(0)
    app._spotify_init()
    configured()
    assert (app.spotify._retry_at, app.spotify._rate_wait) == ((until, 60.0) if same else (0.0, 0.0))


# ------------------------------------------------------------------ what the detection looks at
def _counted(tmp_path, monkeypatch, data):
    """The real worker loop on a fake screen: the lobby, then a round with the pause menu opened once. Which extra looks
    there were, how often the library of the loadouts was made, and the ordinary looks (the round's end)."""
    pytest.importorskip("onnxruntime")
    from test_loadouts import _crop_frame
    from fogscout import detector, lobby, loadouts, worker
    from fogscout.app_loadouts import LoadoutsCard
    from fogscout.app_timers import TimersCard
    from fogscout.catalog import Catalog
    W, H = 3440, 1440
    menu, hud = _crop_frame("real_menu_crop.webp", True), _crop_frame("real_hud_crop_1.jpg", False)
    screen = {"frame": hud, "pointer": False, "lobby": True}
    seen = {k: 0 for k in ("bp", "score", "hooks", "icons", "menu", "hud", "end", "templates", "button")}

    def count(key, answer=None):
        def look(*_a, **_k):
            seen[key] += 1
            return answer
        return look

    def whole(key, real):
        def look(*a, **k):
            seen[key] += 1
            return real(*a, **k)
        return look
    grabber = SimpleNamespace(grab=lambda x, y, w, h: screen["frame"][y:y + h, x:x + w].copy(),
                              primary_monitor=lambda: (0, 0, W, H), close=lambda: None)
    game = SimpleNamespace(hwnd=1, left=0, top=0, width=W, height=H, minimized=False)
    for name, value in {"ScreenGrabber": lambda *a, **k: grabber, "find_game_window": lambda *a, **k: game,
                        "foreground_root": lambda: 1, "cursor_state": lambda: (screen["pointer"], 1720, 720)}.items():
        monkeypatch.setattr(worker, name, value)
    monkeypatch.setattr(lobby.LobbyReader, "read", lambda *_a: seen.update(button=seen["button"] + 1) or lobby.LobbyView(
        button="play" if screen["lobby"] else None))
    for name, key in {"_bp_look": "bp", "_score_look": "score", "_hook_look": "hooks", "_learn_icons": "icons"}.items():
        monkeypatch.setattr(worker.DetectionWorker, name, count(key))
    monkeypatch.setattr(loadouts.Reader, "__init__", whole("templates", loadouts.Reader.__init__))
    monkeypatch.setattr(loadouts.Reader, "read", whole("menu", loadouts.Reader.read))
    monkeypatch.setattr(loadouts.HudFinder, "find", whole("hud", loadouts.HudFinder.find))
    monkeypatch.setattr(detector.OutOfMatchWatcher, "observe", whole("end", detector.OutOfMatchWatcher.observe))

    class Ui(TimersCard, LoadoutsCard):                           # what the program asks the worker for, every tick
        def __init__(self, settings):
            self.settings, self._hist = settings, {"role": "survivor"}
    ui = Ui(settings_of(tmp_path, data))
    wk = ui.worker = worker.DetectionWorker(ROOT, ui.settings, Catalog(ROOT, ["en"]), queue.Queue(), data_dir=str(tmp_path))

    def until(test, seconds=60):                                  # generous: shared CI runners
        deadline = time.time() + seconds
        while not test():
            assert time.time() < deadline, seen
            time.sleep(0.02)
    ui._hooks_want()
    ui._loadouts_want()
    wk.start()
    try:
        until(lambda: seen["button"] >= 2)
        screen["lobby"] = False
        wk.watch_gen, wk.map_on_screen = (1, "auto"), True        # the map is found
        until(lambda: seen["end"] >= 2)
        screen["frame"], screen["pointer"] = menu, True           # the menu, and shut again
        n = seen["end"]
        until(lambda: seen["end"] >= n + (4 if wk.loadouts_wanted else 2))
        screen["frame"], screen["pointer"] = hud, False
        n = seen["end"]
        until(lambda: seen["end"] >= n + 3)
    finally:
        wk.stop()
        wk.join(timeout=10)
    return seen


def _usual(**own):
    data = copy.deepcopy(DEFAULTS)
    data["overlay"].update(show_loadouts=True)
    return {**data, "scope": "all", **own}


def test_with_alles_the_extra_looks_are_there(tmp_path, monkeypatch):
    seen = _counted(tmp_path, monkeypatch, _usual())
    assert all(seen[k] > 0 for k in ("bp", "score", "hooks", "menu", "hud", "end")) and seen["templates"] == 1, seen


def test_with_minimal_no_extra_look_is_taken(tmp_path, monkeypatch):
    seen = _counted(tmp_path, monkeypatch, _usual(scope="minimal"))
    assert seen["end"] >= 7 and not any(seen[k] for k in ("bp", "score", "hooks", "icons", "menu", "hud", "templates")), seen


def test_with_minimal_and_loadouts_only_theirs_are_taken(tmp_path, monkeypatch):
    seen = _counted(tmp_path, monkeypatch, _usual(scope="minimal", minimal_loadouts=True))
    assert not any(seen[k] for k in ("bp", "score", "hooks", "icons")), seen
    from fogscout.worker import LOADOUT_LOOKS
    assert 0 < seen["menu"] <= LOADOUT_LOOKS and seen["hud"] > 0 and seen["templates"] == 1, seen


# ------------------------------------------------------------------ the whole program
@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


class Window:
    """Stands in for overlay_win32.HudWindow: only that it is there."""
    made = []

    def __init__(self, title="Fog Scout"):
        self.title, self.shown, self.size, self.editing, self.opacity = title, False, (100, 50), False, 1.0
        self.gone = False
        Window.made.append(self)

    def destroy(self):
        self.gone = True

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return lambda *a, **k: self.size if name.startswith("render") else None


def _app(app_root, monkeypatch, data):
    from fogscout import app as app_mod, app_charts, app_inputs, app_loadouts, app_sysinfo, app_timers, overlay_win32
    Window.made = []
    from fogscout import media, sysinfo
    for cls in (sysinfo.SysMonitor, media.MediaWatcher):              # threads on Windows only: counted alike everywhere
        monkeypatch.setattr(cls, "runs", False, raising=False)
        monkeypatch.setattr(cls, "start", lambda self: setattr(self, "runs", True))
        monkeypatch.setattr(cls, "stop", lambda self: setattr(self, "runs", False))
    monkeypatch.setattr(app_sysinfo, "make_hud", lambda title="Fog Scout Systemwerte": Window(title))
    monkeypatch.setattr(overlay_win32, "HudWindow", Window, raising=False)
    for mod in (app_charts, app_inputs, app_loadouts, app_timers):
        monkeypatch.setattr(mod, "IS_WIN", True)
    (app_root / "settings.json").write_text(json.dumps({**data, "welcome_seen": True, "tour_ask": False}), encoding="utf-8")
    return app_mod.App(str(app_root), simulate=str(app_root / "sim"))


def _running(app):
    """What runs or stands for functions only "Alles" has."""
    wins = {a for _f, _m, ws in app_scope.WINDOWS for a, _n, _r in ws if getattr(app, a) is not None}
    threads = {name for name in ("sysmon", "media") if getattr(app, name).runs}
    threads |= {"spotify"} if app.spotify.is_alive() else set()
    threads |= {"youtube"} if app.youtube.is_alive() and not app.youtube._resting else set()
    return wins, threads


ALL_WINDOWS = {"hud", "today_win", "media_win", "inputs_win", "loadouts_win", "charts_win", "timers_win", "duel_win"}


def _settle(app, test, seconds=20):
    deadline = time.time() + seconds
    while not test() and time.time() < deadline:
        time.sleep(0.05)
    return test()


def _close(app):
    app.quit()


def test_the_program_starts_minimal_without_the_threads_and_windows_of_the_rest(app_root, monkeypatch, caplog):
    from fogscout.app import App
    called = []
    for name in ("_joined_preload", "timer_start", "timer_clear", "chase_toggle", "chase_swap", "chase_reset", "streak_verdict",
                 "record_pause_toggle", *scope.IDLE_STEPS):
        monkeypatch.setattr(App, name, lambda *_a, name=name: called.append(name))
    app = _app(app_root, monkeypatch, _usual(scope="minimal", rec_on=True, spotify_on=True))
    try:
        app._tick_overlay(reschedule=False)
        assert _running(app) == (set(), set()) and len([w for w in Window.made if not w.gone]) == 1     # the infos
        assert not app.worker.loadouts_wanted and not app.worker.hook_wanted
        assert _settle(app, lambda: app.recorder.cfg.port and not app.recorder.cfg.on)
        for name in scope.HIDDEN_HOTKEYS:                         # one pressed just before its key was given back
            app._hotkey(name)
        assert called == []
        app.record_toggle()
        app.quick_switch("media", True)
        app._el_show_switch("hud", True)
        assert app.settings["sysinfo"] == "off" and app.settings["overlay"]["show_media"] is False
        assert app.set_scope_extra("loadouts", True) == app.DONE
        assert _running(app) == ({"loadouts_win"}, set()) and app.worker.loadouts_wanted and not app.worker.hook_wanted
        assert app.loadouts_on_var.get() is True
        assert app.set_scope_extra("loadouts", False) == app.DONE
        assert _running(app) == (set(), set()) and not app.worker.loadouts_wanted
        assert app.set_scope("all") == app.DONE                   # … and what was never there begins
        assert _running(app) == (ALL_WINDOWS, {"sysmon", "media", "spotify", "youtube"})
        assert not [r for r in caplog.records if r.exc_info]
    finally:
        _close(app)
    stored = json.loads((app_root / "settings.json").read_text(encoding="utf-8"))
    assert stored["rec_on"] is True and stored["overlay"]["show_media"] is True and stored["sysinfo"] == "right"


def test_the_program_changes_there_and_back_without_a_restart(app_root, monkeypatch, caplog):
    data = _usual(rec_on=True, spotify_on=True, youtube_on=True, rec_source="obs")
    data["overlay"].update(show_timers=True, show_duel=True, show_charts=True, show_inputs=True)
    app = _app(app_root, monkeypatch, data)
    try:
        before = copy.deepcopy(app.settings.data)
        shown = {n: getattr(app, n).get() for n in app_scope.BOXES}
        assert _running(app) == (ALL_WINDOWS, {"sysmon", "media", "spotify", "youtube"})
        bound = dict(app.hotkeys.bindings)
        assert "mark_clip" in bound
        for _ in range(2):
            assert app.set_scope("minimal") == app.DONE
            assert _running(app)[0] == set() and _settle(app, lambda: _running(app)[1] == set()), _running(app)
            assert not any(getattr(app, n).get() for n in app_scope.BOXES)
            assert len([w for w in Window.made if not w.gone]) == 1                                # the infos
            assert app.sysinfo_var.get() != "" and not app._rec_cfg().on
            assert app.settings["hotkeys"] == before["hotkeys"]
            assert app.hotkeys.bindings == {k: v for k, v in bound.items() if k not in scope.HIDDEN_HOTKEYS}
            assert app.set_scope("all") == app.DONE
            assert _running(app) == (ALL_WINDOWS, {"sysmon", "media", "spotify", "youtube"})
            assert {n: getattr(app, n).get() for n in app_scope.BOXES} == shown and app._rec_cfg().on
            assert app.settings.data == before
        assert app.hotkeys.bindings == bound and not [r for r in caplog.records if r.exc_info]
    finally:
        _close(app)


def test_settings_that_were_replaced_change_what_runs(app_root, monkeypatch, caplog):
    from fogscout import askai
    monkeypatch.setattr(askai, "block", lambda: None)
    data = _usual(rec_on=True, spotify_on=True, youtube_on=True, rec_source="obs")
    app = _app(app_root, monkeypatch, data)
    try:
        for mode, runs in (("minimal", (set(), set())), ("all", (ALL_WINDOWS, {"sysmon", "media", "spotify", "youtube"}))):
            app._scope_tick()
            old, app.settings.data = app.settings.data, {**copy.deepcopy(scope.full(app.settings.data)), "scope": mode}
            app.settings.frozen = False
            assert app._settings_replaced(old, "")
            kept = (app_root / "settings.json").read_bytes()
            app._scope_tick()
            assert _running(app)[0] == runs[0] and _settle(app, lambda: _running(app)[1] == runs[1]), _running(app)
            assert app.rec_on_var.get() == app._rec_cfg().on == (mode == "all")
            assert app.settings.frozen and (app_root / "settings.json").read_bytes() == kept
        assert not [r for r in caplog.records if r.exc_info]
    finally:
        _close(app)


def test_every_box_of_a_switch_follows(app_root, monkeypatch):
    """Each path of scope.OFF has its variable: else the page shows what is not, and its handler writes the old value."""
    app = _app(app_root, monkeypatch, _usual())
    try:
        paths = set(app_scope.BOXES.values()) | set(app.notify_vars) | {"sysinfo"}
        assert set(scope.OFF) <= paths
        for name, path in app_scope.BOXES.items():
            assert bool(getattr(app, name).get()) == bool(scope.now(app.settings.data, path)), name
    finally:
        _close(app)


@pytest.mark.parametrize("change, calm", [
    ({}, True), ({"minimal": False}, False), ({"live": False}, False), ({"in_match": False}, False), ({"session": True}, False),
    ({"candidate": "Ladebildschirm"}, False), ({"since_start": 29.0}, False)])
def test_when_every_second_tick_goes_without_a_picture(change, calm):
    from fogscout.worker import is_calm
    now = dict(minimal=True, live=True, in_match=True, session=False, candidate=None, since_start=30.0)
    assert is_calm(**{**now, **change}) is calm


@pytest.mark.parametrize("minimal", [True, False])
def test_well_into_a_round_minimal_takes_half_the_pictures_and_still_sees_the_end(tmp_path, monkeypatch, minimal):
    """The real worker loop on a clock of its own: 40 s of a round, then its end. Counted are the pictures, never the time."""
    import numpy as np
    from fogscout import detector, worker
    from fogscout.catalog import Catalog
    from fogscout.detector import EndObservation
    W, H = 640, 360
    clock, grabs, ends, banners, over = [1000.0], [], [], [], [None]

    def grab(x, y, w, h):
        grabs.append((clock[0], (w, h) == (W, H)))
        return np.full((h, w, 3), 40, np.uint8)

    def observe(self, frame, ignore=None):
        ends.append(clock[0])
        end = over[0] is not None and clock[0] >= over[0]
        return EndObservation(reason="Lobby/Menü" if end else None, currency_groups=3 if end else 0)
    game = SimpleNamespace(hwnd=1, left=0, top=0, width=W, height=H, minimized=False)
    for name, value in {"ScreenGrabber": lambda *a, **k: SimpleNamespace(grab=grab, primary_monitor=lambda: (0, 0, W, H),
                                                                         close=lambda: None),
                        "find_game_window": lambda *a, **k: game, "foreground_root": lambda: 1,
                        "cursor_state": lambda: (False, 1, 1), "windows_above": lambda *a, **k: []}.items():
        monkeypatch.setattr(worker, name, value)
    monkeypatch.setattr(worker.LazyRecognizer, "load", lambda self: None)
    monkeypatch.setattr(worker.BannerReader, "load", lambda self: None)
    monkeypatch.setattr(worker.BannerReader, "read", lambda *a, **k: banners.append(clock[0]) or (None, None))
    monkeypatch.setattr(detector.OutOfMatchWatcher, "observe", observe)
    data = {"scope": "minimal" if minimal else "all", "score_track": False}
    events = queue.Queue()
    wk = worker.DetectionWorker(ROOT, settings_of(tmp_path, data), Catalog(ROOT, ["en"]), events, data_dir=str(tmp_path))
    wk.ui_ready.set()

    class Commands(queue.Queue):                                  # the wait for the next tick moves the clock
        def get(self, block=True, timeout=None):
            if block and not self.qsize():
                clock[0] += timeout + 0.01
                if clock[0] >= 1045 and over[0] is None:
                    over[0] = clock[0]
                if clock[0] >= 1060:
                    wk.running = False
                raise queue.Empty
            return super().get(block, timeout)
    wk.commands = Commands()
    monkeypatch.setattr(worker.time, "time", lambda: clock[0])
    wk.watch_gen, wk.map_on_screen = (1, "auto"), True
    wk.running = True
    wk._run()
    early, calm = [[t for t in ends if a <= t < b] for a, b in ((1002, 1029), (1032, 1045))]
    assert 25 <= len(early) <= 28                                 # the first half minute is looked at as ever
    assert len(calm) in ((6, 7) if minimal else (12, 13, 14))
    assert sum(1032 <= t < 1045 for t, _whole in grabs) == len(calm)           # no second grab for the banner …
    assert [t for t in banners if 1032 <= t < 1045] == calm                    # … which is looked for in the same picture
    said = [e for e in iter(lambda: events.get_nowait() if events.qsize() else None, None) if e.kind == "match_end"]
    assert len(said) == 1
    after = [t for t in ends if t >= over[0]]
    assert after[1] - over[0] <= (3.2 if minimal else 2.2)        # two looks in a row, the second a second after the first
