"""The editor's media library (1.16): the rounds, clips and imported files as a list with a picture, a name and a
line of facts each, a search field, a sort box and "Importieren"; a row is dragged onto the timeline
(qt_timeline.MIME) or opened with a double click. The pictures come from one ffmpeg key-frame seek per file in a
thread (``ThumbLoader``, never a Qt object there – qt_clip 1.8.66), cached below ``cache/clipthumbs`` so the next
editor shows them at once. The list itself is medialib.py (pure)."""
from __future__ import annotations

import hashlib
import os
import queue
import threading
import time

from PySide6.QtCore import QAbstractListModel, QMimeData, QModelIndex, QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
                               QListView, QStyle, QStyledItemDelegate, QToolButton, QVBoxLayout)

from . import clipedit, medialib, qt_icons, qt_theme
from .i18n import _
from .qt_common import Menu, guard_wheel
from .qt_timeline import MIME
from .pictures import open_picture

TILE_MIN, TILE_PAD = 116, 4          # px: the narrowest tile at 100 %, the room around its picture
THUMB_W, THUMB_H = 144, 81
THUMB_AT = 0.3                      # the picture from this share into the video (not the black first frame)
THUMB_MAX_S = 20.0                  # … but at most this many seconds in
BUSY_WAIT_S = 5.0                   # 1.57.100: a loader with busy() looks again this often while a round runs
CACHE_DIR = os.path.join("cache", "clipthumbs")
ITEM_ROLE = Qt.UserRole + 1
_MEM = {}                           # (path, size, mtime) -> PIL image, for the editors of one program run
_MEM_LOCK = threading.Lock()        # CR-011: the loaders of several editors share _MEM


def _cache_key(path: str) -> tuple:
    try:
        st = os.stat(path)
        return path, st.st_size, st.st_mtime_ns
    except OSError:
        return path, 0, 0


class ThumbLoader:
    """Pictures of videos in a thread: ``request(items)`` sets what to do (newest first), ``take()`` in the window
    thread gives (path, PIL image or None, seconds) – ``seconds`` probed for items that did not know their length."""

    def __init__(self, cache_dir: str | None, ffmpeg: str | None, ratio: float = 1.0, size=None, warm=False,
                 busy=None, elsewhere=None):
        """``size``: (width, height) in logical px the pictures are made for – the library's rows by default; the
        tiles of the recordings page ask for their own (1.57.97: they showed these 144 × 80 px pictures stretched
        to 390 px – blurred)."""
        self.cache_dir, self.ffmpeg = cache_dir, ffmpeg
        w, h = size or (THUMB_W * 2, THUMB_H * 2)
        self.box = (int(w * ratio), int(h * ratio)) if size else (int(THUMB_W * ratio) * 2, int(THUMB_H * ratio) * 2)
        self._small = size is None           # only the small pictures are kept in memory for every loader (_MEM)
        # 1.57.100 (user: "Clips-Vorschaubilder im Hintergrund bereits laden"): ``warm`` = only fill the cache –
        # a picture already there is not read, nothing is handed out; ``busy()`` true = wait (a round runs)
        self._warm, self._busy = bool(warm), busy
        self._elsewhere = elsewhere       # FSC-0132: ``elsewhere(path)``: on a drive that is not woken for a picture beside a round
        self._done: queue.Queue = queue.Queue()
        self._lock = threading.Condition()
        self._todo = []
        self._looked = False              # beside a round: none of what is asked for is made already
        self._thread = None
        self._stop = False
        self._pruned = False              # 1.16.1: old cache files go once per session (thumbs.prune)

    def request(self, items):
        with self._lock:
            self._todo = [(it.path, it.seconds) for it in items]
            self._looked = False
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(target=self._run, daemon=True, name="clip-library")
                self._thread.start()
            self._lock.notify()

    def take(self, limit: int = 8) -> list:
        out = []
        while len(out) < limit:
            try:
                out.append(self._done.get_nowait())
            except queue.Empty:
                break
        return out

    def stop(self):
        with self._lock:
            self._stop = True
            self._todo = []
            self._lock.notify()

    def _next(self):
        with self._lock:
            while not self._stop:
                if not self._todo:
                    if not self._lock.wait(20):
                        return None
                    continue
                if not self._held():
                    return self._todo.pop(0)
                # beside a running round only what is made already is shown. The others stay on the list, so that a later request
                # does not wait behind one of them; the disk is asked once for each request
                at = None if self._looked else next((i for i, (p, _s) in enumerate(self._todo) if self._made(p)), None)
                if at is not None:
                    return self._todo.pop(at)
                self._looked = True
                self._lock.wait(BUSY_WAIT_S)
            return None

    def _held(self) -> bool:
        return self._busy is not None and not self._warm and bool(self._busy())

    def _made(self, path: str) -> bool:
        """Asked beside a round only."""
        if self._elsewhere is not None and self._elsewhere(path):
            return False
        target = self._file(_cache_key(path))
        return bool(target) and os.path.isfile(target)

    def _file(self, key) -> str | None:
        if not self.cache_dir:
            return None
        name = hashlib.sha1(f"{key[0]}|{key[1]}|{key[2]}|{self.box}".encode("utf-8")).hexdigest()[:24] + ".jpg"
        return os.path.join(self.cache_dir, name)

    def _store(self, img, target: str) -> None:
        """CR-011 (code review): the cache picture complete or not at all – written under a temp name of its own
        (two editors' loaders made the same picture at once) and only into a cache folder that is no link."""
        import io
        from . import fsops
        try:
            if fsops.linked_root(self.cache_dir, 2):
                return
            os.makedirs(self.cache_dir, exist_ok=True)
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=85)
            fsops.write_atomic(target, buf.getvalue())
        except (OSError, ValueError):
            pass

    def _run(self):
        from PIL import Image
        from .recindex import STILL_EXTS
        from .thumbs import prune, thumbnail
        if not self._pruned and self.cache_dir:
            self._pruned = True
            try:
                prune(self.cache_dir)
            except Exception:
                pass
        while True:
            job = self._next()
            if job is None:
                with self._lock:
                    if self._stop or not self._todo:
                        self._thread = None
                        return
                continue
            path, seconds = job
            made = self._held() and self._made(path)
            while self._busy is not None and not made and not self._stop and self._busy():
                time.sleep(BUSY_WAIT_S)                    # never ffmpeg beside a running round
            if self._stop:                                 # 1.57.84: stopped meanwhile – no ffmpeg for this one
                with self._lock:
                    self._thread = None
                return
            key = _cache_key(path)
            if self._warm:
                target = self._file(key)
                if not target or os.path.isfile(target):
                    continue
                try:
                    info = clipedit.probe(path, self.ffmpeg)
                    if info.ok:
                        img = clipedit.frame_at(path, min(THUMB_MAX_S, info.duration * THUMB_AT), self.box[1], info,
                                                self.ffmpeg, keyframe=True)
                        if img is not None:
                            img.thumbnail(self.box, Image.LANCZOS)
                            self._store(img, target)
                except Exception:                          # one broken file never ends the thread
                    pass
                continue
            with _MEM_LOCK:
                img = _MEM.get(key) if self._small else None       # a small picture is no answer for a tile
            if img is None:
                target = self._file(key)
                if target and os.path.isfile(target):
                    try:
                        with open_picture(target) as im:
                            img = im.convert("RGB")
                    except (OSError, ValueError):
                        img = None
            try:
                if img is None and path.lower().endswith(STILL_EXTS):      # FSC-0111: a still is a picture itself, it has no length
                    img = thumbnail(path, self.box).convert("RGB")
                    if target:
                        self._store(img, target)
                elif img is None or seconds <= 0:
                    info = clipedit.probe(path, self.ffmpeg)
                    if info.ok:
                        seconds = seconds or info.duration
                        if img is None:
                            at = min(THUMB_MAX_S, info.duration * THUMB_AT)
                            img = clipedit.frame_at(path, at, self.box[1], info, self.ffmpeg, keyframe=True)
                            if img is not None:
                                img.thumbnail(self.box, Image.LANCZOS)
                                target = self._file(key)
                                if target:
                                    self._store(img, target)
                if img is not None and self._small:
                    with _MEM_LOCK:
                        _MEM[key] = img
                        if len(_MEM) > 400:
                            _MEM.pop(next(iter(_MEM)))
            except Exception:                              # one broken file never ends the thread
                img = None
            self._done.put((path, img, seconds))


class MediaModel(QAbstractListModel):
    """The rows: medialib.MediaItem each; drags carry the item's path."""

    def __init__(self):
        super().__init__()
        self.items = []
        self.thumbs = {}                 # path -> QPixmap
        self.current = None              # path of the recording open in the editor

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.items)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self.items):
            return None
        it = self.items[index.row()]
        if role == Qt.DisplayRole:
            return it.name
        if role == ITEM_ROLE:
            return it
        if role == Qt.ToolTipRole:
            return f"{it.name}\n{medialib.facts(it)}\n{it.path}"
        return None

    def flags(self, index):
        base = Qt.ItemIsEnabled | Qt.ItemIsSelectable
        return base | Qt.ItemIsDragEnabled if index.isValid() else base

    def mimeTypes(self):
        return [MIME, "text/plain"]

    def mimeData(self, indexes):
        mime = QMimeData()
        for idx in indexes:
            if idx.isValid():
                it = self.items[idx.row()]
                mime.setData(MIME, it.path.encode("utf-8"))
                mime.setText(it.path)
                break
        return mime

    def set_items(self, items):
        self.beginResetModel()
        self.items = list(items)
        self.endResetModel()

    def row_of(self, path: str) -> int:
        key = os.path.normcase(os.path.abspath(path))
        return next((i for i, it in enumerate(self.items) if it.key == key), -1)

    def set_thumb(self, path: str, pm: QPixmap, seconds: float = 0.0):
        self.thumbs[path] = pm
        row = self.row_of(path)
        if row >= 0:
            if seconds > 0 and self.items[row].seconds <= 0:
                self.items[row].seconds = seconds
            idx = self.index(row, 0)
            self.dataChanged.emit(idx, idx)


def tile_room(view) -> int:
    """The width Qt lays the tiles out in: always without the scroll bar, also while there is none."""
    return view.maximumViewportSize().width() - view.style().pixelMetric(QStyle.PM_ScrollBarExtent, None, view.verticalScrollBar()) - 1


class MediaDelegate(QStyledItemDelegate):
    def __init__(self, model: MediaModel, dark: bool, parent=None):
        super().__init__(parent)
        self.model_, self.dark = model, dark
        self._film = {}

    def tile(self, room: int) -> tuple:
        """(width, height) of one tile in a list ``room`` px wide: two beside each other, more when there is room."""
        zoom = qt_theme.current_zoom()
        n = max(1, int(room // (TILE_MIN * min(zoom, 1.2))))
        w = room // n
        return w, round((w - 2 * TILE_PAD) * 9 / 16 + 2 * TILE_PAD + 36 * zoom)

    @staticmethod
    def second_line(it, fm, room: int) -> tuple:
        """(date and time, what stands before it): rounds on the same map differ only in it, so it is never cut – where
        there is no room for both, the word before it is."""
        when = medialib.fmt_when(it.when)
        if not (it.project or it.kind == "montage"):
            return when, ""
        word = _("Projekt")
        if not when:
            return "", fm.elidedText(word, Qt.ElideRight, room)
        dot = " · "
        left = room - fm.horizontalAdvance(dot + when)
        word = fm.elidedText(word, Qt.ElideRight, left) if left > 0 else ""
        return when, word + dot if len(word) > 1 else ""

    def sizeHint(self, option, index):
        return QSize(*self.tile(tile_room(self.parent())))

    def paint(self, p, option, index):
        c = qt_theme.colours(self.dark)
        it = index.data(ITEM_ROLE)
        if it is None:
            return
        zoom = qt_theme.current_zoom()
        r = QRectF(option.rect).adjusted(TILE_PAD, TILE_PAD, -TILE_PAD, -TILE_PAD)
        p.save()
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        selected, hover = bool(option.state & QStyle.State_Selected), bool(option.state & QStyle.State_MouseOver)
        here = it.key == (self.model_.current or "")
        pr = QRectF(r.left(), r.top(), r.width(), r.width() * 9 / 16)
        path = QPainterPath()
        path.addRoundedRect(pr, 6, 6)
        p.setClipPath(path)
        p.fillRect(pr, QColor(c["field"]))
        pm = self.model_.thumbs.get(it.path)
        if pm is not None and not pm.isNull():
            s = max(pr.width() / pm.width(), pr.height() / pm.height())
            w, h = pr.width() / s, pr.height() / s
            p.drawPixmap(pr, pm, QRectF((pm.width() - w) / 2, (pm.height() - h) / 2, w, h))
        else:
            icon = qt_icons.pixmap("film", c["dim"], 18, option.widget.devicePixelRatioF() if option.widget else 1.0)
            p.drawPixmap(int(pr.center().x() - 9), int(pr.center().y() - 9), icon)
        p.setClipping(False)
        font = QFont(option.font)
        font.setPixelSize(round(11 * zoom))
        p.setFont(font)
        if it.seconds > 0:                                   # its length in the corner
            text = medialib.fmt_len(it.seconds)
            fm = p.fontMetrics()
            chip = QRectF(0, 0, fm.horizontalAdvance(text) + 10, fm.height() + 2)
            chip.moveBottomRight(QPointF(pr.right() - 5, pr.bottom() - 5))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, 175))
            p.drawRoundedRect(chip, 4, 4)
            p.setPen(QColor("#ffffff"))
            p.drawText(chip, Qt.AlignCenter, text)
        if here or selected or hover:
            p.setPen(QPen(QColor(c["accent"] if here else c["head"] if selected else c["dim"]), 2 if here or selected else 1))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(pr.adjusted(1, 1, -1, -1), 5, 5)
        p.setPen(QColor(c["head"] if here or selected else c["fg"]))
        p.drawText(QRectF(r.left() + 1, pr.bottom() + 3, r.width() - 2, 18 * zoom), Qt.AlignLeft | Qt.AlignVCenter,
                   p.fontMetrics().elidedText(it.name, Qt.ElideRight, int(r.width() - 2)))
        when, word = self.second_line(it, p.fontMetrics(), int(r.width() - 2))
        p.setPen(QColor(c["dim"]))
        p.drawText(QRectF(r.left() + 1, pr.bottom() + 3 + 16 * zoom, r.width() - 2, 16 * zoom),
                   Qt.AlignLeft | Qt.AlignVCenter, word + when)
        p.restore()


class MediaLibrary(QFrame):
    """The panel: search, sort and import on top, the list below."""
    opened = Signal(object)              # a MediaItem the user wants on the timeline
    shown = Signal(object)               # … shown in Explorer

    def __init__(self, dark: bool, cache_dir: str | None, ffmpeg: str | None, ratio: float = 1.0):
        super().__init__()
        self.dark = dark
        self.setObjectName("panel")
        self.items = []
        self.extra = []                  # imported files of this session
        self.model = MediaModel()
        self.loader = ThumbLoader(cache_dir, ffmpeg, ratio)
        self.ratio = ratio
        self._dialog = None
        self._menu = None
        c = qt_theme.colours(dark)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 8, 10)
        lay.setSpacing(8)
        head = QHBoxLayout()
        head.setSpacing(6)
        title = QLabel(_("Bibliothek"))
        title.setProperty("class", "section")
        head.addWidget(title)
        head.addStretch()
        self.import_btn = QToolButton()
        self.import_btn.setObjectName("toolbtn")
        self.import_btn.setIcon(qt_icons.icon("import", c["fg"], c["head"], c["fg_dis"], c["on_accent"], ratio=ratio))
        self.import_btn.setToolTip(_("Videodatei importieren – sie erscheint in der Bibliothek und lässt sich wie "
                                     "eine Aufnahme öffnen."))
        self.import_btn.setAutoRaise(True)
        self.import_btn.setFocusPolicy(Qt.NoFocus)
        self.import_btn.clicked.connect(self.import_files)
        head.addWidget(self.import_btn)
        lay.addLayout(head)
        row = QHBoxLayout()
        row.setSpacing(6)
        self.search = QLineEdit()
        self.search.setObjectName("search")
        self.search.setPlaceholderText(_("Suchen …"))
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._refill)
        row.addWidget(self.search, 1)
        self.sort_box = guard_wheel(QComboBox())
        self.sort_box.setObjectName("sort")
        self.sort_box.setFocusPolicy(Qt.NoFocus)
        for key, label in medialib.SORTS:
            self.sort_box.addItem(_(label), key)
        self.sort_box.setToolTip(_("Sortierung der Bibliothek."))
        self.sort_box.currentIndexChanged.connect(self._refill)
        row.addWidget(self.sort_box)
        lay.addLayout(row)
        self.view = QListView()
        self.view.setObjectName("media")
        self.view.setModel(self.model)
        self.view.setItemDelegate(MediaDelegate(self.model, dark, self.view))
        self.view.setUniformItemSizes(True)
        self.view.setViewMode(QListView.IconMode)
        self.view.setMovement(QListView.Static)
        self.view.setResizeMode(QListView.Adjust)
        self.view.setSpacing(0)
        self.view.setDragEnabled(True)
        self.view.setDragDropMode(QAbstractItemView.DragOnly)
        self.view.setSelectionMode(QAbstractItemView.SingleSelection)
        self.view.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.view.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.view.setMouseTracking(True)
        self.view.setFrameShape(QFrame.NoFrame)
        self.view.setFocusPolicy(Qt.NoFocus)
        self.view.setContextMenuPolicy(Qt.CustomContextMenu)
        self.view.customContextMenuRequested.connect(self._menu_at)
        self.view.doubleClicked.connect(lambda idx: self._open(idx))
        lay.addWidget(self.view, 1)
        self.empty = QLabel(_("Keine Aufnahmen – OBS-Aufnahmen und Clips erscheinen hier, „Importieren“ holt eine "
                              "andere Videodatei."))
        self.empty.setProperty("class", "dim")
        self.empty.setWordWrap(True)
        self.empty.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.empty, 1)              # 1.17: in the middle of the panel, not above a floating count
        self.count = QLabel("")
        self.count.setProperty("class", "dim")
        lay.addWidget(self.count)
        self._refill()

    # ---- data
    def set_items(self, items, current: str | None = None):
        self.items = list(items)
        if current is not None:
            self.model.current = os.path.normcase(os.path.abspath(current))
        self._refill()

    def set_current(self, path: str):
        self.model.current = os.path.normcase(os.path.abspath(path))
        self.view.viewport().update()

    def all_items(self) -> list:
        seen, out = set(), []
        for it in self.extra + self.items:
            if it.key not in seen:
                seen.add(it.key)
                out.append(it)
        return out

    def item_for(self, path: str):
        key = os.path.normcase(os.path.abspath(path))
        return next((it for it in self.all_items() if it.key == key), None)

    def _refill(self, *_a):
        shown = medialib.sort_items(medialib.filter_items(self.all_items(), self.search.text()),
                                    self.sort_box.currentData() or "new")
        self.model.set_items(shown)
        self.empty.setVisible(not shown and not self.search.text())
        self.view.setVisible(bool(shown) or bool(self.search.text()))
        self.count.setText(_("{n} Einträge", n=len(shown)) if len(shown) != 1 else _("1 Eintrag"))
        self.count.setVisible(bool(shown) or bool(self.search.text()))
        self.loader.request([it for it in shown if it.path not in self.model.thumbs])

    def pump(self):
        """Window thread: finished pictures into the model."""
        for path, img, seconds in self.loader.take():
            if img is None:
                pm = QPixmap()
            else:
                w, h = img.size
                data = img.convert("RGB").tobytes()
                pm = QPixmap.fromImage(QImage(data, w, h, w * 3, QImage.Format_RGB888).copy())
                pm.setDevicePixelRatio(self.ratio * 2)
            self.model.set_thumb(path, pm, seconds)
            it = self.item_for(path)
            if it is not None and seconds > 0 and it.seconds <= 0:
                it.seconds = seconds

    # ---- actions
    def _open(self, idx):
        it = idx.data(ITEM_ROLE) if idx is not None and idx.isValid() else None
        if it is not None:
            self.opened.emit(it)

    def _menu_at(self, pos):
        idx = self.view.indexAt(pos)
        it = idx.data(ITEM_ROLE) if idx.isValid() else None
        if it is None:
            return
        menu = Menu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        menu.addAction(_("Auf der Zeitleiste öffnen")).triggered.connect(lambda _c=False: self.opened.emit(it))
        menu.addAction(_("Im Explorer zeigen")).triggered.connect(lambda _c=False: self.shown.emit(it))
        self._menu = menu
        menu.popup(self.view.viewport().mapToGlobal(pos))

    def import_files(self):
        """Qt's own non-modal file dialog (no second message loop); the files join the list for this session."""
        start = os.path.dirname(self.items[0].path) if self.items else os.path.expanduser("~")
        dlg = QFileDialog(self, _("Videodatei importieren"), start,
                          _("Videos") + " (*.mp4 *.mkv *.mov *.webm *.flv *.ts *.m4v *.avi);;* (*.*)")
        dlg.setOption(QFileDialog.DontUseNativeDialog, True)
        dlg.setFileMode(QFileDialog.ExistingFiles)
        dlg.filesSelected.connect(self.add_files)
        dlg.open()
        self._dialog = dlg

    def add_files(self, paths):
        added = None
        for path in paths or ():
            if not path or not os.path.isfile(path):
                continue
            if self.item_for(path) is None:
                it = medialib.from_file(path)
                self.extra.insert(0, it)
                added = it
        self._refill()
        if added is not None:
            row = self.model.row_of(added.path)
            if row >= 0:
                self.view.setCurrentIndex(self.model.index(row, 0))
        return added

    def closeEvent(self, e):
        self.loader.stop()
        super().closeEvent(e)
