"""«Bereich» in the big editor (FSC-0080): a stretch is marked on the timeline – with the button and a drag, or with Shift held –
and a small menu offers what can be done with it: cut it out, keep only it, another tempo. Every one is one step to undo. The
subtitles move along (they stand in seconds of the finished clip), the music runs on; drawings and censor boxes belong to the
recording and need nothing. The arithmetic is sequence.py's, the drag qt_timeline's."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QMenu, QWidgetAction

from . import clipedit, qt_icons, sequence
from .i18n import _


class RangeMixin:
    def _range_button(self):
        """The button above the timeline, and what the timeline says about a stretch."""
        self.tl_range_btn = self._tool("scissors", _("Einen Bereich markieren: über die Zeitleiste ziehen (geht auch mit Shift ohne "
                                                     "diesen Knopf). Danach rausschneiden, nur ihn behalten oder sein Tempo ändern."),
                                       checkable=True)
        self.tl_range_btn.toggled.connect(self._range_marking)
        return self.tl_range_btn

    def _range_wire(self, timeline):
        timeline.ranged.connect(self._range_menu)
        timeline.range_changed.connect(self._range_changed)

    def _range_marking(self, on: bool):
        self.timeline.marking = bool(on)
        hint = _("Über die Zeitleiste ziehen, um einen Bereich zu markieren.")
        if on:
            self.status.setText(hint)
        elif self.status.text() == hint:
            self.status.setText("")

    def _range_leave(self) -> bool:
        """Esc: the button is let go; False when it was not pressed."""
        on = self.tl_range_btn.isChecked()
        self.tl_range_btn.setChecked(False)
        return on

    def _range_changed(self):
        if self.timeline.range is not None:
            self.preview.mark_shape(None)                 # one thing is marked at a time: Entf means the stretch now
            self.preview.selected = None                  # … no censor box either
            self.preview.update()
        self._inspector_refresh()

    def _range_icon(self, glyph):
        c = self.colours
        return qt_icons.icon(glyph, c["fg"], c["head"], c["fg_dis"], size=16, ratio=self.ratio)

    def _range_menu(self, at):
        span, parts = self.timeline.range, list(self.parts)
        self.tl_range_btn.setChecked(False)
        if span is None or self._edit_locked():
            return
        menu = QMenu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        menu.setObjectName("insert")
        head = QLabel(f"{clipedit.fmt_pos(span[0])} – {clipedit.fmt_pos(span[1])}")
        head.setProperty("class", "dim")
        head.setContentsMargins(10, 4, 10, 4)
        line = QWidgetAction(menu)
        line.setDefaultWidget(head)
        line.setEnabled(False)
        menu.addAction(line)

        def entry(to, label, run, icon=None):
            def act(_c=False):
                if not self._closed and not self._edit_locked() and self.timeline.range == span and self.parts == parts:
                    run()                                 # still the stretch the menu was opened for
            action = to.addAction(label)
            if icon:
                action.setIcon(self._range_icon(icon))
            action.triggered.connect(act)
            return action

        entry(menu, _("Rausschneiden"), self.range_cut, "scissors")
        entry(menu, _("Nur das behalten"), self.range_keep, "clip")
        inside = [p for p, t0, n in zip(parts, sequence.starts(parts), map(sequence.length, parts))
                  if t0 < span[1] - 1e-6 and t0 + n > span[0] + 1e-6 and p.hold <= 0]
        tempo = menu.addMenu(self._range_icon("speed"), _("Tempo ändern"))
        tempo.setEnabled(bool(inside))                    # a still has none
        for i in range(self.speed_box.count()):
            speed = float(self.speed_box.itemData(i))
            action = entry(tempo, self.speed_box.itemText(i), lambda s=speed: self.range_tempo(s))
            action.setCheckable(True)
            action.setChecked(bool(inside) and all(abs(p.speed - speed) < 1e-6 for p in inside))
        self._menu = menu
        menu.popup(at)

    def _range_fps(self, src: int) -> float:
        return float(self._src_info(clipedit.Part(0.0, 0.0, src=src)).fps or 30.0)

    def range_cut(self) -> bool:
        """The marked stretch goes; False when none is marked."""
        if self.timeline.range is None:
            return False
        new, moves = sequence.take_out(self.parts, *self.timeline.range, self._range_fps)
        if not new:
            self.status.setText(_("Das wäre der ganze Schnitt – mindestens ein Stück muss bleiben."))
        else:
            self._range_done(new, moves, _("Bereich herausgeschnitten."))
        return True

    def range_keep(self):
        if self.timeline.range is None:
            return
        new, moves = sequence.keep_only(self.parts, *self.timeline.range, self._range_fps)
        if not new:
            self.status.setText(_("Der Bereich ist zu kurz."))
        else:
            self._range_done(new, moves, _("Nur der Bereich ist geblieben."))

    def range_tempo(self, speed: float):
        if self.timeline.range is None:
            return
        new, moves = sequence.range_speed(self.parts, *self.timeline.range, speed)
        if [p for p in new if p.speed != speed] == [p for p in self.parts if p.speed != speed]:            # none got it
            self.status.setText(_("Dieses Tempo hat der Bereich schon, oder er ist zu kurz dafür."))
        else:
            self._range_done(new, moves, _("Tempo des Bereichs geändert."))

    def _range_done(self, new, moves, words):
        """The new clips with the subtitles where their moments are now – one step to undo."""
        total, at, gone = self.timeline.total(), sequence.moved(moves, self.pos), 0
        if self._short is not None and self._short.subs:
            spec, left = self._short.copy(), []
            for sub, span in zip(spec.subs, sequence.move_spans(moves, total, [(s.t0, s.t1) for s in spec.subs])):
                if span is not None:
                    sub.t0, sub.t1 = (round(t, 2) for t in span)
                    sub.t1 = max(sub.t1, round(sub.t0 + 0.01, 2))
                    left.append(sub)
            gone, spec.subs = len(spec.subs) - len(left), left
            self._short = None if spec.empty() else spec
        self.parts = new
        self.timeline.selection = None
        self.timeline.set_parts(self.parts)
        self._commit()
        self._short_show()
        self.goto(at)
        if gone:
            words += " " + _("Untertitel darin, die mit weg sind: {n}.", n=gone)
        self.status.setText(words)
