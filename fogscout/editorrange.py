"""«Bereich» in the big editor (FSC-0080): a stretch is marked on the timeline – with the button and a drag, or with Shift held –
and a small menu offers what can be done with it: cut it out, keep only it, censor only there, another tempo. Every one is one
step to undo. The subtitles move along (they stand in seconds of the finished clip), the music runs on; drawings and censor boxes belong to the
recording and need nothing. The arithmetic is sequence.py's, the drag qt_timeline's."""
from __future__ import annotations

import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QMenu, QWidgetAction

from . import clipedit, hudnames, keptboxes, qt_icons, sequence
from .i18n import _


class RangeMixin:
    _only = None                                          # „Nur hier zensieren“: the stretch that waits for its new box
    _only_new = None                                      # … and [(recording, box) …] that hide it: put just now or there before
    _only_src = None                                      # the recording it was clicked in, while its box is put
    _only_said = ""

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
        if self.timeline.range != self._only:
            self._only_end()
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
        entry(menu, _("Nur hier zensieren"), self.range_censor, "censor")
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

    # ---- „Nur hier zensieren“: the next new box counts for this stretch only, no other one is touched
    def range_censor(self):
        """The censor tool with „Kasten zeichnen“, the stretch on display. It stays marked until the box is there."""
        span = self.timeline.range
        if span is None:
            return
        gone = {src for src, _a, _b in self._only_windows(span) if self._unknown(src)}
        if gone:                                      # where the game lies in it cannot be told: no box is better than a wrong one
            self.status.setText(_("Nicht gefunden: {files} – ihre Clips sind rot, Exportieren "
                                  "geht erst, wenn sie entfernt sind.",
                                  files=", ".join(os.path.basename(self.sources[s] if s else self.path) for s in sorted(gone))))
            return
        if self.playing or not span[0] <= self.pos < span[1] - 1e-6:                          # (at its end the next clip is seen)
            self.goto(max(span[0], min(max(self.pos, span[0]), span[1] - 1.0 / self._range_fps(0))))
        self._set_mode("censor")
        self.tool_btn.setChecked(True)
        self.preview.set_editing(True)
        self._only, self._only_new, self.preview.only_new = span, None, True
        self.status.setText(_("Neuen Kasten aufziehen oder „Namen links unten“: Er gilt nur von {a} bis {b} im Clip.",
                              a=clipedit.fmt_pos(span[0]), b=clipedit.fmt_pos(span[1])))

    def _only_end(self):
        self._only, self._only_new, self.preview.only_new = None, None, False

    def _only_source(self) -> int:
        """The recording whose picture is on display, or was when its place was clicked."""
        if self._only_src is not None:
            return self._only_src
        return self.preview.now_src if self.preview.shown is None else self.preview.shown.src or 0

    def _only_info(self):
        """For which recording the buttons put their boxes: the first one – for a stretch the one on display."""
        return self.info if self._only is None else self._src_info(clipedit.Part(0.0, 0.0, src=self._only_source()))

    def _unknown(self, src: int) -> bool:
        info = self._src_info(clipedit.Part(0.0, 0.0, src=src))
        return src in self._missing or info.width <= 0 or info.height <= 0

    def _only_windows(self, span) -> list:
        """[(recording, from, to) …] of a stretch, two pictures more on both sides; GIF_FPS: the slowest file there is."""
        fps = min([clipedit.FPS_CAP] + [self._range_fps(p.src) for p in self.parts])
        return sequence.windows(self.parts, *span, 2.0 / fps, (self._range_fps(0), clipedit.FPS_CAP, clipedit.GIF_FPS))

    def _only_place(self, box, src: int) -> list:
        """Where ``box``, seen on the picture on display, lies in recording ``src``: over the same of the game. With bars above
        and below in one of them both heights are covered."""
        own, other = self._only_info(), self._src_info(clipedit.Part(0.0, 0.0, src=src))
        x, y, w, h = keptboxes.here([*box[:4], clipedit.game_part(own.width, own.height)], clipedit.game_part(other.width, other.height))
        (oy, oh), (ty, th) = (hudnames.game_rect(i.width, i.height)[1::2] for i in (own, other))
        a, b = ((v * own.height - oy) / oh * th / other.height + ty / other.height for v in (y, y + h))
        if abs(a - y) > 0.002 or abs(b - y - h) > 0.002:
            a, b = max(0.0, min(a, y)), min(1.0, max(b, y + h))
            y, h = round(a, 4), round(b - a, 4)
        return [x, y, w, h]

    def _only_here(self, box) -> list:
        """What is put for the new ``box``: itself, or for each stretch of a recording one with its seconds (rather a picture too
        many than one too few) – where that lies in the format of this recording. None where one hides it already."""
        if self._only is None or clipedit.box_window(box) is not None:
            return [box]
        out, self._only_new = [], self._only_new or []
        for src, a, b in self._only_windows(self._only):
            place = self._only_place(box, src)
            new = [*place, round(a, 3), round(b, 3)]
            there = self.preview.boxes + out
            if clipedit.has_box(there, place):
                new = place                           # for the whole recording
            elif not clipedit.has_box(there, new):
                out.append(new)
            self._only_new.append((src, new))
        if not self.censor_box.isChecked():           # one step with the box: undone together
            self._applying = True
            try:
                self.censor_box.setChecked(True)
            finally:
                self._applying = False
        return out

    def _only_done(self):
        """The box is there and marked, the one of the picture on display: the stretch has done its work."""
        if self._only is None or not self._only_new:
            return
        put, span, pv = self._only_new, self._only, self.preview
        at = [(src, next((i for i, b in enumerate(pv.boxes) if clipedit.has_box([b], box)), None)) for src, box in put]
        seen = [i for src, i in at if i is not None and src == self._only_source()
                and (pv.now is None or clipedit.box_active(pv.boxes[i], pv.now))]
        pv.selected = (seen or [i for _src, i in at])[-1]
        pv.update()
        self.timeline.set_range(None)
        self._only_end()
        n = sum(1 for _src, box in put if clipedit.box_window(box) is not None)
        if not n:
            self.status.setText(_("Dieser Kasten ist schon da und gilt überall."))
            return
        said = _("Zensiert nur von {a} bis {b} im Clip.", a=clipedit.fmt_pos(span[0]), b=clipedit.fmt_pos(span[1]))
        if n > 1:
            said += " " + _("{n} Kästen, einer je Stelle – einzeln verschieben.", n=n)
        self.status.setText(said)
        self._only_said = said

    def _only_unsaid(self):
        """The clip or a box changed: the stretch may be another one now, what was said of it goes."""
        if self._only_said and self.status.text() == self._only_said:
            self.status.setText("")
        self._only_said = ""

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
