"""The UI model (uimodel.py), how the window reads and operates it (app_qt.ui_layout/ui_state/ui_act), the Qt
overlay, and the whole program started without a screen (Qt offscreen; Linux – the Windows job has its own)."""
import os
import queue
import sys
import threading
import time

import pytest

from fogscout import uimodel as ui

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ------------------------------------------------------------------ the model
def test_pack_order_and_hiding():
    root = ui.Root()
    f = ui.Frame(root)
    a, b, c = ui.Label(f, text="a"), ui.Label(f, text="b"), ui.Label(f, text="c")
    a.pack()
    c.pack()
    b.pack(before=c)
    assert f._packed == [a, b, c] and b.winfo_manager() == "pack" and b.pack_info()["side"] == "top"
    b.pack_forget()
    assert not b.winfo_manager() and f._packed == [a, c]
    b.pack(side="left", after=a)
    assert f._packed == [a, b, c] and b.pack_info()["side"] == "left"
    c.grid(row=1, column=2)
    assert c.winfo_manager() == "grid" and c.grid_info() == {"row": 1, "column": 2, "columnspan": 1, "sticky": ""} and c not in f._packed
    with pytest.raises(ui.UIError):
        c.pack_info()
    assert str(a).startswith(str(f) + ".") and root.nametowidget(str(a)) is a
    f.destroy()
    assert not a.winfo_exists() and root.winfo_children() == []


def test_variables_and_controls():
    seen = []
    v = ui.StringVar(value="x")
    v.trace_add("write", lambda *a: seen.append(v.get()))
    lbl = ui.Label(ui.Root(), textvariable=v)
    v.set("y")
    assert lbl.cget("text") == "y" and seen == ["y"]
    on = ui.BooleanVar(value=False)
    calls = []
    chk = ui.Checkbutton(ui.Root(), text="An", variable=on, command=lambda: calls.append(on.get()))
    chk.invoke()
    assert on.get() and chk.instate(["selected"]) and calls == [True]
    chk.state(["disabled"])
    chk.invoke()
    assert on.get() and calls == [True] and chk.instate(["disabled"])        # disabled: no click
    chk.configure(state="normal")
    assert not chk.instate(["disabled"])
    mode = ui.StringVar(value="a")
    r = ui.Radiobutton(ui.Root(), variable=mode, value="b")
    assert not r.instate(["selected"])
    r.invoke()
    assert mode.get() == "b" and r.instate(["selected"])
    picked = []
    cb = ui.Combobox(ui.Root(), values=["eins", "zwei"], state="readonly")
    cb.bind("<<ComboboxSelected>>", lambda e: picked.append(cb.get()))
    cb.set("zwei")
    cb.event_generate("<<ComboboxSelected>>")
    assert picked == ["zwei"] and not cb.editable() and cb["values"] == ["eins", "zwei"]
    e = ui.Entry(ui.Root())
    e.insert(0, "Name")
    e.delete(0, "end")
    e.insert(0, "Neu")
    assert e.get() == "Neu"
    got = []
    s = ui.Scale(ui.Root(), from_=10, to=50, variable=ui.DoubleVar(value=20), command=lambda v: got.append(v))
    s.set(80)
    assert s.get() == 50 and got == ["80"]                       # clamped, the command runs like a drag
    assert ui.Button(ui.Root(), command=lambda: "ok").invoke() == "ok"


def test_notebook_and_table():
    nb = ui.Notebook(ui.Root())
    a, b = ui.Frame(nb), ui.Frame(nb)
    nb.add(a, text="A")
    nb.add(b, text="B")
    changed = []
    nb.bind("<<NotebookTabChanged>>", lambda e: changed.append(nb.select()))
    assert nb.select() == str(a) and nb.index("current") == 0
    nb.select(b)
    nb.select(b)                                                 # no event without a change
    assert changed == [str(b)] and nb.index("current") == 1
    nb.tab(b, text="B ⚠")
    assert nb.tab(b, "text") == "B ⚠" and nb.tabs() == [str(a), str(b)]
    t = ui.Treeview(ui.Root(), columns=("n", "ping"), show="headings")
    g = t.insert("", "end", text="Europa", open=True)
    r1 = t.insert(g, "end", iid="fra", values=("1", "31 ms"), tags=("good",))
    t.insert("", 0, iid="first", values=("0", ""))
    assert t.get_children() == ("first", g) and t.get_children(g) == (r1,)
    assert t.item("fra", "values") == ("1", "31 ms") and t.set("fra", "ping") == "31 ms"
    t.set("fra", "ping", "28 ms")
    t.item("fra", tags="bad")
    assert t.item("fra")["values"] == ("1", "28 ms") and t.item("fra", "tags") == ("bad",)
    t.selection_set("fra")
    assert t.selection() == ("fra",)
    assert [r[:3] for r in t.rows()] == [("first", 0, ""), (g, 0, "Europa"), ("fra", 1, "")]
    t.delete(g)
    assert not t.exists("fra") and t.selection() == () and t.get_children() == ("first",)
    with pytest.raises(ui.UIError):
        t.insert("", "end", iid="first")


# ------------------------------------------------------------------ what the window reads and does
def test_tab_structure_state_and_clicks():
    pytest.importorskip("PySide6")
    from fogscout.app_qt import ui_act, ui_layout, ui_shown, ui_state
    root = ui.Root()
    nb = ui.Notebook(root)
    tab = ui.Frame(nb)
    nb.add(tab, text="Statistik")
    card = ui.LabelFrame(tab, text="Regionen")
    card.pack(fill="x")
    clicked, sorted_by = [], []
    row = ui.Frame(card)
    row.pack(fill="x")
    btn = ui.Button(row, text="Ping messen", command=lambda: clicked.append("ping"))
    btn.pack(side="left")
    btn._dbdms_tip = lambda: "misst den Ping"
    ui.Label(row, text="rechts", style="Dim.TLabel").pack(side="right")
    t = ui.Treeview(card, columns=("ping",), show="tree headings", selectmode="browse")
    t.heading("ping", text="Ping", anchor="e", command=lambda: sorted_by.append("ping"))
    t.insert("", "end", iid="g:eu", text="Europa")
    t.insert("g:eu", "end", iid="r:fra", text="Frankfurt", values=("31 ms",), tags=("p_good",))
    t.tag_configure("p_good", foreground="#7cc47f")
    t.pack()
    hidden = ui.Label(card, text="erst später")              # not packed: in the layout, but not shown
    reg = {}
    node = ui_layout(tab, reg)
    assert node["kind"] == "box" and node["children"][0]["kind"] == "card"
    rowdesc = node["children"][0]["children"][0]
    assert rowdesc["row"] and [c["side"] for c in rowdesc["children"]] == ["left", "right"]
    assert str(hidden) in reg and not ui_shown(hidden) and ui_shown(t)
    st = ui_state(t)
    assert st["rows"][1][:4] == ("r:fra", 1, "Frankfurt", ["31 ms"]) and st["colours"] == {"p_good": "#7cc47f"}
    assert st["columns"] == [("#0", "", "w"), ("ping", "Ping", "e")] and st["selectable"]
    assert ui_state(btn) == {"visible": True, "text": "Ping messen", "enabled": True, "tip": "misst den Ping"}
    ui_act(t, ("click", "r:fra"))
    assert t.selection() == ("r:fra",)
    ui_act(t, ("sort", "ping"))
    ui_act(btn, None)
    assert sorted_by == ["ping"] and clicked == ["ping"]
    assert ui_state(nb) == {"visible": True, "tabs": ["Statistik"], "index": 0}


def test_how_tables_and_notebooks_are_packed_reaches_the_window():
    """A notebook packed to fill (statistics) takes the page's height; a table packed without expand (server
    regions) is as tall as its rows; the stretching column is the model's, not always the first."""
    pytest.importorskip("PySide6")
    from fogscout.app_qt import ui_layout, ui_state
    root = ui.Root()
    tab = ui.Frame(root)
    nb = ui.Notebook(tab)
    nb.pack(fill="both", expand=True)
    page = ui.Frame(nb)
    nb.add(page, text="Letzte Runden")
    t = ui.Treeview(page, columns=("when", "map"), show="headings")
    t.column("when", width=120)
    t.column("map", width=130, stretch=True)
    t.pack(fill="both", expand=True)
    fit = ui.Treeview(tab, columns=("ping",), show="tree headings")
    fit.pack(fill="x")
    fit.insert("", "end", iid="r:fra", text="Frankfurt", tags=("p_good", ui.CHECK_ON))
    node = ui_layout(tab, {})
    tabs, small = node["children"]
    assert tabs["kind"] == "tabs" and tabs["fill"]
    assert tabs["children"][0]["children"][0]["fit"] is False and small["fit"] is True
    st = ui_state(t)
    assert st["stretch"] == 1 and st["widths"] == [120, 130]
    assert list(ui_state(fit)["rows"][0][4]) == ["p_good", ui.CHECK_ON]


def test_dialog_structure():
    pytest.importorskip("PySide6")
    from fogscout.app_qt import ui_act, ui_layout, ui_shown, ui_state
    dlg = ui.Toplevel(ui.Root())
    body = ui.Frame(dlg)
    body.pack()
    mode = ui.StringVar(value="replace")
    r = ui.Radiobutton(body, text="Neue Map", variable=mode, value="new")
    r.pack()
    name = ui.StringVar(value="")
    e = ui.Entry(body, textvariable=name)
    e.pack()
    pic = ui.Label(body, text="Ergebnis")
    pic._dbdms_pil = None
    pic.pack()
    grid = ui.Frame(body)
    grid.pack()
    ui.Checkbutton(grid, text="EN").grid(row=0, column=0)
    ui.Checkbutton(grid, text="DE").grid(row=0, column=1)
    node = ui_layout(body, {})
    assert [c["kind"] for c in node["children"]] == ["radio", "entry", "image", "box"]
    assert node["children"][3]["grid"] and [c["cell"] for c in node["children"][3]["children"]] == [(0, 0), (0, 1)]
    assert ui_shown(r)                                        # inside a dialog: visible up to the dialog
    ui_act(r)
    ui_act(e, "Shattered Square")
    assert mode.get() == "new" and name.get() == "Shattered Square" and ui_state(r)["value"]
    cb = ui.Combobox(body, values=["A"], state="readonly")
    cb.pack()
    ui_act(cb, "frei getippt")                                # not a value, not editable: ignored
    assert cb.get() == ""
    cb.configure(state="normal")
    ui_act(cb, "frei getippt")
    assert cb.get() == "frei getippt"


# ------------------------------------------------------------------ the Qt overlay (fallback / not Windows)
def test_qt_overlay_shows_the_map_and_reports_a_drag():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    from fogscout.mainloop import MainLoop
    from fogscout.overlay_qt import QtOverlay
    loop = MainLoop(qt_window.application())
    ov = QtOverlay(loop)
    ov.set_map(os.path.join(ROOT, "maps", "McMillan", "Coal Tower.webp"), "Coal Tower")
    ov.set_timer("01:23")
    w, h = ov.render(300)
    assert w > 0 and h > 300                                  # map + timer below it
    ov.show_at(40, 50)
    assert ov.shown and ov.is_visible() and ov.win.image.width() == w
    ov.set_fade(0.5)                                          # fading (1.2.9): a share of the opacity
    assert abs(ov.win.windowOpacity() - ov.opacity * 0.5) < 0.01
    ov.set_fade(1.0)
    moved = []
    ov.on_moved = lambda x, y: moved.append((x, y))
    ov.set_editing(True)
    assert ov.editing and ov.win.isVisible()
    ov._dropped()
    assert moved and not ov.dragging
    ov.set_editing(False)
    ov.hide()
    assert not ov.shown
    ov.destroy()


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


def _uploads_known(app):
    """The uploads' thread has read its file (no recording is moved before)."""
    deadline = time.time() + 10
    while time.time() < deadline and not app.youtube.ready:
        time.sleep(0.01)
    assert app.youtube.ready


def test_the_program_starts_shows_every_page_and_quits(app_root):
    """Smoke test of the whole program (Qt offscreen): every page and both dialogs are drawn from the model,
    clicks go through the event queue, nothing reports an error, quitting ends the loop."""
    from fogscout import qt_window, tooltip
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    errors = []
    app._report_once = lambda key, text: errors.append((key, text))
    assert not (qt_window.page_keys() - set(app._qt_reg)), "a hand-made page names a widget the App never made"
    # 1.38.2: and the other way round – a registered control of a hand-made page that no spec shows is invisible
    # (the Claude card lost Bild/Standbild/Statistik/Modell/Kosten that way in 1.35/1.36, the search never lists it)
    hand_made = {k.split(".")[0] for k in qt_window.page_keys()}
    orphans = {k for k in app._qt_reg if k.split(".")[0] in hand_made} - qt_window.page_keys()
    assert orphans == set(), "registered for a hand-made page, drawn nowhere"
    assert tooltip.missing(app.ui_root) == []                 # every button/checkbox has its info text
    keys = [k for k, _l in qt_window.PAGES]
    assert app.qt.current_key() == "setup"                    # first start: the setup assistant
    steps = []
    failed = []

    def step(i=0):
        try:
            _step(i)
        except BaseException as e:                   # a failed check ends the program (else the loop runs on)
            failed.append(e)
            app.quit()

    def _step(i=0):
        steps.append(i)
        if i < len(keys):
            app.qt.show_page(keys[i])
            assert app.qt.current_key() == keys[i]
        elif i == len(keys):
            app.show_map(next(iter(app.catalog.maps)), 1, "manual")
            app._unknown = ("SHATTERED SQUARE", "")
            app._qt_post("assign")                            # dialog "Map zuordnen"
            app._qt_post("add_picture")                       # dialog "Kartenbild hinzufügen"
            app._qt_post("act", ("ov.caption", False))        # a click on the overlay page
            app._qt_post("search_open")                       # the search fills every page
            app._qt_post("act", ("ov.edit", None))                   # "Mit der Maus verschieben" (also without a map)
            app._qt_post("act", ("ov.preview", ("move", 300, 300)))   # a click on the overlay preview
            app._qt_post("act", ("ov.preview", ("place", "music", 0, 0)))     # the music card dragged there
            app._qt_post("act", ("ov.preview", ("place", "hud", 0, 0)))       # the system values too
            app._qt_post("act", ("ov.preview", ("select", "hud")))            # picked (1.64.9) …
            app._qt_post("act", ("ov.sel_size", 150))                         # … and sized by the one slider
            app._qt_post("act", ("ov.preview", ("resize", "music", 10 ** 6)))  # corner/wheel: as big as it goes
            app._qt_post("act", ("ov.elements", ("select", "map")))           # 1.46: the map from the list
            app._qt_post("act", ("ov.sel_size", 50))
            app._qt_post("act", ("ov.edit", None))                   # "Fertig"
            app._qt_post("setup_done")
            app._qt_post("act", ("st.swatches", "#E0508F"))   # a square of the colour palette
            settings = app.qt.forms["settings"]                # FSC-0118: the areas on the left are dragged, not the cards
            [(tabs_id, tw, ids)] = settings._tabsets
            app._qt_post("tab_order", ("settings", tabs_id, list(reversed(settings._tab_ids(tw, ids)))))
        elif i == len(keys) + 1:
            assert len(app.qt.dialogs) == 2
            assert app.settings["welcome_seen"] and any("Overlay" in e for e in app.qt._found)
            assert app.settings["overlay"]["anchor"] == "custom"
            assert app.settings["overlay"]["media_pos"] == "custom"       # dropped at (0, 0): its centre (1.2.5)
            lays = {lay[0]: lay[1:] for lay in app._preview_data()["layers"]}
            # 1.8.25: dropped on the system values (also at (0, 0)) – it moves next to them, never on top
            assert lays["music"][1] == 0 and lays["music"][0] >= lays["hud"][0] + lays["hud"][2]
            assert (app.settings["sysinfo"], app.settings["sysinfo_pos"]) == ("custom", [0.0, 0.0])
            o = app.settings["overlay"]
            assert (o["hud_scale"], o["media_scale"], o["height"]) == (1.5, 2.0, 0.36)
            assert o["map_heights"][app.current[0]] == 0.5          # a map on display: its own size (1.65.5)
            assert app._sel == "map" and app.sel_scale.cget("to") == 90 and app.media_size_var.get() == 200
            assert (app.settings["color_theme"], app.settings["accent_custom"]) == ("custom", "#e0508f")
            assert app.swatches.current == "#e0508f" and app.theme_var.get() == "Eigene Farbe"
            [order] = app.settings["tab_order"]["settings"].values()
            assert order[0] == "st.tab.about"                  # the last area first
            app._card_order_reset()                            # "Anordnung zurücksetzen"
            tabs = app.qt.forms["settings"].areas.tabs
            assert app.settings["tab_order"] == {} and tabs.tabText(0) == "Allgemein" and tabs.tabText(7) == "Über"
            for key in list(app.qt.dialogs):
                app._qt_post("dlg_close", key)
            assert app.settings["overlay"]["show_caption"] is False
        else:
            assert not app.qt.dialogs and not app._qt_dialogs
            app.quit()
            return
        app.root.after(300, lambda: step(i + 1))
    app.root.after(300, step)
    t0 = time.monotonic()
    app.run()
    if failed:
        raise failed[0]
    assert time.monotonic() - t0 < 60
    assert steps[-1] == len(keys) + 2 and app._quitting
    assert not errors, errors
    assert not [e for e in app._log_entries if e[1] == "Fehler"], list(app._log_entries)


@pytest.mark.parametrize("code", ["en", "it", "ru", "zh", "ja", "ko"])
def test_every_button_has_its_info_text_in_every_language(app_root, code):
    """1.55.3 (audit U-1): two German labels with one translation (it „Annulla“, ru „Удалить все“, zh/ja/ko „系统“ …)
    resolved to the wrong German key – a wrong tip or none. Built in each language, nothing lacks one."""
    import json
    from fogscout import i18n, tooltip
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"ui_language": code, "welcome_seen": True}), encoding="utf-8")
    try:
        app = App(str(app_root), simulate=str(app_root / "sim"))
        try:
            assert i18n.current() == code
            assert tooltip.missing(app.ui_root) == []
        finally:
            app.quit()
    finally:
        i18n.set_language("de")


def test_events_reach_the_app_in_order():
    """Clicks from the window are queued like the detection's events (one place handles both)."""
    q = queue.Queue()
    from fogscout.app_qt import QtShell

    class Shell(QtShell):
        events = q
    Shell()._qt_post("scan")
    Shell()._qt_post("act", ("ov.caption", True))
    assert [q.get_nowait(), q.get_nowait()] == [("ui", "scan", None), ("ui", "act", ("ov.caption", True))]


def test_quitting_ends_the_loop_although_the_window_refuses_to_close():
    """QApplication.quit() would ask the windows first – the control window says no (its X = quit through the App)."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    from fogscout.mainloop import MainLoop
    loop = MainLoop(qt_window.application())
    win = qt_window.MainWindow(lambda a, arg=None: None)
    win.show()
    ended = []
    loop.after(50, loop.quit)
    loop.after(5000, lambda: (ended.append("watchdog"), loop.qapp.exit(1)))
    t0 = time.monotonic()
    loop.mainloop()
    assert not ended and time.monotonic() - t0 < 4
    win.allow_close = True
    win.close()
    import shiboken6
    shiboken6.delete(win)


def test_slow_callbacks_are_noted_for_the_diagnosis():
    """1.13.1: the loop reads its own clock (``loop.clock``), here one that moves only inside the slow callback – the
    test no longer sleeps, and a busy machine cannot make the fast callback look late (it did: the lambda fired
    > 60 ms after its due time once in a loaded container)."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import diagnose, qt_window
    from fogscout.mainloop import MainLoop
    loop = MainLoop(qt_window.application())
    now = {"t": 1000.0}
    loop.clock = lambda: now["t"]

    def slow():
        now["t"] += 0.05                                       # "took" 50 ms, however long it really takes

    loop.after(0, slow)
    loop.after(0, lambda: None)                               # fast, and only 50 ms "late" after slow: not noted
    loop.after(120, loop.quit)
    loop.mainloop()
    assert [s[1] for s in loop.slow] == ["test_slow_callbacks_are_noted_for_the_diagnosis.<locals>.slow"]
    assert loop.slow[0][2] == pytest.approx(50.0) and loop.slow[0][3] == 0.0
    text = "\n".join(diagnose.lag_lines(loop.slow))
    assert "Fenster-Hänger" in text and "slow" in text and " ms" in text
    assert diagnose.lag_lines([]) == ["Fenster-Hänger (≥ 30 ms): keine"]


def test_a_late_callback_is_noted_with_how_late_it_was():
    """A callback that ran quickly but long after its due time (the loop was busy elsewhere) is noted too – from
    2 × SLOW_MS late; one just under is not. No timers: _fire with a due time on the injected clock."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import mainloop, qt_window
    loop = mainloop.MainLoop(qt_window.application())
    now = {"t": 10.0}
    loop.clock = lambda: now["t"]

    def quick():
        pass

    loop._fire(None, quick, due=now["t"] - 0.050)                 # 50 ms late: under 2 × SLOW_MS
    assert list(loop.slow) == []
    loop._fire(None, quick, due=now["t"] - 0.064)                 # 64 ms late: noted, took 0 ms
    assert [(s[1], round(s[2]), round(s[3])) for s in loop.slow] == \
        [("test_a_late_callback_is_noted_with_how_late_it_was.<locals>.quick", 0, 64)]
    assert 2 * mainloop.SLOW_MS == 60


def test_the_longest_hangs_survive_a_flood_of_short_ones():
    """1.8.69 (user: Bloodpoints takes 1–3 min, but the diagnosis copied in a match showed only the tick's 30–48 ms):
    the last 40 are gone after ~10 s of such ticks – the longest since the start stay in a list of their own."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import diagnose, mainloop, qt_window
    loop = mainloop.MainLoop(qt_window.application())
    loop.note("Statistik-Reiter: Bloodpoints", 90000)
    for i in range(mainloop.SLOW_KEPT + 5):
        loop.note("Takt: layout", 40 + i % 5)
    loop.note("Ereignis spät", 10, late_ms=5000)
    assert all(e[1] != "Statistik-Reiter: Bloodpoints" for e in loop.slow)             # pushed out of the last 40
    assert [e[1] for e in loop.worst[:2]] == ["Statistik-Reiter: Bloodpoints", "Ereignis spät"]
    assert len(loop.worst) == mainloop.WORST_KEPT
    text = "\n".join(diagnose.lag_lines(loop.slow, loop.worst))
    assert "Längste Fenster-Hänger seit dem Start" in text and "Bloodpoints  90000 ms" in text


def test_slow_steps_of_the_tick_and_the_statistics_are_named_for_the_diagnosis(app_root, monkeypatch):
    """1.8.67 (user: "Statistik dauert ewig zum Laden, alle Felder darin"; not reproducible here – ~600 rounds and
    matches open the page in 60 ms, the slowest tab ~130 ms – and the diagnosis only said "App._tick_overlay
    6005 ms"): each step of the 250 ms tick and each part of the statistics that holds the window up gets a line of
    its own in "Fenster-Hänger"; quick ones do not."""
    from fogscout import diagnose
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.root.slow.clear()
        monkeypatch.setattr(app, "_official_tick", lambda: time.sleep(0.05))
        app._tick_overlay(reschedule=False)
        names = [s[1] for s in app.root.slow]
        assert "Takt: offizielle Daten (_official_tick)" in names and "Takt: hotkeys" not in names
        assert "Takt: offizielle Daten" not in names                      # 1.57.112: the method, not its group too
        assert all(n.startswith("Takt: ") for n in names)                 # nothing else noted for this tick
        app.root.slow.clear()
        monkeypatch.setattr(app, "_stats_part_records", lambda c: time.sleep(0.05))
        app._stats_select(str(app.stats_records.master))
        app._stats_render()
        names = [s[1] for s in app.root.slow]
        assert "Statistik-Reiter: Rekorde" in names and "Statistik: Auswahl berechnen" in names
        assert not any(n.startswith("Takt: offizielle Daten") for n in names)
        assert any("Statistik-Reiter: Rekorde" in line for line in diagnose.lag_lines(app.root.slow))
    finally:
        app.quit()


def test_moving_without_a_map_shows_a_test_map(app_root):
    """1.64.3 (user: "die Map wird beim Verschieben nicht angezeigt"): "Mit der Maus verschieben" without a map
    shows a test map to grab – in the game too; "Fertig" hides it again, a map chosen meanwhile stays."""
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert not app.overlay.has_map()
        app.toggle_edit()
        assert app.overlay.editing and app.overlay.has_map() and app._test_map
        assert app.edit_btn.cget("text") == "Fertig"
        app.toggle_edit()
        assert not app.overlay.editing and not app._test_map
        # 1.65.2 (user: after the test "Warte auf Map" never came again): the test map is gone completely
        assert not app.overlay.has_map() and app.current is None and not app.worker.map_on_screen
        assert app.worker.watch_gen is None and app.round.start_t is None
        assert app._waiting_lines() == ["Warte auf Map"]
        app.test_overlay()                                    # "Overlay testen" without a map: the same after it
        assert app.overlay.has_map() and app._test_map
        app._force_until = 0
        app._tick_overlay(reschedule=False)
        assert not app.overlay.has_map() and app._waiting_lines() == ["Warte auf Map"]
        app.toggle_edit()                                     # again: a test map to grab
        mid = list(app.catalog.maps)[3]
        app.show_map(mid, 1, "manual")                        # a real choice while moving …
        app.toggle_edit()
        assert app.current[0] == mid and app.user_visible     # … stays after "Fertig"
    finally:
        app.quit()


def test_limiter_lines_are_switched_on_dragged_alike_and_undone(app_root, monkeypatch):
    """1.8.14 (user: "Limiter … oben und unten, wo die GUI-Elemente nicht überschreiten dürfen"): the switch,
    dragging a line in the preview (both bars alike, or one alone), reset, undo, and the preview data."""
    from fogscout import app_layout
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    clock = [100.0]
    monkeypatch.setattr(app_layout.time, "monotonic", lambda: clock[0])
    try:
        o = app.settings["overlay"]
        _gx, _gy, gw, gh = app._game_rect()
        app._preview_pick(("limit", "left", "top", gh * 0.2))               # not moving: nothing
        assert o["bar_limits"] == [0.08] * 4 and not o["bar_limits_on"]
        assert app._preview_data()["limits"] is None                         # off and not moving: no lines
        app.toggle_edit()
        data = app._preview_data()                                          # 1.8.15: moving – faint lines, off
        assert data["limits_on"] is False and (data["limits"] is not None or gw / gh < 2)
        app._preview_pick(("limit", "left", "top", gh * 0.2))               # dragging one switches it on
        assert o["bar_limits_on"] and app.limits_var.get() and app._preview_data()["limits_on"]
        assert o["bar_limits"] == [0.2, 0.08, 0.08, 0.08]                    # 1.8.17: only the left bar
        app._preview_pick(("limit", "right", "bottom", gh * 0.7))
        assert o["bar_limits"] == [0.2, 0.08, 0.08, 0.3]
        app._preview_pick(("limit", "right", "bottom", gh * 0.1))            # never further in than LIMIT_MAX
        assert o["bar_limits"][3] == 0.45
        app.limits_same_var.set(True)                                       # alike again: the right takes the left
        app._limits_changed()
        assert o["bar_limits"] == [0.2, 0.08, 0.2, 0.08]
        app._preview_pick(("limit", "left", "bottom", gh * 0.8))             # alike: both bars move
        assert o["bar_limits"] == [0.2, 0.2, 0.2, 0.2]
        app.limits_same_var.set(False)
        app._limits_changed()
        clock[0] += 5                                                       # a step of its own for "undo"
        app._limits_reset()
        assert o["bar_limits"] == [0.08] * 4
        app.undo_layout()
        assert o["bar_limits"] == [0.2, 0.2, 0.2, 0.2] and app.limits_var.get()
        app.toggle_edit()
    finally:
        app.quit()


def test_undo_arrow_keys_and_a_layout_per_window_size(app_root, monkeypatch):
    """1.65 (user: fine-tune, undo, one layout per window size)."""
    from types import SimpleNamespace
    from fogscout import app_layout, layoutmem
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    clock = [100.0]
    monkeypatch.setattr(app_layout.time, "monotonic", lambda: clock[0])
    try:
        o = app.settings["overlay"]
        app._select("map")
        app._set_size("map", 50)                              # one step …
        clock[0] += 5
        app.toggle_edit()
        app._preview_pick(("place", "map", 0, 0))             # … and another one
        assert o["anchor"] == "custom" and o["height"] == 0.5 and app.undo_btn.instate(["!disabled"])
        x0 = o["pos_x"]
        clock[0] += 5
        app._preview_pick(("nudge", 10, 0))                   # arrow key with Shift: 10 px to the right
        assert o["pos_x"] > x0
        app.undo_layout()                                     # back before the arrow key
        assert o["pos_x"] == x0
        app.undo_layout()
        app.undo_layout()                                     # back to the start
        assert o["anchor"] == "auto" and o["height"] == 0.36 and app.size_var.get() == 36
        assert app.undo_btn.instate(["disabled"])
        app.toggle_edit()

        # one layout per DBD window size: the first size takes the layout in use. The fake windows must stay: after a
        # second of real time App._game_rect looks for DBD again and drops them (a slow CI run did, and the size
        # limit below was measured on the offscreen screen without bars – "assert 'Balken' in ''")
        app._game_checked = time.time() + 3600
        app.game = SimpleNamespace(width=3440, height=1440, minimized=False, rect=(0, 0, 3440, 1440), monitor=None, hwnd=0)
        app._layout_size_tick()                               # a new size must settle first …
        clock[0] += app_layout.SIZE_SETTLE + 0.1
        app._layout_size_tick()
        assert app.settings["layout_key"] == "3440x1440"
        app._set_size("map", 60)
        app._layout_size_tick()                               # changes go to that size
        assert app.settings["layouts"]["3440x1440"]["overlay"]["height"] == 0.6
        app.game = SimpleNamespace(width=1920, height=1080, minimized=False, rect=(0, 0, 1920, 1080), monitor=None, hwnd=0)
        app._layout_size_tick()
        clock[0] += app_layout.SIZE_SETTLE + 0.1
        app._layout_size_tick()                               # 1.57.166: another kind of window, seen for the first time,
        assert o["anchor"] == "top-left" and o["same_size"] is True and o["info_pos"] == "inside"   # takes its preset
        assert app.settings["sysinfo"] == "off"
        app._set_size("map", 30)
        app._layout_size_tick()
        app.game = SimpleNamespace(width=3440, height=1440, minimized=False, rect=(0, 0, 3440, 1440), monitor=None, hwnd=0)
        app._layout_size_tick()
        clock[0] += app_layout.SIZE_SETTLE + 0.1
        app._layout_size_tick()                               # back: its own layout again
        assert o["height"] == 0.6 and app.size_var.get() == 60
        assert app.settings["layouts"]["1920x1080"]["overlay"]["height"] == 0.3
        assert app.per_size_text.get().startswith("Gemerkte Fenstergrössen: ")     # FSC-0082: the size in use …
        assert "Layout für 3440×1440, automatisch geladen" in app._preset_state_text()   # … stands in the presets' line
        assert layoutmem.snapshot(app.settings.data) == app.settings["layouts"]["3440x1440"]
        app._select("map")
        app._size_cap_tick()                                  # 60 % in the 440-px bar: the bar holds it back
        assert "Balken" in app.size_cap_var.get()
        from fogscout import app_qt, qt_pages
        st = app_qt.ui_state(app.sel_scale)                   # 1.8.24: the slider marks where it stops growing
        assert 20 < st["cap"] < 60 and st["text"] == f"60 % → {st['cap']:.0f} %"
        w, extra = qt_pages.make_control("slider", "ov.sel_size", lambda *a: None)
        qt_pages.show_control("slider", w, extra, st)
        assert extra[1].cap == st["cap"]
        w.resize(400, 30)
        w.grab()                                              # paints the mark without an error
        app._set_size("map", 20)
        app._size_cap_tick()
        assert app.size_cap_var.get() == ""
        assert app_qt.ui_state(app.sel_scale)["cap"] is None
    finally:
        app.quit()


def test_size_changes_with_a_map_on_display_are_for_that_map(app_root):
    """1.65.5 (user: "sobald ich eine Map in der Runde bearbeite, zählt dies nur für die Map")."""
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        o = app.settings["overlay"]
        app._select("map")
        assert app._size_scope_text().startswith("Gilt für: alle Maps")
        app._select("hud")                                # 1.2.17: every element says what it applies to
        assert app._size_scope_text() == "Gilt für: alle Fenstergrössen"
        app._select("map")
        app._set_size("map", 40)                              # no map on display: all maps
        assert o["height"] == 0.4 and not o.get("map_heights")
        mid = list(app.catalog.maps)[2]
        app.show_map(mid, 1, "manual")
        assert app._size_scope_text().startswith(f"Gilt für: nur {app.catalog.maps[mid].title}")
        app._set_size("map", 55)                              # a map on display: only this one
        assert o["height"] == 0.4 and o["map_heights"][mid] == 0.55 and app._map_height() == 0.55
        app._resize(0.05)                                     # hotkeys: the same map
        assert o["map_heights"][mid] == 0.6
        app._unload_test_map()
        app.toggle_edit()                                     # the test map: all maps again
        assert app._test_map and app._own_size_map() is None
        app._set_size("map", 30)
        assert o["height"] == 0.3 and len(o["map_heights"]) == 1
        app.toggle_edit()
        # 1.57.161 (user: "bei 1920 … die Grösse speichern und auf allen Maps anwenden"): one size for every map
        app.show_map(mid, 1, "manual")
        assert app._map_height() == 0.6
        app.same_size_var.set(True)
        app._overlay_flags_changed()
        assert o["same_size"] and app._own_size_map() is None and app._map_height() == 0.3
        assert app._size_scope_text().startswith("Gilt für: alle Maps ·")
        app._resize(0.05)                                     # hotkeys with a map on display: all maps now
        assert o["height"] == 0.35 and o["map_heights"][mid] == 0.6 and app._map_height() == 0.35
        app.same_size_var.set(False)
        app._overlay_flags_changed()
        assert app._map_height() == 0.6                       # the map's own size rested, it is not gone
    finally:
        app.quit()


def test_position_sliders_only_for_an_own_position_and_folded_cards_are_gone(app_root):
    """1.66.3 (user: "GUI user friendly"): the sliders "Horizontal/Vertikal" stood there at 1 % with "automatisch";
    the cards under "Mehr" showed as empty headings while folded (the fold is gone since 1.8.90)."""
    from fogscout import uimodel as ui
    from fogscout.app import App, anchor_label
    from fogscout.app_qt import ui_shown, ui_state
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        x, y = (app._qt_reg[k] for k in ("ov.posx", "ov.posy"))
        app.anchor_var.set(anchor_label("auto"))
        app._anchor_changed()
        assert not ui_shown(x) and not ui_shown(y) and "„Anordnen“" in app.pos_hint_var.get()
        app.anchor_var.set(anchor_label("custom"))
        app._anchor_changed()
        assert ui_shown(x) and ui_shown(y)
        rows = [w.master for w in (x, y)]                     # back in their place: above the buttons
        kids = [k for k in rows[0].master.winfo_children() if k.winfo_manager()]
        assert kids.index(rows[1]) == kids.index(rows[0]) + 1 and kids.index(app.edit_btn.master) > kids.index(rows[1])
        app.anchor_var.set(anchor_label("top-left"))
        app._anchor_changed()
        assert not ui_shown(x)
        app._overlay_dragged(500, 300)                        # dragged in the game: own position, sliders there
        assert ui_shown(x) and app.settings["overlay"]["anchor"] == "custom"
        card = app._qt_reg["st.more.backup"]                 # 1.8.90: no fold any more – always there (tab Allgemein)
        assert isinstance(card, ui.LabelFrame) and ui_state(card)["visible"]
    finally:
        app.quit()


_KEEP = []


def test_a_card_is_hidden_with_its_frame():
    """The window hides a card whose model frame is folded away (its title says so) and shows it again."""
    pytest.importorskip("PySide6")
    from fogscout import qt_window
    qt_window.application()
    page = qt_window.FormPage(lambda *a: None, "T", (("card", "c1", (("hint", "h"),)),))
    _KEEP.append(page)                         # a page without a parent freed by Python mid-run crashes Qt later
    kind, head, extra = page.controls["c1"]
    card = head.parentWidget()
    qt_window.show_control(kind, head, extra, {"visible": False, "text": "Karte"})
    assert card.isHidden()
    qt_window.show_control(kind, head, extra, {"visible": True, "text": "Karte"})
    assert not card.isHidden()


def test_a_slider_rows_labels_are_not_drawn_twice():
    """1.2.15 (Erkennung → Erweitert showed "Scans/Sek. Scans/Sek." and the value twice): the name and value
    labels of App._slider belong to the slider control – ui_layout leaves them out."""
    from fogscout import uimodel as ui
    from fogscout.app_qt import ui_layout
    root = ui.Frame(None)
    row = ui.Frame(root)
    row.pack(fill="x")
    name = ui.Label(row, text="Scans/Sek.")
    name.pack(side="left")
    val = ui.Label(row, text="5")
    val.pack(side="right")
    name._dbdms_slider_part = val._dbdms_slider_part = True
    ui.Scale(row, from_=2, to=10, variable=ui.DoubleVar(value=5)).pack(side="left", fill="x", expand=True)
    node = ui_layout(root, {})
    kinds = [c["kind"] for c in node["children"][0]["children"]]
    assert kinds == ["slider"]


def test_the_clips_sub_tab_lists_filters_and_deletes_the_programs_clips(app_root):
    """1.8.13 (user: clips list, "filtern nach Killer/Survivor"): the sub-tab "Clips" of the recordings tab –
    the program's clips with their round, filters for role / killer / kind, a right-click menu, deleting through
    the recorder; a clip the editor saves joins the list with the recording's round."""
    import json
    from fogscout import filekey, obsrec
    from fogscout.app import App
    folder = app_root / "rec"
    cdir = folder / obsrec.CLIPS_DIR
    cdir.mkdir(parents=True)
    t1 = time.time() - 3600
    (folder / "one.mkv").write_bytes(b"\0" * 2048)
    obsrec.save_index(str(folder), [obsrec.Recording(t=t1, file="one.mkv", label="Coal Tower", role="killer",
                                                     killer="Nurse", end=t1 + 600, size=2048)])
    (cdir / "nurse.mp4").write_bytes(b"x" * 4096)
    (cdir / "2026-10-18 20-05 Gas Heaven – Survivor (Sofort-Clip).mp4").write_bytes(b"x")
    (cdir / "holiday.mp4").write_bytes(b"x")                                        # not ours
    obsrec.save_clips(str(cdir), [obsrec.Clip(file="nurse.mp4", t=time.time() - 60, kind="clip", source=t1,
                                              label="Coal Tower", role="killer", killer="Nurse", seconds=28.0)])
    (app_root / "settings.json").write_text(json.dumps({"rec_on": True, "rec_folder": str(folder),
                                                        "welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    shown = []
    app.qt.popup_menu = lambda items, pos: shown.append(items)
    try:
        assert [app.rec_nb.tab(i, "text") for i in app.rec_nb.tabs()] == ["Runden", "Clips", "Screenshots",   # 1.12: + Screenshots
                                                                           "Szenen"]                          # 1.57.177
        app._rec_render()
        t = app.clip_table

        def rows():
            return [t.item(i, "values") for i in t.get_children()]
        assert [(r[1], r[2], r[3], r[4]) for r in rows()] == [("Sprithimmel", "Survivor", "Sofort-Clip", "–"),
                                                               ("Kohlelager", "Krankenschwester", "Clip", "00:28")]
        assert "holiday.mp4" not in [r[6] for r in rows()] and "2 von 2 Clips" in app.clip_summary_var.get()
        assert [lbl for _k, lbl in app._clip_killers] == ["Alle Killer", "Krankenschwester"]
        app.clip_role_var.set("Survivor")
        app._clips_render()
        assert [r[1] for r in rows()] == ["Sprithimmel"] and "1 von 2 Clips" in app.clip_summary_var.get()
        app.clip_role_var.set("Alle Rollen")
        app.clip_killer_var.set("Krankenschwester")
        app._clips_render()
        assert [r[1] for r in rows()] == ["Kohlelager"]
        app.clip_killer_var.set("Alle Killer")
        app.clip_kind_var.set("Sofort-Clips (F8)")
        app._clips_render()
        assert [r[1] for r in rows()] == ["Sprithimmel"]
        app.clip_kind_var.set("Alle Arten")
        app._clips_render()
        assert app.clip_delete_btn.cget("state") == "disabled"
        t.selection_set("nurse.mp4")
        t.event_generate("<<TreeviewSelect>>")
        assert app.clip_delete_btn.cget("state") == "normal"
        ui_act = __import__("fogscout.app_qt", fromlist=["ui_act"]).ui_act
        ui_act(t, ("menu", (1, 2)))
        assert [i[0] for i in shown[-1] if i] == ["play", "edit", "explorer", "copy", "round", "youtube", "delete"]
        app._confirmed = True
        app._menu_act("delete")                                # → recorder thread
        deadline = time.time() + 5
        # 1.38.25: the recorder deletes the file first and writes the index after – wait for both (CI saw the
        # file gone and the index still with the clip)
        while time.time() < deadline and ((cdir / "nurse.mp4").exists() or obsrec.load_clips(str(cdir))):
            time.sleep(0.05)
        assert not (cdir / "nurse.mp4").exists() and (cdir / "holiday.mp4").exists()
        assert obsrec.load_clips(str(cdir)) == []

        class Win:                                             # what the editor reports after saving
            saved_seconds = {str(cdir / "cut.mp4"): 14.2}
            saved_mix = {}
            saved_shared = {}
            saved_key = {}
        (cdir / "cut.mp4").write_bytes(b"x" * 10)
        Win.saved_key[str(cdir / "cut.mp4")] = filekey.of_clip(str(cdir / "cut.mp4"), filekey.clip_place(str(cdir / "cut.mp4")))
        app._clip_saved(obsrec.load_index(str(folder))[0], str(cdir / "cut.mp4"), Win())
        deadline = time.time() + 5
        while time.time() < deadline and not obsrec.load_clips(str(cdir)):
            time.sleep(0.05)
        [c] = obsrec.load_clips(str(cdir))
        assert (c.file, c.kind, c.source, c.role, c.killer, c.seconds) == ("cut.mp4", "clip", t1, "killer", "Nurse",
                                                                           14.2)
    finally:
        app.quit()


def test_the_recordings_tab_lists_the_index_and_acts_on_the_marked_row(app_root):
    """1.5: the tab shows the OBS recording index with filters; play / Explorer / keep / delete work on the marked
    row through the recorder thread; the summary names room and folder."""
    import json
    from fogscout import obsrec
    from fogscout.app import App
    folder = app_root / "rec"
    folder.mkdir()
    for name in ("one.mkv", "two.mkv"):
        (folder / name).write_bytes(b"\0" * 2048)
    t1, t2 = time.time() - 3600, time.time() - 60
    obsrec.save_index(str(folder), [
        obsrec.Recording(t=t1, file="one.mkv", label="Coal Tower", role="killer", killer="Nurse", end=t1 + 600,
                         size=2048, marks=[12.0, 100.5]),
        obsrec.Recording(t=t2, file="two.mkv", label="Gas Heaven", role="survivor", end=t2 + 50, size=2048,
                         farming=True)])
    (app_root / "settings.json").write_text(json.dumps({"rec_on": True, "rec_folder": str(folder), "rounds_view": "list",
                                                        "welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._rec_render()
        t = app.rec_table
        rows = [t.item(i, "values") for i in t.get_children()]                          # 1.11.5: farming counts
        assert [r[1] for r in rows] == ["Sprithimmel", "Kohlelager"]                     # newest first
        assert rows[1][2] == "Krankenschwester" and rows[1][4] == "10:00" and rows[1][6] == "⚑2" and rows[0][2].endswith("Farming")
        assert rows[0][5] == "2 KB"                                                        # size column
        assert "2 Aufnahmen" in app.rec_summary_var.get() and str(folder) in app.rec_folder_btn._dbdms_tip()
        assert app.rec_play_btn.cget("state") == "disabled"
        assert not app.rec_sel_row.winfo_manager() and app.rec_sel_hint.winfo_manager()   # 1.11.14: hint, no buttons
        t.selection_set(repr(t1))
        t.event_generate("<<TreeviewSelect>>")
        assert app.rec_play_btn.cget("state") == "normal" and "00:12" in app.rec_marks_var.get()
        assert app.rec_sel_row.winfo_manager() and not app.rec_sel_hint.winfo_manager()
        assert [lbl for _m, lbl in app._rec_maps] == ["Alle Maps", "Kohlelager", "Sprithimmel"]
        app.rec_map_var.set("Kohlelager")
        app._rec_render(force=True)
        assert [t.item(i, "values")[1] for i in t.get_children()] == ["Kohlelager"]
        app.rec_map_var.set("Alle Maps")
        app.rec_role_var.set("Survivor")
        app._rec_render(force=True)
        assert [t.item(i, "values")[1] for i in t.get_children()] == ["Sprithimmel"]
        app.rec_role_var.set("Alle Rollen")
        app.nb.select(app.tab_recordings)                                          # on display: it follows at once
        app._farming_vars[0].set(True)                                             # "Farming ausblenden"
        app._farming_switch(app._farming_vars[0])
        assert [t.item(i, "values")[1] for i in t.get_children()] == ["Kohlelager"]
        app.nb.select(app.tab_stats)                                               # 1.57.111: not on display – the
        app._farming_vars[0].set(False)                                            # drive is left alone until it is
        app._farming_switch(app._farming_vars[0])
        assert app._rec_dirty and [t.item(i, "values")[1] for i in t.get_children()] == ["Kohlelager"]
        app.nb.select(app.tab_recordings)
        assert [t.item(i, "values")[1] for i in t.get_children()] == ["Sprithimmel", "Kohlelager"]
        t.selection_set(repr(t1))
        app._rec_keep()                                        # → recorder thread → "changed" event
        deadline = time.time() + 5
        while time.time() < deadline and not obsrec.load_index(str(folder))[0].keep:
            time.sleep(0.05)
        assert obsrec.load_index(str(folder))[0].keep
        app._rec_render()
        t.selection_set(repr(t1))
        app._rec_buttons()
        assert t.item(repr(t1), "values")[6].startswith("★") and app.rec_keep_btn.cget("text") == "Nicht mehr behalten"   # 1.12.2
        app._confirmed = True                                  # the question bar answered with OK
        app._rec_delete()
        deadline = time.time() + 5
        while time.time() < deadline and ((folder / "one.mkv").exists()   # the file goes first, the index after it
                                          or [r.file for r in obsrec.load_index(str(folder))] != ["two.mkv"]):
            time.sleep(0.05)
        assert not (folder / "one.mkv").exists() and [r.file for r in obsrec.load_index(str(folder))] == ["two.mkv"]
        assert (folder / "two.mkv").exists()
    finally:
        app.quit()


def test_farming_rounds_have_a_tab_of_their_own_whatever_the_role_filter(app_root):
    """1.8.64 (user: "ich finde es bei letzten Runden nicht" → "wir haben so viele Kategorien, warum keine für
    Farming"): the tab "Farming" lists the farming rounds with tiles, whatever the role filter; the other filters
    (map) still apply. 1.11.5 (user: "die Filterung von Farming find ich kacke"): "Alle Rollen" has the farming
    rounds in "Letzte Runden" too – the box "Farming ausblenden" (setting hide_farming) takes them out."""
    from fogscout import history
    from fogscout.app import App
    t1, t2, t3 = time.time() - 7200, time.time() - 3600, time.time() - 1800
    path = str(app_root / "rounds.jsonl")
    history.append(path, history.Round(t=t1, seconds=600, map_id="coal", map="Coal Tower", role="killer",
                                       killer="The Nurse", farming=True))
    history.append(path, history.Round(t=t2, seconds=500, map_id="mine", map="Ormond Lake Mine", role="survivor",
                                       farming=True))
    history.append(path, history.Round(t=t3, seconds=700, map_id="coal", map="Coal Tower", role="killer"))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_select(str(app.stats_last.master.master))
        app._stats_render()
        assert list(app.stats_last.get_children()) == [repr(t3), repr(t2), repr(t1)]   # 1.11.5: all of them
        assert len(app._farming_vars) == 2      # statistics, scenes (1.57.177); the recordings and the clips have it under „Mehr“
        assert not any(v.get() for v in app._farming_vars)
        app._farming_vars[0].set(True)
        app._farming_switch(app._farming_vars[0])
        assert app.settings.get("hide_farming") is True and all(v.get() for v in app._farming_vars)
        assert list(app.stats_last.get_children()) == [repr(t3)]      # hidden: the normal round only
        farm_tab = app.stats_farm.master.master
        assert app._stats_parts[str(farm_tab)][0] == "Farming"
        app._stats_select(str(farm_tab))
        app._stats_render()
        assert list(app.stats_farm.get_children()) == [repr(t2), repr(t1)]   # newest first
        row = app.stats_farm.item(repr(t1), "values")
        assert row[1] == "Kohlelager" and "Krankenschwester" in row[4] and row[5] == "–"   # no official match: no BP
        # 1.8.85 (user: "Wartezeit, wenn's instant ist, kann man das hinschreiben"): a farming round without a
        # measured search time filled its lobby at once; a normal round without one stays unknown
        assert row[3] == "sofort" and row[6] == "–"
        assert app._wait_text(history.Round(0, 1, "coal", "Coal Tower", wait=12.0, farming=True)) == "00:12"
        assert app._wait_text(history.Round(0, 1, "coal", "Coal Tower", farming=True, custom=True)) == "–"
        assert app._wait_text(history.Round(0, 1, "coal", "Coal Tower")) == "–"
        tiles = {x.title: x for x in app.stats_farm_tiles.data}
        assert tiles["Farming-Runden"].value == "2" and "1 als Killer · 1 als Survivor" in tiles["Farming-Runden"].sub
        app.stats_map_var.set("Kohlelager")
        app._stats_render()
        assert list(app.stats_farm.get_children()) == [repr(t1)]
        app.stats_map_var.set("Mine am Ormond-See")
        app.stats_role_var.set("Killer")
        app._stats_render()
        assert list(app.stats_farm.get_children()) == [repr(t2)]       # the role filter does not hide them here
    finally:
        app.quit()


def test_several_rounds_can_be_marked_as_farming_at_once_and_the_recordings_follow(app_root):
    """1.5.4 (user: "mehrere Zeilen markieren und als Farming markieren", "in der Statistik markiert, bei den
    Aufnahmen nicht"): Ctrl-selection in "Letzte Runden", one click sets every marked round; the recorder moves
    the matching recordings into "Farming"."""
    import json
    from fogscout import history, obsrec
    from fogscout.app import App
    folder = app_root / "rec"
    folder.mkdir()
    t1, t2 = time.time() - 7200, time.time() - 3600
    for t, name in ((t1, "one.mkv"), (t2, "two.mkv")):
        (folder / name).write_bytes(b"\0" * 16)
        history.append(str(app_root / "rounds.jsonl"), history.Round(t=t, seconds=600, map_id="coal", map="Coal Tower",
                                                                     role="killer", killer="The Nurse"))
    obsrec.save_index(str(folder), [obsrec.Recording(t=t1, file="one.mkv", label="Coal Tower"),
                                    obsrec.Recording(t=t2, file="two.mkv", label="Coal Tower")])
    (app_root / "settings.json").write_text(json.dumps({"rec_on": True, "rec_folder": str(folder),
                                                        "welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        t = app.stats_last
        app._stats_select(str(t.master.master))               # the sub-tab "Letzte Runden" (only it is drawn)
        app._stats_render()
        assert str(t.cget("selectmode")) == "extended" and len(t.get_children()) == 2
        t.selection_set(repr(t1), repr(t2))
        t.event_generate("<<TreeviewSelect>>")
        assert app.stats_delete_btn.cget("state") == "normal"
        _uploads_known(app)
        app._stats_toggle_farming()
        rounds = history.load(str(app_root / "rounds.jsonl"))
        assert all(r.farming for r in rounds)
        deadline = time.time() + 5
        while time.time() < deadline and not all(x.farming for x in obsrec.load_index(str(folder))):
            time.sleep(0.05)
        recs = obsrec.load_index(str(folder))
        assert all(x.farming and x.file.startswith("Farming/") for x in recs)
        assert sorted(os.listdir(folder / "Farming")) == ["one.mkv", "two.mkv"]
        # 1.11.5: farming rounds stay listed (the box "Farming ausblenden" is off); the next click turns both back
        assert len(t.get_children()) == 2
        t.selection_set(repr(t1), repr(t2))
        app._stats_toggle_farming()
        assert not any(r.farming for r in history.load(str(app_root / "rounds.jsonl")))
        deadline = time.time() + 5
        while time.time() < deadline and any(x.farming for x in obsrec.load_index(str(folder))):
            time.sleep(0.05)
        assert sorted(os.listdir(folder)) == ["Farming", obsrec.INDEX, "one.mkv", "two.mkv"]
        app._stats_render()
        t.selection_set(repr(t1), repr(t2))
        app._stats_set_role("survivor")
        assert all(r.role == "survivor" for r in history.load(str(app_root / "rounds.jsonl")))
        assert set(t.selection()) == {repr(t1), repr(t2)}          # both stay marked after the re-render
    finally:
        app.quit()


def test_the_match_start_and_f8_reach_the_recorder(app_root):
    """1.6: the worker's match_start event starts the early recording (with the found lobby's role and farming),
    F8 asks for an instant clip even without a running recording; the new boxes are saved."""
    import json
    from fogscout.app import App
    from fogscout.lobby import Found
    from fogscout.worker import Event
    (app_root / "settings.json").write_text(json.dumps({"rec_on": True, "welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    calls = []
    app.recorder.start_early = lambda **m: calls.append(("early", m))
    app.recorder.instant_clip = lambda **m: calls.append(("clip", m))
    app.recorder.apply_audio = lambda: calls.append(("audio", {}))
    try:
        app._queue = {"state": "lobby", "found": Found(time.time(), 12.0, "survivor", crossplay_off=True)}
        lobby = {"role": "survivor", "killer": "", "farming": True}
        app._dispatch(Event("match_loading", {"t": 100.0}))                       # FSC-0102: from the loading screen on
        assert calls.pop() == ("early", {"t": 100.0, **lobby}) and app._scene_state(time.time()) == "match"
        app.recorder.stop_early = lambda: calls.append(("off", {}))
        app._dispatch(Event("match_back", {"t": 110.0}))
        assert calls.pop() == ("off", {}) and app._scene_state(time.time()) == "lobby"
        app._dispatch(Event("match_start", {"t": 123.0}))
        assert calls[0] == ("early", {"t": 123.0, **lobby, "spawn": True})
        assert app.toast.clear_of == app._note_clear_of      # a note never stands over the lobby's button
        toasts = []
        app.toast.show = lambda title, text, seconds=8.0: toasts.append((title, text, seconds))
        app._hist = {"t": 99.0, "map": "Coal Tower", "map_id": "coal", "role": "killer", "killer": "Nurse",
                     "farming": False}
        app.mark_clip()
        assert calls[1] == ("clip", {"label": "Coal Tower", "role": "killer", "killer": "Nurse", "map_id": "coal",
                                     "farming": False, "source": 99.0})
        # 1.8.13 (user: "eine kleine Benachrichtigung, wenn ich mit F8 einen Clip mache"): right away and after
        assert toasts == [("Clip wird gespeichert …", "Die letzten 30 s aus dem Puffer von OBS", 6)]
        app._rec_event("clip", {"ok": True, "file": "x.mp4", "seconds": 30})
        app._rec_event("clip", {"ok": False, "why": "Wiederholungspuffer in OBS läuft nicht"})
        assert toasts[1:] == [("Clip gespeichert ✓", "30 s · im Tab Aufnahmen → Clips", 3),
                              ("Kein Clip", "Wiederholungspuffer in OBS läuft nicht", 5)]
        app.rec_clip_notify_var.set(False)
        app._rec_setting()
        app.mark_clip()
        app._rec_event("clip", {"ok": True, "file": "y.mp4", "seconds": 30})
        assert len(toasts) == 3 and app.settings.get("rec_clip_notify") is False
        app._hist = None
        app.rec_audio_vars["mic"].set(True)
        app._rec_audio_changed()
        assert calls[-1][0] == "audio" and app.settings.get("rec_audio_mic") is True
        assert app._rec_cfg().audio_mic and app._rec_cfg().early and app._rec_cfg().clip_s == 30
        app.rec_early_var.set(False)
        app._rec_setting()
        app._dispatch(Event("match_loading", {"t": 190.0}))
        app._dispatch(Event("match_start", {"t": 200.0}))
        assert len([c for c in calls if c[0] == "early"]) == 1
    finally:
        app.quit()


def test_the_statistics_say_once_what_the_stats_page_would_add_instead_of_tiles_of_nothing(app_root):
    """1.24.2 (phase 2 audit: four of eight tiles said "–" without match data): the dashboard leaves those tiles out,
    one line says why – with "Match-Daten einrichten …" while never set up, without it once set up – and a round
    linked to a match brings the tiles back; a round not counted is a yellow note (Note), no ⚠ in front."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    t0 = time.time() - 3 * 3600
    path = str(app_root / history.FILE)
    history.append(path, history.Round(t=t0, seconds=600, map_id="coal-tower", map="Coal Tower", role="killer",
                                       killer="The Oni"))
    history.append_lost(path, t0 + 900, "The Game", "next banner")
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        titles = [t.title for t in app.stats_dash.data.tiles]
        assert "Ø Kills" not in titles and "Entkommen" not in titles and "Ø Bloodpoints" not in titles
        assert titles[0] == "Runden" and "Ø Rundendauer" in titles
        assert app.stats_data_row.winfo_manager() and app.stats_data_btn.winfo_manager()
        assert app.stats_data_var.get().startswith("Kills, Entkommen und Bloodpoints kommen von der Stats-Seite")
        assert app.stats_data_btn._dbdms_tip()
        assert app.stats_lost_var.get().startswith("Nicht gezählt: 1 × Rundenende") and "⚠" not in app.stats_lost_var.get()
        assert app.stats_lost_label.winfo_manager() and app.stats_lost_label.cget("style") == "Note.TLabel"
        assert not app.stats_saved_label.winfo_manager()
        with open(app_root / official.FILE, "a", encoding="utf-8") as f:        # set up, the round not linked
            f.write(json.dumps({"t": t0 - 5 * 3600, "map": "The Game", "role": "killer", "character": "The Oni",
                                "seconds": 600, "bp": 20000}) + "\n")
        app._stats_render()
        assert app.stats_data_row.winfo_manager() and not app.stats_data_btn.winfo_manager()
        assert app.stats_data_var.get().startswith("In dieser Auswahl ist keine Runde einem Match")
        with open(app_root / official.FILE, "a", encoding="utf-8") as f:        # now the round has its match
            f.write(json.dumps({"t": t0 - 38, "map": "Coal Tower", "role": "killer", "character": "The Oni",
                                "seconds": 600, "bp": 30000}) + "\n")
        app._stats_render()
        assert not app.stats_data_row.winfo_manager()
        assert "Ø Bloodpoints" in [t.title for t in app.stats_dash.data.tiles]
    finally:
        app.quit()


def test_linked_custom_games_are_not_called_unlinked(app_root):
    """1.24.5 (review): the line "keine Runde … zugeordnet" called a selection of linked custom games unlinked;
    1.24.6 (second review): hiding the line left the missing tiles unexplained – the tiles come from the pairs (no
    custom games unless the role filter is "Custom Games"), so linked custom games get their own sentence."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    t0 = time.time() - 3 * 3600
    history.append(str(app_root / history.FILE), history.Round(t=t0, seconds=600, map_id="coal-tower",
                                                               map="Coal Tower", role="survivor", custom=True))
    with open(app_root / official.FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": t0 - 38, "map": "Coal Tower", "custom": True, "role": "survivor", "seconds": 600,
                            "status": "ESCAPED"}) + "\n")
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        c = app._stats_ctx
        assert c.rounds and not c.pairs and any(id(r) in c.off for r in c.rounds)   # linked, no kill pair
        assert app.stats_data_row.winfo_manager() and not app.stats_data_btn.winfo_manager()
        assert "ohne Custom Games" in app.stats_data_var.get()
        assert "Entkommen" not in [t.title for t in app.stats_dash.data.tiles]
    finally:
        app.quit()


def test_custom_rounds_that_were_public_matches_are_offered_as_farming(app_root):
    """1.6.1: rounds saved as custom games, which the stats page lists as public matches (instant lobbies with
    cross-play off before 1.5.5), are shown with a button: all become farming rounds (custom dropped); "Ignorieren"
    hides them for good."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    t0 = time.time() - 3 * 3600
    for i, (custom, page_custom) in enumerate([(True, False), (True, True), (False, False), (True, False)]):
        history.append(str(app_root / history.FILE), history.Round(t=t0 + i * 900, seconds=600, map_id="coal-tower",
                                                                   map="Coal Tower", role="survivor", custom=custom))
        with open(app_root / official.FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": t0 + i * 900 - 38, "map": "Coal Tower", "custom": page_custom,
                                "role": "survivor", "seconds": 600, "status": "ESCAPED"}) + "\n")
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    moved = []
    app.recorder.set_farming = lambda t, on: moved.append((t, on))
    try:
        assert [r.t for r in app._stats_farm_candidates()] == [t0, t0 + 2700]
        app._stats_render()
        text = app.stats_farm_var.get()                       # 1.8.88: the hint names the reason
        assert "2 Runden sehen nach Farming aus: 2 als Custom Game gespeichert" in text and "kurze" not in text
        assert app.stats_farm_row.winfo_manager()
        app._confirmed = True
        app._stats_farm_found()
        saved = {r.t: r for r in history.load(str(app_root / history.FILE))}
        assert saved[t0].farming and not saved[t0].custom and saved[t0 + 900].custom and not saved[t0 + 900].farming
        assert sorted(moved) == [(t0, True), (t0 + 2700, True)] and not app._stats_farm_candidates()
        assert not app.stats_farm_row.winfo_manager()
        r = history.load(str(app_root / history.FILE))                          # a third one appears later
        r[2].custom = True
        history._rewrite(str(app_root / history.FILE), r, [])
        assert [x.t for x in app._stats_farm_candidates()] == [t0 + 1800]
        app._stats_farm_ignore()
        assert not app._stats_farm_candidates() and app.settings.get("farming_ignored") == [repr(t0 + 1800)]
    finally:
        app.quit()


def test_a_round_with_every_score_category_full_is_offered_as_farming_with_its_reason(app_root):
    """1.57.144: a match of the stats page with all four score categories full is offered as farming – with its own
    reason in the hint and in its row, nothing marked by itself; a round already marked is not offered again."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    t0 = time.time() - 7200
    cats = ["DBD_CamperScoreCat_Objectives", "DBD_CamperScoreCat_Survival", "DBD_CamperScoreCat_Altruism",
            "DBD_CamperScoreCat_Boldness"]
    ms = []
    for i, (points, farming) in enumerate([(10000, False), (9000, False), (10000, True)]):
        history.append(str(app_root / history.FILE), history.Round(t0 + i * 1200, 480, "coal", "Coal Tower",
                                                                   role="survivor", farming=farming))
        ms.append(official.Match(t=t0 + i * 1200 - 38, map="Coal Tower", role="survivor", seconds=480,
                                 status="Escaped", score={c: points for c in cats},
                                 opp=[official.Player(role="killer", character="Nurse" + str(i))]))
    official.merge(str(app_root / official.FILE), ms)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        found = app._stats_farm_candidates()
        assert [r.t for r in found] == [t0]
        assert [r.farming for r in app._joined().rounds] == [False, False, True]   # a suggestion, no verdict
        assert app._stats_farm_reasons(found) == "1 mit allen vier Punktekategorien voll"
        assert app._stats_farm_why(found[0]) == "alle vier Punktekategorien voll"
    finally:
        app.quit()


def test_short_rounds_against_the_same_killer_are_offered_as_farming_and_the_overview_asks(app_root):
    """1.8.88 (user: farming rounds the lobby look missed had to be marked by hand): three short rounds in a row
    against the same killer (stats page) are offered with their reason – on the statistics' overview and as the
    tile "Farming?" of the overview page, whose button opens that overview; one answer marks them all, nothing
    is marked by itself."""
    import json
    from fogscout import history, official, overview
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    t0 = time.time() - 7200
    ms = []
    for i, (seconds, killer) in enumerate([(120, "Slasher"), (120, "Slasher"), (150, "Slasher"), (600, "Nurse")]):
        history.append(str(app_root / history.FILE), history.Round(t0 + i * 300, seconds, "coal", "Coal Tower",
                                                                   role="survivor"))
        ms.append(official.Match(t=t0 + i * 300 - 38, map="Coal Tower", role="survivor", seconds=seconds,
                                 status="Escaped", opp=[official.Player(role="killer", character=killer)]))
    official.merge(str(app_root / official.FILE), ms)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    moved = []
    app.recorder.set_farming = lambda t, on: moved.append((t, on))
    try:
        assert [r.t for r in app._stats_farm_candidates()] == [t0, t0 + 300, t0 + 600]
        assert [r.farming for r in app._joined().rounds] == [False] * 4           # a suggestion, no verdict
        app._stats_render()
        text = app.stats_farm_var.get()
        assert text.startswith("3 Runden sehen nach Farming aus: 3 kurze Runden (bis 4 min) hintereinander gegen "
                               "denselben Charakter. Zuletzt: Kohlelager")
        assert app.stats_farm_row.winfo_manager()
        facts, _note = overview.today(app, time.time())
        ask = [f for f in facts if f.title == "Farming?"]
        assert ask and ask[0].value == "3" and (ask[0].action, ask[0].action_label) == ("farm_suggest",
                                                                                           "Farming prüfen …")
        app._qt_event("farm_suggest")
        assert app.qt.current_key() == "stats" and app._stats_current_title() == "Übersicht"
        app._confirmed = True
        app._stats_farm_found()
        saved = {r.t: r for r in history.load(str(app_root / history.FILE))}
        assert [saved[t0 + i * 300].farming for i in range(4)] == [True, True, True, False]
        assert sorted(moved) == [(t0, True), (t0 + 300, True), (t0 + 600, True)]
        assert not app._stats_farm_candidates() and not [f for f in overview.today(app, time.time())[0]
                                                        if f.title == "Farming?"]
    finally:
        app.quit()


def test_the_visible_elements_go_to_obs_as_one_picture_over_the_dbd_window(app_root):
    """1.8.89 (user: "nur das DBD-Fenster aufnehmen und das Overlay im Spiel"): with recordings, the window capture
    and the tick on, every shown element (its picture at the worker's rect) goes to the writer as one picture; the
    recorder gets the picture's box relative to the DBD window; tick off → one transparent picture, no box."""
    import json
    from types import SimpleNamespace
    from PIL import Image
    from fogscout import obsoverlay
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "rec_on": True, "rec_window": True,
                                                        "rec_overlay": True, "rec_voices_told": True}),   # 1.57.216: the
                                            encoding="utf-8")                # note on voices is not what is looked at
    app = App(str(app_root), simulate=str(app_root / "sim"))
    boxes = []
    try:
        app.recorder.set_overlay = boxes.append
        app.game = SimpleNamespace(minimized=False, width=3440, rect=(100, 0, 3440, 1440))
        app._game_rect = lambda: (100, 0, 3440, 1440)
        card = Image.new("RGBA", (400, 900), (255, 0, 0, 255))
        app.overlay._shown, app.overlay.picture = True, lambda: card
        app.worker.overlay_rect = (120, 300, 400, 900)
        hud_pic = Image.new("RGBA", (300, 200), (0, 0, 255, 255))
        app.hud = SimpleNamespace(shown=True, opacity=0.5, fade=1.0, picture=lambda: hud_pic,
                                  destroy=lambda: None, hide=lambda: None)
        app.worker.hud_rect = (3100, 10, 300, 200)
        app.today_win = SimpleNamespace(shown=False, picture=lambda: card,        # hidden: not in the picture
                                        destroy=lambda: None, hide=lambda: None)
        app.worker.today_rect = None
        app._overlay_feed()
        w = app._overlay_writer
        end = time.time() + 5
        while w.writes < 1 and time.time() < end:
            time.sleep(0.02)
        assert boxes == [(20, 10, 3280, 1190)] and not w.last_error            # relative to the window at x=100
        with Image.open(obsoverlay.path(str(app_root))) as img:
            assert img.size == (3280, 1190) and img.getpixel((0, 290)) == (255, 0, 0, 217)   # opacity 0.85 baked in
            assert img.getpixel((3279, 0))[3] == 128                             # the HUD's 0.5 as well
        app._overlay_feed()                                                      # nothing changed: no new picture
        time.sleep(0.1)
        assert w.writes == 1
        hud_box = app._qt_reg["st.more.rec_ov_hud"]                              # 1.57.178: one element out of it
        assert not hud_box.instate(["disabled"]) and not app.rec_ov_vars["loadouts"].get()
        app.rec_ov_vars["hud"].set(False)
        app._rec_overlay_parts_changed()
        assert set(app.settings.get("rec_overlay_off")) == {"hud", "loadouts"}
        app._overlay_feed()
        end = time.time() + 5
        while w.writes < 2 and time.time() < end:
            time.sleep(0.02)
        assert boxes[-1] == (20, 300, 400, 900)
        app.rec_overlay_var.set(False)                                           # the tick off, as the user does
        app._rec_setting()
        app._overlay_feed()
        end = time.time() + 5
        while w.writes < 3 and time.time() < end:
            time.sleep(0.02)
        assert boxes[-1] is None and hud_box.instate(["disabled"])
        assert app._rec_cfg().overlay is False and app._rec_cfg().overlay_file == obsoverlay.path(str(app_root))
    finally:
        app.quit()


def test_the_export_dialog_filters_rounds_and_writes_csv_or_a_text_list(app_root):
    """1.8.91 (user: "ein Fenster, wo ich alles auswählen kann, Killer, Zeit etc."): Statistik → "Exportieren …"
    opens the dialog with the statistics' filters preset; presets fill Von/Bis, typing there makes the range a
    custom one, columns and format are remembered, the list goes to the clipboard or into a file."""
    import json
    from fogscout import history, official, roundexport, tooltip
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    day = history.period_start("day", time.time())
    t_old, t1, t2 = day - 7200, day + 10 * 3600, day + 11 * 3600          # yesterday evening, today 10:00, 11:00
    for t, kw in ((t_old, {"role": "killer", "killer": "The Trapper"}), (t1, {"role": "killer", "killer": "The Nurse"}),
                  (t2, {"role": "survivor", "farming": True})):
        history.append(str(app_root / history.FILE), history.Round(t, 600, "coal", "Coal Tower", **kw))
    official.merge(str(app_root / official.FILE), [official.Match(t=t1 - 38, map="Coal Tower", role="killer", bp=25000,
                                                                  opp=[official.Player(role="survivor", character="Meg Thomas",
                                                                                       status="Sacrificed")])])
    app = App(str(app_root), simulate=str(app_root / "sim"))
    copied = []
    app.root.clipboard_set = copied.append
    try:
        app._stats_render()
        app._export_open()
        assert app._export_dlg.winfo_exists() and str(app._export_dlg) in app._qt_dialogs
        assert tooltip.missing(app.ui_root) == []                           # every button/box of the dialog has a tip
        assert app.export_preset_var.get() == "Gesamter Zeitraum" or app.export_preset_var.get() == "Alles"
        assert app.export_count_var.get() == "3 Runden, 8 Spalten"
        app.export_preset_var.set("Heute")
        app._export_preset_changed()
        assert app.export_from_var.get() == roundexport.fmt_when(day) and app.export_to_var.get() == ""
        assert app.export_count_var.get() == "2 Runden, 8 Spalten"
        for key, var in app.export_col_vars.items():
            var.set(key in ("start", "map", "killer", "kills"))
        app.export_format_var.set("text")
        app._export_refresh()
        assert app.settings.get("export_columns") == ["start", "map", "killer", "kills"]
        assert app.settings.get("export_format") == "text"
        # the round with match data carries the page's layout ("Coal Tower I", official.correct_maps), as the tables do
        assert app.export_preview_var.get().splitlines() == [roundexport.fmt_when(t1) + " · Kohlelager I · Krankenschwester · 1",
                                                             roundexport.fmt_when(t2) + " · Kohlelager"]
        app._export_copy()
        assert copied[-1].splitlines() == app.export_preview_var.get().splitlines()
        assert app.export_msg_var.get() == "2 Runden in die Zwischenablage kopiert."
        app.export_farming_var.set(False)                                    # the farming round out
        app._export_refresh()
        assert app.export_count_var.get() == "1 Runden, 4 Spalten"
        app.export_farming_var.set(True)
        app.export_from_var.set(time.strftime("%H:%M", time.localtime(t2 - 60)))   # typed: a time alone (today)
        assert app.export_preset_var.get() == "Eigener Zeitraum"
        assert app._export_job is not None                                  # 1.55.5: rows follow when typing pauses
        app._export_typed_done()
        assert app.export_count_var.get() == "1 Runden, 4 Spalten"
        app.export_from_var.set("irgendwann")
        app._export_typed_done()
        assert app.export_count_var.get() == "" and "nicht lesbar" in app.export_msg_var.get()
        app.export_from_var.set("")
        app.export_format_var.set("csv")
        app._export_refresh()
        app._export_save(str(app_root / "out.csv"))
        text = (app_root / "out.csv").read_text(encoding="utf-8-sig").splitlines()
        assert text[0] == "Start;Map;Killer;Kills" and len(text) == 4 and text[2].endswith(";Kohlelager I;Krankenschwester;1")
        assert app.export_msg_var.get().startswith("3 Runden exportiert")
        app._qt_event("dlg_close", str(app._export_dlg))                  # X / Esc of the window
        assert not app._export_dlg.winfo_exists()
        app._export_open()                                                   # remembered: columns and format
        assert [k for k, v in app.export_col_vars.items() if v.get()] == ["start", "map", "killer", "kills"]
        assert app.export_format_var.get() == "csv"
    finally:
        app.quit()


def test_typing_a_time_into_the_export_dialog_refreshes_once_the_typing_pauses(app_root):
    """1.55.5 (review): every key in Von/Bis rebuilt the table (~83 ms at 5000 rounds). Now one refresh
    TYPING_PAUSE_MS after the last key – each key moves the timer; copy/save refresh at once and drop it."""
    import json
    from fogscout import app_export, history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    day = history.period_start("day", time.time())
    history.append(str(app_root / history.FILE), history.Round(day + 3600, 600, "coal", "Coal Tower", role="killer"))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    app.root.clipboard_set = lambda text: None
    try:
        app._stats_render()
        app._export_open()
        refreshed, jobs, cancelled = [], [], []
        real = app._export_refresh
        app._export_refresh = lambda: (refreshed.append(1), real())
        app.root.after = lambda ms, fn: jobs.append((ms, fn)) or len(jobs)
        app.root.after_cancel = cancelled.append
        for text in ("1", "12", "12:", "12:3"):
            app.export_from_var.set(text)
        assert refreshed == [] and [ms for ms, _fn in jobs] == [app_export.TYPING_PAUSE_MS] * 4
        assert cancelled == [1, 2, 3] and app._export_job == 4               # only the last one is still due
        jobs[-1][1]()
        assert refreshed == [1] and app._export_job is None
        app.export_from_var.set("")
        app._export_copy()                                                   # at once, the timer dropped
        assert cancelled[-1] == 5 and app._export_job is None
    finally:
        app.quit()


def test_the_records_tab_draws_and_discord_is_gone(app_root):
    """1.7: the statistics' sub-tab "Rekorde" renders from the same selection as the others. 1.57.186 (Saru:
    "Unser Discord einbau ist irrelevant geworden"): no status in Discord any more, its settings go on load."""
    import json
    from fogscout import history
    from fogscout.app import App
    t0 = time.time() - 3600
    history.append(str(app_root / history.FILE), history.Round(t=t0, seconds=600, map_id="coal-tower",
                                                               map="Coal Tower", role="killer", killer="The Nurse"))
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "discord_on": True,
                                                       "discord_client_id": "42"}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert not {"discord_on", "discord_client_id"} & set(app.settings.data)
        assert not hasattr(app, "presence") and "st.more.discord" not in app._qt_reg
        app._stats_render()
        app._stats_select("Rekorde")
        app._stats_render_tab()
        titles = [t.title for t in app.stats_records.data]
        assert titles[:2] == ["Sieg-Serie (Killer)", "Entkommen-Serie"] and "Längste Runde" in titles
    finally:
        app.quit()


def test_a_redraw_of_the_killer_table_keeps_the_marked_killer_and_the_note_being_typed(app_root):
    """1.55.3 (audit S-2): _stats_part_killers emptied the table before reading the selection – every redraw lost
    the marked killer, and _stats_alias_buttons then cleared the killer note the user was typing."""
    import json
    from fogscout import history
    from fogscout.app import App
    t0 = time.time() - 3600
    history.append(str(app_root / history.FILE), history.Round(t=t0, seconds=600, map_id="coal-tower",
                                                               map="Coal Tower", role="killer", killer="The Nurse"))
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        app._stats_select("Killer")
        app._stats_render_tab()
        t = app.stats_kill
        assert t.get_children() == ("The Nurse",)
        t.selection_set("The Nurse")
        app._stats_alias_buttons()
        app.stats_knote_var.set("bleibt")                      # typing, not saved yet
        app._stats_render()
        app._stats_render_tab()
        assert t.selection() == ("The Nurse",) and app.stats_knote_var.get() == "bleibt"
    finally:
        app.quit()


def test_the_killer_table_shows_each_killers_streak_and_sorts_by_it(app_root):
    """1.57.154 (user: "bei jedem Killer wie weit man gekommen ist mit dem Streak"): the part "Killer" has the best
    and the current streak per killer (own verdicts here – no page data); a click on a heading sorts by it, a second
    one turns the order, a killer without a result ("–") stays last."""
    import json
    from fogscout import history
    from fogscout.app import App
    t0 = time.time() - 30000
    path = str(app_root / history.FILE)
    for i, (killer, verdict) in enumerate((("The Nurse", "W"), ("The Nurse", "L"), ("The Nurse", "W"),
                                           ("The Hag", "W"), ("The Hag", "W"), ("The Hag", "W"),
                                           ("The Nurse", None), ("The Nurse", None), ("The Trapper", None))):
        history.append(path, history.Round(t=t0 + i * 1000, seconds=600, map_id="coal-tower", map="Coal Tower",
                                           role="killer", killer=killer, verdict=verdict))
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        app._stats_select("Killer")
        app._stats_render_tab()
        t = app.stats_kill
        cols = list(t["columns"])
        best, cur = cols.index("best"), cols.index("cur")
        rows = {k: t.item(k, "values") for k in t.get_children()}
        assert t.get_children() == ("The Nurse", "The Hag", "The Trapper")          # most rounds first
        assert (str(rows["The Nurse"][best]), str(rows["The Nurse"][cur])) == ("1", "1")
        assert (str(rows["The Hag"][best]), str(rows["The Hag"][cur])) == ("3", "3")
        assert rows["The Trapper"][best] == "–"
        app._stats_sort_by(t, "best")
        app._stats_render_tab()
        assert t.get_children() == ("The Hag", "The Nurse", "The Trapper")
        app._stats_sort_by(t, "best")                                              # again: ascending
        app._stats_render_tab()
        assert t.get_children() == ("The Nurse", "The Hag", "The Trapper")
        app._stats_render()
        app._stats_select("Übersicht")
        app._stats_render_tab()
        tiles = {x.title: x for x in app.stats_dash.data.tiles}
        assert tiles["Sieg-Serie (Killer)"].value == "4"            # no killer filter: W L W, then Hag's three
    finally:
        app.quit()


def test_the_statistics_tabs_keep_their_meaning_when_moved(app_root):
    """1.7.6: a moved sub-tab of the statistics still selects its own model tab (the model index travels with the
    widget), the order is saved as a setting and restored on apply, "Anordnung zurücksetzen" clears it."""
    import json
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.qt.show_page("stats")                                   # the page gets its texts when shown
        app._qt_refresh(force=True)
        page = app.qt.forms["stats"]
        tabs_id, tw, ids = next(s for s in page._tabsets                 # 1.8.76: the group "Runden" holds "Rekorde"
                                if "Rekorde" in [s[1].tabText(i) for i in range(s[1].count())])
        names = [tw.tabText(i) for i in range(tw.count())]
        assert tw.tabBar().isMovable() and names == ["Übersicht", "Letzte Runden", "Rekorde", "Verlauf", "Sitzungen",
                                                     "Form", "Rundenbericht"]
        assert page._tab_ids(tw, ids) == [str(i) for i in range(tw.count())]
        tw.tabBar().moveTab(0, 2)                                   # "Übersicht" behind "Rekorde"
        ev = []
        while not app.events.empty():
            ev.append(app.events.get())
        assert ("ui", "tab_order", ("stats", tabs_id, page._tab_ids(tw, ids))) in ev
        app._qt_event("tab_order", ("stats", tabs_id, page._tab_ids(tw, ids)))
        assert app.settings.get("tab_order")["stats"][tabs_id][:3] == ["1", "2", "0"]
        tw.setCurrentIndex(1)
        tw.setCurrentIndex(0)                                        # a click on the first shown tab = model tab 1
        ev = []
        while not app.events.empty():
            ev.append(app.events.get())
        assert ("ui", "act", (tabs_id, 1)) in ev
        app._qt_event("act", (tabs_id, 1))
        assert app._stats_current_title() == "Letzte Runden"
        app._qt_refresh(force=True)
        assert [tw.tabText(i) for i in range(3)] == [names[1], names[2], names[0]] and tw.currentIndex() == 0
        tw.setCurrentIndex(2)                                        # a click on the moved "Übersicht"
        ev = []
        while not app.events.empty():
            ev.append(app.events.get())
        assert ("ui", "act", (tabs_id, 0)) in ev
        app._card_order_reset()
        assert page._tab_ids(tw, ids) == [str(i) for i in range(tw.count())] and app.settings.get("tab_order") == {}
        app.qt.set_nav_order(["stats"])
        assert app.qt.nav_keys()[0] == "stats"
        app._card_order_reset()
        assert app.qt.nav_keys()[0] == "overview" and app.settings.get("nav_order") == []
    finally:
        app.quit()


def test_the_statistics_tabs_are_short_and_the_last_rounds_come_second(app_root):
    """1.8.2: "Letzte Runden" is the second sub-tab (the most used after the overview), the tab names are short
    enough for all of them to fit side by side, and the second tab draws the rounds table (1.8.46: eleven, the new
    "Gegner" last – the saved order of moved tabs keeps its meaning; 1.8.48: twelve with "Builds"; 1.8.64: thirteen
    with "Farming")."""
    import json
    from fogscout import history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    history.append(str(app_root / "rounds.jsonl"), history.Round(time.time() - 900, 600, "coal", "Coal Tower"))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        groups = [app.stats_nb.tab(t, "text") for t in app.stats_nb.tabs()]      # 1.8.76: four groups
        # 1.12.7 (user: "Bloodpoints und Farming bei Sonstiges macht keinen Sinn"): no "Sonstiges" any more
        assert groups == ["Runden", "Bloodpoints & Farming", "Gegner & Builds", "Maps, Server & PC"]
        parts = {g: [nb.tab(t, "text") for t in nb.tabs()] for g, nb in zip(groups, app._stats_groups.values())}
        # new sub-tabs go last in their group – the saved order of moved tabs counts by position
        assert parts["Runden"] == ["Übersicht", "Letzte Runden", "Rekorde", "Verlauf", "Sitzungen", "Form",
                                   "Rundenbericht"]
        assert parts["Bloodpoints & Farming"] == ["Bloodpoints", "Farming", "Prestige"]   # 1.38.51: last
        assert parts["Gegner & Builds"] == ["Killer", "Gegner", "Builds", "Überleben", "Tempo"]   # 1.38.51: Prestige to BP
        assert parts["Maps, Server & PC"] == ["Maps", "Regionen", "Wartezeit", "System"]
        assert sum(len(v) for v in parts.values()) == 19 and app._stats_current_title() == "Übersicht"
        app._stats_render()
        app._stats_select("Letzte Runden")
        app._stats_render_tab()
        assert len(app.stats_last.get_children()) == 1
        tabs = [c[1] for k, c in app.qt.forms["settings"].controls.items() if c[0] == "tab"]   # 1.8.90
        assert tabs and tabs[0].count() == 8 and not hasattr(app, "more_btn")   # 1.57.85: + "Über"
    finally:
        app.quit()


def test_the_builds_tab_lists_the_own_loadout_with_its_results(app_root):
    """1.8.48: sub-tab "Builds" – perks, add-ons, offering, power from the stats page (userscript 3)."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    perks = [["P1", "Lethal Pursuer"], ["P2", "Pop Goes the Weasel"], ["P3", "Grim Embrace"], ["P4", "Deadlock"]]
    sac = official.Player(role="survivor", character="Meg Thomas", status="SACRIFICED", img="VE_Sacrificed")
    esc = official.Player(role="survivor", character="Feng Min", status="ESCAPED", img="VE_Escaped")
    ms = []
    for i, kills in enumerate((4, 2)):
        t = time.time() - 7200 + i * 1800
        history.append(str(app_root / "rounds.jsonl"), history.Round(t, 600, "coal", "Coal Tower", role="killer"))
        ms.append(official.Match(t=t - 38, map="Coal Tower", role="killer", character="The Nurse", seconds=560,
                                 opp=[sac] * kills + [esc] * (4 - kills), perks=perks,
                                 power=["W1", "Spencer's Last Breath"]))
    official.merge(str(app_root / official.FILE), ms)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        app._stats_select("Builds")
        app._stats_render_tab()
        rows = {app.stats_items.item(c, "values")[0]: app.stats_items.item(c, "values")
                for c in app.stats_items.get_children()}
        assert rows["Lethal Pursuer"][1:6] == ("Perk", "Killer", 2, "100%", "Ø 3.00")
        assert rows["Spencer's Last Breath"][1] == "Kraft/Item"
        builds_rows = [app.stats_builds.item(c, "values") for c in app.stats_builds.get_children()]
        assert len(builds_rows) == 1 and builds_rows[0][1:] == ("Krankenschwester", 2, "Ø 3.00")
        assert app.stats_build_var.get() == ""
        # 1.11.14: the same selection again takes the kept rows; a new round (another join) works them out anew
        import fogscout.builds as builds_mod
        calls = []
        orig = builds_mod.items
        builds_mod.items = lambda pairs: calls.append(1) or orig(pairs)
        try:
            app._stats_render()
            assert calls == [] and len(app.stats_items.get_children()) == len(rows)
            t = time.time() - 600
            history.append(str(app_root / "rounds.jsonl"), history.Round(t, 600, "coal", "Coal Tower", role="killer"))
            official.merge(str(app_root / official.FILE), [official.Match(
                t=t - 38, map="Coal Tower", role="killer", character="The Nurse", seconds=560, opp=[sac] * 4,
                perks=perks)])
            app._stats_render()
            assert calls == [1]
            rows = {app.stats_items.item(c, "values")[0]: app.stats_items.item(c, "values")
                    for c in app.stats_items.get_children()}
            assert rows["Lethal Pursuer"][3] == 3
        finally:
            builds_mod.items = orig
    finally:
        app.quit()


def test_the_builds_hint_says_when_the_selection_leaves_the_loadouts_out(app_root):
    """1.8.68 (user: "Statistik → Perk funktioniert nicht", screenshot: Builds empty with the userscript-3 hint and
    "All roles"): the hint blamed the userscript even when the saved matches have loadouts and only the selection
    leaves them out (custom games count only with their role filter, farming rounds not with "Farming ausblenden"
    since 1.11.5). Now it says which; the diagnosis counts the userscript 3 fields of the saved matches."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    t = time.time() - 3600
    history.append(str(app_root / "rounds.jsonl"), history.Round(t, 600, "coal", "Coal Tower", role="killer",
                                                                 farming=True))
    official.merge(str(app_root / official.FILE), [official.Match(
        t=t - 38, map="Coal Tower", role="killer", character="The Nurse", seconds=560, mode=["Online", "Online"],
        perks=[["P1", "Lethal Pursuer"]])])
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_select("Builds")
        app.settings.set("hide_farming", True)
        app._stats_render()
        assert app.stats_items.get_children() == ()
        hint = app.stats_build_var.get()
        assert hint.startswith("1 gespeicherte Matches haben ein Loadout") and "Farming ausblenden" in hint
        app.settings.set("hide_farming", False)
        app._stats_render()
        assert [app.stats_items.item(c, "values")[0] for c in app.stats_items.get_children()] == ["Lethal Pursuer"]
        assert app.stats_build_var.get() == ""
        lines = app._official_diag()
        assert any(x.strip().startswith("Felder ab Userscript 3: Modus 1, Loadout 1, Embleme 0, Punkte 0 von 1")
                   for x in lines)
        assert any(x.strip().startswith("Erkennung laut Seite: Map ") and "Rolle 1/1" in x for x in lines), lines   # 1.57.133
        official.clear(str(app_root / official.FILE))                     # no loadout saved anywhere: as before
        official.merge(str(app_root / official.FILE), [official.Match(t=t - 38, map="Coal Tower", role="killer")])
        app._stats_render()
        assert "Userscript" in app.stats_build_var.get()
    finally:
        app.quit()


def test_the_mode_filter_appears_with_known_modes_and_filters_the_rounds(app_root):
    """1.8.49: the game mode of the stats page as a filter – hidden while no match names one, "Alle Modi" by default
    (nothing changes on its own), a picked mode keeps only its rounds."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    ms = []
    for i, mode in enumerate((["Online", "Public Match"], ["Online", "Public Match"], ["2v8", "2v8"], [])):
        t = time.time() - 9000 + i * 1800
        history.append(str(app_root / "rounds.jsonl"), history.Round(t, 600, "coal", "Coal Tower", role="killer"))
        ms.append(official.Match(t=t - 38, map="Coal Tower", role="killer", character="The Nurse", seconds=560,
                                 mode=mode))
    official.merge(str(app_root / official.FILE), ms)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert not app.stats_mode_cb.winfo_manager()                 # before any rendering: not there
        app._stats_render()
        assert app.stats_mode_cb.winfo_manager() == "pack"
        assert app.stats_mode_var.get() == "Alle Modi" and len(app._stats_rounds_shown) == 4
        assert [lbl for _k, lbl in app._stats_modes] == ["Alle Modi", "Öffentlich", "2v8"]
        app.stats_mode_var.set("2v8")
        app._stats_render()
        assert len(app._stats_rounds_shown) == 1
        app.stats_mode_var.set("Öffentlich")                        # 1.8.51: known ids get a name of their own
        app._stats_render()
        assert len(app._stats_rounds_shown) == 2                     # the round without a mode is not counted in
        assert app.settings.get("stats_mode", "") == ""              # set by code, not picked: nothing saved
        app._stats_mode_pick()                                       # picked in the box: remembered
        assert app.settings.get("stats_mode") == "Online"
    finally:
        app.quit()
    # 1.8.51 (user: "Merken"): after a restart the saved mode applies again
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        assert app.stats_mode_var.get() == "Öffentlich" and len(app._stats_rounds_shown) == 2
        app.stats_mode_var.set("Alle Modi")
        app._stats_mode_pick()
        assert app.settings.get("stats_mode") == "" and len(app._stats_rounds_shown) == 4
    finally:
        app.quit()


def test_a_saved_tab_order_survives_a_new_tab(app_root):
    """1.8.46: the statistics got an eleventh tab – an order saved with ten keeps it, the new tab goes to the end
    (before, any list that was not a full permutation fell back to the built-in order)."""
    import json
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.qt.show_page("stats")
        app._qt_refresh(force=True)
        page = app.qt.forms["stats"]
        tabs_id, tw, ids = next(s for s in page._tabsets                 # 1.8.76: the group "Runden" (four tabs)
                                if "Rekorde" in [s[1].tabText(i) for i in range(s[1].count())])
        old = ["1", "0", "2", "99"]                                          # three known ids and a vanished one
        page.apply_tab_order({tabs_id: old})
        assert page._tab_ids(tw, ids) == ["1", "0", "2", "3", "4", "5", "6"]   # the new tabs at the end (6: 1.57.176)
        assert tw.tabBar().property("dense") is not True                     # 1.8.76: no row has eleven tabs now
    finally:
        app.quit()


def test_the_opponents_tab_shows_how_the_survivors_matches_ended(app_root):
    """1.8.46: sub-tab "Gegner" – the characters met from the stats page, the fates as tiles, the clean kills."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    t = time.time() - 1800
    history.append(str(app_root / "rounds.jsonl"), history.Round(t, 600, "coal", "Coal Tower", role="killer"))
    meg = official.Player(role="survivor", character="Meg Thomas", status="SACRIFICED", img="VE_Sacrificed")
    feng = official.Player(role="survivor", character="Feng Min", status="ESCAPED", img="VE_Escaped")
    official.merge(str(app_root / official.FILE), [official.Match(t=t - 38, map="Coal Tower", role="killer",
                                                                 character="The Nurse", seconds=560,
                                                                 opp=[meg, meg, meg, feng])])
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        app._stats_select("Gegner")
        app._stats_render_tab()
        rows = [app.stats_opp.item(c, "values") for c in app.stats_opp.get_children()]
        assert rows[0][:5] == ("Meg Thomas", "Survivor", 3, "0%", "100%") and rows[1][0] == "Feng Min"
        tiles = {x.title: x for x in app.stats_opp_tiles.data}
        assert tiles["Geopfert"].value == "75%" and tiles["Entkommen"].value == "25%"
        assert tiles["Ø Kills ohne Aufgaben"].value == "3.00" and app.stats_opp_var.get() == ""
    finally:
        app.quit()


def test_recording_and_clip_menus_copy_mark_farming_and_go_to_the_round(app_root):
    """1.8.60 (user: "Contextactions wären da auch noch praktisch bei Aufnahmen und Clips"): copy the file for
    Discord, a recording's round as farming (statistics and folder follow), from a clip to its round's recording."""
    import json
    from fogscout import history, obsrec
    from fogscout.app import App
    from PySide6.QtGui import QGuiApplication
    folder = app_root / "rec"
    (folder / "Clips").mkdir(parents=True)
    (folder / "one.mkv").write_bytes(b"\0" * 2048)
    t1 = time.time() - 3600
    obsrec.save_index(str(folder), [obsrec.Recording(t=t1, file="one.mkv", label="Coal Tower", end=t1 + 600,
                                                     size=2048)])
    (folder / "Clips" / "c.mp4").write_bytes(b"\0" * 512)
    obsrec.save_clips(str(folder / "Clips"), [obsrec.Clip(file="c.mp4", t=t1 + 700, kind="instant", source=t1,
                                                          label="Coal Tower")])
    history.append(str(app_root / "rounds.jsonl"), history.Round(t1, 600, "coal_tower", "Coal Tower", role="killer"))
    (app_root / "settings.json").write_text(json.dumps({"rec_on": True, "rec_folder": str(folder),
                                                        "welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._rec_render()
        app.rec_table.selection_set(repr(t1))
        app.rec_table.event_generate("<<TreeviewSelect>>")
        app._rec_menu_act("copy")
        urls = QGuiApplication.clipboard().mimeData().urls()
        assert [u.toLocalFile() for u in urls] == [str(folder / "one.mkv")]
        _uploads_known(app)
        app._rec_menu_act("farming")
        assert history.load(str(app_root / "rounds.jsonl"))[0].farming
        deadline = time.time() + 5
        while time.time() < deadline and not (folder / obsrec.FARMING_DIR / "one.mkv").exists():
            time.sleep(0.05)
        assert (folder / obsrec.FARMING_DIR / "one.mkv").exists()        # the recording followed

        app.rec_map_var.set("Coal Tower")
        app.rec_only_var.set(app._rec_onlys[1][1])                          # "Mit Marke" hides it
        app._rec_render()
        assert not app.rec_table.exists(repr(t1))
        assert app.clip_table.exists("c.mp4")                             # 1.11.5: its round is farming – still here
        app.settings.set("hide_farming", True)
        app._rec_render()
        assert not app.clip_table.exists("c.mp4")                         # … unless "Farming ausblenden" is on
        app.settings.set("hide_farming", False)
        app._rec_render()
        app.clip_table.selection_set("c.mp4")
        app.clip_table.event_generate("<<TreeviewSelect>>")
        items = app._clip_menu_items()
        assert dict((i[0], i[2]) for i in items if i)["round"] is True
        app._clip_menu_act("round")
        assert app.rec_nb.select() == str(app.rec_rounds_tab)
        assert list(app.rec_table.selection()) == [repr(t1)]
    finally:
        QGuiApplication.clipboard().clear()     # files left on Qt's clipboard crash the interpreter's exit (offscreen)
        app.quit()


def test_right_click_menus_of_recordings_last_rounds_and_the_overlay_preview(app_root):
    """1.8.10 (user: "context actions"): a right click on a recording / a last round / an element of the overlay
    preview opens a menu with the actions of the buttons nearby; a picked line does the same as the button."""
    import json
    from fogscout import history, obsrec
    from fogscout.app import App
    from fogscout.app_qt import ui_act
    folder = app_root / "rec"
    folder.mkdir()
    (folder / "one.mkv").write_bytes(b"\0" * 2048)
    t1 = time.time() - 3600
    obsrec.save_index(str(folder), [obsrec.Recording(t=t1, file="one.mkv", label="Coal Tower", end=t1 + 600,
                                                     size=2048)])
    t2 = time.time() - 7200
    history.append(str(app_root / "rounds.jsonl"), history.Round(t2, 600, "coal_tower", "Coal Tower", role="survivor"))
    (app_root / "settings.json").write_text(json.dumps({"rec_on": True, "rec_folder": str(folder),
                                                        "welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    shown = []
    app.qt.popup_menu = lambda items, pos: shown.append((items, pos))
    try:
        app._rec_render()
        app.rec_table.selection_set(repr(t1))
        app.rec_table.event_generate("<<TreeviewSelect>>")
        ui_act(app.rec_table, ("menu", (5, 6)))
        items, pos = shown[-1]
        assert pos == (5, 6) and [i[0] for i in items if i] == ["play", "clip", "explorer", "copy", "keep", "farming",
                                                                  "youtube", "delete"]                   # 1.10
        assert dict((i[0], i) for i in items if i)["keep"][3] is False          # a tick: not kept yet
        app._menu_act("keep")                                                   # → recorder thread
        deadline = time.time() + 5
        while time.time() < deadline and not obsrec.load_index(str(folder))[0].keep:
            time.sleep(0.05)
        assert obsrec.load_index(str(folder))[0].keep

        app._stats_select(str(app.stats_last.master.master))     # the sub-tab "Letzte Runden" (only it is drawn)
        app._stats_render()
        app.stats_last.selection_set(repr(t2))
        app.stats_last.event_generate("<<TreeviewSelect>>")
        ui_act(app.stats_last, ("menu", (1, 2)))
        items, _pos = shown[-1]
        # 1.38.46: one round marked – its recording first (greyed out here: t2 has none of its own)
        assert [i[0] for i in items if i] == ["rec_show", "rec_play", "rec_clip", "report", "killer", "survivor", "custom",
                                              "farming", "won", "lost", "site", "delete"]          # 1.57.131
        assert not any(i[2] for i in items if i and i[0].startswith("rec_"))
        app._menu_act("killer")
        assert history.load(str(app_root / "rounds.jsonl"))[0].role == "killer"
        # 1.8.12 (user: "rechtsklick auf eine zeile – kommt nichts"): a real right click on the drawn table
        from PySide6.QtGui import QContextMenuEvent
        from PySide6.QtWidgets import QApplication
        from fogscout import qt_views
        app.qt.show()
        app.qt.show_page("stats")
        QApplication.processEvents()
        app._qt_refresh()
        QApplication.processEvents()
        table = next(t for t in app.qt.findChildren(qt_views.Table) if t._key == str(app.stats_last))
        app.stats_last.selection_set([])
        app.stats_last.event_generate("<<TreeviewSelect>>")
        app._qt_refresh()
        vp = table.viewport()
        at = table.visualItemRect(table.topLevelItem(0)).center()
        n = len(shown)
        QApplication.sendEvent(vp, QContextMenuEvent(QContextMenuEvent.Mouse, at, vp.mapToGlobal(at)))
        while not app.events.empty():
            app._dispatch(app.events.get_nowait())
        assert len(shown) == n + 1 and app.stats_last.selection() == (repr(t2),)

        o = app.settings["overlay"]
        o["hud_scale"] = 1.4
        app._preview_pick(("menu", "hud", 3, 4))
        items, _pos = shown[-1]
        ids = [i[0] for i in items if i]
        assert ids == ["place", "size", "dark", "lock", "hide"] and app._sel == "hud"   # 1.44.2: + position; 1.46
        app._menu_act("size")
        assert abs(app.settings["overlay"]["hud_scale"] - 1.0) < 0.01
        before = bool(o.get("hud_backdrop"))
        app._menu_act("dark")
        assert bool(app.settings["overlay"].get("hud_backdrop")) != before
        app._preview_pick(("menu", "music", 3, 4))
        assert [i[0] for i in shown[-1][0] if i] == ["place", "size", "dark", "lock", "hide"]
        app._menu_act("lock")                                     # 1.46: locked from the menu …
        assert app.settings["overlay"]["locked"] == ["music"]
        app._preview_pick(("menu", "music", 3, 4))
        place = next(i for i in shown[-1][0] if i and i[0] == "place")
        assert place[2] is False and next(i for i in shown[-1][0] if i and i[0] == "lock")[3] is True
        app._menu_act("lock")                                     # … and unlocked
        assert app.settings["overlay"]["locked"] == []

        # 1.46.2 (Saru: „Rechtsklick im Overlay, um das Feld auszublenden“): a right click on an element in the game
        # opens the same menu at the mouse pointer (pos None) – its "Ausblenden" hides the element
        for win, name in ((app.overlay, "map"),):             # the HudWindows exist on Windows (test_windows)
            assert win.on_menu is not None
            win.on_menu()                                         # what the window procedure calls on WM_NCRBUTTONUP
            while not app.events.empty():
                app._dispatch(app.events.get_nowait())
            items, pos = shown[-1]
            assert pos is None and app._sel == name
            assert [i[0] for i in items if i] == ["place", "size", "dark", "lock", "hide"]
            assert app._el_shown(name)
            app._menu_act("hide")
            assert not app._el_shown(name)
    finally:
        app.quit()


def test_no_update_restart_while_a_round_runs(app_root, monkeypatch):
    """1.8.63 (user: "mach eine Sperre rein, dass wenn es in einer Runde ist, kein Update stattfinden kann"):
    "Aktualisieren und neu starten" restarts the program – not while a round is open or OBS records."""
    from fogscout import restart
    from fogscout.app import App
    spawned = []
    monkeypatch.setattr(restart, "spawn_helper", lambda root: spawned.append(root) or False)   # False: no quit
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._hist = {"t": time.time(), "map_id": "x", "map": "X"}
        app.apply_update()
        assert spawned == [] and "gesperrt: eine Runde läuft" in app.upd_status.get()
        app._hist = None
        monkeypatch.setattr(type(app.recorder), "recording", property(lambda self: True))
        app.apply_update()
        assert spawned == []                                            # the recording runs on (Nachlauf)
        # 1.52.1 (Saru's picture: "a round is running" in the lobby while OBS recorded by hand): the line names
        # what really blocks – and the installed program's last step (the setup is downloaded) says the same
        assert "OBS nimmt gerade auf" in app.upd_status.get() and "Runde läuft" not in app.upd_status.get()
        assert app._update_blocked() == app.upd_status.get()
        app._release_install("setup.exe")
        assert spawned == [] and "OBS nimmt gerade auf" in app.upd_status.get()
        monkeypatch.setattr(type(app.recorder), "recording", property(lambda self: False))
        app.apply_update()
        assert spawned == [str(app_root)]                               # between rounds: as before
    finally:
        app.quit()


def test_a_small_dbd_window_hides_the_overlay_and_the_round_still_counts(app_root):
    """1.8.62 (user: "wenn das Fenster so klein ist, soll das Overlay automatisch aus sein, aber die Runden soll es
    zählen und aufnehmen"): DBD at 1714×1360 hides every overlay window like the master switch; the detected round
    is saved and OBS starts and stops; a big window or the box off shows it again; the change is logged once."""
    from fogscout import history
    from fogscout.app import App
    from fogscout.app_place import small_window
    from fogscout.capture import GameWindow
    from fogscout.worker import Event
    assert small_window(1714, 1360) and small_window(1600, 900) and not small_window(3440, 1440)
    assert not small_window(1920, 1080) and not small_window(2560, 1440)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    calls = []
    app.recorder.start_round = lambda **k: calls.append("start")
    app.recorder.stop_round = lambda **k: calls.append("stop")
    logs = []
    log = app._log
    app._log = lambda text, *a, **k: (logs.append(text), log(text, *a, **k))
    try:
        app.settings["overlay"]["fade"] = False
        app.game = GameWindow(1, "DeadByDaylight", 0, 0, 1714, 1360, client=(0, 0, 1714, 1360))
        app._game_checked = time.time() + 3600                          # keep the fake window
        mid = list(app.catalog.maps)[2]
        app._dispatch(Event("detected", {"map_id": mid, "variant": 1, "probability": .9, "variant_probability": 1.0,
                                         "name_text": "x", "realm_text": "y"}))
        app._place_overlay()
        assert app._overlay_off() and not app.overlay.shown and app.worker.overlay_rect is None
        assert app.worker.map_on_screen and app._hist is not None and calls == ["start"]
        app._place_overlay()
        assert sum("Kleines DBD-Fenster" in t for t in logs) == 1           # once, not every tick
        app._hist["t"] -= 600
        app._dispatch(Event("match_end", {"reason": "x", "gen": app._watch_gen, "t": time.time()}))
        assert calls == ["start", "stop"] and len(history.load(str(app_root / "rounds.jsonl"))) == 1
        app.show_map(mid, 1, "manual")
        app.small_off_var.set(False)
        app._small_off_changed()                                            # the box on the overlay page
        assert app.settings["overlay_small_off"] is False and not app._overlay_off()
        app.small_off_var.set(True)
        app._small_off_changed()
        assert app._overlay_off()
        app.game = GameWindow(1, "DeadByDaylight", 0, 0, 3440, 1440, client=(0, 0, 3440, 1440))
        assert not app._overlay_off() and any("wieder gross genug" in t for t in logs)
    finally:
        app.quit()


def test_the_app_reports_its_start_steps_for_the_splash_screen(app_root):
    """1.14.2: App(progress=) hears every step of the start in rising order, the last one at 1.0 – the splash
    screen's bar and line come from nothing else; without a callback nothing changes (the other tests)."""
    from fogscout.app import App
    steps = []
    app = App(str(app_root), simulate=str(app_root / "sim"), progress=lambda f, t: steps.append((f, t)))
    try:
        fractions = [f for f, _t in steps]
        assert fractions == sorted(fractions) and len(set(fractions)) == len(fractions) and fractions[-1] == 1.0
        assert all(t for _f, t in steps) and steps[0][1] == "Lade Maps …" and steps[-1][1] == "Fog Scout ist bereit."
        assert len(steps) >= 5
    finally:
        app.quit()


def test_the_quick_switches_flip_the_same_boxes_as_the_settings_pages(app_root):
    """1.14 (user: "in der Übersicht Knöpfe … wo man schnell Sachen ausschalten kann (OBS-Aufnahmen etc.)"): the
    card "Schnell ein/aus" posts ("switch", (key, on)); the App sets the variable of the matching box on the
    settings/overlay/server page and runs its handler, so setting, box and side effects agree; the system values
    come back to the side they had; a switch at its value does nothing; what is not set up has no switch."""
    from fogscout import overview
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        state = lambda: {s.key: s.on for s in overview.switches(app)}
        assert list(state()) == ["detect", "notify", "sysinfo", "today", "media", "inputs", "timers",
                                 "duel"]                                              # no OBS, …; 1.57.128 grouped
        n = len(app._log_entries)
        app._qt_event("switch", ("detect", True))                             # already on: nothing, no log line
        assert len(app._log_entries) == n and app.settings["auto_detect"] is True
        app._qt_event("switch", ("detect", False))
        assert app.settings["auto_detect"] is False and app.auto_var.get() is False and not state()["detect"]
        assert app._log_entries[-1][1:] == ("System", "Automatische Erkennung ausgeschaltet.")
        app._qt_event("switch", ("notify", False))
        assert app.settings["lobby_notify"] is False and app.notify_vars["lobby_notify"].get() is False
        assert app.settings["lobby_remind"] is True                           # the other boxes of the card stay
        assert app.settings["sysinfo"] == "right"
        app._qt_event("switch", ("sysinfo", False))
        assert app.settings["sysinfo"] == "off" and app.sysinfo_var.get() == "Aus" and not state()["sysinfo"]
        assert app._log_entries[-1][1:] == ("Overlay", "Systemwerte im Spiel ausgeschaltet.")
        app._qt_event("switch", ("sysinfo", True))
        assert app.settings["sysinfo"] == "right" and app.sysinfo_var.get() == "Rechts oben"    # back where it was
        app._qt_event("switch", ("today", False))
        app._qt_event("switch", ("media", False))
        assert app.settings["overlay"]["show_today"] is False and app.settings["overlay"]["show_media"] is False
        assert app.today_var.get() is False and app.media_var.get() is False
        app._qt_event("switch", ("inputs", True))                             # 1.39: the overlay page's box, once told
        assert app.settings["overlay"]["show_inputs"] is True and app.inputs_on_var.get() is True and state()["inputs"]
        assert app._log_entries[-1][1:] == ("Overlay", "Eingaben im Spiel eingeschaltet.")
        assert app.settings["inputs_told"] is True and app._qt_question[0] == "Eingaben im Spiel"
        app._qt_event("switch", ("inputs", False))
        assert app.settings["overlay"]["show_inputs"] is False and not app.inputs.allowed
        app._qt_event("switch", ("timers", True))                             # 1.57.127: the timers and the 1v1 board
        app._qt_event("switch", ("duel", True))
        assert app.settings["overlay"]["show_timers"] is True and app.settings["overlay"]["show_duel"] is True
        assert app.timers_on_var.get() is True and app.duel_on_var.get() is True
        app._qt_event("switch", ("timers", False))
        app._qt_event("switch", ("duel", False))
        assert state()["timers"] is False and state()["duel"] is False
        app._qt_event("switch", ("rec", True))                                # no switch without a folder: ignored
        assert app.settings["rec_on"] is False
        app.settings.set("rec_folder", str(app_root))
        assert list(state()) == ["detect", "rec", "notify", "sysinfo", "today", "media", "inputs", "timers",
                                 "duel"]
        app._qt_event("switch", ("rec", True))
        assert app.settings["rec_on"] is True and app.rec_on_var.get() is True and state()["rec"]
        assert app._log_entries[-1][2] == "Aufnahmen mit OBS eingeschaltet."
        app.qt.show_page("overview")                                          # the page draws the card
        app._qt_refresh(force=True)
        boxes = {w.key: w for w in app.qt.overview.switches if not w.isHidden()}
        assert boxes["rec"].isChecked() and not boxes["detect"].isChecked() and boxes["rec"].toolTip()
    finally:
        app.quit()


def test_the_master_switch_hides_every_overlay_window_and_detection_goes_on(app_root):
    """1.8.18 (user: "eine Einstellung, dass man das Overlay deaktiviert, evtl. im Overview"): a button on the
    overview and a box on the overlay page – off hides the map and every card, the detection keeps watching the
    map; "Overlay testen" shows it all the same; the switch is remembered."""
    from fogscout import overview
    from fogscout.app import App
    from fogscout.app_qt import ui_act
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.settings["overlay"]["fade"] = False
        app.show_map(list(app.catalog.maps)[2], 1, "manual")
        acts = overview.actions(app)
        assert acts["power"] == (True, "Overlay ausschalten") and acts["toggle"] is not None
        assert "Erkennung" in app._button_tip("power")
        app._qt_event("power")                                              # the overview's button
        assert app.settings["overlay_on"] is False and app.master_var.get() is False
        acts = overview.actions(app)
        assert acts["power"] == (True, "Overlay einschalten") and acts["toggle"] is None
        app._place_overlay()
        assert not app.overlay.shown and app.worker.overlay_rect is None and app.worker.map_on_screen
        app.test_overlay()                                                  # the test shows it all the same
        assert not app._overlay_off()
        app._force_until = 0
        assert app._overlay_off()
        ui_act(app._qt_reg["ov.master"], True)                              # the box on the overlay page
        assert app.settings["overlay_on"] is True and not app._overlay_off()
        app.toggle_overlay_master()
        app.settings.save()
        import json
        with open(app.settings.path, encoding="utf-8") as fh:
            assert json.load(fh)["overlay_on"] is False
    finally:
        app.quit()


def test_a_map_style_click_never_makes_a_picture_in_the_window_thread(app_root, monkeypatch):
    """1.8.21 (user: "im Maps ist alles sehr langsam beim Wechseln, wenn ich zwischen den Buttons klicke"): the
    overlay preview's sample and the maps page picture made the styled picture in the window thread – ~2 s per
    floor style. Now the original shows at once, a thread makes it, ``_style_ready`` takes it."""
    import threading
    from fogscout import mapstyle
    from fogscout.app import App
    calls = []
    real = mapstyle.styled_path

    def spy(path, cache_dir, make=True, style="dark"):
        calls.append((threading.current_thread() is threading.main_thread(), make))
        return real(path, cache_dir, make, style)
    monkeypatch.setattr(mapstyle, "styled_path", spy)
    monkeypatch.setattr(mapstyle, "warm", lambda *a, **k: 0)           # only the asked pictures, not all 52
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.qt.show()
        app.qt.show_page("maps")
        mid = list(app.catalog.maps)[0]
        app._qt_preview_sel = (mid, 1)
        app._set_map_style("grey")
        app._qt_refresh(force=True)
        app._preview_data()
        app.show_map(mid, 1, "manual")
        assert not [c for c in calls if c == (True, True)]                    # never made in the window thread
        original = app.catalog.image_path(mid, 1)[0]
        assert app._map_file(mid, 1, request=False)[0] == original
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline and app._map_file(mid, 1, request=False)[0] == original:
            time.sleep(0.05)
        styled = app._map_file(mid, 1, request=False)[0]
        assert styled != original and "-grey-" in styled
        ev = app.events.get(timeout=10)
        while ev[0] != "call" or getattr(ev[1], "__name__", "") != "_style_ready":
            ev = app.events.get(timeout=10)
        from fogscout import overlay
        decoded = []
        real_decode = overlay._decode
        monkeypatch.setattr(overlay, "_decode", lambda *a: decoded.append(a[0]) or real_decode(*a))
        shown = []
        real_set = app.overlay.set_map
        monkeypatch.setattr(app.overlay, "set_map", lambda path, *a, **k: shown.append(path) or real_set(path, *a, **k))
        app._dispatch(ev)                                                     # the map on display takes it
        assert shown == [styled]                                             # (the preview is drawn anew with it)
        assert not decoded              # 1.57.22: decoded already in the style's thread, not in the window's
    finally:
        app.quit()


def test_both_midwich_floors_at_an_own_place_stay_between_the_limiter_lines(app_root):
    """1.8.22 (user: "Midwich ignoriert die Regel"): at an own place the map was only moved to the top line, not
    made smaller – both floors one below the other ran past the bottom line. The fixed positions already fitted."""
    from fogscout import layout
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._game_rect = lambda: (0, 0, 3440, 1440)
        o = app.settings["overlay"]
        o.update(bar_limits_on=True, bar_limits=[0.35, 0.05, 0.08, 0.08], bar_limits_same=False, fade=False)
        mid = next(m for m in app.catalog.maps if "midwich" in m.lower())
        top, bottom = layout.bar_bands(o, (0, 0, 3440, 1440), int(1440 * o["margin"]))["left"]
        for anchor in ("custom", "auto", "top-left", "bottom-left"):
            o.update(anchor=anchor, pos_x=0.0, pos_y=0.6)
            app._force_until = time.time() + 30
            app.show_map(mid, 1, "manual")
            app._place_overlay()
            _x, y, _w, h = app._last_place
            assert app.overlay.stacked() == 2 and top <= y and y + h <= bottom, (anchor, app._last_place)
        # 1.8.23 (user, right after 1.8.22: "die Map wurde ständig grösser und kleiner"): every tick showed the full
        # size, then the smaller one – only the final size may reach the screen, and no tick shows another one
        o.update(anchor="custom")
        app.show_map(mid, 1, "manual")
        app._force_until = time.time() + 30
        app._place_overlay()
        pushed = []
        real_push = app.overlay._push
        app.overlay._push = lambda pos=None: (pushed.append(app.overlay._prepared[app.overlay._frame_i][1:3]),
                                              real_push(pos))[1]
        for _ in range(6):
            app._place_overlay()
        assert len(set(pushed)) <= 1 and app._last_place[1] + app._last_place[3] <= bottom, (set(pushed),)
        assert layout.own_room((17, 0, 300, 900), (0, 0, 3440, 1440), {"left": (504, 1368), "right": (0, 1)}) == 864
        assert layout.own_room((1500, 0, 300, 900), (0, 0, 3440, 1440), {"left": (504, 1368)}) == 1440   # over the game
        assert layout.own_room((17, 0, 300, 900), (0, 0, 3440, 1440), None) == 1440
    finally:
        app.quit()


class _InfoWin:
    """A HudWindow for the map's lines on Linux (1.8.24)."""

    def __init__(self):
        self.shown = False
        self.opacity = 0.85
        self.editing = False
        self.fade = 1.0
        self.size = (0, 0)
        self.edit_label = "INFOS"
        self.at = None

    def set_editing(self, on):
        self.editing = bool(on)

    def set_picture(self, pic, key):
        self.size = pic.size
        return self.size

    def show_at(self, x, y):
        self.shown, self.at = True, (int(x), int(y))

    def set_fade(self, f):
        self.fade = f

    def hide(self):
        self.shown = False

    def destroy(self):
        self.shown = False


def test_the_maps_lines_are_their_own_window_and_only_the_map_follows_its_size(app_root):
    """1.8.24 (user: "Zeit etc. nicht mehr mit der Map verbunden – ich will ab und zu nur die eigentliche Map-Grösse
    ändern"): timer and record in a window of their own right below the map, the map makes room for them."""
    from fogscout import layout
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.info_win = _InfoWin()
        app._game_rect = lambda: (0, 0, 3440, 1440)
        o = app.settings["overlay"]
        o.update(anchor="auto", fade=False, info_pos="below")
        app._force_until = time.time() + 30
        app.show_map(next(iter(app.catalog.maps)), 1, "manual")
        app.overlay.set_record("Ø 2.8 Kills · 12 Runden")
        sizes = set()
        for v in (20, 25, 30):
            app._select("map")
            app._set_size("map", v)
            app._place_overlay()
            x, y, w, h = app._last_place
            ix, iy = app.info_win.at
            iw, ih = app.info_win.size
            assert app.info_win.shown and iy >= y + h and iy + ih <= 1440 - int(1440 * o["margin"]) + 1
            assert ix >= 0 and ix + iw <= layout.bar_width(3440, 1440)
            assert app.worker.info_rect == (ix, iy, iw, ih)
            sizes.add((iw, ih))
        assert len(sizes) == 1                                       # the lines keep their size
        assert app.overlay.info_apart
        o["info_pos"] = "inside"                                     # as before: drawn with the map
        app._place_overlay()
        assert not app.info_win.shown and not app.overlay.info_apart and app.worker.info_rect is None
        o["info_pos"] = "below"
        app._place_overlay()
        assert app.info_win.shown
        app._info_dragged(1700, 600)                                 # dropped over the game: its own place
        assert o["info_pos"] == "custom" and abs(app.info_win.at[0] - 1700) <= 1
        app.set_overlay_on(False)
        app._force_until = 0
        app._place_overlay()
        assert not app.info_win.shown and app.worker.info_rect is None
    finally:
        app.quit()


def test_the_maps_lines_never_sit_on_the_map_in_any_layout(app_root):
    """1.8.24 (user screenshot: the lines sat on Midwich's top floor): at an own place the vertical slider spread
    the map over the whole free height – a tall map left room neither below nor above for its lines. Map + lines
    now go as one block; checked in the App and the preview over the combinations that matter."""
    import itertools
    from fogscout import layout, preview
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.info_win = _InfoWin()
        app._game_rect = lambda: (0, 0, 3440, 1440)
        o = app.settings["overlay"]
        mid = next(m for m in app.catalog.maps if "midwich" in m.lower())
        cases = itertools.product((("custom", 0.0), ("custom", 0.37), ("custom", 1.0), ("auto", 0.0),
                                   ("bottom-left", 0.0)), ("below", "above"), (0.3, 0.6), (False, True),
                                  (False, True))
        bad = []
        for (anchor, py), spot, height, limits, grow in cases:
            o.update(anchor=anchor, pos_x=0.0, pos_y=py, info_pos=spot, height=height, fade=False,
                     bar_limits_on=limits, bar_limits=[0.1, 0.05, 0.1, 0.05], grow_past_bar=grow)
            app._force_until = time.time() + 30
            app.show_map(mid, 1, "manual")
            app.overlay.set_record("33% escaped · 3 rounds")
            app._place_overlay()
            x, y, w, h = app._last_place
            ix, iy = app.info_win.at
            iw, ih = app.info_win.size
            if iy < y + h and iy + ih > y and ix < x + w and ix + iw > x:
                bad.append(("app", anchor, py, spot, height, limits, grow))
            layers, _r = preview.layers(3440, 1440, dict(o), "", [], None, app.overlay._frames[0][0], "",
                                        {"timer": "3:27", "record": "Bilanz"}, height)
            by = {n: (img.size, lx, ly) for n, img, lx, ly in layers}
            (mw, mh), mx, my = by["map"]
            (tw, th), tx, ty = by["text"]
            if ty < my + mh and ty + th > my and tx < mx + mw and tx + tw > mx:
                bad.append(("preview", anchor, py, spot, height, limits, grow))
        assert not bad, bad
        extra, shift = layout.own_block(dict(o, anchor="custom", info_pos="above"), (300, 90), 8)
        assert (extra, shift) == (98, 98)
        assert layout.own_block(dict(o, anchor="auto"), (300, 90), 8) == (0, 0)
    finally:
        app.quit()


def test_a_map_that_fills_the_bar_is_as_wide_as_the_bar(app_root):
    """1.11.12 (user: "die linke Map links und rechts ausfüllt"): fill_bar – the map in the left bar takes its full
    width (minus the margin), whatever the size slider says; off: the slider's size as before."""
    from fogscout import layout
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._game_rect = lambda: (0, 0, 3440, 1440)
        o = app.settings["overlay"]
        name = next(m for m in app.catalog.maps if "midwich" not in m.lower())
        avail = layout.max_width(440, int(1440 * o["margin"]))
        widths = {}
        for fill in (False, True):
            o.update(anchor="auto", height=0.2, fade=False, fill_bar=fill, show_timer=False)
            app._force_until = time.time() + 30
            app.show_map(name, 1, "manual")
            app._place_overlay()
            x, _y, w, _h = app._last_place
            widths[fill] = w
            assert x >= 0 and x + w <= 440
        assert widths[False] < avail - 40
        edge = app.overlay.backdrop_pad(app._text_height(1440))
        assert avail - 4 <= widths[True] <= avail + 2 * edge
    finally:
        app.quit()


def test_an_element_dropped_on_the_map_moves_off_it(app_root):
    """1.8.25 (user screenshots: the lines dragged onto Midwich's top floor): an element at an own place that lies
    on the map moves to the nearest free place – shown there at once and in later ticks without going back and
    forth."""
    from fogscout import layout
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.info_win = _InfoWin()
        app._game_rect = lambda: (0, 0, 3440, 1440)
        o = app.settings["overlay"]
        o.update(anchor="auto", info_pos="custom", fade=False, bar_limits_on=False)
        mid = next(m for m in app.catalog.maps if "midwich" in m.lower())
        app._force_until = time.time() + 30
        app.show_map(mid, 1, "manual")
        app.overlay.set_record("33% escaped · 3 rounds")
        app._place_overlay()
        x, y, w, h = app._last_place
        o["info_xy"] = [0.06, (y + h / 3) / 1440]                     # dropped onto the map's top floor
        seen = set()
        for _tick in range(4):
            app._place_overlay()
            ix, iy = app.info_win.at
            iw, ih = app.info_win.size
            seen.add((ix, iy))
            assert not layout.boxes_overlap((ix, iy, iw, ih), app._last_place)
            assert app.worker.info_rect == (ix, iy, iw, ih)
        assert len(seen) == 1                                         # no back and forth between ticks
    finally:
        app.quit()


def test_a_farming_lobby_that_looked_custom_and_the_pages_role_and_killer_win(app_root, monkeypatch):
    """1.8.36 (user's diagnosis: "Rolle/Killer nicht sauber", killer read as "Aeaiily"; "Farming-Runden rutschen
    immer noch als normale Runden in die Statistik"): cross-play off makes a farming round even when the lobby
    looked like a custom game (READY without countdown) – the stats page then shows it public: farming, never a
    normal round; a real custom game stays custom. The page's role and killer win over the lobby reading, also
    for a killer not on our list; the overlay's "Heute" leaves farming rounds out of Ø kills like the overview."""
    import json
    from fogscout import app_sysinfo, history, official
    from fogscout.app import App
    from fogscout.lobby import Found
    real_start = history.period_start                             # run at midnight, the rounds just played were yesterday's
    monkeypatch.setattr(history, "period_start", lambda period, now: now - 3600 if period == "day" else real_start(period, now))
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    starts, played = [], []
    app.recorder.start_round = lambda **k: starts.append(k)
    try:
        def play(found, seconds=600):
            app._queue = {"state": "lobby", "found": found}
            app._hist_open("coal-tower", 1, "auto")
            played.append(found)                                  # matches are told apart by the second they start
            t = app._hist["t"] = app._hist["t"] - 20 + 5 * len(played)
            app._hist_close(t + seconds)
            return t

        t1 = play(Found(time.time(), None, "killer", custom=True, killer="Aeaiily", crossplay_off=True))
        assert starts[-1]["farming"] is False                     # the recording waits for the page (custom?)
        t2 = play(Found(time.time(), None, "survivor", custom=True, crossplay_off=True))
        t3 = play(Found(time.time(), 30.0, "survivor", crossplay_off=False))
        saved = {r.t: r for r in history.load(str(app_root / history.FILE))}
        assert saved[t1].farming and saved[t1].custom and saved[t2].farming and not saved[t3].farming
        with open(app_root / official.FILE, "a", encoding="utf-8") as f:
            for t, custom, role, char, kills in ((t1, False, "killer", "The Newcomer", 4),
                                                 (t2, True, "survivor", "Meg Thomas", None),
                                                 (t3, False, "killer", "The Nurse", 2)):
                d = {"t": t - 38, "map": "Coal Tower", "custom": custom, "role": role, "character": char,
                     "seconds": 600, "status": "ESCAPED" if role == "survivor" else ""}
                if kills is not None:
                    d["opp"] = [{"role": "survivor", "status": "SACRIFICED" if i < kills else "ESCAPED"}
                                      for i in range(4)]
                f.write(json.dumps(d) + "\n")
        app._joined_cache = None
        j = app._joined()
        got = {r.t: r for r in j.rounds}
        assert got[t1].farming and not got[t1].custom and got[t1].killer == "The Newcomer"
        assert got[t2].custom                                     # a real custom game stays one
        assert (got[t3].role, got[t3].killer) == ("killer", "The Nurse")      # the page over the lobby's survivor
        assert [r.t for r in history.select(j.rounds)] == [t1, t2, t3]        # 1.11.5: "Alle Rollen" has farming in
        assert [r.t for r in history.select(j.rounds, farming=False)] == [t2, t3]   # "Farming ausblenden"
        assert [r.t for r in history.select(j.rounds, role="farming")] == [t1]
        assert not app._stats_farm_candidates()
        rows = app_sysinfo.today_rows(j, time.time())
        kills = [t for row in rows for t, _c in row if "." in t and t.replace(".", "").isdigit()]
        assert kills == ["2.0"]                                   # Ø kills of the normal killer round only
        heads = lambda: [row[0][0] for row in app._today_rows(time.time())]
        app._hist, app._queue = None, {"state": "idle"}
        assert heads() == ["HEUTE ", "NORMAL ", "UHR "]               # 1.8.57: the last round (t3) was normal
        app._hist = {"t": time.time(), "farming": True}
        assert heads() == ["HEUTE ", "FARMING ", "UHR "]              # a farming round is open: farming only
        app._hist = None
    finally:
        app.quit()


def test_a_dragged_statistics_tab_shows_its_content_at_once(app_root, monkeypatch):
    """1.8.70 (user: "wenn ich drauf bleibe, passiert nichts – ich muss immer verschiedene Fenster anklicken"; the
    diagnosis showed no hang): after the tabs were dragged into another order, AutoPage.visible_keys compared the
    model's tab index with the position in the row – the tab on display counted as hidden and was never filled; its
    content came only with the next page switch. A real click in the reordered row fills the table at once."""
    import json
    from fogscout import history
    from fogscout.app import App
    from fogscout.app_qt import QtShell
    from fogscout.qt_views import Table
    monkeypatch.setattr(QtShell, "_qt_warm", lambda self: None)       # it fills every page once – not the click
    now = time.time()
    for i in range(5):
        history.append(str(app_root / "rounds.jsonl"), history.Round(t=now - 3600 * (i + 1), seconds=600,
                                                                     map_id="coal", map="Coal Tower", role="killer",
                                                                     killer="The Trapper" if i < 2 else "The Nurse"))
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    seen, failed = {}, []

    def start():
        try:
            app.qt.show_page("stats")
            app.qt.show()
            page = app.qt.forms["stats"]
            tabs_id, tw, ids = max(page._tabsets, key=lambda s: len(s[2]))
            order = list(reversed(sorted(ids, key=int)))              # every tab somewhere else
            app.qt.set_tab_order({"stats": {tabs_id: order}})
            seen["tw"], seen["want"] = tw, ids["1"]                    # model tab 1 = "Letzte Runden"
            app._stats_render()
            app.stats_killer_var.set(next(lbl for k, lbl in app._stats_killers if k == "The Trapper"))
            app._stats_render()                                        # the content changes after the build
            tw.setCurrentIndex(tw.indexOf(ids["1"]))                   # as a click on it
        except BaseException as e:
            failed.append(e)
            app.quit()

    def check():
        # 1.57.135: wait for the switch instead of a fixed 1.5 s – a slow CI runner had not got there yet
        try:
            tw = seen["tw"]
            ready = tw.currentWidget() is seen["want"] and app._stats_current_title() == "Letzte Runden"
            if not ready and time.time() < seen.setdefault("until", time.time() + 30):
                app.root.after(100, check)
                return
            assert tw.currentWidget() is seen["want"]
            assert app._stats_current_title() == "Letzte Runden" and len(app.stats_last.get_children()) == 2
            seen["rows"] = [t.topLevelItemCount() for t in tw.currentWidget().findChildren(Table)]
        except BaseException as e:
            failed.append(e)
        app.quit()

    def start_then_check():
        start()
        if not failed:
            app.root.after(300, check)

    app.root.after(300, start_then_check)
    app.root.mainloop()
    assert not failed, failed
    assert seen["rows"] == [2]                                         # in the window, not only in the model


def test_a_round_from_a_briefly_seen_lobby_with_cross_play_off_is_a_farming_round(app_root):
    """1.8.71 (user log: farming rounds stored as normal rounds, "No lobby for this round (lobby not seen)"): the
    worker sends what it saw of the lobby with the banner; with no confirmed lobby here the round takes role and
    cross-play from it. A confirmed lobby still wins."""
    from fogscout.app import App
    from fogscout.lobby import Found
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        now = time.time()
        brief = Found(now - 20, None, "survivor", crossplay_off=True, cross_looks=(1, 0))
        app._hist_open("coal", 1, "auto", lobby=brief)
        assert app._hist["farming"] and app._hist["role"] == "survivor" and app._hist["wait"] is None
        app._hist = None
        confirmed = Found(now - 60, 30.0, "killer", killer="The Nurse", crossplay_off=False)
        app._queue = {"state": "lobby", "found": confirmed}
        app._hist_open("coal", 1, "auto", lobby=brief)
        assert not app._hist["farming"] and app._hist["role"] == "killer" and app._hist["wait"] == 30.0
        app._hist = None
        app._hist_open("coal", 1, "auto")                                # no lobby at all: as before
        assert not app._hist.get("farming") and "role" not in app._hist
    finally:
        app.quit()


def test_one_box_hides_farming_rounds_in_statistics_recordings_and_clips(app_root):
    """1.8.71 (user: "Farming und normale Runden sollen bei Aufnahmen separiert werden") gave the recordings
    "Farming" and "Alle inkl. Farming" as roles; 1.11.5 (user: "die Filterung von Farming find ich kacke" →
    "überall mitzählen, Schalter zum Ausblenden"): the roles are roles again, one box "Farming ausblenden" per
    filter row – statistics, recordings, clips – all on the setting hide_farming, a click on one sets the others,
    and the setting survives a restart."""
    import json
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert [lbl for _k, lbl in app._rec_roles] == ["Alle Rollen", "Killer", "Survivor"]
        assert [lbl for _k, lbl in app._stats_roles] == ["Alle Rollen", "Killer", "Survivor", "Custom Games"]
        assert app.rec_role_var.get() == "Alle Rollen" and app._rec_filters()[2] is None
        app.rec_role_var.set("Killer")
        assert app._rec_filters()[2] == "killer" and app.clip_role_var.get() == "Alle Rollen"
        stats_box, scene_box = app._farming_vars
        assert not app._farming_hidden()
        app._context_menu = lambda items, pos, act: act("farming")     # FSC-0111: the recordings and the clips have it under „Mehr“
        app.rec_more_btn.invoke()
        assert app.rec_more_btn.cget("text") == "Mehr · 1"
        assert app._farming_hidden() and stats_box.get() and scene_box.get()
        app.settings.save()
        assert json.loads((app_root / "settings.json").read_text(encoding="utf-8"))["hide_farming"] is True
        app.clip_more_btn.invoke()
        assert not app._farming_hidden() and not stats_box.get() and not scene_box.get()
    finally:
        app.quit()


def test_the_overview_shows_the_programs_own_load(app_root):
    """1.11.3 (user: "wie viel Leistung braucht das Programm alleine?"): the system card's last row is the program's
    own CPU share and memory – with the system values off and without the game too; the tick samples once a second
    and the diagnosis names average and peak."""
    from fogscout import diagnose, overview
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.settings.set("sysinfo", "off")
        assert overview.self_row(app) is None                                   # one sample: no span yet
        app.selfload.sample(100.0, 1.0, 150 << 20)
        app.selfload.sample(101.0, 1.0 + 0.1 * app.selfload.cores, 160 << 20)   # 10 % of the machine
        rows, note = overview.system(app, 101.0, False)
        assert len(rows) == 1 and "aus" in note
        name, text, frac, colour = rows[0]
        assert (name, text, colour) == ("Fog Scout", "10.0 % CPU · 160 MB", None) and frac == pytest.approx(0.1)
        assert any("Eigene Last (nur dieser Prozess" in line for line in diagnose.collect(app).split("\n"))
        before = app.selfload.current.t
        app._selfload_tick()                                                    # a real reading, a second later
        assert app.selfload.current.t > before and app.selfload.current.rss > 0
        app._selfload_tick()                                                    # within the second: nothing new
        assert len(app.selfload.samples) == 2
    finally:
        app.quit()


def test_a_map_is_decoded_once_and_the_preview_sample_loads_in_a_thread(app_root, monkeypatch):
    """1.11.1 (user diagnosis: "Takt: layout 74 ms" at the start, "Takt: overlay 84 ms"): show_map decoded every map
    picture twice (App and PictureOverlay.set_map, ~80 ms each time a banner was read) – now once; the preview's
    sample picture (WebP decode + thumbnail, 250 ms measured in the first layout tick) is loaded in a thread, the
    tick only starts it, and a picture of a dropped sample (map style changed meanwhile) is not taken."""
    from fogscout import app as app_mod, overlay_win32
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        calls = []
        real = app_mod.load_frames

        def counted(*a, **k):
            calls.append(a[0])
            return real(*a, **k)
        monkeypatch.setattr(app_mod, "load_frames", counted)
        monkeypatch.setattr(overlay_win32, "load_frames", counted)
        mid = next(iter(app.catalog.maps))
        app.show_map(mid, 1, "manual")
        assert len(calls) == 1 and app.overlay._frames

        started = []
        monkeypatch.setattr(app_mod.threading, "Thread",
                            lambda target, args, **k: type("T", (), {"start": lambda s: started.append((target, args))})())
        app._preview_drop()
        assert app._preview_sample() is None and len(started) == 1        # the tick does not wait for the picture
        assert app._preview_sample() is None and len(started) == 1        # started once
        target, args = started[0]
        target(*args)                                                       # the thread's work
        assert app._preview_sample() is not None
        app._preview_drop()
        app._preview_sample()
        target, args = started[1]
        app._preview_drop()                                                # style changed while it loaded
        target(*args)
        assert getattr(app, "_preview_pic", None) is None                  # the old picture is not taken
    finally:
        app.quit()


def test_the_worker_decodes_a_found_map_and_the_window_thread_only_takes_it(app_root, monkeypatch):
    """1.57.20 (user: "Ich will das alles schnell läuft"; diagnosis: "Ereignis detected" 212–235 ms in the window
    thread): the worker calls App._map_prefetch in its own thread before it reports the map – the picture is in
    load_frames' cache then, show_map decodes nothing (measured here: the handler 84 → 46 ms, median of 24 maps)."""
    from fogscout import overlay
    from fogscout.app import App
    from fogscout.worker import Event
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app.worker.prefetch == app._map_prefetch
        decoded = []
        real = overlay._decode
        monkeypatch.setattr(overlay, "_decode", lambda *a: decoded.append(a[0]) or real(*a))
        overlay.clear_frames()
        mid = next(iter(app.catalog.maps))
        app._map_prefetch(mid, 1)                                          # in the worker's thread
        assert len(decoded) == 1
        app._dispatch(Event("detected", dict(lobby=None, map_id=mid, variant=1, probability=1.0,
                                             variant_probability=1.0, name_text="X", realm_text="Y", frames=3,
                                             name_fit=0.0, unsure=False, latency=0.1)))
        assert app.current and app.current[0] == mid and len(decoded) == 1    # taken from the cache
        app._map_prefetch("no-such-map", 1)                               # an unknown map: nothing, no error
    finally:
        overlay.clear_frames()
        app.quit()


def test_a_changed_history_is_joined_in_a_thread_before_the_next_map_asks_for_it(app_root, monkeypatch):
    """1.57.22 (diagnosis: "Ereignis detected 434 ms", of it "Statistik: Runden und Matches laden 272 ms"): after
    rounds.jsonl changed, the overlay tick joins rounds and matches in a thread; the window's _joined() only takes
    the result – and never one that is older than the files."""
    import threading
    from fogscout import history
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._joined()
        app._hist_open("coal-tower", 1, "auto")
        app._hist_close(app._hist["t"] + 300)                       # the round is written: the file changed
        where = []
        real = app._official_join
        monkeypatch.setattr(app, "_official_join",
                            lambda snap=None: where.append(threading.current_thread().name) or real(snap))
        app._join_looked = -1e9
        app._joined_ahead_tick()
        app._join_thread.join(10)
        assert where == ["stats-join"]
        app._joined_ahead_tick()                                    # nothing new: no second thread
        assert len(app._joined().rounds) == len(history.load(app._hist_path())) and where == ["stats-join"]
        app._hist_open("coal-tower", 1, "auto")
        app._hist_close(app._hist["t"] + 300)                       # changed again, no tick yet
        assert len(app._joined().rounds) == len(history.load(app._hist_path()))
        assert where == ["stats-join", threading.current_thread().name]    # joined here: never an older state
    finally:
        app.quit()


def test_the_loadouts_hide_with_the_map_when_dbd_is_not_in_front(app_root):
    """1.57.23 (user's screenshot of a controller menu with the setting "Nur zeigen, wenn DBD das aktive Fenster ist":
    the map was hidden, the loadouts row stayed on its own in the middle of the screen): whatever hides the map –
    another window in front, a menu, hidden by hand – hides the loadouts too."""
    import types
    from fogscout.app import App
    from fogscout.app_loadouts import SAMPLE
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.loadouts_win = types.SimpleNamespace(editing=False)
        app.settings["overlay"]["show_loadouts"] = True
        app.show_map(next(iter(app.catalog.maps)), 1, "manual")
        app._loadout_board, app._loadout_gen = SAMPLE, app.worker.watch_gen
        app._map_reason = None
        assert app._loadouts_board() == (SAMPLE, False)
        app._map_reason = "aktives Fenster ist Browser"
        assert app._loadouts_board() == (None, False)
        # 1.57.40 (user: "wieso verschwindet die perk ansicht immer wenn ich ins menü gehe? Die soll drin bleiben"):
        # DBD's pause menu and the map's menu pause leave them on
        app._map_reason, app._map_by_menu, app.menu_paused = "Menü offen", True, True
        app.worker.menu_open = True
        assert app._loadouts_board() == (SAMPLE, False)
        app._map_by_menu = False
        app._map_reason = "aktives Fenster ist Browser"
        assert app._loadouts_board() == (None, False)
    finally:
        app.loadouts_win = None
        app.quit()


def test_own_presets_are_saved_listed_applied_and_deleted(app_root):
    """1.57.42 (user: "Kannst du mir Preset möglichkeiten geben? falls ich 1920x1080 oder meine normale grösse
    spiele?" – "Gerne"): the layout in use under a name, listed in the box "Vorlage" after the program's presets,
    applied like one (undo works), deleted again; without a name nothing is saved."""
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.inform_calls = []
        app._inform = lambda title, text: app.inform_calls.append(text)
        app.own_preset_var.set("   ")
        app._own_preset_save()
        assert app.settings.get("own_presets") == {} and len(app.inform_calls) == 1
        o = app.settings["overlay"]
        o["loadouts_scale"], o["pos_x"] = 1.4, 0.2
        app.own_preset_var.set("  Turnier  1080 ")
        app._own_preset_save()
        assert set(app.settings.get("own_presets")) == {"Turnier 1080"}
        label = app._own_label("Turnier 1080")
        assert app.preset_cb.cget("values")[-1] == label and app.preset_var.get() == label
        o["loadouts_scale"], o["pos_x"] = 0.8, 0.5
        app._preset_apply()
        assert (o["loadouts_scale"], o["pos_x"]) == (1.4, 0.2)
        app.undo_layout()
        assert (o["loadouts_scale"], o["pos_x"]) == (0.8, 0.5)
        app._own_preset_delete()
        assert app.settings.get("own_presets") == {} and label not in app.preset_cb.cget("values")
    finally:
        app.quit()


def test_the_presets_say_what_is_saved_and_the_points_take_a_direction(app_root):
    """FSC-0082 on the whole program (the logic alone: tests/test_overlay_presets.py, test_scoreview.py): "Speichern"
    is grey until an own preset is picked and asks before it writes; the line below the choice says whether the
    layout still is that preset; "Ausrichtung" follows the look of the points and is grey for the one line."""
    from fogscout import layoutmem
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        for key in ("ov.preset_save", "ov.preset_state", "ov.score_dir", "ov.score_dir.label"):
            assert key in app._qt_reg, key
        asked = []
        app._ask = lambda title, text, retry, **kw: asked.append(text) or True
        assert app.preset_save_btn.instate(["disabled"])
        app.own_preset_var.set("Turnier")
        app._own_preset_save()
        assert app.preset_save_btn.instate(["!disabled"]) and not asked
        app._preset_state_tick()
        assert "Vorlage: Turnier · gespeichert" in app.preset_state_var.get()
        app._set_size("map", 55)
        app._preset_state_tick()
        assert "Vorlage: Turnier · geändert, nicht gespeichert" in app.preset_state_var.get()
        app._preset_save()
        app._preset_state_tick()
        assert len(asked) == 1 and "Vorlage: Turnier · gespeichert" in app.preset_state_var.get()
        assert layoutmem.matches(app.settings.data, app.settings.get("own_presets")["Turnier"])
        assert app.score_dir_var.get() == "Quer (nebeneinander)" and app.settings["overlay"]["score_dir"] == "auto"
        app.score_style_var.set("Balken")
        app._score_style_changed()
        assert app.score_dir_var.get() == "Hoch (untereinander)"
        app.score_dir_var.set("Quer (nebeneinander)")
        app._score_dir_changed()
        assert app.settings["overlay"]["score_dir"] == "across"
        app.score_style_var.set("Eine Zeile")
        app._score_style_changed()
        assert app.score_dir_cb.cget("state") == "disabled" and app.settings["overlay"]["score_dir"] == "across"
    finally:
        app.quit()


def test_the_overview_picture_of_a_found_map_is_made_by_the_worker(app_root, monkeypatch):
    """1.57.34 (user: "Weiter mit Optimierungen"): with the map's picture the worker makes the overview's picture
    too – the window's thread only takes it (a map change 39 → 27 ms there, median of 12 maps); a picture of
    another map is never taken."""
    import threading
    from PIL import Image
    from fogscout.app import App
    from fogscout.worker import Event
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        mids = list(app.catalog.maps)[:2]
        where = []
        real = Image.Image.thumbnail
        monkeypatch.setattr(Image.Image, "thumbnail",
                            lambda self, *a, **k: where.append(threading.current_thread().name) or real(self, *a, **k))
        done = threading.Thread(target=app._map_prefetch, args=(mids[0], 1), name="worker-like")
        done.start()
        done.join()
        app._dispatch(Event("detected", dict(lobby=None, map_id=mids[0], variant=1, probability=1.0,
                                             variant_probability=1.0, name_text="X", realm_text="Y", frames=3,
                                             name_fit=0.0, unsure=False, latency=0.1)))
        assert app._overview_thumb() is app._thumb_ahead[1]
        assert "worker-like" in where and threading.main_thread().name not in where   # never the window's thread
        app.show_map(mids[1], 1, "manual")                                # not prefetched: made here, as before
        assert app._overview_thumb() is not None and app._overview_thumb() is not app._thumb_ahead[1]
    finally:
        app.quit()


def test_a_search_on_the_maps_page_filters_at_once_without_building_the_tiles_anew(app_root):
    """1.8.72: the page's search went into the event queue and showed its hits with the next overlay tick
    (≤ 250 ms later) by building every tile anew; now the App filters the one grid as soon as the event is in."""
    import json
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.qt.show_page("maps")
        app._qt_refresh(force=True)
        page = app.qt.maps
        tiles = dict(page._tiles)
        assert len(tiles) == len(app._qt_map_items(search=False)) and len(page.visible_tiles()) == len(tiles)
        app._qt_event("search", "coal")                      # what _poll does with the page's ("search", text)
        shown = [t.key for t in page.visible_tiles()]
        assert shown and all("coal" in app.catalog.maps[m].name.lower() for m, _v in shown)
        assert page._tiles == tiles                           # filtered, not rebuilt
        assert app._list_items[0] == shown[0]                 # the hotkeys walk the hits
        app._qt_event("search", "")
        assert len(page.visible_tiles()) == len(tiles) and page._tiles == tiles
    finally:
        app.quit()


def test_rounds_with_a_farming_partner_count_as_farming_by_a_right_click_on_the_opponent(app_root):
    """1.8.73 (user: the opponents tab showed "Slasher 38×" – "das kommt safe vom Farmen"): a character picked in
    "Gegner" as farming partner makes every match with that character a farming round (older ones too, display
    only like the farming region). 1.11.5: it stays in the main count until "Farming ausblenden" moves it into the
    column "Farming"."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    t = time.time() - 7200
    ms = []
    for i, killer in enumerate(("Slasher", "The Nurse")):
        history.append(str(app_root / "rounds.jsonl"), history.Round(t + i * 1800, 600, "coal", "Coal Tower",
                                                                     role="survivor"))
        ms.append(official.Match(t=t + i * 1800 - 38, map="Coal Tower", role="survivor", seconds=560,
                                 status="Escaped", opp=[official.Player(role="killer", character=killer,
                                                                        status="Escaped")]))
    official.merge(str(app_root / official.FILE), ms)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_select("Gegner")
        app._stats_render()
        rows = lambda: [app.stats_opp.item(c, "values")[0] for c in app.stats_opp.get_children()]   # noqa: E731
        assert rows() == ["Schlitzer", "Krankenschwester"] and app.stats_opp.get_children()[0] == "killer\tSlasher"   # by name
        app.stats_opp.selection_set("killer\tSlasher")
        items = app._stats_opp_menu_items()
        assert [it[0] for it in items] == ["opp_on:Slasher"] and "Farming" in items[0][1]
        app._stats_opp_menu_act("opp_on:Slasher")
        assert app.settings.get("farming_opponents") == ["Slasher"]
        j = app._joined()
        assert [r.farming for r in j.rounds] == [True, False]
        # 1.8.81: the partner stays listed; 1.11.5: in "Begegnungen" as long as farming counts, with "Farming
        # ausblenden" its rounds move into the column "Farming"
        vals = lambda: {c.split("\t")[1]: app.stats_opp.item(c, "values") for c in app.stats_opp.get_children()}  # noqa: E731
        assert rows() == ["Schlitzer", "Krankenschwester"] and vals()["Slasher"][2] == 1 and vals()["Slasher"][7] == "–"
        assert vals()["The Nurse"][2] == 1 and vals()["The Nurse"][7] == "–"
        assert any("„Slasher“ gilt jetzt als Farming-Gegner – 1 Runden" in e[2] for e in app._log_entries)
        assert app.farm_opp_var.get().startswith("Slasher · ") and "Farming-Gegner" not in app.farm_opp_var.get()   # (the row's own name)
        app.settings.set("hide_farming", True)
        app._stats_render()
        assert rows() == ["Schlitzer", "Krankenschwester"] and vals()["Slasher"][2] == 0 and vals()["Slasher"][7] == 1   # not twice
        app.settings.set("hide_farming", False)
        app._stats_render()
        app.stats_opp.selection_set("killer\tThe Nurse")
        assert [it[0] for it in app._stats_opp_menu_items()] == ["opp_on:The Nurse"]
        app._stats_opp_menu_act("opp_off:Slasher")                        # not marked: taken off again
        assert app.settings.get("farming_opponents") == [] and [r.farming for r in app._joined().rounds] == [False, False]
        assert rows() == ["Schlitzer", "Krankenschwester"] and "Slasher" not in app.farm_opp_var.get()
    finally:
        app.quit()


def test_the_right_click_on_an_opponent_reaches_the_menu_through_the_qt_table(app_root):
    """1.8.74 (user: "das geht nicht"): the opponents table was not selectable, and the Qt table opens no row menu
    on a NoSelection table – the right click of 1.8.73 never reached the App. The whole chain: Qt row menu →
    events → the model's marking → the App's menu → the picked entry marks the farming partner."""
    import json
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QTreeWidget
    from fogscout import history, official
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    t = time.time() - 7200
    history.append(str(app_root / "rounds.jsonl"), history.Round(t, 600, "coal", "Coal Tower", role="survivor"))
    official.merge(str(app_root / official.FILE), [official.Match(
        t=t - 38, map="Coal Tower", role="survivor", seconds=560, status="Escaped",
        opp=[official.Player(role="killer", character="Slasher", status="Escaped")])])
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        qapp = app.qapp
        app.qt.show_page("stats")
        app._stats_select("Gegner")
        app._stats_render()
        for _n in range(3):                       # the tab row follows the model, then the table gets its rows
            app._qt_refresh(force=True)
            qapp.processEvents()
        kind, table, _extra = app.qt.forms["stats"].controls[str(app.stats_opp)]
        assert kind == "table" and table.selectionMode() != QTreeWidget.NoSelection
        item = next(table.topLevelItem(k) for k in range(table.topLevelItemCount())
                    if table.topLevelItem(k).data(0, Qt.UserRole) == "killer\tSlasher")
        menus = []
        app.qt.popup_menu = lambda items, pos: menus.append(items)
        table._row_menu(table.visualItemRect(item).center())            # the right click on the row
        app._poll()                                                       # the events it posted
        assert menus and [it[0] for it in menus[-1]] == ["opp_on:Slasher"]
        app._menu_act("opp_on:Slasher")                                   # the entry picked in the menu
        assert app.settings.get("farming_opponents") == ["Slasher"]
        assert [r.farming for r in app._joined().rounds] == [True]
    finally:
        app.quit()


def test_the_detection_page_went_into_the_settings_and_the_log(app_root):
    """1.8.78 (UI review point 3: nine pages, "Erkennung" held three check boxes, the game languages and the
    technical part): the detection's cards are on the settings page, "Erweitert" at the foot of the log page
    (folded, as before), the stats check in the card "Offizielle Match-Daten" and filled when the settings open."""
    import json
    from fogscout import qt_window
    from fogscout.app import App
    from fogscout.app_qt import ui_layout, ui_shown
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert not hasattr(app, "tab_detect") and "detect" not in dict(qt_window.PAGES)
        assert "detect" not in qt_window.AUTO_PAGES and len(app.nb.tabs()) == len(qt_window.PAGES) - 1   # no overview tab
        keys = qt_window.page_keys("settings")
        assert {"st.detect", "st.det_auto", "st.det_hide", "st.det_menu", "st.langs", "det.lang.en", "det.lang.tr",
                "st.more.off_check", "st.det_tech", "st.det_wgc", "st.det_rate"} <= keys
        assert all(k in app._qt_reg for k in keys)                       # every key names a widget the App made
        # the troubleshooting tools: in the log tab's model, hidden until "Erweitert" is unfolded; the settings
        # window capture and scan rate are not there any more (1.38.12: Einstellungen → Erkennung → Technik)
        reg = {}
        ui_layout(app.tab_log, reg)
        assert str(app.adv_frame) in reg and not ui_shown(app.adv_frame)
        assert str(app._qt_reg["st.det_wgc"]) not in reg and str(app._qt_reg["st.det_rate"]) not in reg
        app._toggle_advanced()
        assert ui_shown(app.adv_frame) and app.settings["show_advanced"] is True
        # opening the settings fills the stats check (no data: one line, no pointer to a page that is gone)
        assert app.off_check_var.get() == ""
        app.nb.select(app.tab_settings)
        app._tab_changed()
        assert app.off_sum_var.get() == "Noch keine offiziellen Daten." and app.off_check_var.get() == ""
    finally:
        app.quit()


def test_an_update_shows_what_is_new_once(app_root):
    """1.8.79: the first start only remembers the version; a start with another version remembered lists the
    HISTORY.md rows after it on the overview until "Verstanden"."""
    import json
    from fogscout import __version__, overview
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app.settings["seen_version"] == __version__ and app._news == []
    finally:
        app.quit()
    (app_root / "HISTORY.de.md").write_text("| A 1.0.1 (alt) | x |\n| B 1.0.2 (Anlass) – neu | x |\n", encoding="utf-8")
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "seen_version": "1.0.1"}),
                                            encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app._news == [("1.0.2", "B", "neu")] and app.settings["seen_version"] == "1.0.1"
        o = overview.overview_model(app, time.time(), is_win=False)
        assert o.news == [("1.0.2", "B", "neu")] and o.news_since == "Neu seit 1.0.1"
        app._qt_event("news_seen")
        assert app._news == [] and app.settings["seen_version"] == __version__
        assert overview.overview_model(app, time.time(), is_win=False).news == []
    finally:
        app.quit()


def test_the_history_is_copied_before_it_is_cleared(app_root):
    """1.8.80: the start copies rounds.jsonl/official.jsonl to backup/ (in a thread; here the worker is run in
    line), the settings' hint counts the copies, and "Verlauf löschen" takes one more copy first."""
    import json
    from fogscout import backups, history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    history.append(str(app_root / "rounds.jsonl"), history.Round(time.time() - 900, 600, "coal", "Coal Tower"))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        end = time.time() + 10
        while time.time() < end and not os.path.isdir(app_root / "backup"):       # the start's thread
            time.sleep(0.05)
        for t in threading.enumerate():   # … finished: its write_atomic temp file is gone (CI saw it listed)
            if t.name == "backup":
                t.join(timeout=10)
        app._backup_done(backups.snapshot(str(app_root)))                       # nothing new: only the hint
        names = sorted(os.listdir(app_root / "backup"))
        assert len(names) == 1 and names[0].startswith("rounds-") and "1 Datei," in app.backup_var.get()   # 1.25: not "1 Dateien"
        app._ask = lambda *a, **k: True
        app._stats_clear()
        names = sorted(os.listdir(app_root / "backup"))
        assert len(names) == 2 and any(n.endswith("-vorher.jsonl") for n in names)
        assert not os.path.exists(app_root / "rounds.jsonl")
        assert "2 Dateien" in app.backup_var.get()
        assert any("Sicherung: rounds-" in e[2] and "-vorher.jsonl" in e[2] for e in app._log_entries)
    finally:
        app.quit()


def test_the_search_finds_statistics_tabs_and_log_categories(app_root):
    """1.8.82 (UI review idea 5): the search field (Ctrl+F) also lists the statistics' groups and parts and the
    log's categories; going to a statistics part opens its group and the part, and the model follows."""
    import json
    from fogscout import history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    # 1.11.14: one round – without any the statistics show their empty note instead of the tabs
    history.append(str(app_root / "rounds.jsonl"), history.Round(time.time() - 900, 600, "coal", "Coal Tower"))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._qt_event("search_open")                                      # every page built and filled
        app.qapp.processEvents()
        app._qt_refresh(force=True)
        app.qt.update_search_index()
        found = app.qt._found
        assert "Gegner  ·  Statistik" in found and "Gegner & Builds  ·  Statistik" in found
        assert "Letzte Runden  ·  Statistik" in found and "Overlay  ·  Log" in found      # a log category
        assert app._stats_current_title() == "Übersicht"
        app.qt.go_to_found("Gegner  ·  Statistik")
        for _i in range(5):
            app.qapp.processEvents()
            app._poll()
        assert app.qt.current_key() == "stats" and app._stats_current_title() == "Gegner"
        assert app.stats_nb.tab(app.stats_nb.select(), "text") == "Gegner & Builds"
    finally:
        app.quit()


def test_a_round_without_hwinfo_is_said_once_per_dbd_start(app_root):
    """1.8.86 (user: empty CPU columns in the statistics): with the system values on and DBD running, the log says
    once per DBD start that HWiNFO is not running – after HWINFO_WAIT_S, not again until DBD was closed."""
    import json
    from fogscout import app_sysinfo
    from fogscout.app import App
    from fogscout.sysinfo import Snapshot
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        told = lambda: sum(1 for e in app._log_entries if "HWiNFO läuft nicht" in e[2])   # noqa: E731
        now = time.time()
        app.game = object()
        app.sysmon.active = True
        app.sysmon.snapshot = Snapshot(cpu_load=10, t=now)
        app._hwinfo_check(now)
        app._hwinfo_check(now + app_sysinfo.HWINFO_WAIT_S - 1)
        assert told() == 0
        app.sysmon.snapshot = Snapshot(cpu_load=10, t=now + app_sysinfo.HWINFO_WAIT_S)
        app._hwinfo_check(now + app_sysinfo.HWINFO_WAIT_S)
        app._hwinfo_check(now + app_sysinfo.HWINFO_WAIT_S + 30)
        assert told() == 1                                               # once
        app.game = None
        app._hwinfo_check(now + 100)                                     # DBD gone: the next start may say it again
        app.game = object()
        app.sysmon.snapshot = Snapshot(cpu_load=10, t=now + 200)
        app._hwinfo_check(now + 200)
        app.sysmon.snapshot = Snapshot(cpu_load=10, t=now + 200 + app_sysinfo.HWINFO_WAIT_S)   # a fresh reading
        app._hwinfo_check(now + 200 + app_sysinfo.HWINFO_WAIT_S)
        assert told() == 2
        app.sysmon.snapshot = Snapshot(cpu_load=10, t=now + 300, hwinfo=True)       # HWiNFO there: never
        app.game = None
        app._hwinfo_check(now + 300)
        app.game = object()
        app._hwinfo_check(now + 300)
        app._hwinfo_check(now + 400)
        assert told() == 2
    finally:
        app.quit()


def test_the_game_capture_box_reaches_the_setting_and_the_recorder(app_root):
    """1.11.7: "Dafür die OBS-Spielaufnahme verwenden" → setting rec_capture "game" → Config.capture; off again
    → "window". The setting comes back after a restart."""
    import json
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "rec_capture": "game"}),
                                            encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app.rec_game_var.get() and app._rec_cfg().capture == "game"
        app.rec_game_var.set(False)
        app._rec_setting()
        assert app.settings.get("rec_capture") == "window" and app._rec_cfg().capture == "window"
        app.rec_game_var.set(True)
        app._rec_setting()
        assert app.settings.get("rec_capture") == "game"
    finally:
        app.quit()


def test_a_role_read_on_the_second_look_corrects_the_round_just_saved(app_root):
    """1.11.8: match_end without a role saves the round with the lobby's role (here none); the worker's later
    "result_role" for that end sets it – only for the round of that end (gen), a custom game stays one."""
    from types import SimpleNamespace as NS
    from fogscout import history
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        t0 = time.time() - 700
        app._hist = {"t": t0, "map_id": "coal", "map": "Coal Tower", "custom": True}
        app._event(NS(kind="match_end", data={"gen": None, "t": t0 + 600, "role": None}))
        assert history.load(str(app_root / "rounds.jsonl"))[0].role == ""
        app._event(NS(kind="result_role", data={"gen": (99, "x"), "t": t0 + 600, "role": "killer"}))
        assert history.load(str(app_root / "rounds.jsonl"))[0].role == ""          # another end: ignored
        app._event(NS(kind="result_role", data={"gen": None, "t": t0 + 600, "role": "killer"}))
        r = history.load(str(app_root / "rounds.jsonl"))[0]
        assert (r.role, r.custom) == ("killer", True) and app._queue.get("role") == "killer"
        assert any("zweiter Blick" in e[2] for e in app._log_entries)
    finally:
        app.quit()


def test_the_dropouts_of_older_rounds_stay_in_the_statistics(app_root):
    """1.11.9: "3× Aussetzer" next to the ping. 1.57.196: nothing measures them any more, the stored ones stay."""
    from fogscout import history
    from fogscout.app import App
    history.append(str(app_root / "rounds.jsonl"), history.Round(
        time.time() - 700, 600, "coal", "Coal Tower", role="killer", region="eu-central-1", ping=28.0, stalls=3,
        stall_max=0.9))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        r = history.load(str(app_root / "rounds.jsonl"))[0]
        assert (r.region, r.ping, r.stalls, r.stall_max) == ("eu-central-1", 28.0, 3, 0.9)
        assert app._server_cell(r).endswith("· 3× Aussetzer") and app._server_cell(history.Round(0, 1, "a", "A")) == "–"
        app._hist_open("coal", "Coal Tower", "manual")
        assert "pings" not in app._hist and not any("stall" in k for k in app._hist)
    finally:
        app.quit()


def test_the_statistics_filters_fold_away_count_and_reset(app_root):
    """1.11.14 (user picked "Filterzeile entschlacken" and "Segment-Schalter"): period and role stay in the row,
    region/killer/map/mode/farming sit behind "Filter ▾" – the button counts the set ones and the row opens by itself
    while one is set (a click on the dashboard sets the map); "Filter zurücksetzen" shows only while any filter is
    set and puts every one back. The four groups are a segment switch in the window."""
    import json
    from fogscout import history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    history.append(str(app_root / "rounds.jsonl"), history.Round(time.time() - 900, 600, "coal", "Coal Tower"))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        assert not app.stats_more_row.winfo_manager() and not app.stats_reset_btn.winfo_manager()
        assert app.stats_filter_btn.cget("text") == "Filter" and app.stats_filter_btn._dbdms_glyph == "chevron_down"
        app._stats_more_toggle()
        assert app.stats_more_row.winfo_manager() and app.stats_filter_btn.cget("text") == "Filter"
        assert app.stats_filter_btn._dbdms_glyph == "chevron_up"                 # 1.24: a drawn chevron, not "▴"
        app._stats_more_toggle()
        # 1.57.99 (draft H): a hidden filter set shows as a chip with × – the row stays shut
        app._dash_clicked(("map", "Coal Tower"))
        assert not app.stats_more_row.winfo_manager() and app.stats_filter_btn.cget("text") == "Filter (1)"
        assert app.stats_reset_btn.winfo_manager() and app.stats_chips.winfo_manager()
        chip = app.stats_chip_btns["map"]
        assert chip.winfo_manager() and chip.cget("text") == "Map: Kohlelager" and chip._dbdms_tip()
        chip.invoke()                                                  # the chip drops its filter
        assert app.stats_map_var.get() == "Alle Maps" and not app.stats_chips.winfo_manager()
        app._dash_clicked(("map", "Coal Tower"))
        app.stats_period_var.set(app._stats_periods[1][1])
        app._farming_vars[0].set(True)
        app._farming_switch(app._farming_vars[0])
        assert app.stats_filter_btn.cget("text") == "Filter (2)"
        app._stats_filters_reset()
        assert app.stats_map_var.get() == "Alle Maps" and app.stats_period_var.get() == app._stats_periods[0][1]
        assert not app._farming_hidden() and not app.stats_reset_btn.winfo_manager()
        assert not app.stats_more_row.winfo_manager() and app.stats_filter_btn.cget("text") == "Filter"
        assert app.stats_filter_btn._dbdms_tip() and app.stats_reset_btn._dbdms_tip()
        page = app.qt.forms["stats"]
        seg = [tw for _k, tw, _p, _w in page._tabs if tw.objectName() == "segments"]
        assert len(seg) == 1 and seg[0].count() == 4 and seg[0].tabBar().objectName() == "segbar"
        assert all(tw.tabBar().isHidden() for _k, tw, _p, _w in page._tabs)     # 1.57.99: no tab rows
    finally:
        app.quit()


def test_the_server_regions_show_the_ping_beside_the_name_fastest_first(app_root):
    """1.11.14 (user picked "Ping neben dem Namen, sortierbar"): after a measurement each group lists its fastest
    region first (unanswered last), before one in the table's own order. 1.57.105 (draft "Server A"): one card per
    continent with a tick for the group and a ping bar per region; "schnellste" at the fastest of all; a tick on a
    region or a continent toggles like before."""
    from fogscout import regions
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._srv_refresh = lambda *a, **k: app._srv_render()                  # never the real hosts file
        app.srv_ping = {}
        app._srv_render()
        group = regions.GROUPS[0]
        codes = [c for c, _n, g in regions.REGIONS if g == group]
        card = lambda: next(g for g in app.srv_cards.data if g["id"] == f"g:{group}")   # noqa: E731
        assert [g["id"] for g in app.srv_cards.data] == [f"g:{g}" for g in regions.GROUPS]
        assert [r["id"][2:] for r in card()["rows"]] == codes and card()["check"] == "on"
        fake = {c: {"ms": 200.0 - 10 * i} for i, c in enumerate(codes)}
        fake[codes[-1]] = {"ms": None}                                        # no answer: last
        app._srv_ping_done(fake)
        rows = card()["rows"]
        assert [r["id"][2:] for r in rows] == list(reversed(codes[:-1])) + [codes[-1]]
        assert rows[0]["ms"] == 200 - 10 * (len(codes) - 2) and rows[0]["best"] and not rows[1]["best"]
        app.srv_cards.command(rows[0]["id"])                                  # a region's tick
        assert card()["check"] == "part" and not next(r for r in card()["rows"] if r["id"] == rows[0]["id"])["check"]
        app.srv_cards.command(f"g:{group}")                                   # the continent's name: all again
        assert card()["check"] == "on"
        assert app._srv_word("frei", True) == "erlaubt" and app._srv_word("gesperrt", False) == "gesperrt"
        assert app._srv_word("frei", False) == "wird gesperrt" and app._srv_word(None, True) == "–"
        assert app._srv_word("gesperrt (fremd)", True) == "wird erlaubt"
    finally:
        app.quit()


def test_empty_statistics_and_recordings_say_the_next_step(app_root):
    """1.11.14 (user picked "leere Zustände mit Handlung"): without a round the statistics show a short note (with
    "Match-Daten einrichten …" while no match data came) instead of filters and empty tabs – the first round brings
    them back; without recordings or clips the recordings page shows "Aufnahmen einrichten …" (recording off)."""
    import json
    from fogscout import history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        assert app.stats_empty.winfo_manager() and app.stats_empty_btn.winfo_manager()
        assert not app.stats_nb.winfo_manager() and not app.stats_filter_btn.master.winfo_manager()
        assert app.stats_empty_btn._dbdms_tip()
        from fogscout.app_qt import ui_layout
        assert ui_layout(app.stats_nb, {})["fill"]                # hidden for now, still fills the page later
        app._farming_set(True)                                   # a hidden filter set: its row stays away too
        app._stats_render()
        assert not app.stats_more_row.winfo_manager()
        app._farming_set(False)
        history.append(str(app_root / "rounds.jsonl"), history.Round(time.time() - 900, 600, "coal", "Coal Tower"))
        app._stats_render()
        assert not app.stats_empty.winfo_manager() and app.stats_nb.winfo_manager()
        assert app.stats_filter_btn.master.winfo_manager()
        app._rec_render(force=True)
        assert app.rec_setup_btn.winfo_manager() and not app.rec_nb.winfo_manager()
        assert app.rec_setup_btn._dbdms_tip() and app.rec_empty_var.get() == ""
    finally:
        app.quit()


def test_the_screenshots_tab_lists_pictures_and_opens_the_picture_editor(app_root, tmp_path):
    """1.12 (user: "Screenshots die ich mit F12 mache" → "lass es ruhig auf F12"): the recordings page has a tab
    "Screenshots" – Steam's DBD folder (or an own one) read only, plus the copies edited here; "Bild bearbeiten …"
    opens the picture editor, whose saved copy shows up as "Bearbeitet"; the empty-page note stays away while there
    are pictures."""
    import json
    import os
    from PIL import Image
    from fogscout import qt_gallery
    from fogscout.app import App
    shots = tmp_path / "shots"
    shots.mkdir()
    Image.new("RGB", (320, 180), (90, 30, 30)).save(shots / "20261025_1.jpg")
    (shots / "notes.txt").write_text("x", encoding="utf-8")
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "shots_folder": str(shots)}),
                                            encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._rec_render(force=True)
        assert [(os.path.basename(s.path), s.source) for s in app._shot_items] == [("20261025_1.jpg", "own")]
        assert app.rec_nb.winfo_manager() and not app.rec_setup_btn.winfo_manager()     # pictures: the tabs show
        assert app.shot_src_var.get() == "1 Bild · Eigener Ordner" and app.shot_steam_btn.winfo_manager()
        assert not app.shot_sel_row.winfo_manager()
        # 1.12.2: a gallery of tiles in the page's host – a click picks, a double click opens the editor
        app.rec_nb.select(app.rec_nb.tabs()[2])
        app.qt.show_page("recordings")
        app._shots_render()
        gallery = app.qt.host(str(app.shot_host)).content
        assert gallery.paths() == [str(shots / "20261025_1.jpg")] and gallery.height() >= gallery.row_height() > 150
        assert gallery.item(0).data(qt_gallery.INFO_ROLE)[2] == ""                         # no badge: not edited
        gallery.load_all()
        assert not gallery.pixmap(str(shots / "20261025_1.jpg")).isNull()
        gallery.item(0).setSelected(True)                                                  # a click
        assert app._shot_sel == str(shots / "20261025_1.jpg")
        assert app.shot_sel_row.winfo_manager() and app.shot_edit_btn._dbdms_tip()
        out_dir = tmp_path / "edited"
        app._shot_edit_dir = lambda: str(out_dir)
        gallery.itemActivated.emit(gallery.item(0))                                        # a double click
        win = app._clip_windows[-1]
        assert win.path == str(shots / "20261025_1.jpg")
        win.turn(1)
        win.save()
        win.wait_saved()                                                   # 1.12.1: saved in a thread
        assert os.listdir(out_dir) == ["20261025_1 – bearbeitet.png"]
        assert Image.open(out_dir / "20261025_1 – bearbeitet.png").size == (180, 320)
        assert sorted(s.source for s in app._shot_items) == ["edited", "own"]               # refreshed on save
        assert app._shot_sel == str(shots / "20261025_1.jpg")                                # the pick stays
        badges = [gallery.item(i).data(qt_gallery.INFO_ROLE)[2] for i in range(gallery.count())]
        assert sorted(badges) == ["", "Bearbeitet"]
        app.shot_kind_var.set("Bearbeitet")
        app._shots_render()
        assert [os.path.basename(p) for p in gallery.paths()] == ["20261025_1 – bearbeitet.png"]
        assert app._shot_sel is None and not app.shot_sel_row.winfo_manager()            # the pick is filtered out
        win.close()
        app._shot_steam_folder()
        assert app.settings.get("shots_folder") == "" and not app.shot_steam_btn.winfo_manager()
    finally:
        app.quit()


def test_the_recording_card_is_drawn_once_when_the_page_is_built(app_root):
    """1.55.7 (audit V-5): the card was built saying "Warte auf OBS …" and showing, and only the first tick of the
    shown page hid it while recordings were off – it flashed. Built, it already says how things are."""
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app.rec_state_var.get() == "Aufnahmen sind aus." and not app.rec_card.winfo_manager()
    finally:
        app.quit()


def test_the_recording_card_and_its_hotkeys_drive_the_recorder(app_root):
    """1.15 (audit of the video system): start/stop and pause by button or hotkey go to the recorder with the open
    round's names, the card follows the recorder's events and polls OBS only while the page is shown."""
    import json
    from fogscout import config, hotkeys
    from fogscout.app import App
    assert config.DEFAULTS["hotkeys"]["record_toggle"] == "f9" and hotkeys.game_only("f9")
    assert config.DEFAULTS["hotkeys"]["record_pause"] == "f10"
    (app_root / "settings.json").write_text(json.dumps({"rec_on": True, "welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    calls = []
    for name in ("record_start", "record_stop", "record_pause", "poll", "mark"):
        setattr(app.recorder, name, lambda *a, _n=name, **m: calls.append((_n, a, m)))
    toasts = []
    app.toast.show = lambda title, text, seconds=8.0: toasts.append(title)
    try:
        app._hist = {"t": 99.0, "map": "Coal Tower", "map_id": "coal", "role": "killer", "killer": "Nurse"}
        app._hotkey("record_toggle")
        assert calls == [("record_start", (), {"t": 99.0, "label": "Coal Tower", "map_id": "coal", "role": "killer",
                                                "killer": "Nurse", "farming": False, "source": 99.0})]
        assert toasts == ["Aufnahme gestartet"]
        app.record_pause_toggle()                                  # nothing on air (the fake never started): a note
        assert len(calls) == 1
        app.recorder.active = {"t": 99.0, "label": "Coal Tower", "map_id": "coal", "since": time.time(), "marks": []}
        app._rec_event("started", {"t": 99.0, "manual": True})
        app._hotkey("record_pause")
        assert calls[-1] == ("record_pause", (True,), {})
        app._rec_event("paused", {"on": True})
        assert app._rec_paused
        app.rec_pause_btn.invoke()
        assert calls[-1] == ("record_pause", (False,), {})
        app.rec_mark_btn.invoke()
        assert calls[-1] == ("mark", (), {})
        app._rec_event("obs_status", {"connected": True, "recording": True, "paused": True, "ours": True,
                                      "label": "Coal Tower", "seconds": 30.0, "bytes": 0, "buffer": True,
                                      "width": 2560, "height": 1440, "fps": 60.0, "encoder": "x264 (CPU)"})
        assert app.rec_state_var.get().startswith("Pausiert · Kohlelager")
        assert app.rec_state_label._dbdms_level == "warn"                        # 1.24.3: colour + words
        assert "2560×1440" in app.rec_live_var.get() and app.rec_start_btn.cget("text") == "Aufnahme stoppen"
        assert app.rec_pause_btn.cget("text") == "Fortsetzen" and str(app.rec_mark_btn.cget("state")) == "normal"
        app.rec_start_btn.invoke()
        assert calls[-1] == ("record_stop", (), {}) and toasts[-1] == "Aufnahme wird beendet …"
        app.recorder.active = None
        app._rec_event("obs_status", {"connected": True, "recording": False, "ours": False, "buffer": False})
        assert app.rec_state_var.get() == "Bereit · Wiederholungspuffer aus"
        assert app.rec_start_btn.cget("text") == "Aufnahme starten" and str(app.rec_pause_btn.cget("state")) == "disabled"
        # polling: only on the recordings page, every STATUS_POLL_S
        n = len([c for c in calls if c[0] == "poll"])
        app.nb.select(str(app.tab_stats) if hasattr(app, "tab_stats") else app.nb.tabs()[0])
        app._rec_tab_tick()
        assert len([c for c in calls if c[0] == "poll"]) == n
        app.nb.select(str(app.tab_recordings))
        app._rec_poll_t = 0.0
        app._rec_tab_tick()
        app._rec_tab_tick()
        assert len([c for c in calls if c[0] == "poll"]) == n + 1
        # OBS unreachable: the card says so and the start button waits
        app._rec_event("obs_status", {"connected": False, "error": "x", "ours": False})
        assert app.rec_state_var.get() == "OBS nicht erreichbar" and str(app.rec_start_btn.cget("state")) == "disabled"
        assert app.rec_state_label._dbdms_level == "err" and app.rec_obs_btn.winfo_manager()   # 1.24.3: next step
        assert app.rec_obs_btn._dbdms_tip()
        app.rec_obs_btn.invoke()
        assert app._guide[0] == "obs" and app._guide[1].winfo_exists()      # FSC-0100: the window that leads through it
        app._guide[1].destroy()
        # F8 clip saved: the card names it
        app._rec_event("obs_status", {"connected": True, "recording": False, "ours": False, "buffer": True})
        app._rec_event("clip", {"ok": True, "file": "c.mp4", "seconds": 30})
        assert "letzter Clip c.mp4" in app._rec_values_text      # FSC-0111: behind the sliders
        assert not app.rec_obs_btn.winfo_manager() and app.rec_state_label._dbdms_level == ""
        # no folder and recordings off: the card says so instead of polling
        app.rec_on_var.set(False)
        app._rec_setting()
        n = len([c for c in calls if c[0] == "poll"])
        app._rec_poll_t = 0.0
        app._rec_tab_tick()
        assert len([c for c in calls if c[0] == "poll"]) == n and app.rec_state_var.get() == "Aufnahmen sind aus."
        assert not app.rec_card.winfo_manager()           # 1.24.3: the summary above says it – not twice
        app.record_toggle()
        assert toasts[-1] == "Keine Aufnahme" and calls[-1][0] != "record_start"
    finally:
        app.quit()


def test_a_fired_or_cancelled_timer_is_freed():
    """1.16.1 (audit, measured): every ``after`` left its QTimer alive for good – the lambda of the connection held
    the timer, the timer's connection the lambda, a cycle through Qt – 24 per second in the running program
    (≈ 2.9 KB each, ≈ 250 MB per hour). Fired and cancelled timers are released now."""
    import gc
    import weakref
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from PySide6.QtCore import QCoreApplication, QEvent
    from fogscout import qt_window
    from fogscout.mainloop import MainLoop
    app = qt_window.application()
    loop = MainLoop(app)
    fired = []
    made = weakref.WeakSet()                                  # every timer this loop handed out
    real_after = loop.after

    def after(ms, fn):
        t = real_after(ms, fn)
        made.add(t)
        return t
    loop.after = after

    def tick():
        fired.append(1)
        if len(fired) < 300:
            loop.after(0, tick)
    loop.after(0, tick)
    cancelled = [loop.after(10_000, tick) for _ in range(50)]
    for job in cancelled:
        loop.after_cancel(job)
    loop.after_cancel(cancelled[0])                           # twice: harmless
    deadline = time.time() + 20
    while len(fired) < 300 and time.time() < deadline:
        app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)   # what the real loop does by itself
    del cancelled
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    gc.collect()
    gc.collect()
    assert len(fired) == 300 and loop._jobs == set()
    assert len(made) <= 2, len(made)                          # not 350: fired and cancelled timers are gone


def test_the_search_finds_the_folded_advanced_part_and_opens_it(app_root):
    """1.23 (audit, prompt.md): Log › „Erweitert“ is folded by default – the search skipped its button (and the
    folded tick boxes). Its name and what it holds (debug pictures, the end-of-round line …) find it; going there
    opens it. 1.38.12: window capture moved to Einstellungen → Erkennung and is found there."""
    import json
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert not app.adv_open.get()
        app._qt_event("search_open")
        app.qapp.processEvents()
        app._qt_refresh(force=True)
        app.qt.update_search_index()
        hit = "Erweitert (Fehlersuche)  ·  Log"
        assert hit in app.qt._found
        hay = app.qt._search_hits()[hit][3]
        assert "debug" in hay and "rundenende" in hay and "fensteraufnahme" not in hay
        covered = [h for h in app.qt._found if h.startswith("Auch erkennen, wenn etwas über DBD liegt") and "Einstellungen" in h]
        assert len(covered) == 1, [h for h in app.qt._found if "DBD" in h]
        # FSC-0118: the row has a short name; the tick box's own words still find it
        assert "auch erkennen, wenn andere fenster über dbd liegen" in app.qt._search_hits()[covered[0]][3]
        app.qt.go_to_found(hit)
        for _i in range(5):
            app.qapp.processEvents()
            app._poll()
        assert app.qt.current_key() == "log" and app.adv_open.get()
    finally:
        app.quit()


def test_an_unreadable_hosts_file_is_an_error_and_locks_apply_and_release(app_root, monkeypatch):
    """1.24.3 (phase 2 audit: the hosts error was plain text, the buttons stayed active): the line in the error
    colour (ui.level – with its words), "Auswahl anwenden" and "Alles freigeben" locked until the file reads again;
    "Ping messen" stays (it never touches the file). "Auswahl anwenden" is the page's main action."""
    import json
    from fogscout import regions
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        codes = [c for c, _n, _g in regions.REGIONS]
        assert getattr(app.srv_btns[1], "_dbdms_primary", False) and not getattr(app.srv_btns[0], "_dbdms_primary", False)
        monkeypatch.setattr(regions, "current_state",              # never the real hosts file (conftest)
                            lambda text=None: {"error": "Zugriff verweigert", "regions": {}, "own": False,
                                               "myc": False, "foreign": 0})
        app._srv_refresh()
        assert app.srv_status.get() == "hosts-Datei nicht lesbar: Zugriff verweigert"
        assert app.srv_status_label._dbdms_level == "err"
        assert [b.instate(["disabled"]) for b in app.srv_btns] == [False, True, True]
        app._srv_ping_done({"_error": "x"})                      # 1.24.5 (review): a failed ping kept no lock
        assert [b.instate(["disabled"]) for b in app.srv_btns] == [False, True, True]
        assert app.srv_status_label._dbdms_level == "err"
        monkeypatch.setattr(regions, "current_state",
                            lambda text=None: {"regions": {c: "frei" for c in codes}, "own": False, "myc": False,
                                               "foreign": 0})
        app._srv_refresh()
        assert app.srv_status_label._dbdms_level == "" and not any(b.instate(["disabled"]) for b in app.srv_btns)
        from fogscout.app_qt import ui_state
        assert ui_state(app.srv_btns[1]).get("primary") and ui_state(app.srv_status_label)["level"] == ""
    finally:
        app.quit()


def test_the_obs_line_in_the_settings_is_coloured_by_what_it_says():
    """1.24.3 (phase 2 audit: a failed test was grey like a hint): ok green, OBS away or a failure red, the rest
    of "not ok" (sound source, buffer, drive) amber – the words are always there."""
    from fogscout.app_settings import rec_status_level
    assert rec_status_level("OBS bereit – Runden werden aufgenommen", True) == "ok"
    assert rec_status_level("OBS nicht erreichbar – läuft OBS, ist der WebSocket-Server an? (ConnectionRefusedError)",
                            False) == "err"
    assert rec_status_level("Fehler: x", False) == "err"
    assert rec_status_level("Aufnahme-Laufwerk nicht angeschlossen – nichts gestartet", False) == "warn"
    # 1.24.5 (review): every failure the recorder marks (ObsError: wrong password, no obs-websocket …) is red
    assert rec_status_level("OBS hat die Anmeldung abgelehnt – Passwort falsch?", False, err=True) == "err"
    assert rec_status_level("OBS hat die Anmeldung abgelehnt – Passwort falsch?", False) == "warn"   # unmarked


def test_the_server_page_says_when_the_ticks_are_not_applied(app_root):
    """1.23 (audit, prompt.md): ticking a region changes nothing until „Auswahl anwenden“ – the list looked
    applied. A line says how many regions differ from the hosts file."""
    import json
    from fogscout import regions
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        codes = [c for c, _n, _g in regions.REGIONS]
        app.srv_state = {"regions": {c: "frei" for c in codes}, "own": False, "foreign": 0}
        app.srv_sel = set(codes)
        app._srv_render()
        assert app.srv_pending.get() == ""
        app._srv_toggle("r:" + codes[0])
        assert app.srv_pending.get().startswith("1 Änderung wartet noch")
        app._srv_toggle("r:" + codes[1])
        assert app.srv_pending.get().startswith("2 Änderungen warten noch")
        app.srv_state = {"regions": {c: ("frei" if c in app.srv_sel else "gesperrt") for c in codes}, "own": True}
        app._srv_render()
        assert app.srv_pending.get() == ""                                 # applied: the line goes
        app.srv_sel = set()
        app._srv_render()
        assert app.srv_pending.get().startswith("Keine Region ausgewählt")    # 1.23.1: "Anwenden" would refuse
        from fogscout.app_qt import ui_layout
        reg = {}
        node = ui_layout(app.tab_server, reg)
        notes = []

        def walk(n):
            if n.get("note"):
                notes.append(n)
            for c in n.get("children", ()):
                walk(c)
        walk(node)
        assert notes and notes[0]["kind"] == "hint"                        # amber in the Qt window (class note)
    finally:
        app.quit()


def test_deleting_all_rounds_asks_with_a_red_button_or_says_there_are_none(app_root):
    """1.23: „Verlauf löschen“ did nothing without saved rounds, and asked with "OK" as the default otherwise."""
    import json
    from fogscout import history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_clear()
        assert app._qt_question == ("Alle Runden löschen", "Es sind keine Runden gespeichert.", None, None, False)
        app._qt_question = None
        history.append(str(app_root / "rounds.jsonl"), history.Round(time.time() - 900, 600, "coal", "Coal Tower"))
        app._stats_clear()
        title, _text, retry, ok_text, danger = app._qt_question
        assert (title, ok_text, danger) == ("Alle Runden löschen", "Alle löschen", True) and retry is not None
        assert (app_root / "rounds.jsonl").exists()                        # nothing deleted before the answer
    finally:
        app.quit()


def test_the_state_reaches_the_foot_of_the_navigation_on_every_page(app_root):
    """1.24 (phase 2): the App hands status.user_state to the window on every refresh – the same words as the tray's
    dot – whatever page is open; a map on display shows its name there (1.57.200: in the window's language)."""
    import json
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.qt.show_page("log")
        app._qt_refresh(force=True)
        assert app.qt.status_btn.text.text().replace("\n", " ") == "Simulation – wartet auf das Map-Banner"
        app.show_map("coal-tower", 1, source="manual")
        app._qt_refresh(force=True)
        assert app.qt.status_btn.text.text().replace("\n", " ").startswith("Im Match: Kohlelager")
    finally:
        app.quit()


def test_the_page_warm_up_waits_while_the_user_clicks_or_types(app_root):
    """1.25 (measured: a search in the maps page took up to 198 ms when the warm-up built a page in the same pass):
    no warm-up step within WARM_QUIET_S of a click or key – it comes back later instead."""
    import json
    from fogscout import app_qt
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        built, later = [], []
        app.qt.build_next = lambda: built.append(1) or False
        app.root.after = lambda ms, fn, *a: later.append((ms, fn))
        app._warm_queue = []
        app._ui_refresh_t = time.monotonic()                     # a click just now
        app._qt_warm()
        assert built == [] and later and later[0][1] == app._qt_warm
        assert later[0][0] == round(app_qt.WARM_QUIET_S * 1000)
        app._ui_refresh_t = time.monotonic() - app_qt.WARM_QUIET_S - 1
        app._qt_warm()
        assert built == [1]                                     # quiet again: the step runs
    finally:
        app.quit()


def test_a_tray_start_builds_the_pages_only_once_the_window_is_opened(app_root):
    """1.50.4 (optimisation review: the tray start built every page while the window sat unseen): after a start in
    the tray the warm-up only looks every WARM_HIDDEN_MS whether the window was opened; once it was, it runs."""
    import json
    from fogscout import app_qt
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        built, later = [], []
        app.qt.build_next = lambda: built.append(1) or False
        app.root.after = lambda ms, fn, *a: later.append((ms, fn))
        app._warm_queue = []
        app._ui_refresh_t = -1e9
        app.qt.hide()
        app._warm_hidden = True                                  # as _qt_build(start_in_tray=True) leaves it
        app._qt_warm()
        assert built == [] and later == [(app_qt.WARM_HIDDEN_MS, app._qt_warm)]
        app.qt.show()
        app._qt_warm()
        assert built == [1] and app._warm_hidden is False
        app._warm_hidden = False                                 # a normal start: no waiting for the window
        app.qt.hide()
        app._qt_warm()
        assert built == [1, 1]
    finally:
        app.quit()


def test_check_connection_opens_the_obs_card_on_connections_and_shows_the_test_there(app_root):
    """1.28 (user: "warum ist OBS auf einer separaten Seite und nicht in Verbindungen"): port, password and
    „Verbindung testen“ are the card „OBS-Verbindung“ on the tab "Verbindungen"; „Verbindung prüfen …“ of the
    recording card opens the window "Einrichten" (FSC-0100), and "Alle Einstellungen zeigen" in it that tab; the test's
    result shows there as well as under "Aufnahmen"."""
    import json
    import time
    from fogscout import qt_window
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.qt.show()
        app.recorder.test = lambda *a: None                   # no OBS here: only the button's path is checked
        app._qt_reg["st.more.rec_test"].invoke()
        assert app.obs_status_label.cget("textvariable") is app.rec_status_label.cget("textvariable")
        assert app.rec_status_var.get() == "Verbinde mit OBS …"
        app.rec_obs_btn.invoke()
        next(w for w in _walk(app._guide[1]) if isinstance(w, ui.Button) and w.cget("text") == "Alle Einstellungen zeigen").invoke()
        for _i in range(5):
            app.qapp.processEvents()
            time.sleep(0.03)
        assert app.qt.current_key() == "settings"
        w = app.qt.forms["settings"].controls["st.more.rec_port"][1]
        tabs = qt_window._tab_of(w)
        assert tabs and tabs[0][0].currentWidget() is tabs[0][1]
        assert tabs[0][0].tabText(tabs[0][0].currentIndex()) == "Verbindungen"
    finally:
        app.quit()


def test_the_app_marks_its_steps(app_root):
    """1.38.15: App() with a clock records its build steps in order (the diagnosis' line "Schritte:")."""
    import json
    from fogscout import starttime
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    clock = starttime.StartClock(before=0.1)
    app = App(str(app_root), simulate=str(app_root / "sim"), start_clock=clock)
    try:
        labels = [label for label, _ms in clock.steps_ms()]
        assert labels == ["Einstellungen (App)", "Katalog", "Qt-Schleife", "OBS", "Overlay", "Seitenmodell",
                          "Erkennung, Hotkeys", "Server, Updates, Sicherung", "Infobereich", "Steuerfenster"]
    finally:
        app.quit()


def test_farming_is_answered_per_round_in_the_list(app_root):
    """1.38.41 (user: "Farming prüfen" should let me check each round – yes or no): the candidates are rows of a
    list (newest first, with reason and opponent); "Ist Farming" marks only the marked rows, "Kein Farming" keeps
    them as they are and never suggests them again; the button of the overview tile scrolls to the list."""
    import json
    from fogscout import history, official
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    t0 = time.time() - 7200
    ms = []
    for i, (seconds, killer) in enumerate([(120, "Slasher"), (120, "Slasher"), (150, "Slasher"), (600, "Nurse")]):
        history.append(str(app_root / history.FILE), history.Round(t0 + i * 300, seconds, "coal", "Coal Tower",
                                                                   role="survivor"))
        ms.append(official.Match(t=t0 + i * 300 - 38, map="Coal Tower", role="survivor", seconds=seconds,
                                 status="Escaped", opp=[official.Player(role="killer", character=killer)]))
    official.merge(str(app_root / official.FILE), ms)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    moved, revealed = [], []
    app.recorder.set_farming = lambda t, on: moved.append((t, on))
    app.qt.reveal = lambda page, key: revealed.append((page, key))
    try:
        app._stats_render()
        tree = app.stats_farm_tree
        assert list(tree.get_children()) == [repr(t0 + 600), repr(t0 + 300), repr(t0)]       # newest first
        row = tree.item(repr(t0), "values")
        assert row[1].startswith("Kohlelager") and "Slasher" in row[4] and row[5] == "kurze Serie, gleicher Gegner"
        app._qt_event("farm_suggest")
        assert revealed == [("stats", str(app.stats_farm_row))]
        app._stats_farm_pick(True)                                      # nothing marked: nothing happens
        assert moved == [] and len(app._stats_farm_candidates()) == 3
        tree.selection_set([repr(t0)])
        app._stats_farm_pick(True)
        saved = {r.t: r for r in history.load(str(app_root / history.FILE))}
        assert saved[t0].farming and not saved[t0 + 300].farming and moved == [(t0, True)]
        tree.selection_set([repr(t0 + 300)])
        app._stats_farm_pick(False)
        assert app.settings.get("farming_ignored") == [repr(t0 + 300)]
        assert [r.t for r in app._stats_farm_candidates()] == [t0 + 600]
        assert list(tree.get_children()) == [repr(t0 + 600)]
        assert not history.load(str(app_root / history.FILE))[1].farming
    finally:
        app.quit()


def test_a_backup_zip_is_merged_back_after_one_question(app_root, tmp_path):
    """1.38.42 (user: "zusammenführen"): "Aus Sicherung wiederherstellen (ZIP) …" looks at the ZIP in a thread,
    asks once with what would come, merges in a thread (rounds there stay), says what was added and offers the
    backup's settings through "Einstellungen importieren" – a question of its own; never during a round."""
    import json
    from fogscout import backups, history
    from fogscout.app import App
    other = tmp_path / "other"
    other.mkdir()
    history.append(str(other / history.FILE), history.Round(1000.0, 600, "coal", "Coal Tower", role="survivor"))
    zpath = str(tmp_path / "s.zip")
    backups.archive(str(other), zpath, {"overlay": {}, "hotkeys": {}})
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    offered = []
    app._import_settings = lambda path=None: offered.append(path)

    def settle():
        for _ in range(200):
            app._poll()
            if not [t for t in __import__("threading").enumerate() if t.name.startswith("restore")]:
                app._poll()
                return
            time.sleep(0.01)
    try:
        app._hist = {"t": 1.0}                                         # a round runs: refused, nothing read
        app._restore_archive(zpath)
        assert "Während einer Runde" in app._qt_question[1] and not history.load(str(app_root / history.FILE))
        app._hist = None
        app._restore_archive(zpath)
        settle()
        title, text, retry = app._qt_question[:3]
        assert title == "Aus Sicherung wiederherstellen" and "1 Runden" in text and retry is not None
        assert not history.load(str(app_root / history.FILE))           # nothing before the answer
        app._qt_answer(True)
        settle()
        assert [r.t for r in history.load(str(app_root / history.FILE))] == [1000.0]
        assert offered and offered[0].endswith(os.path.join("cache", "restore-settings.json"))
        assert json.loads(open(offered[0], encoding="utf-8").read()) == {"overlay": {}, "hotkeys": {}}
        (tmp_path / "no.zip").write_bytes(b"x")
        app._restore_archive(str(tmp_path / "no.zip"))
        settle()
        assert "keine Sicherung von Fog Scout" in app._qt_question[1]
    finally:
        app.quit()


def test_the_bar_options_are_greyed_without_black_bars_and_come_back_with_them(app_root, monkeypatch):
    """1.46.8 (user: "erkennen, ob jemand Widescreen benutzt oder 1920×1080"): what only does something in a black
    bar beside the picture is greyed on 16:9 and usable again on ultrawide; the values stay."""
    from fogscout import app_layout
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        reg, rect = app._qt_reg, [(0, 0, 1920, 1080)]
        monkeypatch.setattr(app, "_game_rect", lambda: rect[0])
        app.settings["overlay"]["keep_in_bar"] = True
        app._bar_options_on = None
        app._bar_options_tick()
        assert all(reg[key].instate(["disabled"]) for key, _usual in app_layout.BAR_OPTIONS)
        assert app.settings["overlay"]["keep_in_bar"] is True and app.keep_bar_var.get()
        assert not reg["ov.anchor"].instate(["disabled"]) and "ov.keep_out" not in reg   # 1.57.10: Discord gone
        rect[0] = (0, 0, 3440, 1440)
        app._bar_options_tick()
        assert not any(reg[key].instate(["disabled"]) for key, _usual in app_layout.BAR_OPTIONS)
        assert reg["ov.bar_align"].cget("state") == "readonly" and reg["ov.keep_bar"].cget("state") == "normal"
        rect[0] = (0, 0, 2560, 1440)                                        # a 16:9 window on the same PC
        app._bar_options_tick()
        assert reg["ov.fill_bar"].instate(["disabled"]) and reg["ov.limits"].instate(["disabled"])
    finally:
        app.quit()


def test_a_first_start_without_black_bars_switches_off_what_stands_in_them(app_root, monkeypatch):
    """1.46.8 (user: "falls 1920×1080, soll das mit schwarzen Balken standardmässig aus sein"): system values,
    "today" and music start off on a 16:9 screen, stay on on ultrawide, and saved settings are never touched."""
    import json
    from fogscout import mainloop
    from fogscout.app import App
    screen = [(1920, 1080)]
    monkeypatch.setattr(mainloop.MainLoop, "screen_size", lambda self: screen[0])

    def started(**kw):
        app = App(str(app_root), **kw)
        try:
            o = app.settings["overlay"]
            return app.settings["sysinfo"], o["show_today"], o["show_media"], o["show_map"], app.today_var.get()
        finally:
            app.quit()
    assert started() == ("off", False, False, True, False)                  # 16:9: only the map
    if os.path.exists(app_root / "settings.json"):
        os.remove(app_root / "settings.json")
    screen[0] = (3440, 1440)
    assert started() == ("right", True, True, True, True)                   # ultrawide: as before
    if os.path.exists(app_root / "settings.json"):
        os.remove(app_root / "settings.json")
    screen[0] = (1920, 1080)
    assert started(simulate=str(app_root / "sim")) == ("right", True, True, True, True)   # pictures, not the screen
    with open(app_root / "settings.json", "w", encoding="utf-8") as fh:     # the user's own choice on 16:9 stays
        json.dump({"settings_version": 13, "sysinfo": "left", "overlay": {"show_today": True}, "hotkeys": {}}, fh)
    assert started()[:2] == ("left", True)


def test_a_banner_in_a_game_language_not_ticked_ticks_it(app_root, monkeypatch):
    """1.48 (gamelang.py): the worker's "game_language" ticks the language, the worker gets the new catalog and the
    log says so – once; with the switch off or the language ticked already nothing changes."""
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        sent = []
        monkeypatch.setattr(app.worker, "set_catalog", lambda cat: sent.append(list(cat.languages)))
        assert app.settings["languages"] == ["en", "de"] and app.lang_auto_var.get()
        app._game_language("fr", "TERRAIN DE LA CASSE")
        assert app.settings["languages"] == ["en", "de", "fr"] and app.lang_vars["fr"].get()
        assert sent == [["en", "de", "fr"]] and app.catalog.languages == ["en", "de", "fr"]
        assert any("TERRAIN DE LA CASSE" in str(e) and "Französisch" in str(e) for e in app._log_entries)
        app._game_language("fr", "TERRAIN DE LA CASSE")                    # ticked already: nothing new
        assert len(sent) == 1
        app.lang_auto_var.set(False)
        app._lang_auto_changed()
        app._game_language("tr", "BADHAM ANAOKULU")                        # switched off
        assert app.settings["game_lang_auto"] is False and "tr" not in app.settings["languages"] and len(sent) == 1
        app._game_language("xx", "?")                                       # never an unknown code
        assert "xx" not in app.settings["languages"]
    finally:
        app.quit()


def _stats_part(app, title):
    app.qt.show_page("stats")
    app._stats_render()
    app._stats_select(title)
    app._stats_render_tab()
    app._qt_refresh(force=True)              # the first refresh opens the tab, the second reads what is on it
    app._qt_refresh(force=True)


def test_the_new_statistics_draw_from_rounds_and_matches_already_stored(app_root):
    """Statistik: Runden › Form (weekday × time of day as heatmaps, result by place in the session), Gegner & Builds ›
    Überleben (share of the match lived through), Regionen › connection against the result, Wartezeit › median wait
    over time, Builds › perk pairs and bloodpoints per entry – all from data the program already stores."""
    import datetime
    import json
    from fogscout import history, official
    from fogscout.app import App
    from fogscout.catalog import shown
    from fogscout.lobby import killer_label
    from fogscout.qt_views import HeatmapView
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    base = (datetime.datetime.now() - datetime.timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
    t1 = base.timestamp()
    t2, t3 = t1 + 700, t1 + 1400
    path = str(app_root / "rounds.jsonl")
    history.append(path, history.Round(t1, 600, "coal", "Coal Tower", role="killer", ping=30.0, stalls=0, wait=30.0))
    history.append(path, history.Round(t2, 600, "coal", "Coal Tower", role="killer", ping=50.0, stalls=1, wait=90.0))
    history.append(path, history.Round(t3, 600, "coal", "Coal Tower", role="survivor"))

    def killer(t, kills, perks, bp):
        dead = official.Player(role="survivor", character="Meg Thomas", status="SACRIFICED", img="VE_Sacrificed")
        out = official.Player(role="survivor", character="Feng Min", status="ESCAPED", img="VE_Escaped")
        return official.Match(t=t - 38, map="Coal Tower", role="killer", character="The Nurse", seconds=560, bp=bp,
                              opp=[dead] * kills + [out] * (4 - kills), perks=[[p, p] for p in perks])
    surv = official.Match(t=t3 - 38, map="Coal Tower", role="survivor", character="Meg Thomas", seconds=300,
                          duration=600, status="ESCAPED", img="VE_Escaped",
                          opp=[official.Player(role="killer", character="The Nurse")])
    official.merge(str(app_root / official.FILE), [killer(t1, 4, "ABCD", 30000), killer(t2, 2, "ABEF", 20000), surv])
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        _stats_part(app, "Form")
        rows = [app.stats_form.item(i, "values") for i in app.stats_form.get_children()]
        assert rows == [("1. Runde", 1, "4.00", "–", "–", "30k"), ("2. Runde", 1, "2.00", "–", "–", "20k"),
                        ("3. Runde", "–", "–", 1, "100%", "–"), ("ab der 4. Runde", "–", "–", "–", "–", "–")]
        day = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"][base.weekday()]
        assert app.stats_heat_k.data.cells == {(day, "09–12"): (3.0, 2)} and app.stats_heat_k_var.get()
        assert app.stats_heat_s.data.rows == [] and app.stats_heat_s_var.get() == ""   # one survivor round: no cell
        assert app.stats_form_var.get() == ""
        views = app.qt.forms["stats"].findChildren(HeatmapView)
        assert len(views) == 2 and {id(v._d) for v in views} == {id(app.stats_heat_k.data), id(app.stats_heat_s.data)}
        assert [v.isVisibleTo(v.parentWidget()) for v in views if v._d is app.stats_heat_s.data] == [False]
        _stats_part(app, "Überleben")
        assert [app.stats_surv_maps.item(i, "values") for i in app.stats_surv_maps.get_children()] == \
            [(shown(app._joined().rounds[2].map), 1, "50%")]        # the map label as the statistics hold it
        assert [app.stats_surv_killers.item(i, "values") for i in app.stats_surv_killers.get_children()] == \
            [(killer_label("The Nurse"), 1, "50%")]
        assert app.stats_surv_tiles.data[0].value == "50% des Matches" and app.stats_surv_var.get() == ""
        _stats_part(app, "Regionen")
        assert list(app.stats_conn.get_children()) == ["<40", "40-80", "stalls", "no_stalls"]
        assert app.stats_conn.item("<40", "values") == ("Ping unter 40 ms", 1, "4.00", "–", "–")
        assert app.stats_conn.item("stalls", "values")[:3] == ("mit Aussetzern", 1, "2.00")
        _stats_part(app, "Wartezeit")
        panel = app.wait_trend.data["killer"]
        assert panel["last"] == "01:00" and [v for v, _l, _t in panel["bars"] if v is not None] == [60.0]
        assert app.wait_trend.data["survivor"]["bars"] == []
        _stats_part(app, "Builds")
        pairs = {app.stats_pairs.item(i, "values")[0]: app.stats_pairs.item(i, "values")
                 for i in app.stats_pairs.get_children()}
        assert list(pairs) == ["A + B"] and pairs["A + B"][1:] == ("Killer", 2, "100%", "Ø 3.00", "–", "25k", "–")
        items = {app.stats_items.item(i, "values")[0]: app.stats_items.item(i, "values")
                 for i in app.stats_items.get_children()}
        assert items["C"][7:] == ("30k", "20k") and items["A"][7:] == ("25k", "–")
    finally:
        app.quit()


def test_the_new_statistics_say_what_is_missing_and_how_to_get_it(app_root):
    """Without matches from the stats page (and without ping or waiting times) each new part says once what is
    missing and the next step – no empty heatmaps, no table of dashes."""
    import json
    from fogscout import history
    from fogscout.app import App
    from fogscout.qt_views import HeatmapView
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    history.append(str(app_root / "rounds.jsonl"), history.Round(time.time() - 900, 600, "coal", "Coal Tower",
                                                                  role="killer"))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        _stats_part(app, "Form")
        assert "Match-Daten" in app.stats_form_var.get() and not app.stats_form.get_children()
        assert app.stats_heat_k.data.rows == [] and app.stats_heat_k_var.get() == ""
        assert not any(v.isVisibleTo(v.parentWidget()) for v in app.qt.forms["stats"].findChildren(HeatmapView))
        _stats_part(app, "Überleben")
        assert "Skript installieren" in app.stats_surv_var.get() and app.stats_surv_tiles.data == []
        assert not app.stats_surv_maps.get_children() and not app.stats_surv_killers.get_children()
        _stats_part(app, "Regionen")
        assert "Aussetzern" in app.stats_conn_var.get() and not app.stats_conn.get_children()
        _stats_part(app, "Wartezeit")
        assert app.wait_trend.data["killer"]["bars"] == [] and app.wait_trend.data["killer"]["empty"]
        _stats_part(app, "Builds")
        assert not app.stats_pairs.get_children()
    finally:
        app.quit()


def test_a_slow_click_names_its_control_in_the_lag_list_never_its_value():
    """1.57.27 (user's diagnosis 1.57.26: "Ereignis ui act 11052 ms" – which click was it?): the lag list names the
    control of a click ("ui act ov.loadouts_look"), never the value typed or chosen (could be a path or a name)."""
    from fogscout.app import _event_name
    assert _event_name(("ui", "act", ("ov.loadouts_look", "Bild aus dem Menü"))) == "ui act ov.loadouts_look"
    assert _event_name(("ui", "page", "stats")) == "ui page stats"
    assert _event_name(("ui", "act", (None, "x"))) == "ui act"
    assert "secret" not in _event_name(("ui", "act", ("st.claude_key", "secret")))


def test_the_first_looks_wait_until_the_window_is_up(app_root):
    """1.57.34 (user: "Weiter mit Optimierungen"): with DBD already running the worker loaded its OCR models while
    the window was being built (window 119–191 → ~97 ms on Linux without it). The App holds the worker's looks until
    the first turn of its event loop; a worker without an App never waits."""
    from fogscout import config, worker
    from fogscout.app import App
    from fogscout.catalog import Catalog
    alone = worker.DetectionWorker(str(app_root), config.Settings(str(app_root / "alone.json")),
                                   Catalog(str(app_root), ["en"]), queue.Queue())
    assert alone.ui_ready.is_set()
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert not app.worker.ui_ready.is_set()                 # built, the event loop has not turned yet
        deadline = time.monotonic() + 10
        while not app.worker.ui_ready.is_set() and time.monotonic() < deadline:
            app.root.qapp.processEvents()
        assert app.worker.ui_ready.is_set()
        assert worker.UI_WAIT_S <= 10                            # never longer than a moment without a window
    finally:
        app.quit()


def test_the_join_thread_works_on_copies_taken_in_the_window_thread(app_root):
    """CR-011 (code review): the stats-join thread read the live settings and wrote the App's _off_index while the
    window changed them; now it gets copies (_join_snapshot) and keeps its own map index."""
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.settings.set("killer_aliases", {"GRIZZLY": "The Hillbilly"})
        snap = app._join_snapshot()
        app.settings.set("killer_aliases", {})                       # changed by the window meanwhile
        assert snap.aliases == {"GRIZZLY": "The Hillbilly"} and snap.catalog is app.catalog
        before = getattr(app, "_off_index", None)
        app._official_join(snap)
        assert getattr(app, "_off_index", None) is before            # the thread never touches the App's index
    finally:
        app.quit()


def test_switching_light_and_dark_reaches_every_statistics_chart(app_root):
    """CR-018 (code review): only two charts followed the switch – the bloodpoints, waiting and prestige charts and
    the heatmaps stayed in the old colours."""
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        for dark in (False, True):
            app.dark_var.set(dark)
            app._dark_changed()
            for name in ("bp_trend", "wait_trend", "prestige_trend", "stats_heat_k", "stats_heat_s"):
                chart = getattr(app, name, None)
                assert chart is None or chart.dark == dark, name
    finally:
        app.quit()


def test_a_map_without_a_picture_still_runs_the_round_and_shows_the_timer(app_root):
    """1.57.51 (Saru: "die map gibt es noch nicht … Wichtig ist das wenn ich die map aktuell kriege timer etc trotzdem
    laufen"): Hartshorne Mall has no callout picture yet – show_map stopped at "kein Bild" and nothing showed. Now the
    round is counted and the overlay shows the info lines alone, like "nur Infos". Since 1.57.113 its picture is
    supplied – the test takes it away again, the next new map comes without one."""
    from fogscout.app import App
    from fogscout.worker import Event
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.catalog.maps["hartshorne-mall"].variants[1] = None
        assert app.catalog.image_path("hartshorne-mall")[0] is None
        app._dispatch(Event("detected", dict(lobby=None, map_id="hartshorne-mall", variant=1, probability=1.0,
                                             variant_probability=1.0, name_text="HARTSHORNE MALL",
                                             realm_text="THE SUBDIVISIONS", frames=3, name_fit=0.0, unsure=False,
                                             latency=0.1)))
        assert app.current == ("hartshorne-mall", 1) and app._hist is not None and app.round.running
        assert app.overlay.has_map() and not app.overlay.show_map                # info only: no map drawn
        app.overlay.set_timer("0:05")
        w, h = app.overlay.render(200, push=False)
        assert w > 1 and h > 1                                                    # the timer is drawn
        app.overlay.set_map(None)                                                  # the next map has its picture
        assert app.overlay.show_map and not app.overlay.has_map()
    finally:
        app.quit()


def test_a_broken_map_picture_still_arms_the_end_of_the_round(app_root, monkeypatch):
    """1.57.70 (deep review STAB-03, reproduced): a picture that did not decode made show_map return after the round
    (and its recording) had been opened – the end of the round was never armed and the overlay stayed off, at every
    match on that map. Now it counts as no picture: the info lines show, the end of the round is watched."""
    from fogscout import app as app_mod
    from fogscout.app import App
    from fogscout.worker import Event
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        map_id = next(k for k in app.catalog.maps if app.catalog.image_path(k)[0] is not None)

        def broken(*a, **k):
            raise OSError("cannot identify image file")
        monkeypatch.setattr(app_mod, "load_frames", broken)
        app._dispatch(Event("detected", dict(lobby=None, map_id=map_id, variant=1, probability=1.0,
                                             variant_probability=1.0, name_text="X", realm_text="Y", frames=3,
                                             name_fit=0.0, unsure=False, latency=0.1)))
        assert app.current is not None and app.current[0] == map_id and app._hist is not None
        assert app.worker.map_on_screen and app.overlay.has_map() and not app.overlay.show_map   # info lines only
    finally:
        app.quit()


def test_the_statistics_open_on_one_page_and_a_click_filters_everything(app_root):
    """1.57.99 (user picked draft H "Klicken filtert alles"): no tab rows – the first page holds the charts, the
    killers beside the maps and the newest rounds of the selection; a click on a killer row filters by it like a map
    row by its map (the row is marked); the other parts open from "Weitere Auswertungen" and lead back by
    "‹ Übersicht"."""
    import json
    from fogscout import history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    now = time.time()
    for i, (m, label, killer) in enumerate((("coal", "Coal Tower", "Nurse"), ("coal", "Coal Tower", "Huntress"),
                                            ("saloon", "Dead Dawg Saloon", "Nurse"))):
        history.append(str(app_root / "rounds.jsonl"), history.Round(now - 3000 + i * 700, 600, m, label,
                                                                     role="killer", killer=killer))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_render()
        dash = app.stats_dash.data
        assert [(k, n) for k, n, _r in dash.killers][:1] == [("Krankenschwester", 2)]
        assert len(app.stats_recent.get_children()) == 3 and not app.stats_crumb.winfo_manager()
        app._dash_clicked(("killer", "Krankenschwester"))
        assert app.stats_killer_var.get() == "Krankenschwester"
        assert app.stats_dash.data.active == {"map": None, "killer": "Krankenschwester"}
        assert len(app.stats_recent.get_children()) == 2
        assert app.stats_chip_btns["killer"].cget("text") == "Killer: Krankenschwester"
        rekorde = next(b for b in app.stats_part_btns if b.cget("text") == "Rekorde")
        assert "Übersicht" not in [b.cget("text") for b in app.stats_part_btns] and rekorde._dbdms_tip()
        rekorde.invoke()
        app._stats_render_tab()
        assert app._stats_current_title() == "Rekorde" and app.stats_crumb.winfo_manager()
        assert app.stats_crumb_var.get() == "Rekorde" and app.stats_back_btn._dbdms_tip()
        app.stats_back_btn.invoke()
        app._stats_render_tab()
        assert app._stats_current_title() == "Übersicht" and not app.stats_crumb.winfo_manager()
    finally:
        app.quit()


def test_the_last_pings_show_at_once_and_stay_while_a_new_measurement_runs(app_root, monkeypatch):
    """1.57.100 (user: "Server auch, damit man nicht warten muss"): the pings of the last measurement – the ms only,
    never an address – are kept in the settings and show when the program starts; a new measurement leaves them on
    display until its own results are in."""
    import json
    from fogscout import regions
    from fogscout.app import App
    code = regions.REGIONS[0][0]
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "srv_ping_seen": {
        "t": time.time() - 600, "ms": {code: 42.0, "bad": "x"}}}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._srv_refresh = lambda *a, **k: app._srv_render()                  # never the real hosts file
        assert app.srv_ping == {code: {"ms": 42.0}}
        app._srv_render()
        row = lambda: next(r for g in app.srv_cards.data for r in g["rows"] if r["id"] == f"r:{code}")   # noqa: E731
        assert row()["ms"] == 42.0
        monkeypatch.setattr(regions, "measure_all", lambda *a, **k: (time.sleep(0.3), {})[1])
        app.srv_measure()
        assert app._srv_busy and row()["ms"] == 42.0 and row()["busy"]          # the value stays, no "…" over it
        app._srv_ping_done({code: {"ms": 31.4, "ip": "192.0.2.1", "how": "icmp"}})
        seen = app.settings.get("srv_ping_seen")
        assert seen["ms"] == {code: 31.4} and "192.0.2.1" not in json.dumps(seen)
        assert "srv_ping_seen" in __import__("fogscout.config", fromlist=["x"]).LOCAL_KEYS
    finally:
        for t in __import__("threading").enumerate():
            if t.name == "ping":
                t.join()                                                      # none outlives the stand-ins (FSC-0025)
        app.quit()


def test_the_maps_tiles_are_built_ahead_but_never_while_a_round_runs(app_root):
    """1.57.100 (user: "Map-Vorschaubilder ebenfalls"): after the pages the warm-up builds the maps page's tiles –
    their pictures then come from the loader's thread before the first visit; while a round runs it waits."""
    import json
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._tiles_prewarm = lambda: None                    # no recordings here; tested on its own
        assert not app.qt.maps._tiles
        app._hist = {"t": time.time()}                       # a round runs
        assert app._qt_warm_extras() and not app.qt.maps._tiles
        app._hist = None
        assert app._qt_warm_extras() and app.qt.maps._tiles  # the tiles are there, the page never shown
        assert app.qt.current_key() != "maps"
        assert not app._qt_warm_extras() and not app._qt_warm_extras()      # once
    finally:
        app.quit()


def test_the_star_of_a_map_is_kept_and_reaches_the_maps_page(app_root):
    """1.57.103: "Favorit" on the maps page toggles the map in the setting ``map_favorites`` (known maps only),
    and the page gets the set at once."""
    import json
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "map_favorites": ["nope", 3]}),
                                            encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app._map_favs() == set()                          # unknown names and non-texts are ignored
        mid = next(iter(app.catalog.maps))
        app._qt_event("map_action", ("fav", (mid, 1)))
        assert mid in app.settings.get("map_favorites") and app._map_favs() == {mid}
        app.qt.show_page("maps")
        app._qt_refresh(force=True)
        assert app.qt.maps._favs == {mid}
        app._qt_event("map_action", ("fav", (mid, 1)))
        assert app._map_favs() == set()
    finally:
        app.quit()


def test_the_log_filters_are_chips_with_counts_and_errors_stand_out(app_root):
    """1.57.104 (user picked draft "Log A"): each kind of line is a chip with its number; with all shown a click on a
    chip shows only that kind, "Alle" brings everything back, "Nur Fehler" one click; the choice is kept; an error
    line has a background of its own in the window."""
    import json
    from fogscout.app import App
    from fogscout.qt_views import LogView
    from fogscout.theme import LOG_COLORS
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._log_entries.clear()
        for i in range(3):
            app._log(f"erkannt {i}", "Erkennung")
        app._log("OBS antwortet nicht", "Fehler")
        lines, _dark = app._log_lines()
        assert len(lines) == 4
        assert app.log_chips["Erkennung"].cget("text") == "Erkennung 3" and app.log_chips["Overlay"].cget("text") == "Overlay"
        assert app.log_chip_all.cget("text") == "Alle 4" and app.log_chip_all._dbdms_pressed()
        app.log_chips["Erkennung"].invoke()                          # all shown: only this kind
        assert [e[1] for e in app._log_lines()[0]] == ["Erkennung"] * 3
        assert app.log_chips["Erkennung"]._dbdms_pressed() and not app.log_chip_all._dbdms_pressed()
        app.log_chips["Fehler"].invoke()                             # adds one
        assert len(app._log_lines()[0]) == 4 and app.settings.get("log_categories") == ["Erkennung", "Fehler"]
        app.log_only_err.invoke()
        assert [e[2] for e in app._log_lines()[0]] == ["OBS antwortet nicht"]
        app.log_chips["Fehler"].invoke()                             # nothing left would be empty: all again
        assert app.log_chip_all._dbdms_pressed() and len(app._log_lines()[0]) == 4
        assert app.log_chips["Erkennung"]._dbdms_tip() and app.log_chip_all._dbdms_tip()
        row = LogView()._row(("12:00:00", "Fehler", "x"), LOG_COLORS[True])
        assert LOG_COLORS[True]["error_bg"] in row and LOG_COLORS[True]["error_bg"] not in \
            LogView()._row(("12:00:00", "System", "x"), LOG_COLORS[True])
    finally:
        app.quit()


def test_einrichten_opens_a_window_that_walks_through_that_connection(app_root):
    """1.57.172 (Saru: "es ist nicht klar wie man sich mit diesen Diensten verbindet … ein neues Fenster … wo dich
    begleitet beim verbinden"): "Einrichten" in "Stand der Verbindungen" opens a window per connection with its own
    steps in order – each with twins of the controls of that connection's box (same variable, same command) and,
    where the program can tell, "erledigt" or "offen". "Alle Einstellungen zeigen" leads to the box as before."""
    import json
    from fogscout import app_settings, overview, spotify, tooltip
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    copied, revealed = [], []
    app.root.clipboard_set = copied.append
    app._reveal_rec = revealed.append
    try:
        assert set(app_settings.GUIDE_STEPS) == {k for k, _n in overview.LINKS}
        reg = app._qt_reg
        for key, steps in app_settings.GUIDE_STEPS.items():
            assert all(ck in reg for _s, _t, controls in steps for ck in controls), key      # only controls that exist
            reg[f"st.link.{key}.go"].invoke()
            guide_key, dlg, rows = app._guide[:3]
            assert guide_key == key and dlg.winfo_exists() and str(dlg) in app._qt_dialogs
            assert [r[0] for r in rows] == [s for s, _t, _c in steps]            # its own steps, in order
            assert tooltip.missing(app.ui_root) == []                       # every button/box of the window has a tip
        # one window at a time: the one before is gone
        assert len([d for d, _k in app._qt_dialogs.values() if d.winfo_exists()]) == 1

        def state(step):
            app._guide_tick()
            return next((v.get(), getattr(lbl, "_dbdms_level", "")) for s, v, lbl, _a in app._guide[2] if s == step)

        app._guide_open("spotify")
        assert next(r for r in app._guide[2] if r[0] == "app")[1] is None   # a click in the browser: not judged
        app._guide_tick()
        lead = lambda: [r[0] for r in app._guide[2] if r[3] is not None and getattr(r[3], "_dbdms_primary", False)]  # noqa: E731
        assert app._guide[3].get() == "0 von 4 Schritten erledigt" and lead() == ["app"]   # the accent: what is next
        assert state("id") == ("offen", "off") and state("login") == ("offen", "off") and state("on") == ("offen", "off")
        entry = next(w for w in _walk(app._guide[1]) if isinstance(w, ui.Entry))
        assert entry.cget("textvariable") is app.sp_id_var                  # a twin of the box's field
        app.sp_id_var.set("0123456789abcdef0123456789abcdef")
        assert spotify.valid_client_id(app.sp_id_var.get()) and state("id") == ("erledigt", "ok")
        # the dashboard step cannot be seen, but the ID proves it happened; the accent moves on to the login
        assert app._guide[3].get() == "2 von 4 Schritten erledigt" and lead() == ["login"]
        assert app.settings.get("spotify_client_id") == "0123456789abcdef0123456789abcdef"
        check = next(w for w in _walk(app._guide[1]) if isinstance(w, ui.Checkbutton))
        app.sp_on_var.set(True)
        check.invoke()
        assert state("on") == (("erledigt", "ok") if app.settings.get("spotify_on") else ("offen", "off"))
        next(w for w in _walk(app._guide[1]) if isinstance(w, ui.Button)
             and w.cget("text") == "Redirect-URI kopieren").invoke()
        assert copied == [spotify.REDIRECT_URI]
        # the box with everything else is one click away, and the window closes
        dlg = app._guide[1]
        next(w for w in _walk(dlg) if isinstance(w, ui.Button) and w.cget("text") == "Alle Einstellungen zeigen").invoke()
        assert revealed == ["st.more.spotify"] and not dlg.winfo_exists()
        app._guide_tick()
        assert app._guide is None
    finally:
        app.quit()


def _walk(widget):
    stack = [widget]
    while stack:
        w = stack.pop()
        stack.extend(w.winfo_children())
        yield w


def test_with_hiding_off_the_round_still_ends_and_the_map_stays(app_root):
    """1.57.173 (code review): "Overlay ausblenden, sobald ich nicht mehr in der Runde bin" off – the round, its timer
    and its recording ran on until the next map. They end now, the map stays; the next round opens even on the same
    map, and one picked by hand starts the timer anew."""
    from fogscout import history
    from fogscout.app import App
    from fogscout.worker import Event
    app = App(str(app_root), simulate=str(app_root / "sim"))
    calls = []
    app.recorder.start_round = lambda **k: calls.append("start")
    app.recorder.stop_round = lambda **k: calls.append("stop")
    mid = list(app.catalog.maps)[2]
    found = {"map_id": mid, "variant": 1, "probability": .9, "variant_probability": 1.0, "name_text": "x",
             "realm_text": "y"}
    try:
        app.settings.set("hide_after_match", False)
        app._dispatch(Event("detected", dict(found)))
        # 1.57.200: the state at the foot names the map as the pages do (it was always the English name)
        app.catalog.maps[mid].shown_label = lambda variant=1, **k: "Kartenname"
        assert "Kartenname" in app._user_state().text
        del app.catalog.maps[mid].shown_label
        gen = app._watch_gen
        app._hist["t"] -= 600
        app._dispatch(Event("match_end", {"reason": "x", "gen": gen, "t": time.time()}))
        app._place_overlay()
        assert calls == ["start", "stop"] and len(history.load(str(app_root / "rounds.jsonl"))) == 1
        assert not app.round.running and app._hist is None
        assert app.overlay.has_map() and app._map_on() and not app.hidden_after_match          # the map stays …
        assert app.round_over and app.worker.map_kept and not app.worker.map_on_screen           # … its round is over
        assert app._user_state().kind == "done"
        app._dispatch(Event("menu", {"on": True, "gen": gen}))                                   # still pauses in menus
        assert app.menu_paused
        app._dispatch(Event("menu", {"on": False, "gen": gen}))
        app._dispatch(Event("detected", dict(found)))                                            # the same map again
        assert app._watch_gen == gen + 1 and app._hist is not None and app.round.running
        assert not app.round_over and app.worker.map_on_screen and not app.worker.map_kept
        app._dispatch(Event("match_end", {"reason": "x", "gen": app._watch_gen, "t": time.time()}))
        assert app.round_over and not app.round.running
        app.show_map(mid, 1, "manual")
        assert app.round.running and not app.round_over
    finally:
        app.quit()


def test_a_connection_test_asks_obs_for_its_state_too(app_root):
    """1.61.12 (user): OBS was started, the test went well, and the line above said "nicht erreichbar" for a minute."""
    from types import SimpleNamespace
    from fogscout import overview
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    asked, real = [], app.recorder
    app.recorder = SimpleNamespace(configure=lambda cfg: None, test=lambda n: asked.append("test"),
                                   poll=lambda: asked.append("poll"), recording=False, space=None, failed=None,
                                   obs_ready=None)             # the real one looks for a folder in its thread
    try:
        app.settings.set("rec_on", True)

        def line():
            return next((words, level) for key, _n, words, level in overview.connections(app) if key == "obs")
        app._rec_card_state({"connected": False, "error": "x"})
        assert line() == ("OBS nicht erreichbar", "warn")
        app._rec_test()
        assert asked == ["test", "poll"]
        app._rec_card_state({"connected": True})
        assert line() == ("bereit", "ok")
    finally:
        app.recorder = real
        app.quit()


def test_the_obs_guide_counts_only_a_test_with_this_port_and_password(app_root):
    """1.57.173 (code review): the step "Verbindung testen" was "erledigt" for any good news in OBS's status line, also
    after the password was changed."""
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    asked = []
    app.recorder.test = asked.append
    try:
        app._rec_event("status", {"text": "gut", "ok": True})
        assert not app._guide_done("obs", "values")
        app._rec_test()
        app._rec_event("tested", {"number": asked[-1]})
        assert app._guide_done("obs", "values")
        app.rec_port_var.set("4460")
        assert not app._guide_done("obs", "values")
        app._rec_test()
        app._rec_event("tested", {"number": asked[-1] - 1})                    # the one before, late
        assert not app._guide_done("obs", "values")
    finally:
        app.quit()


def test_deleting_a_map_picture_leaves_the_running_round_alone(app_root):
    """1.57.173 (code review): the map was shown as a new one – points, hooks and loadouts of the round began again."""
    from fogscout.app import App
    from fogscout.worker import Event
    app = App(str(app_root), simulate=str(app_root / "sim"))
    mid = list(app.catalog.maps)[2]
    try:
        app._dispatch(Event("detected", {"map_id": mid, "variant": 1, "probability": .9, "variant_probability": 1.0,
                                         "name_text": "x", "realm_text": "y"}))
        gen, start = app.worker.watch_gen, app.round.start_t
        app.picture_deleted("x")
        assert app.worker.watch_gen == gen and app.round.start_t == start and app._map_on()
        app._dispatch(Event("match_end", {"reason": "x", "gen": gen[0], "t": time.time()}))
        app.picture_deleted("x")                                        # after the round as before
        assert app.worker.watch_gen != gen
    finally:
        app.quit()


def test_the_pace_part_shows_first_hit_down_and_hook(app_root):
    """1.57.179: Statistik › Gegner & Builds › Tempo – the medians as tiles, per killer and per map; the last ten
    rounds against those before only while the selection holds one killer."""
    import json
    from fogscout import history
    from fogscout.app import App
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    now = time.time()
    for i in range(24):
        nurse = i < 21
        s = 60 if i < 11 else 30
        history.append(str(app_root / "rounds.jsonl"), history.Round(
            now - (30 - i) * 3600, 600, "coal", "Coal Tower", role="killer", killer="The Nurse" if nurse else "The Hag",
            events=[[s, "hit", 1], [s + 10, "down", 1], [s + 20, "hook", 1]]))
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._stats_select("Tempo")
        app._stats_render()
        assert [(t.title, t.value) for t in app.stats_pace_tiles.data] == [
            ("Erster Treffer", "00:30"), ("Erster Down", "00:40"), ("Erster Haken", "00:50")]
        rows = [app.stats_pace_killers.item(i, "values") for i in app.stats_pace_killers.get_children()]
        assert [tuple(r[1:]) for r in rows] == [(21, "01:00", "01:10", "01:20"), (3, "00:30", "00:40", "00:50")]
        assert len(app.stats_pace_maps.get_children()) == 1 and app.stats_pace_var.get() == ""       # two killers
        app.stats_killer_var.set(next(lbl for k, lbl in app._stats_killers if k == "The Nurse"))
        app._stats_render()
        assert app.stats_pace_var.get() == ("Deine letzten 10 Runden (davor): Erster Treffer 00:30 (01:00) · "
                                            "Erster Down 00:40 (01:10) · Erster Haken 00:50 (01:20)")
    finally:
        app.quit()


def test_the_installation_check_says_what_it_does_beside_its_button(app_root, monkeypatch):
    """1.57.187 (Saru: "kurz ruhig, nix passiert, auf einmal poppt ein Window"): the line beside the button says at
    once that the check runs, then how it went; a window comes only for a failure."""
    from fogscout import app_settings, selftest
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    asked = []
    monkeypatch.setattr(app, "_inform", lambda title, text: asked.append(text))
    monkeypatch.setattr(selftest, "run_child", lambda *a, **k: {"passed": [], "failed": []})
    monkeypatch.setattr(app_settings.threading, "Thread", lambda **k: type("T", (), {"start": lambda self: None})())
    try:
        app._install_check()
        assert app.install_check_var.get() == "Installation wird geprüft …"
        app._install_checked({"passed": ["Dateien", "OCR: 4 ms"], "failed": []})
        assert app.install_check_var.get() == "Alles in Ordnung – 2 Prüfungen bestanden." and not asked
        app._install_checked({"passed": ["Dateien"], "failed": ["OCR: fehlt"]})
        assert app.install_check_var.get() == "Fehler gefunden – Einzelheiten im Log." and len(asked) == 1
    finally:
        app.quit()


def test_the_check_against_the_stats_page_shows_the_result_and_folds_the_numbers(app_root, monkeypatch):
    """1.57.187: the result and the warnings stay in sight, the numbers go to the details; an entry the page gives no
    result for ("–") is no unknown status to report."""
    from fogscout import official
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        j = app._joined()
        monkeypatch.setattr(j, "matches", [official.Match(t=time.time() - 9000, map="Coal Tower", role="survivor")])
        monkeypatch.setattr(app, "_joined", lambda *a, **k: j)
        monkeypatch.setattr(official, "unknown_statuses", lambda m: {"–": 91, "XYZ": 2})
        app._official_check_render()
        top, more = app.off_sum_var.get(), app.off_check_var.get()
        assert "XYZ" in top and "91" not in top and "91× nennt die Stats-Seite kein Ergebnis" in more
    finally:
        app.quit()


def test_the_server_page_marks_allowed_and_blocked_and_names_the_shorter_list(app_root, monkeypatch):
    """1.57.198 (user: "sehr unklar hier was an ist und was nicht"): a check for an allowed region, a lock for a blocked
    one, nothing while unknown; the line on top names the shorter list, and after applying it stands there once."""
    from fogscout import regions
    from fogscout.app import App
    codes = [c for c, _n, _g in regions.REGIONS]
    blocked = {codes[0]}
    state = lambda: {"regions": {c: "gesperrt" if c in blocked else "frei" for c in codes}, "own": True,   # noqa: E731
                     "myc": False, "foreign": 0}
    monkeypatch.setattr(regions, "current_state", state)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._srv_refresh()
        rows = {r["id"][2:]: r for g in app.srv_cards.data for r in g["rows"]}
        assert rows[codes[0]]["sign"] == "lock" and rows[codes[1]]["sign"] == "check"
        assert app.srv_status.get() == f"DBD sucht zurzeit überall ausser hier: {regions.NAMES[codes[0]]}."
        app._srv_job_done({"ok": True}, "Nur noch … erlaubt")
        assert app.srv_status.get().startswith("Übernommen. DBD jetzt neu starten.")
        assert app.srv_status.get().count(regions.NAMES[codes[0]]) == 1
        blocked.update(codes[2:])
        app._srv_refresh()
        assert app.srv_status.get() == f"DBD sucht zurzeit nur hier: {regions.NAMES[codes[1]]}."
        app.srv_state = {}
        app._srv_render()
        assert {r["sign"] for g in app.srv_cards.data for r in g["rows"]} == {""}
    finally:
        app.quit()
