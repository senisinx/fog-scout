"""Qt's layout items and PySide's list of them (qt_layouts.forget_items): one that Qt deleted while PySide still listed it
under its address took the whole program down later (Windows CI, two runs of PR 710; Linux CI once)."""
import gc
import os
import subprocess
import sys

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

import test_window_history  # noqa: E402

qapp, win = test_window_history.qapp, test_window_history.win        # the main window as the other file builds it


def _listed():
    """The items made by Qt that PySide lists and that no layout of ours holds – one whose Qt side is gone neither: Qt deletes
    an item only while it takes it out of a layout, so those stay what they are for as long as Python has the layout."""
    import shiboken6
    from PySide6.QtWidgets import QLayout, QLayoutItem

    from fogscout.qt_layouts import _Layout
    gc.collect()
    every = shiboken6.getAllValidWrappers()
    held = {id(it) for lay in gc.get_objects() if isinstance(lay, _Layout) for it in lay._items}
    return [x for x in every if isinstance(x, QLayoutItem) and not isinstance(x, QLayout)
            and not shiboken6.createdByPython(x) and id(x) not in held]


def widgets_of(layout) -> list:
    """The widgets of a layout, for a test: nothing of it stays listed."""
    from fogscout.qt_layouts import forget_items
    found = [layout.itemAt(i).widget() for i in range(layout.count())]
    forget_items(layout)
    return found


def test_a_layout_of_ours_kept_by_python_after_its_window_is_no_leftover(qapp):
    """The editor's tiles: a window that is closed, while something still has the Python side of it (CI only, by the order of the
    tests)."""
    import shiboken6
    from PySide6.QtWidgets import QToolButton, QWidget

    from fogscout.qt_layouts import TileGrid
    before = len(_listed())
    w = QWidget()
    grid = TileGrid()
    w.setLayout(grid)
    for _i in range(4):
        grid.addWidget(QToolButton())
    shiboken6.delete(w)
    assert not shiboken6.isValid(grid) and len(grid._items) == 4
    assert len(_listed()) == before


def _cases():
    from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QVBoxLayout

    from fogscout.qt_layouts import FlowRow, TileGrid
    def nested(outer):
        middle = QVBoxLayout()
        inner = QHBoxLayout()
        return middle, inner, lambda: (middle.addLayout(inner), outer.addLayout(middle))
    return {"add": lambda o: (i := QHBoxLayout(), i, lambda: o.addLayout(i)),
            "insert": lambda o: (i := QHBoxLayout(), i, lambda: o.insertLayout(0, i)),
            "grid": lambda o: (g := QGridLayout(), i := QHBoxLayout(), lambda: (g.addLayout(i, 0, 0), o.addLayout(g))),
            "nested": nested,
            "flow": lambda o: (i := FlowRow(), i, lambda: o.addLayout(i)),
            "tiles": lambda o: (i := TileGrid(), i, lambda: o.addLayout(i))}


@pytest.mark.parametrize("how", ["delete", "move", "take out"])
@pytest.mark.parametrize("case", ["add", "insert", "grid", "nested", "flow", "tiles"])
def test_no_item_stays_listed_once_its_widget_has_left(qapp, case, how):
    import shiboken6
    from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

    import fogscout.qt_common  # noqa: F401 – what every window imports
    assert fogscout.qt_common.qt_layouts
    before = len(_listed())
    w = QWidget()
    outer = QVBoxLayout(w)
    keep, inner, add = _cases()[case](outer)
    labels = [QLabel("x") for _ in range(8)]
    for x in labels:
        inner.addWidget(x)
    add()
    assert all(x.parentWidget() is w for x in labels) and inner.count() == 8
    other = QVBoxLayout()
    outer.addLayout(other)
    for x in labels:
        if how == "delete":
            shiboken6.delete(x)
        elif how == "move":
            other.addWidget(x)
        else:
            x.setParent(None)
    assert inner.count() == 0 and len(_listed()) == before
    assert not getattr(inner, "_taken", [])
    if how == "move":
        assert [other.itemAt(i).widget() for i in range(8)] == labels         # what was forgotten is found anew
    shiboken6.delete(w)


def test_the_windows_leave_no_item_listed(win, qapp):
    from fogscout import qt_window
    for page, _name in qt_window.PAGES:
        win.show_page(page)
        qapp.processEvents()
        assert not _listed(), page


def test_every_place_that_asks_for_items_forgets_them():
    """01.01.2027: the player of the recordings page and the calculator's shelf did not, and the Linux CI crashed."""
    import ast
    folder, bad, seen = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout"), [], 0
    allowed = {("qt_pages.py", "_holder"),                    # HintLabel._decide forgets them
               ("qt_layouts.py", "itemAt"), ("qt_layouts.py", "takeAt")}
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".py"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for f in ast.walk(tree):
            if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            calls = [c for c in ast.walk(f) if isinstance(c, ast.Call)]
            asks = [c for c in calls if isinstance(c.func, ast.Attribute) and c.func.attr in ("itemAt", "itemAtPosition")
                    and not (len(c.args) == 1 and isinstance(c.args[0], ast.Name) and c.args[0].id == "pos")]      # a table's entry at a point
            if asks and (name, f.name) not in allowed:
                seen += 1
                if not any(getattr(c.func, "id", getattr(c.func, "attr", "")) == "forget_items" for c in calls):
                    bad.append(f"{name}:{asks[0].lineno} {f.name}")
    assert not bad and seen > 8, bad


CRASH = """
import sys
sys.path.insert(0, sys.argv[1])
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QVBoxLayout, QWidget
import shiboken6
if sys.argv[2] == "ours":
    from fogscout import qt_layouts
    qt_layouts.layouts_forget()
app, keep = QApplication([]), []
for _ in range(60):
    w = QWidget()
    outer, row = QVBoxLayout(w), QHBoxLayout()
    labels = [QLabel() for _ in range(100)]
    for x in labels:
        row.addWidget(x)
    outer.addLayout(row)
    keep.append((w, outer, row))
    for x in labels:
        shiboken6.delete(x)
box = QListWidget()
for x in [QListWidgetItem("a") for _ in range(30000)]:
    box.addItem(x)
x = None
shiboken6.delete(box)
print("alive", flush=True)
"""


def test_an_entry_at_the_address_of_a_deleted_item_is_harmless():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = subprocess.run([sys.executable, "-c", CRASH, root, "ours"], capture_output=True, text=True, timeout=120,
                       env=dict(os.environ, QT_QPA_PLATFORM="offscreen"))
    assert r.returncode == 0 and r.stdout.strip() == "alive", (r.returncode, r.stderr[-800:])
