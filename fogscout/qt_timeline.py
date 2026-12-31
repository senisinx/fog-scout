"""The editor's timeline (1.16, user: "eine echte Timeline wie in DaVinci Resolve / CapCut, keine tabellenartige
Darstellung"): a ruler, a video track with the clips' thumbnails and an audio track with their waveform, the
playhead, the F8 marks, zoom and horizontal scrolling. Clips are selected with a click, moved by dragging, trimmed
at their edges, split at the playhead; everything the user does comes out as a signal with the new list of parts
– the window keeps the parts (and the undo history), the timeline only shows them (``set_parts``).

All arithmetic on the parts is sequence.py (pure, tested); here is the painting and the mouse."""
from __future__ import annotations

import os
from dataclasses import replace
from functools import lru_cache

from PySide6.QtCore import QMimeData, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPainterPath, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QSizePolicy, QToolTip, QWidget

from . import clipedit, qt_theme, sequence
from .qt_common import Menu
from .i18n import _

MIME = "application/x-fogscout-media"          # a library row dragged onto the timeline (its path as text)
HEAD_W = 56                                    # px: the track names at the left
RULER_H = 36                                   # 1.57.143: 26 → 36, room for the larger game shapes
# 1.57.138: each kind of game event its own shape and colour on the ruler (moments.GAME_KINDS) – colour names of
# qt_theme.colours() so light and dark pages both read them
GAME_LOOK = {"hook": ("square", "err"), "unhook": ("ring", "ok"), "down": ("dot", "warn"),
             "hit": ("diamond", "info"),          # 1.57.139: healthy → injured
             "gone": ("cross", "fg"), "chase": ("bar", "accent")}
GAME_Y = RULER_H - 8                    # the row of the shapes, under the F8 triangles
GAME_R = 5.0                            # 1.57.143 (user: "Zeichen zu klein"): half a shape's size (was 2.8)
GAME_GAP = 2.0                          # px between shapes of the same moment (side by side, never on top)
GAME_SPREAD = 5                         # … at most this many in one group
GAME_HIT_PX = 7                         # a pointer this close to a shape shows its tooltip
V_H, A_H = 64, 40                              # px: the two tracks (the video track grows with the panel, up to V_MAX)
V_MAX = 120
M_H = 30                                       # px: 1.21 the own audio track A2 (music, commentary)
GAP = 3                                        # px between the tracks
EDGE = 7                                       # px from a clip's edge that trims instead of moving
MIN_SCALE, MAX_SCALE = 0.02, 600.0             # px per second
ZOOM_STEP = 1.4
PAD_END_S = 2.0                                # seconds of room after the last clip at "fit"
SUB_BAND = 9                                   # 1.42.1: px at the foot of the ruler where a subtitle bar is grabbed
MIN_SUB_S = 0.1                                # … and the shortest it can be trimmed to
SNAP_PX = 6                                    # a trimmed edge snaps to the playhead / a mark this close
SKIM_HALF = 44                                 # 1.57.108: px left/right of the hover line its time chip may cover
CLIP_COLOURS = {True: {"video": "#355a80", "audio": "#2f6b4c", "text": "#ffffff", "label": QColor(0, 0, 0, 110)},
                False: {"video": "#a9c4e2", "audio": "#b4dac2", "text": "#17191c", "label": QColor(255, 255, 255, 140)}}
MUSIC_COLOURS = {True: "#6a4c93", False: "#cdb8e8"}   # 1.21: the clips on A2
WAVE_CONTRAST = 4.0                            # FSC-0080: the waveform on its clip (was 2.1 dark, 1.3 light)


@lru_cache(maxsize=2)
def wave_colour(dark: bool) -> str:
    """The clip's text colour over its strip, only as strong as WAVE_CONTRAST needs."""
    cc = CLIP_COLOURS[bool(dark)]
    mixes = (qt_theme.blend(cc["text"], cc["audio"], step / 100) for step in range(30, 100, 5))
    return next((m for m in mixes if qt_theme.contrast(m, cc["audio"]) >= WAVE_CONTRAST), cc["text"])


def _qimage(img) -> QImage:
    img = img.convert("RGB")
    w, h = img.size
    return QImage(img.tobytes(), w, h, w * 3, QImage.Format_RGB888).copy()


def clip_label(i: int, part, name: str = "") -> str:
    """The text on a clip's strip: number, where it comes from, tempo – 1.19: a still, backwards, effects; 1.22: in
    a montage the recording's name first."""
    if part.hold > 0:
        return _("{n}  Standbild {length} s", n=i + 1, length=f"{part.hold:g}") + (f"  · {name}" if name else "")
    tempo = "" if abs(part.speed - 1.0) < 1e-6 else f"   ×{part.speed:g}"
    marks = ("  ◀" if part.reverse else "") + ("  fx" if part.color or part.zoom else "")
    where = f"{name}  " if name else ""
    return f"{i + 1}  {where}{clipedit.fmt_pos(part.start)} – {clipedit.fmt_pos(part.end)}{tempo}{marks}"


def paint_mark(p, c, x, top):
    """An F8 mark: a triangle that points down at ``x``."""
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(c["mark"]))                                     # 1.22.3: readable on light pages
    p.drawPolygon(QPolygonF([QPointF(x - 4, top), QPointF(x + 4, top), QPointF(x, top + 7)]))


def paint_game(p, c, x, kind, y=GAME_Y):
    """1.57.138: one game event as its shape (GAME_LOOK), its middle at (``x``, ``y``)."""
    shape, colour = GAME_LOOK.get(kind, ("dot", "accent"))
    col = QColor(c.get(colour, c["accent"]))
    p.save()
    p.setRenderHint(QPainter.Antialiasing, True)
    r = GAME_R
    if shape in ("ring", "cross", "bar"):
        p.setPen(QPen(col, 2.0))
        p.setBrush(Qt.NoBrush)
        if shape == "ring":
            p.drawEllipse(QPointF(x, y), r - 0.5, r - 0.5)
        elif shape == "cross":
            p.drawLine(QPointF(x - r + 0.5, y - r + 0.5), QPointF(x + r - 0.5, y + r - 0.5))
            p.drawLine(QPointF(x - r + 0.5, y + r - 0.5), QPointF(x + r - 0.5, y - r + 0.5))
        else:
            p.drawLine(QPointF(x, y - r - 1), QPointF(x, y + r + 1))
    else:
        # a dark rim keeps the filled shapes apart from the ruler's ticks and from each other
        rim = QColor(c.get("bg", "#000000"))
        p.setPen(QPen(rim, 1.0))
        p.setBrush(col)
        if shape == "square":
            p.drawRect(QRectF(x - r + 0.5, y - r + 0.5, 2 * r - 1, 2 * r - 1))
        elif shape == "diamond":                       # 1.57.139
            d = r + 1.2
            p.drawPolygon(QPolygonF([QPointF(x, y - d), QPointF(x + d, y), QPointF(x, y + d),
                                     QPointF(x - d, y)]))
        else:
            p.drawEllipse(QPointF(x, y), r, r)
    p.restore()


MARK_KINDS = ("mark", *GAME_LOOK)             # FSC-0080: every sign of the ruler that is explained


class MarkLegend(QFrame):
    """FSC-0080 (user: "irgendwo die Symbole erklären die unten erscheinen"): the ruler's signs, each with its word – drawn as
    there (paint_mark, paint_game), the words of editormoments.KIND_WORDS."""

    def __init__(self, colours, ratio, kinds=(), bar=True):
        super().__init__()
        if bar:
            self.setObjectName("legend")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(*((10, 3, 10, 3) if bar else (5, 0, 0, 0)))
        lay.setSpacing(4)
        from .editormoments import KIND_WORDS
        self.items = {}
        for kind in MARK_KINDS:
            pix = QPixmap(round(16 * ratio), round(16 * ratio))
            pix.setDevicePixelRatio(ratio)
            pix.fill(Qt.transparent)
            p = QPainter(pix)
            paint_mark(p, colours, 8, 4.5) if kind == "mark" else paint_game(p, colours, 8, kind, 8)
            p.end()
            sign, word = QLabel(), QLabel(_(KIND_WORDS[kind]))
            sign.setPixmap(pix)
            sign.setFixedSize(16, 16)
            word.setTextFormat(Qt.PlainText)
            word.setProperty("class", "dim")
            word.setContentsMargins(0, 0, 10, 0)
            lay.addWidget(sign)
            lay.addWidget(word)
            self.items[kind] = sign, word
        lay.addStretch()
        self.show_kinds(kinds)

    def show_kinds(self, kinds):
        self.kinds = list(kinds)
        for kind, pair in self.items.items():
            for w in pair:
                w.setVisible(kind in self.kinds)


def game_words(hit) -> str:
    """1.57.138: "Haken · Survivor 2 · 3:41" for an event (t, kind, row) – the words of editormoments.KIND_WORDS."""
    from .editormoments import KIND_WORDS
    t, kind, row = hit
    parts = [_(KIND_WORDS[kind]) if kind in KIND_WORDS else _("Spielereignis")]
    if row:
        parts.append(_("Survivor {n}", n=row))
    parts.append(clipedit.fmt_pos(t))
    return " · ".join(parts)


class SequenceTimeline(QWidget):
    seek = Signal(float)              # the playhead wanted at this output time
    scrubbed = Signal(float, int, float)     # show this source second (a trimmed edge) of that recording (1.22), held that long
    selected = Signal(object)         # a clip index or None
    edited = Signal(str, object)      # (what, new parts): "trim" / "move" / "split" / "delete" / "speed"
    picked = Signal(str, float, object)   # right-click menu: (ident, output time, clip index or None)
    dropped = Signal(str)             # a media path from the library was dropped here
    viewed = Signal()                 # scale or offset changed (the scroll bar follows)
    music_edited = Signal(object)     # 1.21: the clips on A2 after a drag (list of musictrack.AudioClip)
    music_selected = Signal(object)   # 1.21: a clip on A2 (index) or None
    music_dropped = Signal(str, float)    # 1.21: an audio file dropped on A2 at this output time
    ranged = Signal(object)               # FSC-0080: a stretch was marked, or asked for by a right click (place on the screen)
    range_changed = Signal()              # … there is another one now, or none
    skimmed = Signal(object)          # 1.57.169: the hover line's output time (None: away) – the editor reads ahead there
    subs_edited = Signal(int, object)     # 1.42.1: (subtitle dragged, [(from, to)] of all) after a drag in the ruler

    def __init__(self, dark=True):
        super().__init__()
        self.dark = dark
        self.parts = []
        self.pos = 0.0                # output time of the playhead
        self.duration = 1.0           # seconds of the recording (the strip's thumbnails span it)
        self.fps = 30.0
        self.marks = []
        self.game_marks = {}              # 1.57.135: source → [(second, kind, row)] of the game (moments.load_game)
        self.game_filter = ""             # 1.57.138: "" = every kind, else only this one (the editor's choice)
        self.subs = []                    # 1.20: (from, to) of the short's subtitles, output seconds
        self.music = []                   # 1.21: musictrack.AudioClip on A2 (output times)
        self.music_lengths = {}           # 1.21: {path: seconds of the file} – trimming stops at the file's end
        self.music_sel = None
        self._drop_lane = None            # 1.21: "music" while an audio file hovers over A2
        self.thumbs = {}
        self.n_thumbs = clipedit.THUMBS
        self.view = None              # the game part of each thumbnail (x, y, w, h), None = all of it
        self.wave = []
        self.wave_per_s = clipedit.WAVE_PER_S
        self.input_bins = {}          # 1.39.1: {source: input changes per bin, 0…1} – a strip at the foot of A1
        self.input_per_s = 4
        # 1.22: a montage's other recordings (index ≥ 1; 0 is the fields above): length, strip pictures, loudness,
        # F8 marks, short names on the clips, and the ones whose file is missing
        self.src_duration, self.src_thumbs, self.src_wave, self.src_marks, self.src_names = {}, {}, {}, {}, {}
        self.missing = set()
        self.scale = 10.0             # px per output second
        self.offset = 0.0             # output second at the left edge of the tracks
        self.auto_fit = True          # keep the whole sequence in view until the user zooms
        self.selection = None
        self.range = None             # FSC-0080: (from, to), the marked stretch in output seconds – never beside a selection
        self.marking = False          # … a drag marks one also without Shift
        self.hover = None             # (kind, index) under the mouse: ("edge_start"/"edge_end"/"body", i)
        self.skim_x = None            # 1.57.108: x of the mouse over the tracks – a thin line with its time
        self._drag = None             # see mousePressEvent
        self._drop_hover = False
        self._menu = None
        self._layer = None            # 1.16.1: (key, QPixmap) of everything but the playhead – playback moves only that
        self.setMinimumHeight(RULER_H + V_H + A_H + M_H + 2 * GAP + 6)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.NoFocus)
        self.setAcceptDrops(True)

    # ---- data
    def set_parts(self, parts, keep_selection=True):
        if list(parts) != self.parts:
            if self._drag is not None and self._drag[0] == "range":
                self.cancel_gesture()
            self.set_range(None)                        # its seconds are others now
        self.parts = list(parts)
        if self.selection is not None and self.selection >= len(self.parts):
            self.selection = None
            self.selected.emit(None)
        if self.auto_fit:
            self.fit()
        self.update()

    def set_duration(self, d: float, fps: float = 30.0):
        self.duration = max(0.1, float(d))
        self.fps = fps or 30.0
        self.update()

    def set_subs(self, subs):
        """1.20: the short's subtitles as thin bars under the ruler (where they show in the finished clip)."""
        subs = [(float(a), float(b)) for a, b in subs]
        if subs != self.subs:
            self.subs = subs
            self.update()

    def set_music(self, clips, lengths=None):
        """1.21: the clips on A2 (copies); ``lengths`` = {path: seconds} of their files."""
        self.music = [replace(c) for c in clips]
        if lengths is not None:
            self.music_lengths = dict(lengths)
        if self.music_sel is not None and self.music_sel >= len(self.music):
            self.music_sel = None
            self.music_selected.emit(None)
        self.update()

    def select_music(self, k):
        k = k if k is not None and 0 <= k < len(self.music) else None
        if k is not None:
            self.set_range(None)
        if k != self.music_sel:
            self.music_sel = k
            self.update()
            self.music_selected.emit(k)

    def set_marks(self, marks):
        self.marks = sorted(float(m) for m in marks)
        self.update()

    def set_game_marks(self, src: int, items):
        """1.57.135: hooks, downs, chase ends … of recording ``src`` – shapes under the F8 triangles; 1.57.138:
        [(second, kind, row)] (a bare second counts as an unknown kind, drawn as a dot)."""
        out = []
        for g in items:
            t, kind, row = (g, "", 0) if isinstance(g, (int, float)) else (tuple(g) + ("", 0))[:3]
            out.append((float(t), str(kind), int(row or 0)))
        self.game_marks[src] = sorted(out)
        self.update()

    def set_game_filter(self, kind: str):
        self.game_filter = kind or ""
        self.update()

    def shown_game_marks(self) -> list:
        """1.57.138: [(output second, kind, row, source second)] of the events the filter lets through, in time order."""
        out = []
        for s, items in self.game_marks.items():
            for m, kind, row in items:
                if self.game_filter and kind != self.game_filter:
                    continue
                out += [(t, kind, row, m) for t in sequence.occurrences(self.parts, m, source=s)]
        return sorted(out)

    def game_spots(self) -> list:
        """1.57.143: [(x drawn, (output second, kind, row))] – events whose shapes would touch (an unhook and a down
        in one look, two events a second apart) side by side around their middle instead of one hiding the other;
        a group of more than GAME_SPREAD stays where it is (zoomed far out a spread would move them by seconds)."""
        step = 2 * GAME_R + GAME_GAP
        groups = []
        for t, kind, row, _m in self.shown_game_marks():
            x = self._x(t)
            if groups and x - groups[-1][-1][0] < step:
                groups[-1].append((x, (t, kind, row)))
            else:
                groups.append([(x, (t, kind, row))])
        out = []
        for g in groups:
            if len(g) == 1 or len(g) > GAME_SPREAD:
                out += g
                continue
            mid = (g[0][0] + g[-1][0]) / 2
            first = mid - step * (len(g) - 1) / 2
            out += [(first + n * step, item) for n, (_x, item) in enumerate(g)]
        return out

    def game_mark_at(self, x: float, y: float):
        """1.57.138: the event drawn at (x, y) – the nearest within GAME_HIT_PX – or None."""
        if abs(y - GAME_Y) > GAME_HIT_PX + 2:
            return None
        near = [(abs(gx - x), item) for gx, item in self.game_spots()]
        near = [n for n in near if n[0] <= GAME_HIT_PX]
        return min(near)[1] if near else None

    def set_source(self, src: int, duration=None, wave=None, marks=None, name=None):
        """1.22: what the timeline knows of montage recording ``src`` (≥ 1; 0 is set_duration/set_wave/…)."""
        if duration is not None:
            self.src_duration[src] = max(0.1, float(duration))
        if wave is not None:
            self.src_wave[src] = list(wave)
        if marks is not None:
            self.src_marks[src] = sorted(float(m) for m in marks)
        if name is not None:
            self.src_names[src] = name
        self.update()

    def set_src_thumb(self, src: int, i: int, img):
        if src == 0:
            self.set_thumb(i, img)
            return
        self.src_thumbs.setdefault(src, {})[i] = _qimage(img)
        self.update()

    def set_missing(self, sources):
        self.missing = set(sources)
        self.update()

    def source_duration(self, src: int) -> float:
        return self.duration if src == 0 else self.src_duration.get(src, 0.0)

    def marks_of(self, src: int) -> list:
        return self.marks if src == 0 else self.src_marks.get(src, [])

    def set_playhead(self, t: float):
        self.pos = max(0.0, float(t))
        self.update()

    def set_thumb(self, i: int, img):
        self.thumbs[i] = _qimage(img)
        self.update()

    def set_view(self, box):
        self.view = tuple(box) if box else None
        self.update()

    def set_inputs(self, src: int, bins, per_s: int):
        """1.39.1: how busy the keys were in recording ``src`` (inputtrack.density) – drawn under the waveform."""
        self.input_bins[src] = list(bins)
        self.input_per_s = max(1, int(per_s))
        self.update()

    def set_wave(self, bins, per_s: int):
        self.wave = list(bins)
        self.wave_per_s = max(1, int(per_s))
        self.update()

    def select(self, i):
        i = i if i is not None and 0 <= i < len(self.parts) else None
        if i is not None:
            self.set_range(None)
            self.select_music(None)                     # 1.21: one selection at a time (Entf deletes it)
        if i != self.selection:
            self.selection = i
            self.update()
            self.selected.emit(i)

    def set_range(self, span):
        """Mark the output seconds ``span``, None = no stretch. One thing is marked at a time (Entf means that one)."""
        if span is not None:
            a, b = sorted(min(max(0.0, float(t)), self.total()) for t in span)
            span = (a, b) if b - a >= sequence.MIN_LEN - 1e-9 else None
        if span is not None:
            self.select(None)
            self.select_music(None)
        if span != self.range:
            self.range = span
            self.update()
            self.range_changed.emit()

    def gesture_active(self) -> bool:
        """1.18: a press-drag (seek, trim, move) is under way."""
        return self._drag is not None

    def cancel_gesture(self) -> bool:
        """1.18 (Esc): the drag under way ends without its result – trimming and moving draw from ``_drag`` and
        change ``parts`` only on release, so dropping it is all; False when there was none."""
        if self._drag is None:
            return False
        self._drag = None
        self.setCursor(Qt.ArrowCursor)
        self.update()
        return True

    # ---- zoom and scrolling
    def _track_width(self) -> float:
        return max(1.0, self.width() - HEAD_W - 8)

    def total(self) -> float:
        return sequence.duration(self.parts)

    def fit(self):
        """The whole sequence (plus a little room) across the tracks."""
        span = max(1.0, self.total() + PAD_END_S)
        self.scale = min(MAX_SCALE, max(MIN_SCALE, self._track_width() / span))
        self.offset = 0.0
        self.viewed.emit()
        self.update()

    def zoom(self, factor: float, around_x: float | None = None):
        """Zoom by ``factor`` keeping the moment under ``around_x`` (px) where it is (None: the playhead)."""
        self.auto_fit = False
        x = around_x if around_x is not None else self._x(self.pos)
        t = self._t(x)
        self.scale = min(MAX_SCALE, max(MIN_SCALE, self.scale * factor))
        self.offset = max(0.0, t - (x - HEAD_W) / self.scale)
        self._clamp_offset()
        self.viewed.emit()
        self.update()

    def zoom_in(self):
        self.zoom(ZOOM_STEP)

    def zoom_out(self):
        self.zoom(1 / ZOOM_STEP)

    def zoom_fit(self):
        self.auto_fit = True
        self.fit()

    def max_offset(self) -> float:
        return max(0.0, self.total() + PAD_END_S - self._track_width() / self.scale)

    def set_offset(self, t: float):
        t = min(max(0.0, t), self.max_offset())
        if abs(t - self.offset) > 1e-9:
            self.offset = t
            self.viewed.emit()
            self.update()

    def _clamp_offset(self):
        self.offset = min(max(0.0, self.offset), self.max_offset())

    def ensure_visible(self, t: float):
        """Scroll so output time ``t`` is in view (playback: when the playhead leaves on the right, it comes back
        at the left tenth)."""
        w = self._track_width() / self.scale
        if t < self.offset or t > self.offset + w:
            self.set_offset(t - w * 0.1)

    def resizeEvent(self, e):
        if self.auto_fit:
            self.fit()
        else:
            self._clamp_offset()
            self.viewed.emit()
        super().resizeEvent(e)

    # ---- geometry
    def _x(self, t: float) -> float:
        return HEAD_W + (t - self.offset) * self.scale

    def _t(self, x: float) -> float:
        return max(0.0, self.offset + (x - HEAD_W) / self.scale)

    def _v_h(self) -> float:
        return min(V_MAX, max(V_H, self.height() - RULER_H - 2 - 2 * GAP - A_H - M_H - 8))

    def _v_rect(self) -> QRectF:
        return QRectF(HEAD_W, RULER_H + 2, self._track_width(), self._v_h())

    def _a_rect(self) -> QRectF:
        return QRectF(HEAD_W, RULER_H + 2 + self._v_h() + GAP, self._track_width(), A_H)

    def _m_rect(self) -> QRectF:
        """1.21: the own audio track A2 under the game sound."""
        return QRectF(HEAD_W, RULER_H + 2 + self._v_h() + GAP + A_H + GAP, self._track_width(), M_H)

    def music_rect(self, k: int, clip=None) -> QRectF:
        c = clip or self.music[k]
        r = self._m_rect()
        x0, x1 = self._x(c.at), self._x(c.at + c.length)
        return QRectF(x0, r.top(), max(2.0, x1 - x0), r.height())

    def _hit_music(self, x) -> tuple:
        for k in range(len(self.music) - 1, -1, -1):
            r = self.music_rect(k)
            if r.left() - EDGE <= x <= r.right() + EDGE:
                if abs(x - r.left()) <= EDGE and x >= r.left() - EDGE / 2:
                    return "m_edge_start", k
                if abs(x - r.right()) <= EDGE:
                    return "m_edge_end", k
                if r.left() <= x <= r.right():
                    return "m_body", k
        return "m_lane", None

    def clip_rect(self, i: int, lane: str = "video") -> QRectF:
        """Where clip ``i`` lies on the video (or audio) track, in widget px."""
        st = sequence.starts(self.parts)
        lane_r = self._v_rect() if lane == "video" else self._a_rect()
        x0, x1 = self._x(st[i]), self._x(st[i + 1])
        return QRectF(x0, lane_r.top(), max(1.0, x1 - x0), lane_r.height())

    def sub_rect(self, k: int, span=None) -> QRectF:
        """1.42.1: where subtitle ``k`` (or ``span`` = (from, to)) lies in the foot of the ruler."""
        a, b = span or self.subs[k]
        xa, xb = self._x(a), self._x(b)
        return QRectF(xa, RULER_H - SUB_BAND, max(2.0, xb - xa), SUB_BAND)

    def _hit_subs(self, x):
        for k in range(len(self.subs) - 1, -1, -1):
            r = self.sub_rect(k)
            if r.left() - EDGE / 2 <= x <= r.right() + EDGE / 2:
                if abs(x - r.left()) <= EDGE / 2:
                    return "s_edge_start", k
                if abs(x - r.right()) <= EDGE / 2:
                    return "s_edge_end", k
                if r.left() <= x <= r.right():
                    return "s_body", k
        return None, None

    def _hit(self, pt) -> tuple:
        """("ruler" | "edge_start" | "edge_end" | "body" | "lane" | "head" | "s_…" | None, index or None)."""
        x, y = pt.x(), pt.y()
        if x < HEAD_W:
            return "head", None
        if y < RULER_H:
            if self.subs and y >= RULER_H - SUB_BAND:                 # 1.42.1: a subtitle bar is grabbed here
                kind, k = self._hit_subs(x)
                if kind:
                    return kind, k
            return "ruler", None
        mr = self._m_rect()
        if mr.top() <= y <= mr.bottom():
            return self._hit_music(x)
        lanes = (self._v_rect(), self._a_rect())
        if not any(r.top() <= y <= r.bottom() for r in lanes):
            return None, None
        for i in range(len(self.parts)):
            r = self.clip_rect(i)
            if r.left() - EDGE <= x <= r.right() + EDGE:
                if abs(x - r.left()) <= EDGE and (i == 0 or x >= r.left()):
                    return "edge_start", i
                if abs(x - r.right()) <= EDGE and (i == len(self.parts) - 1 or x <= r.right()):
                    return "edge_end", i
                if r.left() <= x <= r.right():
                    return "body", i
        return "lane", None

    # ---- painting
    def _layer_key(self) -> tuple:
        return (self.width(), self.height(), round(self.scale, 6), round(self.offset, 6),
                tuple(repr(p) for p in self.parts), tuple(self.subs), self.selection, self.hover, len(self.thumbs),
                tuple(repr(m) for m in self.music), self.music_sel,
                len(self.wave), self.view, tuple(self.marks), self.dark, self.devicePixelRatioF(),
                tuple((s, len(b)) for s, b in sorted(self.input_bins.items())),
                tuple((s, len(t)) for s, t in sorted(self.src_thumbs.items())), tuple(sorted(self.src_wave)),
                repr(sorted(self.src_marks.items())), repr(sorted(self.src_names.items())), tuple(sorted(self.missing)),
                tuple(sorted(qt_theme.colours(self.dark).items())))   # post-review: a theme change redraws

    def paintEvent(self, e):
        """1.16.1 (audit, measured 9.9 ms per repaint at 30 fps = a third of a core): the tracks, ruler and head
        are drawn into a pixmap once per state and only blitted while just the playhead moves; a drag (trim, move,
        drop) paints live as before."""
        c = qt_theme.colours(self.dark)
        cc = CLIP_COLOURS[bool(self.dark)]
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        live = (self._drag is not None and self._drag[0] in ("trim_start", "trim_end", "move", "m_trim_start",
                                                               "m_trim_end", "m_move", "s_move", "s_trim_start",
                                                               "s_trim_end")) or self._drop_hover
        if live:
            self._paint_tracks(p, c, cc)
        else:
            key = self._layer_key()
            if self._layer is None or self._layer[0] != key:
                ratio = self.devicePixelRatioF()
                pm = QPixmap(int(self.width() * ratio), int(self.height() * ratio))
                pm.setDevicePixelRatio(ratio)
                pm.fill(Qt.transparent)
                lp = QPainter(pm)
                lp.setRenderHint(QPainter.Antialiasing)
                self._paint_tracks(lp, c, cc)
                lp.end()
                self._layer = (key, pm)
            p.drawPixmap(0, 0, self._layer[1])
        p.setClipRect(QRectF(HEAD_W, 0, self._track_width(), self.height()))
        marked = self._range_now()
        if marked is not None:
            self._paint_range(p, c, *marked)
        if self.skim_x is not None and self._drag is None:
            self._paint_skim(p, c)
        self._paint_playhead(p, c)
        p.end()

    def _range_now(self):
        """The marked stretch as drawn: during its drag the one under the mouse."""
        if self._drag is not None and self._drag[0] == "range":
            a, b = sorted(self._drag[1:3])
            return (a, b) if b > a else None
        return self.range

    def _paint_range(self, p, c, a, b):
        """Over the game's two tracks, with its length – the music under them runs on, whatever is done with it."""
        r = QRectF(self._x(a), RULER_H, (b - a) * self.scale, self._a_rect().bottom() - RULER_H)
        veil = QColor(c["head"])
        veil.setAlpha(60)
        p.fillRect(r, veil)
        p.setPen(QPen(QColor(c["accent"]), 2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(r.adjusted(1, 1, -1, -1))
        self._paint_chip(p, c, r.center().x(), _("{n} s", n=f"{b - a:.1f}"))

    def _paint_skim(self, p, c):
        """1.57.108: where a click would put the playhead – a thin line through the tracks and its time in the
        ruler (as the skimmer of Final Cut and the hover line of Premiere). Drawn over the cached layer, so a mouse
        move repaints only the strip around it."""
        x = self.skim_x
        line = QColor(c["head"])
        line.setAlpha(90)
        p.setPen(QPen(line, 1))
        p.drawLine(QPointF(x + 0.5, RULER_H), QPointF(x + 0.5, self.height()))
        self._paint_chip(p, c, x, clipedit.fmt_pos(min(max(0.0, self._t(x)), self.total())))

    def _paint_chip(self, p, c, x, text):
        """``text`` on a small plate in the ruler, around ``x``."""
        font = QFont(self.font())
        font.setPixelSize(11)
        p.setFont(font)
        w = min(2 * SKIM_HALF - 4, p.fontMetrics().horizontalAdvance(text) + 12)
        chip = QRectF(x - w / 2, 3, w, RULER_H - 9)
        p.setPen(QPen(QColor(c["border"]), 1))
        p.setBrush(QColor(c["field"]))
        p.drawRoundedRect(chip, 4, 4)
        p.setPen(QColor(c["head"]))
        p.drawText(chip, Qt.AlignCenter, text)

    def _skim_to(self, x):
        """The hover line to ``x`` (None: away) – only the strips around the old and the new line are repainted."""
        if x is not None:
            x = float(round(x))
            if x < HEAD_W or self._t(x) > self.total() + 1e-6:
                x = None
        if x == self.skim_x:
            return
        for old in (self.skim_x, x):
            if old is not None:
                self.update(int(old) - SKIM_HALF, 0, 2 * SKIM_HALF + 2, self.height())
        self.skim_x = x
        self.skimmed.emit(None if x is None else self._t(x))

    def _click_x(self, x: float) -> float:
        """1.57.169: a click lands on the hover line under it (whole pixels; the line and its time are what the user
        sees, and the picture read ahead is that moment's)."""
        return self.skim_x if self.skim_x is not None and abs(self.skim_x - x) <= 1.0 else x

    def _paint_tracks(self, p, c, cc):
        p.fillRect(self.rect(), QColor(c["panel"]))
        vr, ar, mr = self._v_rect(), self._a_rect(), self._m_rect()
        for r in (vr, ar, mr):
            p.fillRect(r, QColor(c["field"]))
        p.setClipRect(QRectF(HEAD_W, 0, self._track_width(), self.height()))
        self._paint_ruler(p, c)
        parts = self._drag[2] if self._drag and self._drag[0] in ("trim_start", "trim_end") else self.parts
        st = sequence.starts(parts)
        for i, part in enumerate(parts):
            x0, x1 = self._x(st[i]), self._x(st[i + 1])
            if x1 < HEAD_W or x0 > self.width():
                continue
            ghost = self._drag and self._drag[0] == "move" and self._drag[1] == i
            self._paint_clip(p, c, cc, i, part, QRectF(x0, vr.top(), x1 - x0, vr.height()),
                             QRectF(x0, ar.top(), x1 - x0, ar.height()), faded=bool(ghost))
        if self._drag and self._drag[0] == "move":
            self._paint_move(p, c, cc, st)
        self._paint_music(p, c, mr)
        if self._drop_hover:                                     # a library row over the tracks
            pen = QPen(QColor(c["accent"]), 2, Qt.DashLine)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect((mr if self._drop_lane == "music" else vr).adjusted(1, 1, -1, -1), 4, 4)
        p.setClipping(False)
        self._paint_head(p, c)

    def _music_now(self) -> list:
        """The clips on A2 as drawn: during a drag on A2 its preview."""
        if self._drag and self._drag[0] in ("m_trim_start", "m_trim_end", "m_move"):
            return self._drag[2]
        return self.music

    def _paint_music(self, p, c, mr):
        """1.21: the clips on A2 – file name and level; past the end of the cut faded (it is cut off there)."""
        clips = self._music_now()
        if not clips:
            font = QFont(self.font())
            font.setPixelSize(11)
            p.setFont(font)
            p.setPen(QColor(c["dim"]))
            p.drawText(mr.adjusted(8, 0, -8, 0), Qt.AlignLeft | Qt.AlignVCenter,
                       _("Musik oder Kommentar hierher ziehen – oder Rechtsklick „Musik hinzufügen …“"))
            return
        base = QColor(MUSIC_COLOURS[bool(self.dark)])
        font = QFont(self.font())
        font.setPixelSize(11)
        font.setBold(True)
        p.setFont(font)
        end_x = self._x(self.total())
        for k, clip in enumerate(clips):
            r = self.music_rect(k, clip)
            if r.right() < HEAD_W or r.left() > self.width():
                continue
            p.setPen(Qt.NoPen)
            p.setBrush(base)
            p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), 3, 3)
            if r.right() > end_x:                                    # beyond the cut: not in the export
                p.fillRect(QRectF(max(end_x, r.left()), r.top(), r.right() - max(end_x, r.left()), r.height()),
                           QColor(0, 0, 0, 110) if self.dark else QColor(255, 255, 255, 140))
            p.save()
            p.setClipRect(r.adjusted(0, 0, -0.5, 0), Qt.IntersectClip)
            p.setPen(QColor(CLIP_COLOURS[bool(self.dark)]["text"]))
            vol = "" if abs(clip.volume - 1.0) < 1e-6 else f"  {round(clip.volume * 100)} %"
            p.drawText(r.adjusted(6, 0, -4, 0), Qt.AlignLeft | Qt.AlignVCenter,
                       f"♪ {os.path.basename(clip.path)}{vol}")
            p.restore()
            sel = k == self.music_sel and not (self._drag and self._drag[0] == "m_move" and self._drag[1] != k)
            if sel:
                p.setPen(QPen(QColor(c["accent"]), 2))
                p.setBrush(Qt.NoBrush)
                p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 3, 3)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(c["accent"]))
                for x in (r.left() + 1, r.right() - 4):
                    p.drawRoundedRect(QRectF(x, r.top() + 4, 3, r.height() - 8), 1.5, 1.5)

    def _paint_head(self, p, c):
        """The track names at the left."""
        p.fillRect(QRectF(0, 0, HEAD_W, self.height()), QColor(c["panel"]))
        p.setPen(QPen(QColor(c["border"]), 1))
        p.drawLine(QPointF(HEAD_W - 0.5, 0), QPointF(HEAD_W - 0.5, self.height()))
        font = QFont(self.font())
        font.setPixelSize(11)
        font.setBold(True)
        p.setFont(font)
        p.setPen(QColor(c["dim"]))
        for name, r in (("V1", self._v_rect()), ("A1", self._a_rect()), ("A2", self._m_rect())):
            p.drawText(QRectF(0, r.top(), HEAD_W - 10, r.height()), Qt.AlignRight | Qt.AlignVCenter, name)

    def _paint_ruler(self, p, c):
        step, minor = sequence.ruler_step(self.scale)
        font = QFont(self.font())
        font.setPixelSize(11)
        p.setFont(font)
        first = int(self.offset // step)
        last = int(self._t(self.width()) // step) + 1
        dim = QColor(c["dim"])
        tick = QColor(c["border"])
        for k in range(first, last + 1):
            t = k * step
            x = self._x(t)
            p.setPen(QPen(tick, 1))
            p.drawLine(QPointF(x, RULER_H - 9), QPointF(x, RULER_H))
            for m in range(1, minor):
                xm = self._x(t + step * m / minor)
                p.drawLine(QPointF(xm, RULER_H - 4), QPointF(xm, RULER_H))
            p.setPen(dim)
            p.drawText(QRectF(x + 4, 2, 70, 16), Qt.AlignLeft | Qt.AlignVCenter, sequence.fmt_ruler(t, step))
        p.setPen(QPen(tick, 1))
        p.drawLine(QPointF(HEAD_W, RULER_H - 0.5), QPointF(self.width(), RULER_H - 0.5))
        total = self.total()                                          # the end of the sequence
        xe = self._x(total)
        p.setPen(QPen(QColor(c["dim"]), 1, Qt.DotLine))
        p.drawLine(QPointF(xe, RULER_H), QPointF(xe, self.height()))
        marks = [(0, m) for m in self.marks] + [(s, m) for s, ms in self.src_marks.items() for m in ms]
        for s, m in marks:                                            # F8 marks wherever their moment plays
            for t in sequence.occurrences(self.parts, m, source=s):
                x = self._x(t)
                top = GAME_Y - GAME_R - 9                             # 1.57.143: right above the game shapes
                paint_mark(p, c, x, top)
        for x, (_t, kind, _row) in self.game_spots():                  # 1.57.135/137: the game's moments
            paint_game(p, c, x, kind)
        if self.subs:                                                 # 1.20: the short's subtitles
            p.setBrush(QColor(c["dim"]))
            for k, (a, b) in enumerate(self._shown_subs()):
                xa, xb = self._x(a), self._x(b)
                grabbed = self._drag is not None and self._drag[0].startswith("s_") and self._drag[1] == k
                p.drawRoundedRect(QRectF(xa, RULER_H - (7 if grabbed else 5), max(2.0, xb - xa), 6 if grabbed else 4),
                                  2, 2)

    def _paint_clip(self, p, c, cc, i, part, vrect, arect, faded=False):
        sel = i == self.selection
        video, audio = QColor(cc["video"]), QColor(cc["audio"])
        if faded:
            video.setAlpha(90)
            audio.setAlpha(90)
        for r, col in ((vrect, video), (arect, audio)):
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), 3, 3)
        if not faded:
            self._paint_thumbs(p, vrect, part)
            if part.hold <= 0:                                        # 1.19: a still is silent
                self._paint_wave(p, arect, part)
                self._paint_inputs(p, arect, part)                    # 1.39.1
        if part.hold > 0:                                             # 1.19: a still – stripes over its picture
            p.save()
            p.setClipRect(vrect.adjusted(0.5, 16, -0.5, -0.5), Qt.IntersectClip)
            p.setPen(QPen(QColor(255, 255, 255, 55), 3))
            step = 12.0
            x = vrect.left() - vrect.height()
            while x < vrect.right():
                p.drawLine(QPointF(x, vrect.bottom()), QPointF(x + vrect.height(), vrect.top()))
                x += step
            p.restore()
        # the label strip: number and tempo
        font = QFont(self.font())
        font.setPixelSize(11)
        font.setBold(True)
        p.setFont(font)
        label = QRectF(vrect.left(), vrect.top(), vrect.width(), 16).adjusted(0.5, 0.5, -0.5, 0)
        p.setClipRect(vrect.adjusted(0, 0, -0.5, 0), Qt.IntersectClip)
        p.fillRect(label, cc["label"])
        p.setPen(QColor(cc["text"]))
        if part.src in self.missing:                                  # 1.22: its recording is gone – red, no export
            red = QColor(c["err"])
            red.setAlpha(120)
            p.fillRect(vrect.adjusted(0.5, 0.5, -0.5, -0.5), red)
        p.drawText(label.adjusted(6, 0, -4, 0), Qt.AlignLeft | Qt.AlignVCenter,
                   clip_label(i, part, self.src_names.get(part.src, "") if self.src_names else ""))
        p.setClipRect(QRectF(HEAD_W, 0, self._track_width(), self.height()))
        pen = QPen(QColor(c["accent"]) if sel else QColor(0, 0, 0, 120), 2 if sel else 1)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        for r in (vrect, arect):
            p.drawRoundedRect(r.adjusted(1, 1, -1, -1) if sel else r.adjusted(0.5, 0.5, -0.5, -0.5), 3, 3)
        if sel or (self.hover and self.hover[1] == i and self.hover[0].startswith("edge")):
            p.setPen(Qt.NoPen)                                        # the trim handles
            p.setBrush(QColor(c["accent"]) if sel else QColor(255, 255, 255, 170))
            for x in (vrect.left() + 1, vrect.right() - 4):
                p.drawRoundedRect(QRectF(x, vrect.top() + 18, 3, vrect.height() - 22), 1.5, 1.5)

    def _paint_thumbs(self, p, r, part):
        thumbs = self.thumbs if part.src == 0 else self.src_thumbs.get(part.src, {})   # 1.22: its own recording's
        duration = self.source_duration(part.src) or self.duration
        img = next(iter(thumbs.values()), None)
        if img is None or r.width() < 4:
            return
        vx, vy, vw, vh = self.view or (0.0, 0.0, 1.0, 1.0)
        tile_h = r.height() - 16                                      # below the label strip
        tile_w = max(8.0, tile_h * img.width() * vw / max(1.0, img.height() * vh))
        src_per_tile = 0.0 if part.hold > 0 else tile_w / self.scale * part.speed   # 1.19: a still: one picture
        p.setClipRect(QRectF(r.left() + 0.5, r.top() + 16, r.width() - 1, tile_h), Qt.IntersectClip)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        left = max(r.left(), HEAD_W)
        j = int((left - r.left()) // tile_w)
        x = r.left() + j * tile_w
        while x < min(r.right(), self.width()) and x < r.right():
            src = (part.end - (j + 0.5) * src_per_tile) if part.reverse else part.start + (j + 0.5) * src_per_tile
            idx = min(self.n_thumbs - 1, max(0, int(src / duration * self.n_thumbs)))
            im = thumbs.get(idx)
            if im is not None:
                p.drawImage(QRectF(x, r.top() + 16, tile_w, tile_h),
                            im, QRectF(im.width() * vx, im.height() * vy, im.width() * vw, im.height() * vh))
            x += tile_w
            j += 1
        p.setClipRect(QRectF(HEAD_W, 0, self._track_width(), self.height()))

    def _paint_wave(self, p, r, part):
        wave = self.wave if part.src == 0 else self.src_wave.get(part.src, [])   # 1.22: its own recording's
        if not wave or r.width() < 2:
            return
        mid = r.center().y()
        half = r.height() / 2 - 3
        p.setPen(QPen(QColor(wave_colour(bool(self.dark))), 1))
        left, right = max(int(r.left()) + 1, HEAD_W), min(int(r.right()), self.width())
        per_px = part.speed / self.scale                              # source seconds under one pixel
        n = len(wave)
        for x in range(left, right):
            off = (x - r.left()) * per_px
            s0 = part.end - off - per_px if part.reverse else part.start + off     # 1.19: backwards
            b0 = int(s0 * self.wave_per_s)
            b1 = max(b0 + 1, int((s0 + per_px) * self.wave_per_s))
            if b0 >= n or b1 <= 0:          # CR-012: outside the known wave – backwards, the rest may still be in it
                continue
            v = max(wave[max(0, b0):min(n, b1)], default=0.0)
            h = max(1.0, v * half)
            p.drawLine(QPointF(x + 0.5, mid - h), QPointF(x + 0.5, mid + h))

    INPUT_STRIP_H = 6

    def _paint_inputs(self, p, r, part):
        """1.39.1: the input changes of the clip's recording as a strip at the foot of A1 – brighter = busier keys
        (the same source-to-pixel mapping as the waveform, backwards included)."""
        bins = self.input_bins.get(part.src)
        if not bins or r.width() < 2:
            return
        top = r.bottom() - self.INPUT_STRIP_H - 1
        busy = QColor(CLIP_COLOURS[bool(self.dark)]["text"])
        left, right = max(int(r.left()) + 1, HEAD_W), min(int(r.right()), self.width())
        per_px = part.speed / self.scale
        n = len(bins)
        p.setPen(Qt.NoPen)
        for x in range(left, right):
            off = (x - r.left()) * per_px
            s0 = part.end - off - per_px if part.reverse else part.start + off
            b0 = int(s0 * self.input_per_s)
            b1 = max(b0 + 1, int((s0 + per_px) * self.input_per_s))
            if b0 >= n or b1 <= 0:          # CR-012: see _paint_wave (backwards)
                continue
            v = max(bins[max(0, b0):min(n, b1)], default=0.0)
            if v <= 0:
                continue
            c = QColor(busy)
            c.setAlpha(int(70 + 185 * v))
            p.setBrush(c)
            p.drawRect(QRectF(x, top, 1, self.INPUT_STRIP_H))

    def _paint_move(self, p, c, cc, st):
        """The dragged clip as a ghost under the mouse and the insertion line where it will land."""
        _k, i, _parts, x_off, x_now = self._drag
        part = self.parts[i]
        w = sequence.length(part) * self.scale
        x = x_now - x_off
        vr = self._v_rect()
        ghost = QRectF(x, vr.top(), w, vr.height() + GAP + A_H)   # both tracks
        col = QColor(cc["video"])
        col.setAlpha(170)
        p.setPen(QPen(QColor(c["accent"]), 1))
        p.setBrush(col)
        p.drawRoundedRect(ghost, 4, 4)
        j = sequence.drop_index(self.parts, i, self._t(x))
        others = [k for k in range(len(self.parts)) if k != i]
        xi = self._x(sum(sequence.length(self.parts[k]) for k in others[:j]))   # the sequence without the clip
        p.setPen(QPen(QColor(c["accent"]), 3))
        p.drawLine(QPointF(xi, vr.top() - 2), QPointF(xi, self._a_rect().bottom() + 2))

    def _paint_playhead(self, p, c):
        x = self._x(self.pos)
        if x < HEAD_W - 1:
            return
        p.setPen(QPen(QColor(c["playhead"]), 1.5))                     # 1.22.3: was white – invisible on light
        p.drawLine(QPointF(x, RULER_H - 8), QPointF(x, self.height()))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["playhead"]))
        path = QPainterPath()
        path.moveTo(x - 6, 4)
        path.lineTo(x + 6, 4)
        path.lineTo(x + 6, RULER_H - 12)
        path.lineTo(x, RULER_H - 6)
        path.lineTo(x - 6, RULER_H - 12)
        path.closeSubpath()
        p.drawPath(path)

    # ---- mouse
    def _shown_subs(self) -> list:
        """1.42.1: the subtitles as drawn – during a drag where the mouse has them (``subs`` keeps the original until
        the release, like the clips)."""
        if self._drag is not None and self._drag[0] in ("s_move", "s_trim_start", "s_trim_end"):
            return self._drag[2]
        return self.subs

    def _cursor_for(self, kind):
        if self.marking and kind not in ("head", None):
            return Qt.CrossCursor
        if kind in ("edge_start", "edge_end", "m_edge_start", "m_edge_end", "s_edge_start", "s_edge_end"):
            return Qt.SizeHorCursor
        if kind in ("body", "m_body", "s_body"):
            return Qt.OpenHandCursor
        if kind in ("ruler", "lane", "m_lane"):
            return Qt.PointingHandCursor
        return Qt.ArrowCursor

    def mousePressEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        pt = e.position()
        kind, i = self._hit(pt)
        if kind != "head" and (self.marking or e.modifiers() & Qt.ShiftModifier) and self.parts:
            t = self._range_t(pt.x())                         # FSC-0080: marks a stretch, wherever it begins
            self._drag = ("range", t, t, pt)
            self.setCursor(Qt.CrossCursor)
            e.accept()
            return
        if kind != "ruler":
            self.set_range(None)
        if kind in ("s_edge_start", "s_edge_end"):            # 1.42.1: a subtitle's edge in the ruler
            self._drag = ("s_trim_start" if kind == "s_edge_start" else "s_trim_end", i, list(self.subs))
            self.setCursor(Qt.SizeHorCursor)
        elif kind == "s_body":
            self._drag = ("s_press", i, pt.x(), pt)
            self.setCursor(Qt.ClosedHandCursor)
        elif kind == "ruler" or kind == "lane":
            self._drag = ("seek",)
            if kind == "lane":
                self.select(None)
            self.seek.emit(self._t(self._click_x(pt.x())))
        elif kind in ("edge_start", "edge_end"):
            self.select(i)
            self._drag = ("trim_start" if kind == "edge_start" else "trim_end", i, list(self.parts))
            self.setCursor(Qt.SizeHorCursor)
        elif kind == "body":
            self.select(i)
            r = self.clip_rect(i)
            self._drag = ("press", i, pt.x() - r.left(), pt.x(), pt)
            self.setCursor(Qt.ClosedHandCursor)
        elif kind == "m_lane":                                  # 1.21: an empty spot on A2 – seek like a lane
            self.select(None)
            self.select_music(None)
            self._drag = ("seek",)
            self.seek.emit(self._t(self._click_x(pt.x())))
        elif kind in ("m_edge_start", "m_edge_end"):
            self.select(None)
            self.select_music(i)
            self._drag = ("m_trim_start" if kind == "m_edge_start" else "m_trim_end", i, list(self.music))
            self.setCursor(Qt.SizeHorCursor)
        elif kind == "m_body":
            self.select(None)
            self.select_music(i)
            self._drag = ("m_press", i, pt.x(), pt)
            self.setCursor(Qt.ClosedHandCursor)
        e.accept()

    def mouseMoveEvent(self, e):
        pt = e.position()
        if self._drag is None:
            hit = self.game_mark_at(pt.x(), pt.y())                  # 1.57.138: what the game showed here
            if hit is not None:
                QToolTip.showText(e.globalPosition().toPoint(), self.game_tip(hit), self)
            kind, i = self._hit(pt)
            self._skim_to(pt.x() if kind not in ("head", None) else None)
            hover = (kind, i) if kind in ("edge_start", "edge_end", "body") else None   # A2 has no hover look
            if hover != self.hover:
                self.hover = hover
                self.update()
            self.setCursor(self._cursor_for(kind))
            return
        kind = self._drag[0]
        if kind == "seek":
            self.seek.emit(self._t(pt.x()))
        elif kind == "range":
            self._drag = ("range", self._drag[1], self._range_t(pt.x()), self._drag[3])
            i, src = sequence.source_at(self.parts, self._drag[2])
            self.scrubbed.emit(src, self.parts[i].src, self.parts[i].hold)               # its edge is seen, as when a clip is trimmed
            self.update()
        elif kind in ("trim_start", "trim_end"):
            _k, i, _orig = self._drag
            self._trim_to(i, kind, pt.x())
        elif kind == "press":
            _k, i, x_off, x0, p0 = self._drag
            if (pt - p0).manhattanLength() >= QApplication.startDragDistance():
                self._drag = ("move", i, list(self.parts), x_off, pt.x())
                self.update()
        elif kind == "move":
            self._drag = self._drag[:4] + (pt.x(),)
            self.update()
        elif kind == "m_press":
            _k, k, x0, p0 = self._drag
            if (pt - p0).manhattanLength() >= QApplication.startDragDistance():
                self._drag = ("m_move", k, list(self.music), x0)
                self._music_move_to(pt.x())
        elif kind == "m_move":
            self._music_move_to(pt.x())
        elif kind == "s_press":
            _k, k, x0, p0 = self._drag
            if (pt - p0).manhattanLength() >= QApplication.startDragDistance():
                self._drag = ("s_move", k, list(self.subs), x0)
                self._sub_move_to(pt.x())
        elif kind == "s_move":
            self._sub_move_to(pt.x())
        elif kind in ("s_trim_start", "s_trim_end"):
            self._sub_trim_to(kind, pt.x())
        elif kind in ("m_trim_start", "m_trim_end"):
            self._music_trim_to(kind, pt.x())

    def _music_snap(self, t: float) -> float:
        """1.21: an output second on A2 pulled onto the playhead, a clip boundary, 0 or the end within SNAP_PX."""
        tol = SNAP_PX / self.scale
        targets = [0.0, self.pos, self.total()] + list(sequence.starts(self.parts))
        for x in targets:
            if abs(x - t) <= tol:
                return x
        return t

    def _music_move_to(self, x):
        _k, k, _clips, x0 = self._drag[:4]
        orig = self.music[k]
        at = max(0.0, orig.at + (x - x0) / self.scale)
        snapped = self._music_snap(at)
        if snapped == at:                                       # or its end onto a target
            end = self._music_snap(at + orig.length)
            snapped = end - orig.length if end != at + orig.length and end - orig.length >= 0 else at
        new = [replace(c) for c in self.music]
        new[k] = replace(orig, at=round(snapped, 3))
        self._drag = ("m_move", k, new, x0)
        self.update()

    def _sub_move_to(self, x):
        """1.42.1: the whole subtitle follows the mouse, its start (or end) snapping like a clip on A2, inside the
        cut."""
        k, x0 = self._drag[1], self._drag[3]
        a, b = self.subs[k]
        length, total = b - a, self.total()
        at = min(max(0.0, a + (x - x0) / self.scale), max(0.0, total - length))
        snapped = self._music_snap(at)
        if snapped == at:
            end = self._music_snap(at + length)
            snapped = end - length if end != at + length and 0 <= end - length else at
        at = min(max(0.0, snapped), max(0.0, total - length))
        new = list(self.subs)
        new[k] = (round(at, 2), round(at + length, 2))
        self._drag = ("s_move", k, new, x0)
        self.update()

    def _sub_trim_to(self, kind, x):
        """1.42.1: one edge of the subtitle, never past the other (MIN_SUB_S apart) nor outside the cut."""
        k = self._drag[1]
        a, b = self.subs[k]
        t = self._music_snap(self._t(x))
        new = list(self.subs)
        if kind == "s_trim_start":
            new[k] = (round(min(max(0.0, t), b - MIN_SUB_S), 2), b)
        else:
            new[k] = (a, round(max(min(self.total(), t), a + MIN_SUB_S), 2))
        self._drag = (kind, k, new)
        self.update()

    def _music_trim_to(self, kind, x):
        """1.21: the left edge moves where the clip starts and what of the file it plays from (the right edge stays);
        the right edge where it stops – never before the file's start or past its end."""
        k = self._drag[1]
        c = self.music[k]
        t = self._music_snap(self._t(x))
        new = [replace(m) for m in self.music]
        if kind == "m_trim_start":
            d = min(max(t - c.at, -c.start, -c.at), c.length - 0.1)
            new[k] = replace(c, at=round(c.at + d, 3), start=round(c.start + d, 3))
        else:
            end = c.start + max(0.1, t - c.at)
            limit = self.music_lengths.get(c.path)
            if limit:
                end = min(end, limit)
            new[k] = replace(c, end=round(end, 3))
        self._drag = (kind, k, new)
        self.update()

    def _trim_to(self, i, kind, x):
        """The edge of clip ``i`` under the mouse, snapped to the playhead or a mark when close."""
        part = self.parts[i]
        st = sequence.starts(self.parts)
        out = self._t(x)
        if part.hold > 0:                                   # 1.19: a still: its edges set its length
            length = (st[i + 1] - out) if kind == "trim_start" else (out - st[i])
            new = sequence.set_hold(self.parts, i, round(max(0.1, length) * 10) / 10)
            self._drag = (kind, i, new)
            self.scrubbed.emit(part.start, part.src, part.hold)
            self.update()
            return
        if part.reverse:                                    # 1.19: backwards, the left edge is the source's end
            src = part.end - (out - st[i]) * part.speed
            edge_name = "end" if kind == "trim_start" else "start"
        else:
            src = part.start + (out - st[i]) * part.speed   # the clip's edge in source seconds
            edge_name = "start" if kind == "trim_start" else "end"
        src = self._snap(src, part, kind)
        new = sequence.trim(self.parts, i, edge_name, src, self.source_duration(part.src))
        self._drag = (kind, i, new)
        edge = new[i].start if edge_name == "start" else new[i].end
        self.scrubbed.emit(edge, part.src, 0.0)
        self.update()

    def _range_t(self, x) -> float:
        """The output second under ``x``, pulled onto a cut, the playhead or an F8 mark within SNAP_PX."""
        t = min(self._t(x), self.total())
        marks = [at for src in {p.src for p in self.parts} for m in self.marks_of(src)
                 for at in sequence.occurrences(self.parts, m, src)]
        near = min([*sequence.starts(self.parts), self.pos, *marks], key=lambda at: abs(at - t))
        return near if abs(near - t) <= SNAP_PX / self.scale else t

    def _snap(self, src, part, kind) -> float:
        """Source second ``src`` pulled onto the playhead's source moment or an F8 mark within SNAP_PX."""
        tol = SNAP_PX / self.scale * part.speed
        targets = list(self.marks_of(part.src))                       # 1.22: the marks of its own recording
        pi, psrc = sequence.source_at(self.parts, self.pos)
        if pi is not None and self.parts[pi].src == part.src:
            targets.append(psrc)
        for t in targets:
            if abs(t - src) <= tol:
                return t
        return src

    def mouseReleaseEvent(self, e):
        drag, self._drag = self._drag, None
        self.setCursor(Qt.ArrowCursor)
        if not drag:
            return
        kind = drag[0]
        if kind == "range":
            if abs(e.position().x() - drag[3].x()) < QApplication.startDragDistance():     # a click: as one without it
                self.set_range(None)
                under, i = self._hit(drag[3])
                if under in ("body", "edge_start", "edge_end"):
                    self.select(i)
                self.seek.emit(self._t(self._click_x(drag[3].x())))
            else:
                self.set_range(drag[1:3])
                self.seek.emit(self.pos)                             # the picture of the playhead again
                if self.range is not None:
                    self.ranged.emit(e.globalPosition().toPoint())
        elif kind in ("trim_start", "trim_end"):
            _k, i, new = drag
            if new != self.parts:
                self.edited.emit("trim", new)
        elif kind == "press":                                   # 1.57.170 (user): a plain click on a clip – no drag
            self.seek.emit(self._t(self._click_x(drag[3])))     # came of it – puts the playhead there (it only
        elif kind == "move":                                    # selected the clip; the ruler alone moved it)
            _k, i, _parts, x_off, x_now = drag
            j = sequence.drop_index(self.parts, i, self._t(x_now - x_off))
            if j != i:
                new = sequence.move(self.parts, i, j)
                self.selection = j
                self.edited.emit("move", new)
                self.selected.emit(j)
        elif kind in ("m_move", "m_trim_start", "m_trim_end"):    # 1.21: the editor cleans (no overlaps) and commits
            if drag[2] != self.music:
                self.music_edited.emit(drag[2])
        elif kind in ("s_move", "s_trim_start", "s_trim_end"):    # 1.42.1: the editor takes it as one undo step
            if drag[2] != self.subs:
                self.subs_edited.emit(drag[1], list(drag[2]))
        self.update()

    def mouseDoubleClickEvent(self, e):
        kind, i = self._hit(e.position())
        if kind == "body" and i is not None:
            self.seek.emit(sequence.starts(self.parts)[i])
        elif kind == "m_body" and i is not None:
            self.seek.emit(self.music[i].at)
        elif kind == "s_body" and i is not None:
            self.seek.emit(self.subs[i][0])

    def game_tip(self, hit) -> str:
        return game_words(hit)

    def leaveEvent(self, e):
        self._skim_to(None)
        if self.hover is not None:
            self.hover = None
            self.update()
        super().leaveEvent(e)

    def wheelEvent(self, e):
        d = e.angleDelta().y() or e.angleDelta().x()
        if not d:
            return
        if e.modifiers() & Qt.ControlModifier:
            self.zoom(ZOOM_STEP if d > 0 else 1 / ZOOM_STEP, e.position().x())
        else:
            self.auto_fit = False
            self.set_offset(self.offset - d / 120.0 * (self._track_width() / self.scale) * 0.1)
        e.accept()

    def contextMenuEvent(self, e):
        kind, i = self._hit(e.pos())
        if kind in ("head", None):
            return
        t = self._t(e.pos().x())
        if self.range is not None and not kind.startswith("m_") and self.range[0] <= t <= self.range[1]:
            self.ranged.emit(e.globalPos())                      # FSC-0080: what can be done with it
            return
        menu = Menu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)                   # 1.16.1: else every right click stays a child
        if kind.startswith("m_"):                                # 1.21: the own audio track A2
            if i is not None:
                self.select(None)
                self.select_music(i)
                vol = menu.addMenu(_("Lautstärke"))
                for v in (0.25, 0.5, 0.75, 1.0, 1.5, 2.0):
                    act = vol.addAction(f"{round(v * 100)} %")
                    act.setCheckable(True)
                    act.setChecked(abs(self.music[i].volume - v) < 1e-6)
                    act.triggered.connect(lambda _c=False, v=v: self.picked.emit("m_volume", v, i))
                menu.addAction(_("Beginnt am Abspielkopf")).triggered.connect(
                    lambda _c=False: self.picked.emit("m_here", self.pos, i))
                menu.addAction(_("Entfernen")).triggered.connect(lambda _c=False: self.picked.emit("m_remove", t, i))
                menu.addSeparator()
            menu.addAction(_("Musik hinzufügen …")).triggered.connect(lambda _c=False: self.picked.emit("m_add", t, None))
            self._menu = menu
            menu.popup(e.globalPos())
            return
        if kind in ("body", "edge_start", "edge_end") and i is not None:
            self.select(i)
            menu.addAction(_("Hier teilen")).triggered.connect(lambda _c=False: self.picked.emit("split", t, i))
            menu.addAction(_("Clip beginnt hier")).triggered.connect(lambda _c=False: self.picked.emit("start", t, i))
            menu.addAction(_("Clip endet hier")).triggered.connect(lambda _c=False: self.picked.emit("end", t, i))
            if self.parts[i].hold <= 0:
                tempo = menu.addMenu(_("Tempo"))
                for speed in clipedit.SPEEDS:
                    act = tempo.addAction(_("normal") if speed == 1.0 else f"×{speed:g}")
                    act.setCheckable(True)
                    act.setChecked(abs(self.parts[i].speed - speed) < 1e-6)
                    act.triggered.connect(lambda _c=False, s=speed: self.picked.emit("speed", s, i))
            menu.addAction(_("Standbild hier einfügen")).triggered.connect(        # 1.19
                lambda _c=False: self.picked.emit("hold", t, i))
            if clipedit.has_effects(self.parts[i]) and self.parts[i].hold <= 0:
                menu.addAction(_("Effekte entfernen")).triggered.connect(
                    lambda _c=False: self.picked.emit("fx_clear", t, i))
            menu.addAction(_("Clip löschen")).triggered.connect(lambda _c=False: self.picked.emit("delete", t, i))
            menu.addSeparator()
        menu.addAction(_("Abspielkopf hierher")).triggered.connect(lambda _c=False: self.picked.emit("seek", t, i))
        menu.addAction(_("Standbild hier speichern")).triggered.connect(lambda _c=False: self.picked.emit("still", t, i))
        menu.addSeparator()
        menu.addAction(_("Zeitleiste einpassen")).triggered.connect(lambda _c=False: self.zoom_fit())
        self._menu = menu
        menu.popup(e.globalPos())

    # ---- drag and drop from the library
    @staticmethod
    def mime_path(mime: QMimeData) -> str:
        if mime.hasFormat(MIME):
            return bytes(mime.data(MIME)).decode("utf-8", "replace")
        if mime.hasUrls():
            for url in mime.urls():
                if url.isLocalFile():
                    return url.toLocalFile()
        return ""

    def _lane_at(self, y) -> str | None:
        r = self._m_rect()
        return "music" if r.top() - GAP <= y <= r.bottom() + 4 else None

    def dragEnterEvent(self, e):
        if self.mime_path(e.mimeData()):
            self._drop_hover = True
            self._drop_lane = self._lane_at(e.position().y())
            self.update()
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        if self.mime_path(e.mimeData()):
            lane = self._lane_at(e.position().y())
            if lane != self._drop_lane:
                self._drop_lane = lane
                self.update()
            e.acceptProposedAction()

    def dragLeaveEvent(self, e):
        self._drop_hover = False
        self._drop_lane = None
        self.update()

    def dropEvent(self, e):
        lane, self._drop_lane = self._drop_lane, None
        self._drop_hover = False
        self.update()
        path = self.mime_path(e.mimeData())
        if path:
            e.acceptProposedAction()
            if lane == "music":                                  # 1.21: a file on A2 is its sound, at the drop
                self.music_dropped.emit(path, self._t(e.position().x()))
            else:
                self.dropped.emit(path)
