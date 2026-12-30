"""Measures whether what a page shows fits: nothing narrower than its own words, nothing past an edge, nothing on top of
its neighbour. For tests that take a window through many widths (a layout that jumps is wrong just beside the jump)."""
from PySide6.QtCore import QPoint, QRect
from PySide6.QtWidgets import QAbstractButton, QAbstractScrollArea, QAbstractSlider, QComboBox, QLabel, QLineEdit, QWidget

PARTS = (QAbstractButton, QLabel, QComboBox, QLineEdit, QAbstractSlider)


def _inner(w, top) -> bool:
    """A part of a control (a combo box's own field, a scroll bar), not one of the page."""
    p = w.parentWidget()
    while p is not None and p is not top:
        if isinstance(p, (QComboBox, QAbstractSlider)) or (isinstance(p, QAbstractScrollArea) and w in (
                p.verticalScrollBar(), p.horizontalScrollBar())):
            return True
        p = p.parentWidget()
    return False


def _rect(w, top) -> QRect:
    return QRect(w.mapTo(top, QPoint(0, 0)), w.size())


def _name(w) -> str:
    text = w.text() if hasattr(w, "text") else w.currentText() if isinstance(w, QComboBox) else ""
    return f"{type(w).__name__} {(text or w.accessibleName() or w.objectName())[:40]!r}"


def misfits(top: QWidget, slack: int = 1) -> list:
    """What does not fit in ``top``, as words; empty when all is well. A label that wraps or shortens itself says so with a
    small minimum size hint."""
    parts = [w for c in PARTS for w in top.findChildren(c) if w.isVisibleTo(top) and w.width() and not _inner(w, top)
             and w.window() is top.window()]
    out, seen = [], []
    for w in parts:
        r = _rect(w, top)
        need = w.minimumSizeHint().width()
        if not isinstance(w, (QLineEdit, QAbstractSlider)) and r.width() + slack < need:
            out.append(f"cut: {_name(w)} {r.width()} < {need}")
        if r.left() < -slack or r.right() > top.width() + slack:
            out.append(f"past the edge: {_name(w)} {r.left()}–{r.right()} of {top.width()}")
        for other, o in seen:
            both = r.intersected(o)
            if both.width() > slack and both.height() > slack and not w.isAncestorOf(other) and not other.isAncestorOf(w):
                out.append(f"on top of each other: {_name(w)} {_name(other)}")
        seen.append((w, r))
    return out
