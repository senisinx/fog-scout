"""Small helpers shared by the Qt pages and views (labels, cards, tooltips, pixmaps, scroll pages).
"""
from __future__ import annotations

import logging
import os
import re
import sys
import threading

from PIL import Image
from PySide6.QtCore import QEvent, QObject, QStandardPaths, Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (QAbstractScrollArea, QAbstractSlider, QAbstractSpinBox, QApplication, QComboBox, QFileDialog, QFrame, QHBoxLayout, QMenu,
                               QLabel, QScrollArea, QVBoxLayout, QWidget)

from . import qt_layouts
from . import qt_theme           # 1.24.6: at module level – an import statement in set_glyph cost ~1.9 µs per call
from .i18n import N_, _

log = logging.getLogger("fogscout")
qt_layouts.layouts_forget()


OWN_FILES = [False]          # the setting "own_file_window"
_files_open: list = []       # the file windows open now: kept alive, and closed before the program ends
_files_at = [""]            # … the folder the program was in before them


def windows_files() -> bool:
    """Whether the file window is the one of Windows. Never with administrator rights: the additions other programs
    put into it run in this process, they would get these rights too."""
    from . import launch
    return sys.platform == "win32" and not OWN_FILES[0] and not launch.elevated()


def ask_file(parent, mode: str, title: str, start: str, filters: str, done, suffix: str = ""):
    """Asks for a file ("open", "save"), several ("many") or a folder ("dir"); ``done(path, list or None)`` comes once,
    not at all when the window it belongs to goes.
    Only ever ``open()``: Windows' window then has a thread of its own, the program's loop goes on – ``exec()`` and
    Qt's getOpenFileName would stop the overlay and the detection."""
    if not os.path.isabs(start or ""):                # else it begins in the program's own folder
        home = next((p for p in map(QStandardPaths.writableLocation, (QStandardPaths.DocumentsLocation, QStandardPaths.HomeLocation))
                     if p and os.path.isdir(p)), "")
        start = os.path.join(home, start or "")
    dlg = QFileDialog(parent, title, start, filters)
    dlg.setOption(QFileDialog.DontUseNativeDialog, not windows_files())
    dlg.setAcceptMode(QFileDialog.AcceptSave if mode == "save" else QFileDialog.AcceptOpen)
    dlg.setFileMode({"dir": QFileDialog.Directory, "save": QFileDialog.AnyFile, "many": QFileDialog.ExistingFiles}.get(
        mode, QFileDialog.ExistingFile))
    if mode == "dir":
        dlg.setOption(QFileDialog.ShowDirsOnly, True)
    if suffix:
        dlg.setDefaultSuffix(suffix)
    told = []
    if not _files_open:
        _files_at[0] = os.getcwd()

    def over():
        told.append(True)
        _files_open[:] = [d for d in _files_open if d is not dlg]
        try:
            if os.getcwd() != _files_at[0]:           # Windows' window may move it into the folder picked
                os.chdir(_files_at[0])
        except OSError:
            pass

    def finish(picked):
        if not told:
            over()
            done(picked)
    dlg.setAttribute(Qt.WA_DeleteOnClose)             # gone when closed (each one stayed until the end)
    dlg.filesSelected.connect(lambda paths: finish(list(paths) if mode == "many" else paths[0] if paths else None))
    dlg.finished.connect(lambda *_a: finish(None))    # … also after something without a path was picked (a phone, an address)
    dlg.destroyed.connect(lambda *_a: told or over())                # with the window it belongs to, unanswered
    _files_open.append(dlg)
    dlg.open()
    return dlg


def asking(dlg) -> bool:
    """Is this file window still open?"""
    return dlg is not None and any(d is dlg for d in _files_open)


def close_files():
    """Before the program ends: no file window stays behind."""
    for dlg in list(_files_open):
        try:
            dlg.reject()
        except RuntimeError:                          # its window is gone, and it with it
            pass
    _files_open.clear()


class Channel:
    """One kind of message: ``emit`` from any thread only queues it, the ``connect``-ed handlers run in the GUI
    thread when the window's pump drains the bridge (the same names as Qt signals)."""

    def __init__(self, bridge, name):
        self._bridge, self._name = bridge, name

    def emit(self, *args):
        self._bridge.put(self._name, args)

    def connect(self, fn):
        self._bridge.handlers.setdefault(self._name, []).append(fn)


class Bridge:
    """What worker threads hand to a window – never a QObject. 1.8.66 (clip editor) and 1.38.3 (image editor): a
    thread that emitted a Qt signal on an object of a window closed meanwhile raised "Signal source has been
    deleted", and when the deletion fell into the emit itself the whole program went down. The threads touch no Qt
    object: they append to a plain locked queue, the window's own QTimer (it dies with the window) drains it."""
    NAMES: tuple = ()
    LATEST: tuple = ()          # pictures: only the newest of a batch is handled
    AFTER_CLOSE: tuple = ()     # kinds a closed window still handles
    LABEL = "Fenster"           # in the log line of a failing handler

    def __init__(self, names: tuple = ()):
        self._lock = threading.Lock()
        self._queue = []
        self.handlers = {}
        for name in names or self.NAMES:
            setattr(self, name, Channel(self, name))

    def put(self, name, args):
        with self._lock:
            self._queue.append((name, args))

    def clear(self, keep=()):
        """Drop what is queued – but the kinds in ``keep``."""
        with self._lock:
            self._queue = [m for m in self._queue if m[0] in keep]

    def pending(self) -> bool:
        with self._lock:
            return bool(self._queue)

    def of_kind(self, name, args):
        """What takes the place of what in a batch (``LATEST``)."""
        return name

    def drain(self):
        """Run the handlers of everything queued so far (GUI thread); of the pictures only the newest per kind (of_kind)."""
        with self._lock:
            batch, self._queue = self._queue, []
        last = {self.of_kind(name, args): i for i, (name, args) in enumerate(batch) if name in self.LATEST}
        for i, (name, args) in enumerate(batch):
            if name in self.LATEST and last[self.of_kind(name, args)] != i:
                continue
            for fn in self.handlers.get(name, ()):
                try:
                    fn(*args)
                except Exception:
                    log.exception("%s: %s", self.LABEL, name)


# 1.24 (phase 2, prompt_phase2.md): one line under each page's title – what the page is for
OVERVIEW_MINIMAL = N_("Status und aktuelle Map auf einen Blick")      # FSC-0081
PAGE_SUBTITLES = {
    "overview": N_("Status, aktuelle Map und deine Runden auf einen Blick"),
    "maps": N_("Alle Callout-Karten – ansehen, von Hand einblenden, eigene Bilder und Notizen"),
    "overlay": N_("Was im Spiel erscheint, wo und wie gross"),
    "stats": N_("Deine Runden, Kills und Wartezeiten – nur auf diesem PC gespeichert"),
    "recordings": N_("Runden, Clips und Screenshots – abspielen, schneiden, aufräumen"),
    "calc": N_("Perks kombinieren und ausrechnen, was sie nach Diminishing Returns bringen"),
    "duel": N_("Chase-Uhr für 1v1 – Zeiten, Spielstand und Anzeigetafel im Spiel"),
    "timers": N_("Countdowns für Unhook-Schutz und Perks – starten, zurücksetzen, Tasten"),
    "server": N_("Festlegen, in welchen Regionen DBD Matches sucht"),
    "settings": N_("Alles, was Fog Scout tut – suchen mit Strg+F"),
    "log": N_("Was das Programm gemacht hat – zum Nachlesen und für die Fehlersuche"),
}


SLIDER_MAX = 420                  # px (logical): longest slider (overlay position, size, opacity)


class WheelGuard(QObject):
    """The mouse wheel scrolls the page, never a setting (1.64.8, user: scrolling the page changed some random
    field). Qt hands the wheel to the combo box or slider under the mouse; here it goes to the page's scroll bar.
    1.11.13: installed on those widgets only (``guard_wheel``) – on the whole application every Qt event of every
    widget went through this Python method (~14 000 while the statistics page was built)."""

    def eventFilter(self, obj, event):
        if event.type() != QEvent.Wheel or not isinstance(obj, (QComboBox, QAbstractSlider, QAbstractSpinBox)):
            return False
        if isinstance(obj, QAbstractSlider) and obj.inherits("QScrollBar"):
            return False                               # the scroll bars themselves scroll as usual
        area = obj.parentWidget()
        while area is not None and not isinstance(area, QAbstractScrollArea):
            area = area.parentWidget()
        if area is not None:
            QApplication.sendEvent(area.verticalScrollBar(), event)
        return True                                    # the setting never changes


_WHEEL_GUARD = None                                    # kept here: Python would free the filter otherwise


def guard_wheel(w):
    """``w`` (a combo box, slider or spin box) no longer takes the mouse wheel – every one the windows create."""
    global _WHEEL_GUARD
    if _WHEEL_GUARD is None:
        _WHEEL_GUARD = WheelGuard()
    w.installEventFilter(_WHEEL_GUARD)
    return w


def pixmap_from_pil(img: Image.Image, height: int, ratio: float = 1.0) -> QPixmap:
    """Map picture (PIL, RGBA) -> QPixmap ``height`` logical px tall, sharp on scaled screens."""
    img = img.convert("RGBA")
    h = max(1, round(height * ratio))
    w = max(1, round(img.width * h / img.height))
    # 1.3.3: reducing_gap shrinks in big integer steps first (a 1440-px card to a 120-px preview: ~5× faster,
    # the same picture to the eye)
    img = img.resize((w, h), Image.LANCZOS, reducing_gap=2.0 if h < img.height else None)
    data = img.tobytes("raw", "RGBA")
    pm = QPixmap.fromImage(QImage(data, w, h, 4 * w, QImage.Format_RGBA8888).copy())
    pm.setDevicePixelRatio(ratio)
    return pm


ZWSP = "\u200b"


def soft_wrap(text: str, run: int = 16) -> str:
    """1.28 (audit F5): a zero-width space into every stretch longer than ``run`` characters without a space – a
    word-wrapped QLabel can only break at spaces, so a long URL or a run of letters from outside widened the layout.
    16, not 32: with the Windows font 32 wide letters took ~296 px, more than the editor's inspector (CI 1.28)."""
    out, n = [], 0
    for ch in str(text or ""):
        n = 0 if ch.isspace() else n + 1
        if n > run:
            out.append(ZWSP)
            n = 1
        out.append(ch)
    return "".join(out)


class OwnedLabel(QLabel):
    """FSC-0028: a status line that knows whose words it shows (``owner``, askai.Shown) – never told from the words."""
    owner = None

    def setText(self, text, owner=None):         # noqa: N802 – Qt's name
        self.owner = owner
        super().setText(text)


class PlainLabel(OwnedLabel):
    """1.28 (audit F5): a label for text from outside (Claude's answers): always plain text – "<b>…</b>" or a link is
    shown as typed, never rendered –, wrapped, and long runs without spaces broken (soft_wrap); selectable, never a
    link that could be clicked."""

    def __init__(self, text="", cls=None):
        super().__init__()
        self.setTextFormat(Qt.PlainText)
        self.setWordWrap(True)
        self.setTextInteractionFlags(Qt.TextSelectableByMouse)
        if cls:
            self.setProperty("class", cls)
        self.setText(text)

    def setText(self, text, owner=None):         # noqa: N802 – Qt's name
        super().setText(soft_wrap(text), owner)


def plain_tip(text: str) -> str:
    """FSC-0022 (F07): a tooltip with words from outside (an AI's reason). Qt shows a tooltip with a tag as HTML and has
    no switch for it – so a text with "<" is given as HTML that says exactly these characters."""
    if "<" not in text:
        return text
    import html
    return "<qt>" + html.escape(text).replace("\n", "<br>") + "</qt>"


def ai_changed():
    """FSC-0028 (8): the service, the key or a permission may be another – every open window that asks a service drops what
    it shows of an answer from before."""
    from PySide6.QtWidgets import QApplication
    for w in QApplication.topLevelWidgets():
        if hasattr(w, "claude_key"):
            w._claude_refresh()


def relabel(texts: dict):
    """FSC-0016: every widget that shows one of the texts (label, button, box, tab, placeholder, tooltip) shows the new
    one – all windows open now (i18n.set_ai: another AI service). An editor also forgets a talk begun with the
    other service and an answer still on its way (``_claude_refresh``), and asks again whether it may ask."""
    from PySide6.QtWidgets import QAbstractButton, QApplication, QGroupBox, QLineEdit, QTabWidget
    ai_changed()                                          # first: a window knows its answer by the words it shows
    both = {soft_wrap(a): b for a, b in texts.items()} | {a.upper(): b.upper() for a, b in texts.items()} | texts

    def swap(read, write):
        new = both.get(read())
        if new is not None:
            write(new)
    for w in QApplication.allWidgets():
        swap(w.toolTip, w.setToolTip)
        if hasattr(w, "set_full_text"):                   # a button that shortens its text itself
            swap(w.full_text, w.set_full_text)
        elif isinstance(w, (QLabel, QAbstractButton)):
            swap(w.text, w.setText)
        elif isinstance(w, QGroupBox):
            swap(w.title, w.setTitle)
        elif isinstance(w, QLineEdit):
            swap(w.placeholderText, w.setPlaceholderText)
        elif isinstance(w, QTabWidget):
            for i in range(w.count()):
                swap(lambda i=i: w.tabText(i), lambda t, i=i: w.setTabText(i, t))
    for w in QApplication.topLevelWidgets():
        if hasattr(w, "_claude_talk"):                    # ai_changed said so when a talk or a question ended with it
            w._claude_talk = None


def _label(text="", cls=None, wrap=False):
    w = QLabel()
    # 1.57.62 (security review): Qt's AutoText renders a text with a tag as HTML – <img src="..."> loads that path
    # (checked with a local file; a network path would make Windows contact that share), for a name from an imported
    # match file, say. No label here is meant as HTML (no tag in any program text): every one shows its text as is.
    w.setTextFormat(Qt.PlainText)
    w.setText(text)
    if cls:
        w.setProperty("class", cls)
    if wrap:
        w.setWordWrap(True)
    if cls == "sub":
        w.setIndent(0)                  # its padding gave it Qt's automatic indent: 3 px off the rows below
    return w


def copy_files(paths) -> bool:
    """1.8.60: files onto the clipboard, as Explorer's "Copy" does – Ctrl+V in Discord or Explorer pastes them. FSC-0080:
    False when they are not there afterwards (another program holds the clipboard)."""
    from PySide6.QtCore import QMimeData, QUrl
    from PySide6.QtGui import QGuiApplication
    data, urls = QMimeData(), [QUrl.fromLocalFile(p) for p in paths]
    data.setUrls(urls)
    board = QGuiApplication.clipboard()
    board.setMimeData(data)
    there = board.mimeData()
    return there is not None and there.urls() == urls


class TitleRow(QFrame):
    """FSC-0081: the title of a card or of a part of a page, with the fine line of the style sheet under the whole row.
    What belongs beside the title (a button, a note, a card's grip) goes into ``row`` and so stands above the line.
    ``wrap``: a long title wraps and takes the free width; without it the free width is the caller's. Hidden and shown
    as a whole; ``text``/``setText`` are the title's."""

    LINE_GAP = 5                        # px between the row and its line

    def __init__(self, text="", wrap=True):
        super().__init__()
        self.setProperty("class", "titlerow")
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, self.LINE_GAP + 1)
        self.label = _label(text, "h2", wrap)
        self.row.addWidget(self.label, 1 if wrap else 0)

    def text(self) -> str:
        return self.label.text()

    def setText(self, text: str):                         # noqa: N802 – like QLabel
        self.label.setText(text)


def be_bare(w, on: bool, words: str = ""):
    """FSC-0111: a button that is only its sign; ``words`` name it for screen readers."""
    if on and w.accessibleName() != words:
        w.setAccessibleName(words)
    if bool(w.property("bare")) != on:
        w.setProperty("bare", on)
        w.style().unpolish(w)
        w.style().polish(w)


def set_glyph(w, name, primary=False, tone="fg"):
    """1.24 (phase 2): a drawn sign (qt_icons) on a button in the colours of the theme now – set again only when the
    sign, the mode, the accent or the screen's pixel ratio changed (show_control runs on every refresh). The name is
    kept as the property "glyph" (the search knows a closed fold by "chevron_right"). ``tone`` "dim": a quiet sign
    that turns to the accent with the keyboard focus (the rounds' ▶ on the overview). 1.24.5: what was asked is
    kept (``_glyph_args``) – refresh_glyphs draws signs made before the theme was known, or on another screen."""
    ratio = w.devicePixelRatioF() or 1.0
    side = qt_theme.icon_px(qt_theme.ICON["m"])                    # 1.55.7: grows with the text zoom
    key = (name, bool(primary), tone, ratio, side, qt_theme.look_key())   # 1.24.5: no palette built just to compare
    if w.__dict__.get("_glyph_key") == key:             # (getattr of a missing name on a Qt widget: 3.7 µs)
        return                                          # (_glyph_args is part of the key – unchanged on a hit)
    w._glyph_args = (name, bool(primary), tone)
    from PySide6.QtCore import QSize
    from PySide6.QtGui import QIcon
    from . import qt_icons
    c = qt_theme.colours(qt_theme.current_dark())
    normal = c["on_accent"] if primary else c["dim"] if tone == "dim" else c["fg"]
    w._glyph_key = key
    w.setProperty("glyph", name or "")
    if not name:
        w.setIcon(QIcon())
        return
    w.setIcon(qt_icons.icon(name, normal, active=c["accent"] if tone == "dim" else None, disabled=c["fg_dis"],
                            size=side, ratio=ratio))
    w.setIconSize(QSize(side, side))


def refresh_glyphs(root):
    """1.24.5 (review): signs set once – on pages built before MainWindow.apply_theme (overview, maps) or before the
    window moved to a screen with another scale – drawn again in the colours and pixel ratio of now. Called on a
    theme change and on QEvent.DevicePixelRatioChange; the model's buttons follow on their own (show_control)."""
    from PySide6.QtWidgets import QAbstractButton
    for w in root.findChildren(QAbstractButton):
        args = w.__dict__.get("_glyph_args")
        if args and args[0]:
            set_glyph(w, *args)


class Menu(QMenu):
    """The program's popup menu (1.65, user: "die context action darunter auch nicht"): one look everywhere (QMenu in
    qt_theme.stylesheet), round corners – they need a window without a frame that lets the background through."""

    def __init__(self, *args):
        super().__init__(*args)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.aboutToShow.connect(self._room)

    def _room(self):
        """Room left of the words only where a line has a tick or a picture there."""
        signs = any(a.isCheckable() or not a.icon().isNull() for a in self.actions())
        if bool(self.property("signs")) != signs:
            self.setProperty("signs", signs)
            self.style().unpolish(self)
            self.style().polish(self)

    def sizeHint(self):
        self._room()
        return super().sizeHint()

    def popup(self, *args):
        self._room()
        super().popup(*args)

    def addMenu(self, *what):
        """A submenu by its title, or its icon and title: one made by Qt would be a plain QMenu."""
        sub = Menu(what[-1], self)
        if len(what) > 1:
            sub.setIcon(what[0])
        super().addMenu(sub)
        return sub


def drop_sign(b, up=False, primary=False):
    """The button ``b`` opens something: a drawn chevron right of its words, not the sign ▾ of some font."""
    b.setLayoutDirection(Qt.RightToLeft)                      # Qt draws a button's picture on the leading side
    set_glyph(b, "chevron_up" if up else "chevron_down", primary)


def _tip(label: str) -> str:
    """Hover text of a button of the window itself (tooltip.TIPS, by German label)."""
    from .tooltip import tip_for_label
    return tip_for_label(_(label)) or ""


def _card():
    f = QFrame()
    f.setProperty("class", "card")
    return f


def _set(widget, text):
    if widget.text() != text:
        widget.setText(text)


def steady_text(label, text: str, like: str | None = None):
    """1.63.37 (user: "hier vibriert das fenster irgendwie", the recordings while one played): ``text`` with running digits –
    in Segoe UI Variable a 1 is narrower than the others, so a time was up to 6 px wider or narrower ten times a second, and
    what stood beside it moved. The label is as wide as the widest digits need. ``like``: a longer text it has to hold as well."""
    label.ensurePolished()
    fm = label.fontMetrics()
    widest = max("0123456789", key=fm.horizontalAdvance)
    key = tuple(re.sub("[0-9]", widest, t) for t in (text, like or text)), label.font().key()
    if label.__dict__.get("_dbdms_steady") != key:
        label.__dict__["_dbdms_steady"] = key
        label.setMinimumWidth(0)                        # (QLabel.sizeHint is never below it)
        need = 0
        for t in key[0]:
            label.setText(t)
            need = max(need, label.sizeHint().width())
        label.setMinimumWidth(need)
    label.setText(text)


def on_zoom(widget, fn):
    """1.55.7: a size that follows the text zoom – ``fn(zoom)`` now and again whenever the zoom changes while the
    window runs (MainWindow.apply_theme → ``rezoom``). Sizes set once at build kept the zoom of the start: a switch
    to 150 % left the calculator's choices and names at their old widths, the texts cut."""
    fn(qt_theme.current_zoom())
    widget.__dict__.setdefault("_dbdms_zoom", []).append(fn)


def rezoom(root, zoom: float) -> int:
    """Run the ``on_zoom`` functions of ``root`` and every widget below it; how many ran."""
    n = 0
    for w in [root] + root.findChildren(QWidget):
        for fn in w.__dict__.get("_dbdms_zoom", ()):
            fn(zoom)
            n += 1
    return n


def steady_scroll(sa):
    """1.8.24 (user: "das GUI springt ab und zu kurz nach links und wieder zurück"): a page close to the window's
    height got its scroll bar for a moment whenever a line came and went – everything moved left by its width and
    back. The bar is always there; without anything to scroll its handle is invisible (``idle``)."""
    sa.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
    bar = sa.verticalScrollBar()

    def idle(_lo=0, hi=None):
        on = (bar.maximum() if hi is None else hi) <= 0
        if bar.property("idle") != on:
            bar.setProperty("idle", on)
            bar.style().unpolish(bar)
            bar.style().polish(bar)
    bar.rangeChanged.connect(idle)
    idle()
    return sa


# 1.57.81 (user picked "sechs Seiten"): pages that are no row of the navigation – the log (the button at the navigation's
# foot opens it). The calculator (1.57.101) and the server (FSC-0120) have their row again
NAV_HIDDEN = ("log",)


HISTORY_MAX = 50                   # places the window's back/forward keeps


class PageHistory:
    """FSC-0012: where the user was in the control window, like a browser's history – pure, no Qt in it. A place is
    (page key, section): the section = the tabs open on that page, outer first, () for a page without any. ``top``
    is the place now; only in memory."""

    def __init__(self, first=("", ()), limit: int = HISTORY_MAX):
        self._limit = max(1, limit)
        self.places, self.at = [first], 0

    @property
    def top(self):
        return self.places[self.at]

    def visit(self, place):
        """The user went to ``place``: a new entry, what lay ahead is dropped. The place already on display: none."""
        if place == self.top:
            return
        self.places[self.at + 1:] = [place]
        del self.places[:-self._limit]
        self.at = len(self.places) - 1

    def correct(self, place):
        """The entry on display really is ``place`` (its section became known only now, or is gone): no new entry,
        what lies ahead stays; never the same place twice in a row."""
        self.places[self.at] = place
        if self.at + 1 < len(self.places) and self.places[self.at + 1] == place:
            del self.places[self.at + 1]
        if self.at and self.places[self.at - 1] == place:
            del self.places[self.at]
            self.at -= 1

    def find(self, step: int, leads=lambda _place: True):
        """Index of the next entry back (``step`` -1) or ahead (+1) that ``leads`` anywhere; None without one."""
        i = self.at + step
        while 0 <= i < len(self.places):
            if leads(self.places[i]):
                return i
            i += step
        return None

    def go(self, index: int):
        """Stand on entry ``index`` (from ``find``); its place."""
        self.at = index
        return self.top


def page_head(title: str, page_key: str = "") -> QVBoxLayout:
    """1.24: a page's title and the line under it (PAGE_SUBTITLES) – close together, apart from the page."""
    head = QVBoxLayout()
    head.setContentsMargins(0, 0, 0, 0)
    head.setSpacing(2)
    head.addWidget(_label(title, "h1", wrap=True))       # FSC-0061: "Einrichtung: Aufnahmen mit OBS" in a small window
    sub = PAGE_SUBTITLES.get(page_key)
    if sub:
        head.addWidget(_label(_(sub), "subtitle", wrap=True))
    return head


def _beside_title(head, controls: QWidget):
    """FSC-0125: a page's own controls at the right end of its title where both fit, else below it."""
    from PySide6.QtWidgets import QSizePolicy
    words = QWidget()
    words.setLayout(head)
    labels = [head.itemAt(i).widget() for i in range(head.count())]
    qt_layouts.forget_items(head)
    words.natural_width = lambda: max(min(w.fontMetrics().horizontalAdvance(w.text()), round(420 * qt_theme.current_zoom()))
                                      for w in labels) + 4
    policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
    policy.setHeightForWidth(True)
    words.setSizePolicy(policy)
    for part in (words, controls):         # the row asks each for its height at the width it gets; their own minimum is that
        part.setMinimumHeight(1)           # of a narrow column of text: the page then scrolled for nothing (FSC-0128)
    rows = qt_layouts.HeadRows(spacing=8)
    rows.addWidget(words)
    rows.addWidget(controls)
    return rows


def _scroll_page(title, scroll=True, page_key="", controls=None):
    """(page, body layout): a page that scrolls as a whole, with its title on top (``scroll`` False: a page that
    fits the window, its parts scroll on their own); 1.24: the page's purpose under the title (``page_key``);
    FSC-0125: ``controls`` beside the title."""
    page = QWidget()
    page.setObjectName("page")
    outer = QVBoxLayout(page)
    outer.setContentsMargins(0, 0, 0, 0)
    body = QWidget()
    body.setObjectName("page")
    if scroll:
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QFrame.NoFrame)
        steady_scroll(sa)
        outer.addWidget(sa)
        sa.setWidget(body)
    else:
        outer.addWidget(body)
    lay = QVBoxLayout(body)
    lay.setContentsMargins(22, 18, 22, 18)
    lay.setSpacing(12)
    head = page_head(title, page_key)
    lay.addLayout(_beside_title(head, controls) if controls is not None else head)
    return page, lay
