"""The board beside an area of the settings where there is room: a picture of what is set up (the last recording, the keys
of the hotkeys), a few facts and what differs from the first start. Only values the program holds anyway (settingstate) –
no file is opened for it."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QVBoxLayout, QWidget

from . import qt_icons
from .hotkeys import pretty
from .i18n import _
from .qt_common import _label, _set
from .qt_rows import ElideLabel, SignButton, _Slots, px, tones
from .textnorm import fmt_duration

PAD = 24


class Figure(QWidget):
    """The picture on top of the board."""

    HEIGHT = 230

    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.data = None

    def show_data(self, data):
        if data != self.data:
            self.data = data
            self.setAccessibleName(self.words())
            self.updateGeometry()
            self.update()

    def words(self) -> str:
        return ""

    def sizeHint(self):
        return QSize(px(300), px(self.HEIGHT))

    minimumSizeHint = sizeHint

    def _font(self, p, size, bold=False):
        f = p.font()
        f.setPixelSize(max(1, px(size)))
        f.setBold(bold)
        p.setFont(f)

    def head(self, p, title, value=""):
        t = tones()
        self._font(p, 14, True)
        p.setPen(QColor(t["head"]))
        r = QRectF(px(PAD), px(24), self.width() - 2 * px(PAD), px(22))
        p.drawText(r, Qt.AlignLeft | Qt.AlignVCenter, title)
        if value:
            self._font(p, 13)
            p.drawText(r, Qt.AlignRight | Qt.AlignVCenter, value)


class LastRecording(Figure):
    """The last recording as the index knows it: its length, the round in it, the marks, the tracks by name."""

    def sizeHint(self):
        n = len((self.data or {}).get("tracks") or ()) if self.data else 0
        return QSize(px(300), px(194 + 28 * n if self.data else 168))

    minimumSizeHint = sizeHint

    def words(self):
        d = self.data
        return _("Letzte Aufnahme") + (f", {fmt_duration(d['seconds'])}" if d and d["seconds"] else "")

    def paintEvent(self, _e):
        t, d = tones(), self.data
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        self.head(p, _("Letzte Aufnahme"), fmt_duration(d["seconds"]) if d and d["seconds"] else "")
        x0, w = px(PAD), self.width() - 2 * px(PAD)
        if not d:
            box = QRectF(x0 + .5, px(58) + .5, w - 1, px(84))
            p.setPen(QPen(QColor(t["edge"]), 1, Qt.DashLine))
            p.drawRoundedRect(box, 4, 4)
            self._font(p, 12)
            p.setPen(QColor(t["dim"]))
            p.drawText(box.adjusted(px(12), 0, -px(12), 0), int(Qt.AlignCenter | Qt.TextWordWrap),
                       _("Noch keine Aufnahme. Die nächste erscheint hier."))
            p.end()
            return
        total = d["seconds"] or 1.0

        def at(s):
            return x0 + w * max(0.0, min(1.0, s / total))
        self._font(p, 12)
        p.setPen(QColor(t["dim"]))
        p.drawText(QRectF(x0, px(48), w, px(18)), Qt.AlignLeft | Qt.AlignVCenter,
                   p.fontMetrics().elidedText(d["name"] or _("Runde"), Qt.ElideRight, w))
        top, tall = px(90), px(36)                        # above it the flags of the marks, on a line of their own
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(t["row_sel"]))
        p.drawRoundedRect(QRectF(x0, top, w, tall), 3, 3)
        start = at(d["pre"])
        p.setBrush(QColor(t["edge"]))
        p.drawRoundedRect(QRectF(start, top, x0 + w - start, tall), 3, 3)
        self._font(p, 11)
        y = top + tall + px(12)
        for name in d["tracks"]:                         # plain bars: how loud it was is not known here
            p.setPen(QColor(t["dim"]))
            p.drawText(QRectF(x0, y, w, px(14)), Qt.AlignLeft | Qt.AlignVCenter, name)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t["handle"]))
            p.drawRoundedRect(QRectF(x0, y + px(17), w, max(3, px(4))), 2, 2)
            y += px(28)
        foot = top + tall + px(3)                         # the marks stay in the picture: below stand names
        end = y + px(2)
        for m in d["marks"]:
            x = at(m)
            p.setPen(QPen(QColor(t["accent"]), max(1, px(1.5))))
            p.drawLine(QPointF(x, top - px(2)), QPointF(x, foot))
        self._font(p, 9, True)
        free = -1.0
        for m in sorted(d["marks"]):
            x = min(max(at(m) - px(8), x0), x0 + w - px(17))
            if x < free:                                 # close together: its line says it, flags never cover each other
                continue
            free = x + px(19)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t["accent"]))
            p.drawRoundedRect(QRectF(x, top - px(12), px(17), px(12)), 2, 2)
            p.setPen(QColor(t["on_accent"]))
            p.drawText(QRectF(x, top - px(12), px(17), px(12)), Qt.AlignCenter, "F8")
        p.fillRect(QRectF(x0, end + px(6), w, 1), QColor(t["edge"]))
        if d["seconds"]:
            self._font(p, 11)
            p.setPen(QColor(t["dim"]))
            step = next((s for s in (60, 120, 300, 600, 900, 1800, 3600) if d["seconds"] / s <= 4), 7200)
            ticks = [s * step for s in range(int(d["seconds"] // step) + 1)]
            last = fmt_duration(d["seconds"])
            for s in ticks:
                if s and at(s) > x0 + w - px(70):
                    break
                p.drawText(QRectF(at(s), end + px(10), px(60), px(16)), Qt.AlignLeft | Qt.AlignVCenter, fmt_duration(s))
            p.drawText(QRectF(x0, end + px(10), w, px(16)), Qt.AlignRight | Qt.AlignVCenter, last)
        p.end()


# the keys by rows: (id of hotkeys.py or None, width in units); "" = a gap
KEYS = (
    (("esc", 1), ("", .6), ("f1", 1), ("f2", 1), ("f3", 1), ("f4", 1), ("", .6), ("f5", 1), ("f6", 1), ("f7", 1), ("f8", 1), ("", .6),
     ("f9", 1), ("f10", 1), ("f11", 1), ("f12", 1)),
    ((None, 1), *((c, 1) for c in "1234567890"), (None, 1), (None, 1), (None, 1.8)),
    ((None, 1.5), *((c, 1) for c in "qwertzuiop"), (None, 1), (None, 1), (None, 1.3)),
    ((None, 1.75), *((c, 1) for c in "asdfghjkl"), (None, 1), (None, 1), (None, 1), (None, 1.05)),
    (("shift", 1.25), (None, 1), *((c, 1) for c in "yxcvbnm"), (None, 1), (None, 1), (None, 1), ("up", 1), (None, 1.55)),
    (("ctrl", 1.5), (None, 1.25), ("alt", 1.25), (None, 6), (None, 1.25), ("left", 1), ("down", 1), ("right", 1), (None, .55)),
)
UNITS = 14.8


class Keyboard(Figure):
    """The keyboard with the keys that are in use."""

    def sizeHint(self):
        return QSize(px(300), px(PAD + 34) + round(self._unit() * 6.3) + px(PAD))

    minimumSizeHint = sizeHint

    def _unit(self):
        return max(10.0, (max(self.width(), px(300)) - 2 * px(PAD)) / UNITS)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.updateGeometry()

    def words(self):
        return _("Deine Belegung") + ": " + ", ".join(pretty(c) for c in self.data or ())

    def paintEvent(self, _e):
        t, p = tones(), QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        self.head(p, _("Deine Belegung"))
        used = {part for c in self.data or () for part in c.split("+")}
        mods = used & {"ctrl", "alt", "shift"}
        u, gap = self._unit(), max(2.0, self._unit() * .13)
        y = float(px(PAD + 34))
        self._font(p, 10)
        f = p.font()
        f.setPixelSize(max(6, round(u * .4)))
        p.setFont(f)
        for i, row in enumerate(KEYS):
            x = float(px(PAD))
            for key, width in row:
                w = u * width
                if key != "":
                    r = QRectF(x + .5, y + .5, w - gap, u - gap)
                    on = key in used and key not in mods
                    p.setPen(QPen(QColor(t["accent"] if on else t["line"] if key in mods else t["hair"]), 1))
                    p.setBrush(QColor(t["row_sel"] if on or key in mods else t["bg"]))
                    p.drawRoundedRect(r, 3, 3)
                    if key:
                        text = "Esc" if key == "esc" else pretty(key)
                        p.setPen(QColor(t["head"] if on else t["fg"] if key in mods else t["fg_dis"]))
                        p.drawText(r, Qt.AlignCenter, p.fontMetrics().elidedText(text, Qt.ElideRight, int(r.width())))
                x += w
            y += u + (u * .3 if i == 0 else 0)
        p.end()


class Line(QWidget):
    """name … value (and a way back); a hairline below."""

    def __init__(self):
        super().__init__()
        self._lay = _Slots(self)
        self.name, self.was, self.now = (ElideLabel(cls=c) for c in ("setline", "setline", "setvalue"))
        self.back = SignButton("undo")
        for w in (self.name, self.was, self.now, self.back):
            self._lay.addWidget(w)
        self.arrow = False

    def show_line(self, name, value, was="", faint=False, reset=None):
        _set(self.name, name)
        _set(self.now, value)
        _set(self.was, was)
        self.arrow = bool(was)
        self.was.setVisible(bool(was))
        self.now.setProperty("class", "setline" if faint else "setvalue")
        self.back.setVisible(reset is not None)
        self.now.style().unpolish(self.now)
        self.now.style().polish(self.now)
        self._lay.invalidate()

    def least(self):
        return px(200)

    def place(self, w, apply):
        h, x0, right = px(32), px(PAD), w - px(PAD)
        lh = self.name.sizeHint().height()
        y = (h - lh) // 2
        if not self.back.isHidden() or self.arrow:
            if apply:
                self.back.setGeometry(right - px(20), (h - px(24)) // 2, px(20), px(24))
            right -= px(28)
        most = (right - x0) * 5 // 9
        now = min(self.now.sizeHint().width(), most)
        was = min(self.was.sizeHint().width(), max(px(24), most - now)) if self.arrow else 0
        self._sign_x = right - now - px(18)
        if apply:
            self.now.setGeometry(right - now, y, now, lh)
            left = right - now - (was + px(24) if was else 0)
            if was:
                self.was.setGeometry(left, y, was, lh)
            self.name.setGeometry(x0, y, max(1, left - px(12) - x0), lh)
        return h

    def paintEvent(self, _e):
        t, p = tones(), QPainter(self)
        p.fillRect(QRectF(px(PAD), self.height() - 1, self.width() - 2 * px(PAD), 1), QColor(t["hair"]))
        if self.arrow:
            side = px(12)
            p.drawPixmap(QPointF(self._sign_x, (self.height() - side) / 2),
                         qt_icons.pixmap("chevron_right", t["dim"], side, self.devicePixelRatioF()))
        p.end()

    _sign_x = 0


class Board(QWidget):
    """Picture, "Stand", "Anders als beim ersten Start"."""

    def __init__(self, page):
        super().__init__()
        self.setObjectName("setboardbody")
        self.setAttribute(Qt.WA_StyledBackground)
        self._page, self._shown = page, None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, px(24))
        lay.setSpacing(0)
        self.figures = {"st.tab.rec": LastRecording(), "st.tab.hotkeys": Keyboard()}
        for f in self.figures.values():
            lay.addWidget(f)
        self.state_head, self.diff_head = self._head(_("Stand")), self._head(_("Anders als beim ersten Start"))
        self.facts, self.diffs = [], []
        self.none = _label(_("Alles wie beim ersten Start."), "setnote", wrap=True)
        self._facts_col, self._diffs_col = QVBoxLayout(), QVBoxLayout()
        lay.addWidget(self.state_head)
        lay.addLayout(self._facts_col)
        lay.addWidget(self.diff_head)
        lay.addWidget(self.none)
        lay.addLayout(self._diffs_col)
        lay.addStretch(1)

    @staticmethod
    def _head(text):
        w = _label(text, "setgroup")
        from .qt_common import on_zoom
        on_zoom(w, lambda z: w.setContentsMargins(round(PAD * z), round(24 * z), round(PAD * z), round(8 * z)))
        return w

    def _fill(self, col, lines, n):
        while len(lines) < n:
            line = Line()
            lines.append(line)
            col.addWidget(line)
        for i, line in enumerate(lines):
            line.setVisible(i < n)
        return lines[:n]

    def show_facts(self, area, facts):
        mine = facts.get("board", {}).get(area)
        key = (area, repr(mine), repr(facts.get("changed")))
        if mine is None or key == self._shown:
            return
        self._shown = key
        for k, f in self.figures.items():
            f.setVisible(k == area)
        self.figures[area].show_data(mine.get("last") if area == "st.tab.rec" else mine.get("combos"))
        self.state_head.setVisible(bool(mine["rows"]))
        for line, (name, value) in zip(self._fill(self._facts_col, self.facts, len(mine["rows"])), mine["rows"]):
            line.show_line(name, value)
        changed = sorted(facts.get("changed", ()), key=lambda c: c.area != area)       # this area's own first
        self.none.setVisible(not changed)
        self.none.setContentsMargins(px(PAD), 0, px(PAD), 0)
        for line, c in zip(self._fill(self._diffs_col, self.diffs, len(changed)), changed):
            line.show_line(c.name, c.now, c.default, c.area != area, c.id if c.acts else None)
            if c.acts:
                line.back.say(_("Auf Standard: {value}", value=c.default))
                line.back.__dict__["rid"] = c.id
                if not line.__dict__.get("_wired"):
                    line._wired = True
                    line.back.clicked.connect(lambda _c=False, b=line.back: self._page.reset(b.__dict__["rid"]))
