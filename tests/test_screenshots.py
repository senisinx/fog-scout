"""1.38.2: tools/screenshots.py draws every page offscreen – the pictures are how a GUI change is checked before and
after (not a timing, not a pixel comparison: only that each page, tab and setup step yields a file)."""
import importlib.util
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _tool():
    spec = importlib.util.spec_from_file_location("screenshots", os.path.join(ROOT, "tools", "screenshots.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text('{"welcome_seen": true}', encoding="utf-8")
    return tmp_path


def test_every_page_tab_and_setup_step_gives_a_picture(app_root):
    from fogscout.app import App
    from fogscout import qt_window, settingspec
    tool = _tool()
    app = App(str(app_root), simulate=str(app_root / "sim"))
    app.qt.resize(1100, 760)
    out = app_root / "shots"
    try:
        files = tool.shoot(app, str(out), pages=["settings", "overlay", "log", "setup"])
    finally:
        app.quit()
    names = sorted(os.path.basename(f) for f in files)
    assert all(os.path.getsize(f) > 1000 for f in files)
    tabs = [t for t in qt_window.SPECS["settings"][0][1] if t[0] != settingspec.MAP_TAB]      # ("tabs", ((key, title, items), …))
    assert len(tabs) == 8                                          # 1.57.85: + "Über", FSC-0118: + "Meldungen"
    for _key, title, _items in tabs:
        assert any(n.startswith("settings-" + tool._name(title)[:-4]) for n in names), (title, names)
    assert "log.png" in names and "overlay-Karte.png" in names
    assert [n for n in names if n.startswith("setup-")] == [f"setup-{i}.png" for i in range(1, 6)]
    assert all(not n.startswith(("overview", "stats", "maps")) for n in names)        # only the pages asked for


def test_no_page_is_wider_than_a_small_window(app_root):
    """1.57.200 (walk through every page in the VM, 1024 px): the calculator was 130 px wider than its page, in
    smaller windows the timers, the settings and the recordings too – the right edge was cut off. 560 px is the
    smallest window."""
    from fogscout.app import App
    tool = _tool()
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app.qt.minimumWidth() <= 560
        assert tool.too_wide(app, 1024, ["calc", "settings", "recordings", "timers"]) == []
        assert tool.too_wide(app, 560) == []
        app.rec_folder_var.set("")                         # FSC-0061: a folder with a long name, through the settings
        app.settings.set("rec_folder", "D:\\" + "Aufnahmen_von_Dead_by_Daylight_" * 4)
        app._rec_setting(save=False)
        assert app.rec_folder_var.get().replace("\u200b", "") == app.settings.get("rec_folder")
        assert tool.too_wide(app, 560, ["setup", "settings"]) == []
    finally:
        app.quit()


def test_names_of_tabs_in_other_scripts_stay_apart():
    """1.55.7 (audit): `_name` dropped every non-Latin letter – the Russian/Chinese/Japanese/Korean tabs of one page
    all became "settings.png" and overwrote each other. Letters of any script stay; a repeat gets a number."""
    tool = _tool()
    names = {tool._name("settings", t) for t in ("Общие", "Распознавание", "常规", "識別", "일반", "Match-Daten")}
    assert len(names) == 6 and "settings-Match_Daten.png" in names
    assert tool._name("settings", "Erkennung", "full") == "settings-Erkennung-full.png"
    taken = set()
    assert [tool._unique(p, taken) for p in ("a/x.png", "a/x.png", "a/x.png")] == ["a/x.png", "a/x-2.png", "a/x-3.png"]


def test_every_control_has_an_accessible_name(app_root):
    """1.55.7 (a11y audit, agent-ui/dyn6.py): most controls had no accessible name – every labelled tick box (its text
    is a label beside the box), most choices, the sliders, the entries and the overlay list's icon-only buttons. With
    every page and tab shown once (tools/screenshots.shoot: the App fills what is on display), each tick box, choice,
    slider and entry has a name, and every button a screen reader can reach says what it is."""
    from PySide6.QtGui import QAccessible
    from PySide6.QtWidgets import QAbstractButton, QAbstractSpinBox, QCheckBox, QComboBox, QLineEdit, QSlider
    from fogscout.app import App
    from fogscout.qt_layouts import WrapCheck
    tool = _tool()
    app = App(str(app_root), simulate=str(app_root / "sim"))
    app.qt.resize(1100, 760)
    try:
        tool.shoot(app, str(app_root / "shots"))
        q = app.qt
        missing = []
        checks = [wc for wc in q.findChildren(WrapCheck) if wc.text().strip()]
        missing += [("check", wc.text()[:40]) for wc in checks if wc.box.accessibleName() != wc.text()]
        fields = [w for cls in (QComboBox, QSlider, QLineEdit) for w in q.findChildren(cls)
                  if not isinstance(w.parentWidget(), (QComboBox, QAbstractSpinBox))]
        missing += [(type(w).__name__, w.toolTip()[:40]) for w in fields if not w.accessibleName().strip()]
        for b in q.findChildren(QAbstractButton):
            if isinstance(b, QCheckBox) and isinstance(b.parentWidget(), WrapCheck):
                continue
            if not b.isVisibleTo(q) and not b.text():             # a button the App never showed (no text yet)
                continue
            i = QAccessible.queryAccessibleInterface(b)
            if not (i and i.text(QAccessible.Name).strip()):
                missing.append((type(b).__name__, b.objectName(), b.toolTip()[:40]))
        assert len(checks) > 40 and len(fields) > 100
        assert not missing, missing
        icons = q.findChildren(QAbstractButton, "ovicon") + q.findChildren(QAbstractButton, "ovcell")
        assert len(icons) >= 12 and all(b.accessibleName() for b in icons)
        switches = q.findChildren(QAbstractButton, "ovswitch")             # 1.57.49: on / off instead of the eye
        # 1.57.76: the overview's functions are the same switches – the ten of the overlay's list (1.57.116 Timer,
        # 1.57.125 1v1) and those, all named
        assert len(switches) >= 10 and all(b.accessibleName() for b in switches)
        assert sum(": Ein – " in b.accessibleName() or ": Aus – " in b.accessibleName() for b in switches) == 10
        assert any(b.accessibleName() == "Karte: Ein – zum Ausschalten klicken" for b in switches)
    finally:
        app.quit()


def _bench():
    spec = importlib.util.spec_from_file_location("bench", os.path.join(ROOT, "tools", "bench.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _program(tmp_path):
    """A small stand-in for the program folder: two folders and a file, as bench.SHARED names them."""
    prog = tmp_path / "prog"
    for name in ("maps", "models"):
        (prog / name / "sub").mkdir(parents=True)
        (prog / name / "sub" / "a.bin").write_bytes(b"x" * 10)
    (prog / "maps.json").write_text("{}", encoding="utf-8")
    return prog


def test_the_throw_away_root_copies_where_no_link_is_allowed(tmp_path, monkeypatch):
    """1.57.136 (test on Windows: WinError 1314 – a symlink needs admin rights or developer mode, and
    tools/screenshots.py stopped before its first picture): without a link the parts are copied."""
    bench = _bench()
    prog = _program(tmp_path)

    def refuse(*_a, **_k):
        raise OSError(1314, "A required privilege is not held by the client")
    monkeypatch.setattr(bench.os, "symlink", refuse)
    root = tmp_path / "root"
    root.mkdir()
    for name in ("maps", "models", "maps.json"):
        bench._share(str(prog / name), str(root / name))
    assert (root / "maps" / "sub" / "a.bin").read_bytes() == b"x" * 10
    assert (root / "models" / "sub" / "a.bin").is_file() and (root / "maps.json").read_text() == "{}"
    assert not os.path.islink(root / "maps")
    bench._drop(str(root))
    assert not root.exists()
    assert (prog / "maps" / "sub" / "a.bin").is_file()                  # the original stays


def test_the_throw_away_root_drops_its_links_never_what_they_point_to(tmp_path):
    """1.57.136: the root goes at exit – the links themselves first, so the removal never reaches the folder behind
    them (the real program folder in a run of tools/bench.py or tools/screenshots.py)."""
    bench = _bench()
    prog = _program(tmp_path)
    root = tmp_path / "root"
    root.mkdir()
    try:
        os.symlink(prog / "maps", root / "maps", target_is_directory=True)
        os.symlink(prog / "maps.json", root / "maps.json")
    except OSError:
        pytest.skip("no symlinks here (Windows without developer mode) – the copy path is tested above")
    (root / "rounds.jsonl").write_text("", encoding="utf-8")
    bench._drop(str(root))
    assert not root.exists()
    assert (prog / "maps" / "sub" / "a.bin").read_bytes() == b"x" * 10
    assert (prog / "maps.json").is_file()
