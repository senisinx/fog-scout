"""1.57.128 (the user picked the drafts A–E of "Einfachere Bedienung"): hotkeys recorded on the pages "Timer" and
"1v1", switches instead of tick boxes there, a symbol per timer row, quick place and size side by side in the overlay
editor, the overview's switches in groups."""
from __future__ import annotations

import queue

import pytest

from fogscout import uimodel
from fogscout.config import DEFAULTS

pytest.importorskip("PySide6")


@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def keep(qapp):
    """Qt widgets of a test, deleted right after it (none may live on until the interpreter shuts down)."""
    import shiboken6
    widgets = []
    yield lambda w: widgets.append(w) or w
    for w in widgets:
        if shiboken6.isValid(w):
            w.hide()
            shiboken6.delete(w)
    qapp.processEvents()


def _hotkeys():
    from fogscout.app_hotkeys import Hotkeys

    class Thread:
        failed = ()

        def stop(self):
            pass

        def join(self, timeout=None):
            pass

    class H(Hotkeys):
        def __init__(self):
            self.settings = {"hotkeys": dict(DEFAULTS["hotkeys"], timer_1="", chase_toggle="ctrl+alt+f9")}
            self._hk_rec, self._hk_mods = None, set()
            self.root = uimodel.Frame(None)
            self.hk_buttons = {k: uimodel.Button(self.root) for k in self.settings["hotkeys"]}
            self.hotkeys = Thread()
            self._qt_auto = {}
            self.logged = []

        def _start_hotkeys(self):
            return Thread()

        def _hk_restart(self):
            pass

        def _save_soon(self):
            pass

        def _log(self, text, cat=""):
            self.logged.append(text)

    return H()


def test_a_hotkey_is_recorded_beside_what_it_does_and_every_button_shows_the_same_keys():
    """Draft A: the button on a page records the same hotkey as the one in the settings – both show the keys, the
    words while recording and the result; the page's button is found by its widget path."""
    from fogscout.app_qt import ui_layout, ui_state
    h = _hotkeys()
    h._hk_show_all()
    row = uimodel.Frame(h.root)
    row.pack()
    b = h._hk_button(row, "timer_1")
    b.pack(side="left")
    c = h._hk_button(row, "chase_toggle")
    c.pack(side="left")
    assert b.cget("text") == "– aus –" and c.cget("text") == h.hk_buttons["chase_toggle"].cget("text") != "– aus –"
    reg = {}
    node = ui_layout(row, reg)
    assert [n["kind"] for n in node["children"]] == ["hotkey", "hotkey"]
    h._qt_auto = reg
    key = node["children"][0]["key"]
    assert h._hk_name(key) == "timer_1" and h._hk_name("st.hk.scan_now") == "scan_now" and h._hk_name("nix") == ""
    h._hk_begin(h._hk_name(key))
    assert ui_state(b)["recording"] and not ui_state(c)["recording"]
    assert b.cget("text") == h.hk_buttons["timer_1"].cget("text") == "Tasten drücken …"
    h._hk_qt_key("timer_1", ["ctrl", "alt"], "t", None)
    assert h.settings["hotkeys"]["timer_1"] == "ctrl+alt+t" and not ui_state(b)["recording"]
    assert b.cget("text") == h.hk_buttons["timer_1"].cget("text") != "– aus –"
    # a combination another action holds is refused on the page as in the settings
    h._hk_begin("timer_1")
    h._hk_qt_key("timer_1", ["ctrl", "alt"], "F9", None)
    assert h.settings["hotkeys"]["timer_1"] == "ctrl+alt+t" and "schon" in h.hk_status.get()
    h._hk_stop(save=False)
    assert b.cget("text") == h.hk_buttons["timer_1"].cget("text") != "Tasten drücken …"


def test_a_model_page_draws_switches_hotkey_buttons_and_small_symbols(qapp, keep):
    """Drafts A and C: on a page built from the model a tick box marked ``ui.switch`` is the on / off switch (before
    its name), ``ui.hotkey`` a HotkeyButton that posts its own key, a picture with ``_dbdms_px`` a small symbol."""
    from PIL import Image
    from fogscout import qt_window
    from fogscout.app_qt import ui_layout, ui_state
    from fogscout.qt_overlay import SwitchButton
    from fogscout.qt_views import HotkeyButton
    root = uimodel.Frame(None)
    card = uimodel.LabelFrame(root, text="Countdowns")
    card.pack(fill="x")
    var = uimodel.BooleanVar(value=True)
    sw = uimodel.switch(uimodel.Checkbutton(card, text="Timer-Karte im Spiel zeigen", variable=var))
    sw.pack(anchor="w")
    plain = uimodel.Checkbutton(card, text="Kästchen", variable=uimodel.BooleanVar(value=False))
    plain.pack(anchor="w")
    row = uimodel.Frame(card)
    row.pack(fill="x")
    icon = uimodel.Label(row, text="")
    icon._dbdms_pil, icon._dbdms_px = Image.new("RGBA", (64, 64), (200, 30, 30, 255)), 28
    icon.pack(side="left")
    hk = uimodel.hotkey(uimodel.Button(row, text="Strg+Alt+T"), "timer_1")
    hk._dbdms_recording = lambda: False
    hk.pack(side="left")
    reg = {}
    node = ui_layout(root, reg)
    posted = queue.Queue()
    page = keep(qt_window.AutoPage(lambda a, arg=None: posted.put((a, arg)), "Timer", node))
    page.show_states({k: ui_state(w) for k, w in reg.items()})
    page.resize(800, 500)
    page.show()
    qapp.processEvents()
    box = page.controls[str(sw)][1]
    assert isinstance(box.box, SwitchButton) and box.isChecked() and box.text() == "Timer-Karte im Spiel zeigen"
    assert box.layout().indexOf(box.box) < box.layout().indexOf(box.label)                                   # the switch before its name
    assert not isinstance(page.controls[str(plain)][1].box, SwitchButton)
    box.box.click()
    assert posted.get_nowait() == ("act", (str(sw), False))
    button = page.controls[str(hk)][1]
    assert isinstance(button, HotkeyButton) and button.text() == "Strg+Alt+T"
    button.click()
    assert posted.get_nowait() == ("hk_record", str(hk))
    pic = page.controls[str(icon)][1]
    assert (pic.width(), pic.height()) == (28, 28) and not pic.pixmap().isNull()
    assert round(pic.pixmap().height() / pic.pixmap().devicePixelRatio()) == 28


def test_quick_place_and_size_stand_side_by_side_below_the_picture(qapp, keep):
    """Draft D, FSC-0128: where the settings are at the picture's right, the quick place and size / opacity share a line below
    it; where they are below it, both are their first column."""
    from PySide6.QtCore import Qt
    from fogscout import qt_overlay, qt_window
    page = keep(qt_window.FormPage(lambda a, arg=None: None, "Overlay", qt_window.SPECS["overlay"], "overlay"))
    ed = page.editor
    page.setAttribute(Qt.WA_DontShowOnScreen, True)
    page.show()
    seen = set()
    for width in (1500, 900):
        page.resize(width, 860)
        for _i in range(8):
            qapp.processEvents()
        a, s, own = page.controls["ov.anchors"][1], page.controls["ov.sel_size"][1], ed.own_box
        pa, ps, po = (w.mapTo(ed, w.rect().topLeft()) for w in (a, s, own))
        beside = ed.mode() == "beside"
        assert (ps.x() > pa.x() + a.width() - 1) == beside, (width, ed.width())
        assert (ps.y() >= pa.y() + a.height()) == (not beside), (width, ed.width())
        assert po.x() > max(pa.x() + a.width(), ps.x()) and a.title.isVisible() == beside
        assert not any(h.isVisible() for h in ed.place_heads) or not beside
        seen.add(ed.mode())
    assert seen == {"beside", "below"} and qt_overlay.COLUMNS_FROM < 900 - 54 < qt_overlay.beside_from(1.0)


def test_the_lock_of_an_overlay_element_stands_above_its_settings(qapp, keep):
    """FSC-0128: the elements are chips – a chip shows its lock only while it is locked; the head of its settings always
    has one, and it does what the one in the list did. Place and size are the chip's tooltip."""
    from PySide6.QtCore import Qt
    from fogscout import qt_overlay, qt_window
    posted = []
    page = keep(qt_window.FormPage(lambda a, arg=None: posted.append((a, arg)), "Overlay", qt_window.SPECS["overlay"], "overlay"))
    page.setAttribute(Qt.WA_DontShowOnScreen, True)
    page.resize(1500, 860)
    page.show()
    ed, order = page.editor, ("map", "hud")

    def shown(locked):
        page.show_states({"ov.elements": {"visible": True, "data": {"order": order, "selected": "map", "rows": {
            n: {"shown": True, "size": 80, "locked": locked and n == "map"} for n in order}}}})
        for _i in range(8):
            qapp.processEvents()
    for locked in (False, True):
        shown(locked)
        row = ed.rail_view.rows()["map"]
        assert row.lock.isVisible() == locked and row.toolTip() == row.info.text() != "" and "80 %" in ed.subhead.text()
        assert ed.lock.isVisible() and bool(ed.lock.property("on")) == locked
        ed.lock.click()
        mine = posted[-1]
        row.lock.click()
        assert posted[-1] == mine == ("act", ("ov.elements", ("lock", "map", not locked)))
    general = next(i for i in range(ed.tabs.count())
                   if (ed.tabs.setCurrentIndex(i), ed._current_frame())[1] == qt_overlay.GENERAL_TAB)
    assert ed.tabs.currentIndex() == general
    shown(True)
    assert not ed.lock.isVisible()


def test_the_overviews_switches_stand_under_the_heading_of_their_group(qapp, keep):
    """Draft E: a grid per group with its heading, the same columns in each; switches without a group (older
    models) keep the one grid without a heading."""
    from fogscout import overview, qt_pages
    assert [k for _n, keys in overview.SWITCH_GROUPS for k in keys] == [
        "detect", "rec", "notify", "sysinfo", "today", "media", "inputs", "timers", "duel",
        "spotify", "youtube"]
    page = keep(qt_pages.OverviewPage(lambda a, arg=None: None))
    groups = ["Erkennung und Aufnahme"] * 2 + ["Im Spiel sichtbar"] * 6 + ["Verbindungen"]
    page._show_switches([overview.Switch(key=f"k{i}", label=f"Schalter {i}", on=True, state="an", group=g)
                         for i, g in enumerate(groups)])
    page.switch_card.setVisible(True)
    page.resize(900, 700)
    page.show()
    for _i in range(5):
        qapp.processEvents()
    heads = [h for h, _g in page.switch_grids]
    assert [h.text() for h in heads] == ["Erkennung und Aufnahme", "Im Spiel sichtbar", "Verbindungen"]
    assert all(not h.isHidden() for h in heads)
    items = page.switch_items[:len(groups)]
    xs = sorted({it.x() for it in items})
    assert len({it.width() for it in items}) == 1                          # one column width in every group
    assert items[0].x() == items[2].x() == items[8].x() == xs[0]           # each group starts in the first column
    assert heads[0].y() < items[0].y() < heads[1].y() < items[2].y() < heads[2].y() < items[8].y()
    # no groups: one grid, no heading
    page._show_switches([overview.Switch(key=f"k{i}", label=f"Schalter {i}", on=True) for i in range(4)])
    qapp.processEvents()
    assert all(h.isHidden() for h in heads) and page.switch_grids[0][1].count() == 9
