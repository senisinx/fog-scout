"""«Hier einfügen» in the big editor (FSC-0080 package E): a click on free picture with the pointer – or a right click –
opens a small menu there: censor box, text, arrow, frame, still. What it puts in belongs to the picture that was clicked:
the place, the second and the recording are taken when the mouse is pressed (``Spot``), because another picture may stand
there once a tool is on. A drawing under the mouse is taken and moved instead (PreviewView)."""
from __future__ import annotations

from typing import NamedTuple

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QWidgetAction

from . import annotate, qt_icons
from .qt_common import Menu
from .i18n import _

BOX = (0.16, 0.12)                  # a new box, frame and arrow: shares of the picture seen
FRAME = (0.20, 0.25)
ARROW = (0.10, 0.14)
NEAR_S = 0.25                       # a playback shows a picture up to this far beside the playhead's own


class PictureMenu(Menu):
    """A menu over the picture that a click beside it only closes. Windows hands that same press on to what lies under
    the menu, whatever WA_NoMouseReplay says: the picture is told which one it was (PreviewView.closing)."""

    def __init__(self, window):
        super().__init__(window)
        self._picture = window.preview
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setAttribute(Qt.WA_NoMouseReplay)

    def mousePressEvent(self, e):
        if not self.rect().contains(e.position().toPoint()):
            self._picture.closing = e.timestamp(), e.globalPosition().toPoint()
        super().mousePressEvent(e)


class Spot(NamedTuple):
    """Where and when the picture was clicked."""
    place: tuple                    # (x, y), shares of the recording's picture
    room: tuple                     # (x, y, w, h) of it that is seen
    times: tuple | None             # (from, to) a drawing gets, None = the picture's second is not known
    src: int                        # the recording
    pos: float                      # the playhead (seconds of the cut)


def box_at(place, room, share) -> list:
    """A box around ``place``, ``share`` of the picture seen large and all of it in there."""
    (x, y), (rx, ry, rw, rh) = place, room
    w, h = share[0] * rw, share[1] * rh
    return [min(max(rx, x - w / 2), rx + rw - w), min(max(ry, y - h / 2), ry + rh - h), w, h]


def arrow_to(place, room) -> list:
    """An arrow whose tip is ``place`` – from below left, from the other side where there is no room."""
    (x, y), (rx, ry, rw, rh) = place, room
    dx, dy = ARROW[0] * rw, ARROW[1] * rh
    return [(x - dx if x - dx >= rx else x + dx, y + dy if y + dy <= ry + rh else y - dy), (x, y)]


class InsertMixin:
    def _insert_init(self):
        pv = self.preview
        pv.new_spot = self._insert_spot
        pv.free_click.connect(self._insert_menu)
        pv.shape_picked.connect(self._insert_picked)

    def _insert_spot(self, place, room):
        """Everything of the picture under the mouse; None = nothing can be put in now."""
        if self._fullscreen is not None or self._zoom_edit is not None or not self.parts:
            return None
        when, (t, src) = self.draw_when_box.currentData(), self._picture_at()
        times = None
        if t is not None or when is None:
            times = self._times_from_here()
            own = self._src_pos()
            if times[0] is not None and own < times[0] <= own + NEAR_S:
                times = own, times[1]                 # the playhead's own picture, which the pause brings, has it too
        return Spot(place, room, times, src, self.pos)

    def _insert_menu(self, spot, at):
        if self.playing:
            self._play_to = None
            self._stop_player()
        menu = PictureMenu(self)
        menu.setObjectName("insert")
        head = QLabel(_("Hier einfügen"))
        head.setProperty("class", "dim")
        head.setContentsMargins(10, 4, 10, 4)
        line = QWidgetAction(menu)
        line.setDefaultWidget(head)
        line.setEnabled(False)
        menu.addAction(line)

        def entry(glyph, label, run, on=True):
            def act(_c=False):
                if not self._closed and not self._edit_locked():
                    run(spot)
            c = self.colours
            line = menu.addAction(qt_icons.icon(glyph, c["fg"], c["head"], c["fg_dis"], size=16, ratio=self.ratio), label)
            line.setEnabled(on)
            line.triggered.connect(act)
        drawn = spot.times is not None
        entry("censor", _("Zensurkasten"), self._insert_box)
        entry("text", _("Text"), self._insert_text, drawn)
        entry("arrow", _("Pfeil"), self._insert_arrow, drawn)
        entry("rect", _("Rahmen"), self._insert_frame, drawn)
        entry("film", _("Standbild"), lambda s: self._hold_at(s.pos))
        self._menu = menu
        menu.popup(at)

    def _insert_box(self, spot):
        self._set_mode("censor")
        if not self.censor_box.isChecked():           # one step with the box: undone together
            self._applying = True
            try:
                self.censor_box.setChecked(True)
            finally:
                self._applying = False
        self._only_src = spot.src                     # where it was clicked: another picture may be there by now
        try:
            self.preview.add_box(box_at(spot.place, spot.room, BOX))
        finally:
            self._only_src = None

    def _insert_shape(self, spot, shape):
        """The pointer stays the tool: the new drawing is marked and can be moved right away."""
        self._set_mode("select")
        shape.t0, shape.t1 = spot.times
        self.preview.put_shape(shape, spot.src)

    def _insert_text(self, spot):
        pv, text = self.preview, _("Text")
        shape = annotate.Shape("text", [spot.place], pv.pen["colour"], pv.pen["text_size"], text)
        size = pv.recording_rect()
        x0, _y0, x1, y1 = annotate.text_box(shape, max(1, int(size.width())), max(1, int(size.height())))
        (x, y), (rx, ry, rw, rh) = spot.place, spot.room
        shape.pts = [(max(rx, min(x, rx + rw - (x1 - x0) / max(1.0, size.width()))),
                      max(ry, min(y, ry + rh - (y1 - _y0) / max(1.0, size.height()))))]
        self._commit_key = ("text", len(pv.shapes))   # what is typed now belongs to this step
        self._insert_shape(spot, shape)
        if not self.insp_btn.isChecked():
            self.insp_btn.setChecked(True)            # the field stands on the panel
        self.draw_text.setText(text)
        self.draw_text.setFocus()
        self.draw_text.selectAll()

    def _insert_arrow(self, spot):
        pen = self.preview.pen
        self._insert_shape(spot, annotate.Shape("arrow", arrow_to(spot.place, spot.room), pen["colour"], pen["size"]))

    def _insert_frame(self, spot):
        pen = self.preview.pen
        x, y, w, h = box_at(spot.place, spot.room, FRAME)
        self._insert_shape(spot, annotate.Shape("rect", [(x, y), (x + w, y + h)], pen["colour"], pen["size"]))

    def _insert_picked(self, i):
        """A drawing was taken with the pointer: its colour, text and time come onto the panel."""
        if i >= 0 and self.mode == "select":
            self.set_page("textzoom")
            self.sections["draw"].set_folded(False)
