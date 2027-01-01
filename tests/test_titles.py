"""FSC-0081 (user: "was mich stört sind diese fetten Titel"; "Nimm C"): titles in plain weight and spelling with a fine
line under the whole row, small headings grey without a line; numbers and states stay bold."""
from __future__ import annotations

import re

import pytest

from fogscout import qt_theme

pytest.importorskip("PySide6")

MODES = [(dark, oled, theme) for dark, oled in ((True, False), (True, True), (False, False)) for theme in ("gold", "table")]


@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def keep(qapp):
    """Qt widgets of a test, deleted right after it."""
    import shiboken6
    widgets = []
    yield lambda w: widgets.append(w) or w
    for w in widgets:
        if shiboken6.isValid(w):
            w.hide()
            shiboken6.delete(w)
    qapp.processEvents()


@pytest.fixture
def look():
    """Another theme, mode and text size for one test; the ones from before come back."""
    before = (qt_theme._theme, qt_theme._oled, qt_theme._custom, qt_theme._dark, qt_theme._zoom)

    def use(dark=True, oled=False, theme="gold", zoom=1.0):
        qt_theme.set_theme(theme, oled)
        qt_theme.set_dark(dark, zoom)
        return qt_theme.colours(dark)
    yield use
    qt_theme._theme, qt_theme._oled, qt_theme._custom, qt_theme._dark, qt_theme._zoom = before


def _rules(css, cls):
    """What the style sheet says about labels of the class ``cls``."""
    return " ".join(re.findall(r'QLabel\[class="%s"\] \{([^}]*)\}' % cls, css))


def _line_rows(img, colour, left, right):
    """The rows of the picture that are the line's colour from ``left`` to ``right`` without a gap."""
    from PySide6.QtGui import QColor
    want = QColor(colour).rgb()
    return [y for y in range(img.height()) if all(img.pixel(x, y) == want for x in range(left, right))]


def _picture(w):
    """The widget in a picture of one dot per px, whatever the screen's scale is."""
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QImage
    img = QImage(w.size(), QImage.Format_RGB32)
    w.render(img, QPoint())
    return img


@pytest.mark.parametrize("dark, oled, theme", MODES)
def test_the_line_under_a_title_is_fine_but_visible(look, dark, oled, theme):
    c = look(dark, oled, theme)
    for ground in ("bg", "card"):
        seen = qt_theme.contrast(c["line"], c[ground])
        assert 2.0 <= seen < qt_theme.contrast(c["dim"], c[ground]), (ground, round(seen, 2))


def test_titles_are_plain_and_numbers_and_states_bold():
    css = qt_theme.stylesheet(True)
    for cls in ("h1", "h2", "sub", "navlab"):
        assert _rules(css, cls) and not re.search("font-weight|letter-spacing", _rules(css, cls)), cls
    assert "font-size: 14px" in _rules(css, "h2")
    for cls in ("sub", "navlab"):
        assert "font-size: 12px" in _rules(css, cls) and qt_theme.colours(True)["dim"] in _rules(css, cls)
    for cls in ("opstate", "big", "kpi", "tile"):
        assert re.search("font-weight: [67]00", _rules(css, cls)), cls


def test_no_page_shows_a_title_in_capitals(qapp, keep):
    """Every page of the window and every step of the assistant, as far as they are built without the App."""
    from PySide6.QtWidgets import QLabel
    from fogscout import qt_window
    from fogscout.qt_common import TitleRow
    win = keep(qt_window.MainWindow(lambda *a: None))
    win.build_all()
    labels = [w for w in win.findChildren(QLabel)
              if w.property("class") in ("h1", "h2", "sub", "navlab", "settitle", "setgroup", "setheading", "setname") and w.text()]
    groups = [g for b in win.forms["settings"].areas.bodies.values() for g in b.groups]      # FSC-0118: its titles stand over rows
    assert len(labels) > 140 and len(win.findChildren(TitleRow)) > 10 and len(groups) > 20
    capitals = {w.text() for w in labels if len(w.text()) > 3 and w.text().isupper()}
    assert capitals == set()


@pytest.mark.parametrize("dark, oled", [(True, False), (True, True), (False, False)])
@pytest.mark.parametrize("beside", [False, True])
def test_the_line_runs_under_the_whole_row_and_the_title_stands_flush(qapp, keep, look, dark, oled, beside):
    from PySide6.QtWidgets import QPushButton, QVBoxLayout, QWidget
    from fogscout.qt_common import TitleRow, _label
    c = look(dark, oled)
    page = keep(QWidget())
    page.setObjectName("page")
    page.setStyleSheet(qt_theme.stylesheet(dark))
    lay = QVBoxLayout(page)
    lay.setContentsMargins(20, 10, 20, 10)
    title, below = TitleRow("Heute"), _label("Heute")
    if beside:
        title.row.addWidget(QPushButton("Details"))
    small = _label("Heute", "sub")
    for w in (title, small, below):
        lay.addWidget(w)
    lay.addStretch()
    page.resize(400, 160)
    page.show()
    qapp.processEvents()
    img = _picture(page)
    rows = _line_rows(img, c["line"], 20, 380)
    assert len(rows) == 1 and title.geometry().bottom() == rows[0]
    from PySide6.QtGui import QColor
    assert img.pixel(19, rows[0]) != QColor(c["line"]).rgb() != img.pixel(380, rows[0])
    ground = img.pixel(5, 5)

    def starts(w):
        at = w.mapTo(page, w.rect().topLeft())
        return next(x for x in range(at.x(), at.x() + 60)
                    if any(img.pixel(x, y) != ground for y in range(at.y(), at.y() + w.height())))
    assert abs(starts(title.label) - starts(below)) <= 1 and abs(starts(small) - starts(below)) <= 1


def test_a_long_title_wraps_above_its_line(qapp, keep):
    from PySide6.QtWidgets import QVBoxLayout, QWidget
    from fogscout.qt_common import TitleRow
    page = keep(QWidget())
    page.setStyleSheet(qt_theme.stylesheet(True))
    lay = QVBoxLayout(page)
    short, long = TitleRow("Heute"), TitleRow("Wann du spielst – Runden nach Wochentag und Uhrzeit")
    lay.addWidget(short)
    lay.addWidget(long)
    lay.addStretch()
    page.resize(200, 400)
    page.show()
    qapp.processEvents()
    assert long.width() == short.width() and long.height() >= short.height() + long.label.fontMetrics().height()
    assert long.label.height() >= long.label.heightForWidth(long.label.width())


def test_a_hidden_title_takes_its_line_with_it(qapp, keep):
    from fogscout.qt_common import TitleRow, _set
    title = keep(TitleRow("Diese Woche"))
    _set(title, "Heute")
    assert title.text() == title.label.text() == "Heute"
    title.show()
    title.hide()
    assert not title.isVisible() and not title.label.isVisible()


@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("dark", [True, False])
def test_a_drawn_chart_has_the_same_title_and_line(qapp, keep, look, zoom, dark):
    from fogscout.qt_views import Chart
    c = look(dark, zoom=zoom)
    chart = keep(Chart())
    chart.setStyleSheet(qt_theme.stylesheet(dark, zoom) + f"QWidget {{ background: {c['card']}; }}")
    bars = [(4, "1.", "a"), (10, "2.", "b")]
    chart.show_state({"data": {"rounds": {"title": "Runden pro Tag", "bars": bars, "max": 10, "ticks": [(0, "0"), (10, "10")],
                                        "last": "10"}},
                      "panels": ("rounds",), "dark": dark})
    chart.resize(500, chart.minimumHeight())
    chart.show()
    qapp.processEvents()
    img = _picture(chart)
    rows = _line_rows(img, c["line"], 0, 500)
    assert len(rows) == 1
    top = min(h[1] for h in chart._hits) + 10                     # where the highest column begins
    assert rows[0] + 16 <= top                                    # the newest value fits between the line and its column
