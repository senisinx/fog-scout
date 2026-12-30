"""1.63.37 (user: "hier vibriert das fenster irgendwie die kacheln werden grösser und kleiner"): while a recording played, the
player and the tiles beside it changed their width with every tenth of a second – a 1 is narrower than the other digits."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, obsrec  # noqa: E402

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QFontMetrics  # noqa: E402
from PySide6.QtWidgets import QLabel  # noqa: E402

from fogscout import qt_clip, qt_common, qt_pages  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
qapp = zoom.qapp
UNEVEN = "QLabel { font-family: 'Fira Sans ExtraBold'; font-size: 13px; }"       # comes with the program: its digits differ as well


def _takes(label) -> tuple:
    """(at the least, preferred) – the widths a layout gives ``label``, shown or not."""
    least = label.minimumWidth() or label.minimumSizeHint().width()
    return least, max(least, label.sizeHint().width())


def _uneven(label):
    label.setStyleSheet(UNEVEN)
    label.ensurePolished()
    fm = QFontMetrics(label.font())
    if len({fm.horizontalAdvance(d) for d in "0123456789"}) < 2:
        pytest.skip("no font with digits of different widths here")


def test_running_digits_do_not_change_the_width(qapp):
    label = QLabel()
    _uneven(label)
    seen, plain = set(), set()
    for t in range(0, 6000, 7):
        qt_common.steady_text(label, clipedit.fmt_pos(t / 10), like="10:00.0")
        assert label.text() == clipedit.fmt_pos(t / 10)
        seen.add(_takes(label))
        plain.add(QFontMetrics(label.font()).horizontalAdvance(label.text()))
    assert len(plain) > 1 and len(seen) == 1 and max(plain) <= label.minimumWidth()


def test_the_width_follows_another_font_and_a_longer_text(qapp):
    label = QLabel()
    _uneven(label)
    qt_common.steady_text(label, "1:11.1")
    small = label.minimumWidth()
    qt_common.steady_text(label, "1:11.1  ×2")
    longer = label.minimumWidth()
    label.setStyleSheet(UNEVEN.replace("13px", "26px"))
    qt_common.steady_text(label, "1:11.1")
    big = label.minimumWidth()
    qt_common.steady_text(label, "1:11.1", like="1:11.1  ×2")
    assert small < longer < big < label.minimumWidth()
    label.setStyleSheet(UNEVEN)
    qt_common.steady_text(label, "1:11.1")
    assert label.minimumWidth() == small                       # … and gives the room back


@needs_ffmpeg
def test_the_tiles_keep_their_width_while_the_player_beside_them_runs(qapp, tmp_path):
    from PySide6.QtWidgets import QWidget
    win = qt_clip.ClipWindow(zoom._video(str(tmp_path / "c.mkv")), [], str(tmp_path / "Clips"), sound=False, player_only=True,
                             on_step=lambda _d: None, on_close=lambda: None)
    both = qt_pages.SideBySide(weights=(1, 1), over=True)
    try:
        _uneven(win.pos_label)
        tiles = QWidget()
        both.add(tiles)
        both.add(win)
        both.set_limits(400, 0)
        both.setAttribute(Qt.WA_DontShowOnScreen)
        win.info.duration = 419.5
        win._show_pos()
        both.resize(win.minimumSizeHint().width() * 2 - 60, 500)      # the player needs more than its half
        both.show()
        assert both.beside()
        seen = set()
        for t in range(600, 1300, 7):
            win.timeline.pos = t / 10
            win._show_pos()
            qapp.sendPostedEvents()
            both.box.activate()
            qapp.sendPostedEvents()
            seen.add((tiles.width(), win.width()))
        assert len(seen) == 1 and win.width() > tiles.width() > 0
    finally:
        win.close()
        both.close()
