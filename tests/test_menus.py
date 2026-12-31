"""1.65 (the user's test round: "finde das pfeil nach unten nicht schön und die context action darunter auch nicht"): one popup
menu for the whole program, and a drawn chevron on a button that opens something."""
import os
import re
import sys

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QPushButton, QWidget  # noqa: E402

from fogscout import qt_icons, qt_theme  # noqa: E402
from fogscout.qt_common import Menu, drop_sign  # noqa: E402
from fogscout.qt_window import application  # noqa: E402

SOURCES = os.path.join(os.path.dirname(__file__), "..", "fogscout")


@pytest.fixture(scope="module")
def qapp():
    return application()                                          # with the program's own font, for the tests after these too


def _lines():
    for name in sorted(os.listdir(SOURCES)):
        if name.endswith(".py") and not name.startswith("i18n"):
            with open(os.path.join(SOURCES, name), encoding="utf-8") as f:
                yield from ((name, line) for line in f)


def test_every_menu_is_the_programs_own():
    assert [(n, line) for n, line in _lines() if re.search(r"\bQMenu\(", line) and "class Menu(QMenu)" not in line] == []


def test_no_button_has_the_sign_of_a_font():
    assert [(n, line) for n, line in _lines() if re.search(r"""["'] ?[▾▴]["']""", line) and "startswith" not in line
            and "text[:1]" not in line and "not \"▾\"" not in line] == []


def test_a_menu_keeps_room_for_a_tick_only_where_there_is_one(qapp):
    top = QWidget()
    top.setStyleSheet(qt_theme.stylesheet(True))
    menu = Menu(top)
    menu.addAction("YouTube")
    menu.sizeHint()
    assert not menu.property("signs") and menu.testAttribute(Qt.WA_TranslucentBackground)
    sub = menu.addMenu("Datei …")
    assert isinstance(sub, Menu)
    icon = qt_icons.icon("speed", "#ffffff")
    assert menu.addMenu(icon, "Tempo").menuAction().icon().cacheKey() == icon.cacheKey() and menu.sizeHint() and menu.property("signs")
    line = sub.addAction("Genau")
    line.setCheckable(True)
    sub.sizeHint()
    assert sub.property("signs") is True


def test_the_chevron_is_drawn_and_turns(qapp):
    b = QPushButton("Exportieren")
    drop_sign(b)
    assert (b.text(), b.property("glyph")) == ("Exportieren", "chevron_down") and not b.icon().isNull()
    drop_sign(b, up=True)
    assert b.property("glyph") == "chevron_up"
