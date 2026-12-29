"""FSC-0080: the big editor looks like the rest of the program – measured at the drawn picture: the waveform stands out from its clip
in every version, a recording's tile says when it was, text stays readable on the new grounds. Nothing is sent."""
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, QPointF, QRect, QSize, Qt  # noqa: E402
from PySide6.QtGui import QFontMetrics, QMouseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QComboBox, QSlider  # noqa: E402

from fogscout import editorcolumn, i18n, medialib, qt_library, qt_theme, qt_timeline  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402
from fogscout.qt_editor import editor_qss  # noqa: E402

import test_editor  # noqa: E402
import test_montage  # noqa: E402

qapp = test_montage.qapp                                                                    # the fixtures
clip = test_editor.clip
LOOKS = pytest.mark.parametrize("dark,oled", [(True, False), (False, False), (True, True)], ids=["dark", "light", "black"])
BEFORE = {True: 2.08, False: 1.34}               # the waveform on its clip up to 1.63, as drawn


@pytest.fixture(autouse=True)
def look():
    was = qt_theme._theme, qt_theme._oled, qt_theme._custom, qt_theme._dark, qt_theme._zoom
    yield
    qt_theme._theme, qt_theme._oled, qt_theme._custom, qt_theme._dark, qt_theme._zoom = was
    i18n.set_language("de")


def _item(name, when, **kw):
    kw = {"kind": "round", "seconds": 754.0, "size": 5_000_000} | kw
    return medialib.MediaItem(f"C:/x/{kw.pop('file', name)}.mkv", name, kw.pop("kind"), when, kw.pop("seconds"), kw.pop("size"), **kw)


def _timeline(dark, wave):
    tl = qt_timeline.SequenceTimeline(dark)
    tl.resize(700, 230)
    tl.set_duration(10.0)
    tl.set_parts([Part(0, 10)])
    tl.set_wave(wave, 10)
    tl.fit()
    return tl


@LOOKS
def test_the_waveform_stands_out_from_its_clip(qapp, dark, oled):
    qt_theme._oled = oled
    tl = _timeline(dark, [0.9] * 50 + [0.2] * 50)
    img, r = tl.grab().toImage(), tl._a_rect()
    k = img.width() / tl.width()

    def column(share):
        x = round((qt_timeline.HEAD_W + share * (tl._x(10.0) - qt_timeline.HEAD_W)) * k)
        return [img.pixelColor(x, y).name() for y in range(round((r.top() + 2) * k), round((r.bottom() - 2) * k))]
    loud, quiet = column(0.25), column(0.75)
    clip = quiet[1]                                                                         # above the quiet curve: the clip itself
    curve = quiet[len(quiet) // 2]
    got = qt_theme.contrast(curve, clip)
    print(f"dark={dark} oled={oled}: {curve} on {clip} = {got:.2f}:1, before {BEFORE[dark]}:1")
    assert got >= 4.0 > BEFORE[dark]
    assert loud.count(curve) > 3 * quiet.count(curve)                                       # loud is higher, not only there


def test_every_tile_says_when_it_was(qapp):
    fm = QFontMetrics(qapp.font())
    now = time.time()
    line = qt_library.MediaDelegate.second_line
    plain, saved = _item("Ormond", now), _item("Ormond", now, project=True)
    montage = _item("Best of", now, kind="montage", recordings=3)
    when = medialib.fmt_when(now)
    assert line(plain, fm, 500) == (when, "")
    assert line(saved, fm, 500) == line(montage, fm, 500) == (when, "Projekt · ")
    for room in range(0, 300, 7):                                                          # narrow: the word goes, never the date
        got = line(saved, fm, room)
        assert got[0] == when and (not got[1] or fm.horizontalAdvance("".join(got)) <= room)
    assert line(saved, fm, 1) == (when, "")
    assert line(_item("alt", 0, project=True), fm, 500) == ("", "Projekt")


def _library(items, width=300, dark=True):
    lib = qt_library.MediaLibrary(dark, None, None)
    lib.setStyleSheet(qt_theme.stylesheet(dark, qt_theme.current_zoom()) + editor_qss(qt_theme.colours(dark), qt_theme.current_zoom()))
    lib.loader.request = lambda _items: None
    lib.set_items(items)
    lib.resize(width, 600)
    lib.show()
    return lib


def _rects(lib):
    return [lib.view.visualRect(lib.model.index(i, 0)) for i in range(lib.model.rowCount())]


def test_two_rounds_on_the_same_map_look_different(qapp):
    now = time.time()
    lib = _library([_item("Ormond", now - 86400 * k, seconds=600.0, file=f"r{i}") for i, k in enumerate((0, 0, 3))])
    try:
        test_montage._pump(qapp, lambda: False, 0.3)
        shot = lib.view.viewport().grab().toImage()
        k = shot.width() / lib.view.viewport().width()
        same, again, other = (shot.copy(QRect(r.topLeft() * k, QSize(round(r.width() * k), round(r.height() * k)))) for r in _rects(lib))
        assert same == again != other
    finally:
        lib.close()


@pytest.mark.parametrize("zoom", [1.0, 1.25, 1.5])
def test_the_tiles_fill_the_width_also_after_it_changed(qapp, zoom):
    qt_theme._zoom = zoom
    lib = _library([_item(f"Runde {i}", time.time() - i) for i in range(30)])
    try:
        for width in (300, 520, 200, 300):
            lib.resize(width, 600)
            test_montage._pump(qapp, lambda: False, 0.4)
            rects, room = _rects(lib), qt_library.tile_room(lib.view)
            first = [r for r in rects if r.top() == rects[0].top()]
            assert first[0].left() >= 0 and room - first[-1].right() <= len(first) + 2 and lib.view.viewport().width() - room < 20, (zoom, width, room, first)
            assert all(a.right() < b.left() for a, b in zip(first, first[1:]))
            assert rects[len(first)].top() > rects[0].bottom() and lib.view.horizontalScrollBar().maximum() == 0
            assert len(first) == max(1, room // round(qt_library.TILE_MIN * min(zoom, 1.2)))
    finally:
        lib.close()


@LOOKS
@pytest.mark.parametrize("theme", sorted(qt_theme.THEMES))
def test_text_is_readable_on_the_editors_grounds(qapp, dark, oled, theme):
    qt_theme._theme, qt_theme._oled = theme, oled
    c = qt_theme.colours(dark)
    for ground in ("bg", "panel", "field", "btn"):
        assert qt_theme.contrast(c["fg"], c[ground]) >= 4.5, ground
        assert qt_theme.contrast(c["dim"], c[ground]) >= (4.5 if ground != "btn" else 4.0), ground
    assert qt_theme.contrast(c["accent"], c["panel"]) >= 3.0
    text = qt_timeline.CLIP_COLOURS[dark]
    assert all(qt_theme.contrast(text["text"], text[k]) >= 4.5 for k in ("video", "audio"))


def test_two_tiles_beside_each_other_in_the_panel_as_it_opens(qapp):
    from fogscout.qt_editor import LIB_W
    lib = _library([_item(f"Runde {i}", time.time() - i) for i in range(30)], width=LIB_W)
    try:
        test_montage._pump(qapp, lambda: False, 0.3)
        rects = _rects(lib)
        assert rects[0].top() == rects[1].top() < rects[2].top()
    finally:
        lib.close()


def test_the_pointer_finds_the_tile_under_it(qapp):
    lib = _library([_item(f"Runde {i}", time.time() - i) for i in range(6)])
    try:
        test_montage._pump(qapp, lambda: False, 0.3)
        for i, r in enumerate(_rects(lib)):
            assert lib.view.indexAt(r.center()).row() == i
        assert not lib.view.indexAt(QPoint(5, lib.view.viewport().height() - 1)).isValid()
    finally:
        lib.close()


def test_a_tile_can_be_dragged_out(qapp):
    """The tiles stay where they are, but the recording goes along with the mouse."""
    lib = _library([_item(f"Runde {i}", time.time() - i) for i in range(4)])
    taken = []
    lib.view.startDrag = lambda actions: taken.append(lib.model.mimeData(lib.view.selectedIndexes()).text())
    try:
        test_montage._pump(qapp, lambda: False, 0.3)
        view, at = lib.view.viewport(), _rects(lib)[1].center()
        QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at)
        for d in (6, 20, 40):
            QTest.mouseMove(view, at + QPoint(d, d))
            view_event = QMouseEvent(QMouseEvent.MouseMove, QPointF(at + QPoint(d, d)), view.mapToGlobal(QPointF(at + QPoint(d, d))),
                                     Qt.NoButton, Qt.LeftButton, Qt.NoModifier)
            qapp.sendEvent(view, view_event)
        QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at + QPoint(40, 40))
        assert taken and taken[0] == lib.model.items[1].path
        assert _rects(lib)[1].center() == at
    finally:
        lib.close()


# ------------------------------------------------------------------ the whole window
def _filled(widget, colour):
    """The share of the widget's own picture that has this colour."""
    img = widget.grab().toImage()
    spots = [img.pixelColor(x, y).name() for x in range(0, img.width(), 2) for y in range(0, img.height(), 2)]
    return spots.count(colour) / max(1, len(spots))


@pytest.mark.skipif(test_editor.FF is None, reason="imageio-ffmpeg not installed")
@pytest.mark.parametrize("dark,theme", [(True, "gold"), (False, "gold"), (True, "custom")])
def test_only_the_export_is_filled_with_the_accent(qapp, clip, tmp_path, dark, theme):
    """Everywhere else the accent is a line around what is chosen – in the colour theme the program has."""
    qt_theme.set_theme(theme, custom="#2f8fe0")
    qt_theme.set_dark(dark)
    w = test_editor._window(qapp, clip, tmp_path, marks=[1.0], dark=dark, qss=qt_theme.stylesheet(dark))
    try:
        accent = qt_theme.colours(dark)["accent"]
        w.show()
        w.timeline.select(0)
        for box in (w.censor_box, w.zoom_still):
            box.setChecked(True)
        test_montage._pump(qapp, lambda: False, 0.2)
        assert _filled(w.save_btn, accent) > 0.4
        seen = {}
        for page in editorcolumn.SECTIONS:
            w.set_page(page)
            seen |= {b: _filled(b, accent) for kind in (QAbstractButton, QComboBox, QSlider) for b in w.findChildren(kind)
                     if b.isVisible() and b not in seen and b is not w.save_btn}
        assert len(seen) > 100 and not [(b.objectName(), b.toolTip()) for b, share in seen.items() if share > 0.12]
        for b in w.findChildren(QAbstractButton):                                            # … also those that show up later
            if b.objectName() == "primary" and b is not w.save_btn:
                b.setEnabled(True)
                assert _filled(b, accent) < 0.2, b.text()
    finally:
        w._closing_asked = True
        w.close()


@pytest.mark.skipif(test_editor.FF is None, reason="imageio-ffmpeg not installed")
def test_a_clip_says_which_recording_it_is(qapp, clip, tmp_path):
    w = test_editor._window(qapp, clip, tmp_path)
    try:
        name = os.path.splitext(os.path.basename(clip))[0]
        assert w.timeline.src_names[0] == name
        assert qt_timeline.clip_label(0, w.parts[0], w.timeline.src_names[0]).startswith(f"1  {name}  ")
        assert [m for m in w.findChildren(QAbstractButton) if m.property("class") == "seg"]
    finally:
        w._closing_asked = True
        w.close()


@pytest.mark.parametrize("dark", [True, False])
def test_what_was_pressed_is_seen_on_the_sound(qapp, dark):
    tl = _timeline(dark, [0.0] * 100)
    tl.input_bins, tl.input_per_s = {0: [1.0] * 100}, 10
    tl.update()
    img, r = tl.grab().toImage(), tl._a_rect()
    k = img.width() / tl.width()
    x, y = round((qt_timeline.HEAD_W + 100) * k), round((r.bottom() - 4) * k)
    assert qt_theme.contrast(img.pixelColor(x, y).name(), qt_timeline.CLIP_COLOURS[dark]["audio"]) >= 4.0


@pytest.mark.skipif(test_editor.FF is None, reason="imageio-ffmpeg not installed")
def test_the_three_tracks_are_whole_when_the_editor_first_opens(qapp, clip, tmp_path):
    """No layout is kept yet: the music's track ends above the scroll bar, with the line of the signs and without it."""
    w = test_editor._window(qapp, clip, tmp_path, marks=[1.0], qss=qt_theme.stylesheet(True))
    try:
        for legend in (True, False, True):
            w.legend_btn.setChecked(legend)
            test_montage._pump(qapp, lambda: False, 0.1)
            foot = w.timeline.mapTo(w.tl_panel, QPoint(0, round(w.timeline._m_rect().bottom()))).y()
            bar = w.tl_scroll.geometry()
            assert foot <= bar.top() and bar.bottom() < w.tl_panel.height(), (legend, foot, bar, w.tl_panel.height())
    finally:
        w._closing_asked = True
        w.close()
