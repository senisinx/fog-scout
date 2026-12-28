"""FSC-0082 (user: "man versteht nicht ganz, wann ein Preset gespeichert wird – es soll einen Speicherknopf geben";
"nur klar anzeigen – Statuszeile nennt die aktive Fenstergrösse und dass ihr Layout von selbst geladen wurde"): the
overlay presets' button "Speichern", the question before a preset is replaced and the status line below the choice.
The App's own methods on a small stand-in (settings, the choice, the button) – no window, no game."""
import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import app_layout, layoutmem, uimodel as ui  # noqa: E402
from fogscout.app_layout import LayoutMemory  # noqa: E402
from fogscout.app_sysinfo import SysInfo  # noqa: E402
from fogscout.config import DEFAULTS, LOCAL_KEYS, Settings  # noqa: E402

RULE = "Eine Vorlage ändert sich nie von selbst"


class Stand(SysInfo, LayoutMemory):
    """Settings, the box "Vorlage" and its button – what the presets' methods of the App use."""

    def __init__(self, folder):
        self.settings = Settings(os.path.join(str(folder), "settings.json"))
        self.game = self.qt = None
        self.logged, self.asked, self.told, self.answer = [], [], [], True
        self._layout_init()
        root = ui.Frame(None)
        self.preset_var = ui.StringVar(value="Alles links")
        self.preset_cb = ui.Combobox(root, textvariable=self.preset_var, values=self._preset_values())
        self.preset_save_btn = ui.Button(root, text="Speichern", command=self._preset_save)
        self.own_preset_var, self.preset_state_var = ui.StringVar(value=""), ui.StringVar(value="")
        self.per_size_text, self.size_scope_var = ui.StringVar(value=""), ui.StringVar(value="")
        self.anchor_var = ui.StringVar(value="")              # the overlay page is built (_layout_size_tick asks)
        self._preset_show_last()

    def _layout_apply(self, snap):                            # the settings' part of LayoutMemory._layout_apply
        layoutmem.apply(self.settings.data, snap)
        self._save_soon()

    def _ask(self, title, text, retry, ok_text=None, danger=False):
        self.asked.append((title, text, ok_text, danger))
        return self.answer

    def _inform(self, title, text):
        self.told.append(text)

    def _log(self, text, _cat=None):
        self.logged.append(text)

    def _save_soon(self):
        self._preset_state_due = True                         # as App._save_soon

    def _size_scope_text(self):
        return ""

    _size_cap_tick = _bar_options_tick = _sel_sync = _undo_btn_state = lambda self, *a: None

    def window(self, w, h, clock):
        """DBD's window at this size, settled."""
        self.game = SimpleNamespace(width=w, height=h, minimized=False)
        self._layout_size_tick()
        clock[0] += app_layout.SIZE_SETTLE + 0.1
        self._layout_size_tick()

    def line(self):
        self._preset_state_due = True
        self._preset_state_tick()
        return self.preset_state_var.get()


@pytest.fixture
def stand(tmp_path):
    return Stand(tmp_path)


@pytest.fixture
def clock(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(app_layout.time, "monotonic", lambda: now[0])
    return now


def test_a_layout_matches_a_preset_only_while_nothing_of_it_was_changed():
    data = {"overlay": dict(DEFAULTS["overlay"]), "sysinfo": "right"}
    snap = layoutmem.snapshot(data)
    assert layoutmem.matches(data, snap)
    data["overlay"]["opacity"] = 0.3                              # no part of a layout
    assert layoutmem.matches(data, snap)
    data["overlay"]["pos_x"] = 0.42
    assert not layoutmem.matches(data, snap)
    data["overlay"]["pos_x"] = snap["overlay"]["pos_x"]
    data["sysinfo"] = "left"
    assert not layoutmem.matches(data, snap)
    part = layoutmem.PRESETS["left"]                              # a partial preset: by its own keys only
    layoutmem.apply(data, part)
    assert layoutmem.matches(data, part)
    data["overlay"]["media_scale"] = 1.7                          # a size is no part of "Alles links"
    assert layoutmem.matches(data, part) == ("media_scale" not in part.get("overlay", {}))
    assert not layoutmem.matches(data, None) and not layoutmem.matches(data, "x") and not layoutmem.matches(data, {"overlay": 3})


def test_the_button_saves_into_the_own_preset_picked_and_only_after_the_question(stand):
    o = stand.settings["overlay"]
    assert stand.preset_save_btn.instate(["disabled"])            # one of the program's presets is picked
    stand._preset_save()
    assert stand.settings.get("own_presets") == {} and len(stand.told) == 1 and not stand.asked
    o["pos_x"] = 0.2
    stand.own_preset_var.set("  Turnier  1080 ")
    stand._own_preset_save()                                      # a new name: saved without a question
    assert set(stand.settings.get("own_presets")) == {"Turnier 1080"} and not stand.asked
    assert stand.preset_var.get() == "Eigene: Turnier 1080" and stand.preset_save_btn.instate(["!disabled"])
    o["pos_x"] = 0.7
    stand.answer = False                                          # "Abbrechen": nothing is written
    stand._preset_save()
    assert stand.settings.get("own_presets")["Turnier 1080"]["overlay"]["pos_x"] == 0.2
    assert len(stand.asked) == 1 and "Turnier 1080" in stand.asked[0][1] and stand.asked[0][2:] == ("Überschreiben", True)
    stand.answer = True
    stand._preset_save()
    assert stand.settings.get("own_presets")["Turnier 1080"]["overlay"]["pos_x"] == 0.7 and len(stand.asked) == 2
    stand.preset_var.set("Alles rechts")                          # back to one of the program's: never written
    stand._preset_picked()
    assert stand.preset_save_btn.instate(["disabled"])
    before = dict(layoutmem.PRESETS["right"])
    stand._preset_save()
    assert layoutmem.PRESETS["right"] == before and len(stand.asked) == 2 and len(stand.told) == 2


def test_saving_as_new_under_a_taken_name_asks_the_same_question(stand):
    o = stand.settings["overlay"]
    o["pos_x"] = 0.2
    stand.own_preset_var.set("Killer")
    stand._own_preset_save()
    o["pos_x"] = 0.9
    stand.answer = False
    stand._own_preset_save()                                      # the same name again: asked, refused
    assert stand.settings.get("own_presets")["Killer"]["overlay"]["pos_x"] == 0.2 and len(stand.asked) == 1
    stand.answer = True
    stand._own_preset_save()
    assert stand.settings.get("own_presets")["Killer"]["overlay"]["pos_x"] == 0.9 and len(stand.asked) == 2
    stand.own_preset_var.set("   ")
    stand._own_preset_save()
    assert len(stand.told) == 1 and set(stand.settings.get("own_presets")) == {"Killer"}


def test_the_line_names_the_preset_and_whether_the_layout_still_is_that_preset(stand):
    assert stand.line().startswith("Keine Vorlage angewendet. ") and RULE in stand.line()
    stand.preset_var.set("Alles rechts")
    stand._preset_apply()
    assert stand.line().startswith("Vorlage: Alles rechts · angewendet. ")
    o = stand.settings["overlay"]
    stand._layout_apply({"overlay": {"anchor": "custom", "pos_x": 0.33}})   # e.g. dragged somewhere else
    assert stand.line().startswith("Vorlage: Alles rechts · geändert. ")
    stand.own_preset_var.set("Meins")
    stand._own_preset_save()
    assert stand.line().startswith("Vorlage: Meins · gespeichert. ")
    o["pos_x"] = 0.5
    assert stand.line().startswith("Vorlage: Meins · geändert, nicht gespeichert. ")
    stand._preset_save()
    assert stand.line().startswith("Vorlage: Meins · gespeichert. ")
    o["pos_x"] = 0.6
    stand._preset_apply()                                          # applying it brings its layout back
    assert o["pos_x"] == 0.5 and stand.line().startswith("Vorlage: Meins · gespeichert. ")
    stand._own_preset_delete()                                     # gone: the line names no preset any more
    assert stand.line().startswith("Keine Vorlage angewendet. ")
    assert "Layout für" not in stand.line()                        # no DBD window yet: no size named


def test_the_line_is_worked_out_only_after_a_change_never_every_tick(stand, monkeypatch):
    calls = []
    real = layoutmem.matches
    monkeypatch.setattr(layoutmem, "matches", lambda d, s: calls.append(1) or real(d, s))
    stand.preset_var.set("Alles links")
    stand._preset_apply()
    for _i in range(8):
        stand._layout_size_tick()                                  # 4×/s on the overlay page
    assert len(calls) == 1 and stand.preset_state_var.get().startswith("Vorlage: Alles links · angewendet")
    stand._save_soon()                                             # a setting changed
    stand._layout_size_tick()
    stand._layout_size_tick()
    assert len(calls) == 2
    stand.qt = SimpleNamespace(current_key=lambda: "stats", isVisible=lambda: True)     # another page: not at all
    stand._save_soon()
    stand._layout_size_tick()
    assert len(calls) == 2


def test_the_last_preset_is_a_value_of_this_pc_and_may_be_missing_or_broken(stand):
    assert "preset_last" in LOCAL_KEYS and DEFAULTS["preset_last"] == {}
    for broken in (None, "x", {"": 5}, {"": "own:gone"}, {"": "std:nonsense"}, {"": "weird"}):
        stand.settings.data["preset_last"] = broken
        assert stand.line().startswith("Keine Vorlage angewendet. "), broken
    stand.settings.data.pop("preset_last")
    assert stand.line().startswith("Keine Vorlage angewendet. ")
    stand.preset_var.set("Alles links")
    stand._preset_apply()
    assert stand.settings.get("preset_last") == {"": "std:left"}


def test_a_known_window_size_says_that_its_layout_was_loaded_by_itself(stand, clock):
    stand.settings.set("layout_auto_preset", False)
    o = stand.settings["overlay"]
    stand.window(3440, 1440, clock)                                # the first size takes the layout in use
    assert stand.line().startswith("Layout für 3440×1440 · Keine Vorlage angewendet. ")
    stand.own_preset_var.set("Breit")
    stand._own_preset_save()
    assert stand.line().startswith("Layout für 3440×1440 · Vorlage: Breit · gespeichert. ")
    stand.window(1920, 1080, clock)                                # a new size: goes on with the layout in use
    assert stand.line().startswith("Layout für 1920×1080 · Vorlage: Breit · gespeichert. ")
    o["pos_x"] = 0.77                                              # arranged for this size only
    stand._layout_size_tick()
    assert stand.line().startswith("Layout für 1920×1080 · Vorlage: Breit · geändert, nicht gespeichert. ")
    stand.window(3440, 1440, clock)                                # back: its own layout, loaded by itself
    assert stand.line().startswith("Layout für 3440×1440, automatisch geladen · Vorlage: Breit · gespeichert. ")
    stand.window(1920, 1080, clock)                                # and there the changed one – never "gespeichert"
    assert o["pos_x"] == 0.77
    assert stand.line().startswith(
        "Layout für 1920×1080, automatisch geladen · Vorlage: Breit · geändert, nicht gespeichert. ")
    stand.preset_var.set("Alles links")
    stand._preset_apply()                                          # picked by hand: no longer "loaded by itself"
    assert stand.line().startswith("Layout für 1920×1080 · Vorlage: Alles links · angewendet. ")
    assert stand.settings.get("preset_last") == {"": "own:Breit", "3440x1440": "own:Breit", "1920x1080": "std:left"} \
        or stand.settings.get("preset_last") == {"3440x1440": "own:Breit", "1920x1080": "std:left"}


def test_a_new_kind_of_window_names_the_preset_taken_for_its_resolution(stand, clock):
    stand.window(3440, 1440, clock)
    stand.preset_var.set("Alles rechts")
    stand._preset_apply()
    stand.window(1920, 1080, clock)                                # another kind, first time: its preset by itself
    assert stand.settings["overlay"]["anchor"] == "top-left"
    assert stand.line().startswith("Layout für 1920×1080 · Vorlage: Für 1920×1080 (Full HD) · automatisch angewendet. ")
    stand.settings["overlay"]["pos_y"] = 0.4
    stand.settings["overlay"]["anchor"] = "custom"
    assert stand.line().startswith("Layout für 1920×1080 · Vorlage: Für 1920×1080 (Full HD) · geändert. ")
    stand.window(3440, 1440, clock)                                # back: not the resolution's preset, the own layout
    assert stand.line().startswith("Layout für 3440×1440, automatisch geladen · Vorlage: Alles rechts · angewendet. ")


def test_with_one_layout_for_every_size_the_line_names_no_size(stand, clock):
    stand.settings.set("layout_per_size", False)
    stand.preset_var.set("Alles rechts")
    stand._preset_apply()
    stand.window(3440, 1440, clock)
    stand.window(1920, 1080, clock)
    assert stand.settings.get("layout_key") in ("", None) and stand.per_size_text.get() == ""
    assert stand.line().startswith("Vorlage: Alles rechts · angewendet. ")


def test_the_size_stands_in_the_line_only_and_the_hint_counts_the_sizes(stand, clock):
    stand.window(3440, 1440, clock)
    stand.window(1920, 1080, clock)
    stand._layout_size_tick()
    assert stand.per_size_text.get() == "Gemerkte Fenstergrössen: 2"
