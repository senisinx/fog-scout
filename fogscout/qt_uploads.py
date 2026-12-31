"""The window „YouTube“: what waits for its upload and why (test round 1.65, the user: a click on the line „YouTube“ at the navigation's
foot led to the connections). Built like „Was ist neu“ (qt_news), over the page on display. It shows only what app_youtube gives it
(``Uploads``) and follows it while it is open; what a click does is the App's."""
from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout, QWidget

from . import qt_icons, qt_theme
from .i18n import _
from .qt_common import _label, pixmap_from_pil
from .qt_news import MARGIN, PAD, TWO_FROM, NewsLayer

PICTURE = (128, 72)                    # px at 100 %: a video's picture


@dataclass(frozen=True)
class Row:
    key: tuple                         # which upload (app_youtube)
    title: str
    file: str
    words: str                         # its state
    level: str = "idle"                # … "ok" it goes up, "warn" it waits for the user, else "idle"
    pct: int | None = None             # how far it is, while it goes up
    out: bool = True                   # it can be taken out of the queue
    now: str = ""                      # "now": it could go up at once, "wait": it does, and can wait again; "": neither is a question
    path: str = ""                     # the video, for its picture; "" = not there


@dataclass(frozen=True)
class Uploads:
    headline: str
    note: str = ""                     # what goes for all of them
    rows: tuple = ()


class UploadsLayer(NewsLayer):
    WIDE = 700

    # ---- open, close
    def open(self, uploads: Uploads, pictures=None):
        """``pictures``: qt_library.ThumbLoader, or None."""
        self._rows, self._spots, self._pictures, self._loader = {}, {}, {}, pictures
        self._pump = QTimer(self)
        self._pump.setInterval(80)
        self._pump.timeout.connect(self._take)
        super().open(uploads, list)
        self._ask()

    # ---- the videos' pictures
    def _ask(self):
        """Those that are not there yet; made in a thread, beside a round only read from the cache (ThumbLoader)."""
        want = [r.path for r in self.release.rows if r.path and r.path not in self._pictures]
        if self._loader is not None and want:
            self._loader.request([SimpleNamespace(path=p, seconds=1.0) for p in want])        # the length is not asked for
            self._pump.start()

    def _take(self):
        for path, img, _seconds in self._loader.take():
            self._pictures[path] = img                        # None: it has none, the sign stays
            self._show_picture(path)
        if self.release is None or all(r.path in self._pictures for r in self.release.rows if r.path):
            self._pump.stop()

    def _show_picture(self, path: str):
        from PIL import ImageOps
        img, ratio, z = self._pictures.get(path), self.devicePixelRatioF() or 1.0, qt_theme.current_zoom()
        spot = self._spots.get(path)
        if img is None or spot is None:
            return
        w, h = spot.width(), spot.height()
        flat = pixmap_from_pil(ImageOps.fit(img, (round(w * ratio), round(h * ratio))), h, ratio)     # (ultrawide: the game's middle)
        pic = QPixmap(round(w * ratio), round(h * ratio))
        pic.setDevicePixelRatio(ratio)
        pic.fill(Qt.transparent)
        p, shape = QPainter(pic), QPainterPath()
        p.setRenderHint(QPainter.Antialiasing)
        shape.addRoundedRect(QRectF(0, 0, w, h), qt_theme.RADIUS["s"] * z, qt_theme.RADIUS["s"] * z)
        p.setClipPath(shape)
        p.drawPixmap(0, 0, flat)
        p.end()
        spot.setPixmap(pic)

    def show_uploads(self, uploads: Uploads):
        """What is known now. Only when a row comes or goes the window is built anew."""
        old = self.release
        if old is None or uploads == old:
            return
        self.release = uploads
        if [(r.key, r.title, r.out, r.now, r.pct is None) for r in old.rows] == [(r.key, r.title, r.out, r.now, r.pct is None) for r in uploads.rows] \
                and bool(old.note) == bool(uploads.note):
            self.title.setText(uploads.headline)
            self.note.setText(uploads.note)
            for r in uploads.rows:
                self._fill(r)
            self._place()
            return
        at, focus = self.scroll.verticalScrollBar().value(), self._win.focusWidget()
        mine = focus is not None and self.isAncestorOf(focus)
        self._build()
        self._place()
        self.scroll.verticalScrollBar().setValue(at)
        self._ask()
        if mine:                                              # its button may be gone
            self.go.setFocus(Qt.OtherFocusReason)

    def leave(self):
        self._gone(stay=True)

    def _answer(self, _place: str = ""):
        self._gone(stay=False)

    def _turn(self):
        """„YouTube-Einstellungen“."""
        self._gone(stay=True)
        self._win.reveal("settings", "st.more.yt_status")

    def _gone(self, stay: bool):
        if self.release is not None:
            self._pump.stop()
            if self._loader is not None:
                self._loader.request([])
                self._loader.take(1000)
            self.close_news(stay=stay)
            self._win.uploads = None
            self.deleteLater()

    # ---- what is on it
    def _sign(self, side: int, ratio: float):
        return qt_icons.pixmap("youtube", qt_theme.colours(qt_theme.current_dark())["accent"], side, ratio)

    def _titles(self) -> tuple:
        return "YouTube", self.release.headline

    def _news(self, z) -> QWidget:
        body, lay = self._body(z)
        self.note, self._rows, self._spots = _label(self.release.note, "dim", wrap=True), {}, {}
        self.note.setVisible(bool(self.release.note))
        lay.addWidget(self.note)
        for r in self.release.rows:
            lay.addWidget(self._row(r, z))
            self._fill(r)
        lay.addStretch(1)
        return body

    def _row(self, r: Row, z) -> QWidget:
        box, c = QFrame(), qt_theme.colours(qt_theme.current_dark())
        box.setObjectName("newstile")
        lay = QHBoxLayout(box)
        lay.setContentsMargins(*(round(v * z) for v in (14, 12, 10, 12)))
        lay.setSpacing(round(12 * z) - PAD)
        spot = QLabel()
        spot.setObjectName("newssign")
        spot.setFixedSize(*(round(v * z) for v in PICTURE))
        spot.setAlignment(Qt.AlignCenter)
        spot.setStyleSheet(f"border-radius: {round(qt_theme.RADIUS['s'] * z)}px;")
        spot.setPixmap(qt_icons.pixmap("video", c["accent"], qt_theme.icon_px(qt_theme.ICON["l"]), self.devicePixelRatioF() or 1.0))
        words = QVBoxLayout()
        words.setSpacing(round(3 * z))
        name, file, state, bar = _label(r.title, wrap=True), _label(r.file, "dim", wrap=True), _label(wrap=True), None
        name.setObjectName("newsname")
        for w in (name, file, state):
            w.setContentsMargins(PAD, 0, 0, 0)
            words.addWidget(w)
        if r.pct is not None:                                 # (a layout with nothing but a hidden one would hold the words narrow)
            bar, line = QProgressBar(), QHBoxLayout()
            bar.setObjectName("setupbar")
            bar.setTextVisible(False)
            bar.setFixedHeight(max(4, round(4 * z)))
            line.setContentsMargins(PAD, round(3 * z), 0, 0)
            line.addWidget(bar)
            words.addLayout(line)
        lay.addWidget(spot, 0, Qt.AlignTop)
        lay.addLayout(words, 1)
        doing = {"now": (_("Jetzt hochladen"), _("Lädt nur dieses Video sofort hoch, auch in der Lobby und während einer Runde. Das kann "
                                                 "deinen Ping erhöhen und etwas Leistung kosten.")),
                 "wait": (_("Nach der Runde"), _("Hält diesen Upload an, bis Lobby und Runde vorbei sind."))}.get(r.now)
        line = QHBoxLayout()                                  # below the words: beside them they would hold them narrow
        line.setContentsMargins(0, round(2 * z), 0, 0)
        for what, (text, tip) in ((r.now, doing),) * bool(doing) + (
                ("out", (_("Herausnehmen"), _("Nimmt das Video aus der Warteschlange. Die Datei bleibt."))),) * r.out:
            b = QPushButton(text)
            b.setObjectName("newsgo")
            b.setCursor(Qt.PointingHandCursor)
            b.setAccessibleName(f"{text}: {r.title}")
            b.setToolTip(tip)
            b.clicked.connect(lambda _c=False, what=what: self._post("uploads", (what, r.key)))
            line.addWidget(b)
        line.addStretch(1)
        if line.count() > 1:
            words.addLayout(line)
        self._rows[r.key] = state, bar
        if r.path:
            self._spots[r.path] = spot
            self._show_picture(r.path)
        return box

    def _place(self):
        if self.release is not None:                          # beside the sentence the two buttons keep one line
            room, z = self.go.parentWidget(), qt_theme.current_zoom()
            for b in (self.older, self.go):
                b.ensurePolished()
            wide = self.parent().width() - 2 * round(MARGIN * z) >= TWO_FROM * z
            room.setMinimumWidth(self.older.sizeHint().width() + self.go.sizeHint().width() + round(8 * z) if wide else 0)
        super()._place()

    def _fill(self, r: Row):
        state, bar = self._rows[r.key]
        c = qt_theme.colours(qt_theme.current_dark())
        state.setText(r.words)
        state.setStyleSheet(f"color: {c['ok'] if r.level == 'ok' else c['warn'] if r.level == 'warn' else c['fg']};")
        if bar is not None:
            bar.setValue(r.pct)

    def _foot(self, z) -> QWidget:
        foot = super()._foot(z)
        self.later.setText(_("Während einer Runde lädt Fog Scout nur hoch, was du selbst startest."))
        self.later.setWordWrap(True)                          # a long sentence: two lines before it is cut
        foot.layout().setStretch(0, 1)
        foot.layout().setStretch(1, 0)
        self.older.setText(_("YouTube-Einstellungen"))
        self.go.setText(_("Schliessen"))
        return foot
