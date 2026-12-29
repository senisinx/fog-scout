"""qt_common.later: one call later, by one timer that stays (FSC-0080)."""
import os
import sys
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_app
    return qt_app.application()


def _pump(qapp, until, s=5.0):
    end = time.monotonic() + s
    while not until() and time.monotonic() < end:
        qapp.processEvents()
        time.sleep(0.001)
    return until()


def test_in_the_order_they_are_due_and_not_too_early(qapp):
    from fogscout.qt_common import later
    seen, start = [], time.perf_counter()

    def note(name):
        return lambda: seen.append((name, time.perf_counter() - start))
    for name, ms in (("c", 60), ("a", 0), ("b", 20), ("a2", 0)):
        later(ms, None, note(name))
    assert not seen                                                                # never at once
    assert _pump(qapp, lambda: len(seen) == 4)
    assert [n for n, _t in seen] == ["a", "a2", "b", "c"] and seen[2][1] >= 0.020 and seen[3][1] >= 0.060


def test_what_is_due_comes_in_one_pass_and_what_it_asks_for_in_the_next(qapp):
    from fogscout.qt_common import later
    seen = []
    for k in range(3):
        later(0, None, lambda k=k: (seen.append(k), later(0, None, lambda: seen.append("next"))))
    assert _pump(qapp, lambda: 0 in seen)
    assert seen == [0, 1, 2]


def test_nothing_is_called_for_what_is_gone(qapp):
    """A widget Qt deleted, one Python let go of, and the owner of a plain function."""
    import gc
    import shiboken6
    from PySide6.QtWidgets import QLabel
    from fogscout.qt_common import later
    seen = []

    class Box(QLabel):
        def hit(self):
            seen.append(self.objectName())
    boxes = {}
    for name in ("stays", "deleted", "let go"):
        boxes[name] = box = Box()
        box.setObjectName(name)
        later(0, box, box.hit)
        later(0, box, lambda name=name: seen.append(name + " by function"))
    shiboken6.delete(boxes["deleted"])
    del box, boxes["let go"]
    gc.collect()
    later(0, None, lambda: seen.append("end"))
    assert _pump(qapp, lambda: "end" in seen)
    assert seen == ["stays", "stays by function", "end"]


def test_a_call_that_fails_or_runs_a_loop_of_its_own_holds_up_no_other(qapp, monkeypatch):
    from fogscout.qt_common import later
    seen, said = [], []
    monkeypatch.setattr(sys, "excepthook", lambda kind, e, tb: said.append(kind))

    def fails():
        raise ValueError("x")

    def loops():
        assert _pump(qapp, lambda: "inner" in seen)                                # a dialog's loop, say
        seen.append("outer")
    later(0, None, fails)
    later(0, None, loops)
    later(0, None, lambda: seen.append("inner"))
    assert _pump(qapp, lambda: "outer" in seen)
    assert seen == ["inner", "outer"] and said == [ValueError]


def test_many_calls_make_no_more_timers(qapp):
    from PySide6.QtCore import QTimer
    from fogscout import qt_common
    seen = []
    for _k in range(500):
        qt_common.later(0, None, lambda: seen.append(1))
    assert len(qt_common._LATER[0].findChildren(QTimer)) == 1
    assert _pump(qapp, lambda: len(seen) == 500) and not qt_common._LATER[0]._due
