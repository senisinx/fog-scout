"""The overlay editor (1.46, user: "Overlay-Steuerung grundlegend modernisieren … das Overlay-Fenster ist sehr klein"):
the page "Overlay" as one workspace – the tools beside the page's title (Anordnen, Rückgängig, Vorlage, Test, Fokus), the
elements in a row below it (each with its switch), the canvas as wide as it can be (qt_preview.PreviewView in fill mode)
with a status line, and the inspector of the element picked (quick places, size, opacity, its settings) at its right or
below it, whichever the window has room for (FSC-0128, user picked draft "B": in a low window the picture was narrower
than its column and the settings stood below the fold). Built by qt_pages.FormPage from the spec kind "editor";
every control is still one of the page's ``controls`` – the search, ``open_tab`` and the App work as before.
"""
from __future__ import annotations

from PySide6.QtCore import QByteArray, QEvent, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QImage, QKeySequence, QPainter, QPixmap, QShortcut
from PySide6.QtWidgets import (QAbstractButton, QBoxLayout, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                               QSizePolicy, QToolButton, QVBoxLayout, QWidget)

from . import qt_icons, qt_theme
from .i18n import N_, _
from .qt_common import TitleRow, _label, on_zoom

# element -> its settings tab (appconst.ELEMENT_TABS; repeated here: the Qt side never imports the App's mixins)
TABS = {"map": "ov.look", "text": "ov.info_f", "hud": "ov.sys", "today": "ov.today_f", "music": "ov.music_f",
        "inputs": "ov.inputs_f", "loadouts": "ov.loadouts_f", "charts": "ov.charts_f",
        "timers": "ov.timers_f", "duel": "ov.duel_f"}
GENERAL_TAB = "ov.pos"
NAMES = {"map": N_("Karte"), "text": N_("Infos"), "hud": N_("Systemwerte"), "today": N_("Heute"),
         "music": N_("Musik"), "inputs": N_("Eingaben"), "loadouts": N_("Loadouts"), "charts": N_("Diagramme"),
         "timers": N_("Timer"), "duel": N_("1v1")}
WHAT = {"map": N_("Callout-Karte der Map"), "text": N_("Timer, Bilanz, Server"), "hud": N_("CPU, GPU, RAM"),
        "today": N_("Runden und Zeit heute"), "music": N_("Läuft gerade"), "inputs": N_("Tasten und Gamepad"),
        "loadouts": N_("Perks der Mitspieler"), "charts": N_("Ping, Punkte, Kills …"),
        "timers": N_("Countdowns per Hotkey"), "duel": N_("Chase-Uhr mit Spielstand")}
COLUMNS_FROM = 720           # px (× zoom): below it all in one column
PICTURE_W = 640              # px (at least 480 × zoom): the settings are at the picture's right only where it keeps this width …
BELOW_LEAST = 260            # px (× zoom): … and do so when below the picture they would not have this much left
SETTINGS_W = 460             # px (× zoom): their least width there; what a low window's picture cannot use is theirs too
SETTINGS_H = 280             # px: below the picture they are at least this tall, the page scrolls to them
CANVAS_MIN_H = 200           # px: the canvas is at least this tall
UNDER_H = 106                # px (× zoom): what quick place and size need below the picture
PLACE_W = 330                # px (× zoom): … and the width of their column where the settings are below it
GAP = 10
ALIGN_LABEL, ALIGN_COMBO = 104, 196     # px: row labels / choices of the inspector aligned at most this wide
PRESET_W = 180               # px: the choice of a preset in the tool bar
CELL = QSize(30, 20)         # one cell of the quick places (a small screen, 3×3)


def _icon_button(glyph: str, tip: str) -> QToolButton:
    b = QToolButton()
    b.setObjectName("ovicon")
    b.setAutoRaise(True)
    b.setCursor(Qt.PointingHandCursor)
    b.setFocusPolicy(Qt.TabFocus)
    on_zoom(b, lambda _z: b.setIconSize(QSize(qt_theme.icon_px(qt_theme.ICON["m"]),     # 1.55.7: with the text
                                              qt_theme.icon_px(qt_theme.ICON["m"]))))   # zoom
    b._glyph = glyph
    _set_tip(b, tip)
    return b


def _set_tip(b, tip: str, owner: str = ""):
    """An icon-only button's tooltip – 1.55.7 (a11y audit): also its accessible name (a screen reader read nothing),
    with the element it belongs to in front ("Karte: Ausblenden")."""
    name = f"{owner}: {tip}" if owner else tip
    if b.toolTip() != tip:
        b.setToolTip(tip)
    if b.accessibleName() != name:
        b.setAccessibleName(name)


class SwitchButton(QAbstractButton):
    """1.57.49 (user: "Ein/Aus-Knopf für jedes Overlay-Element wäre einfacher"): an on / off switch – a pill with a
    knob, the accent when on. Checkable; ``clicked`` only for the user (``setChecked`` from the App posts nothing)."""

    W, H = 34, 18                # px at text zoom 1.0

    def __init__(self, tip: str = ""):
        super().__init__()
        self.setObjectName("ovswitch")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.setAccessibleName(tip)
        on_zoom(self, lambda _z: self.updateGeometry())

    def sizeHint(self):
        return QSize(qt_theme.icon_px(self.W), qt_theme.icon_px(self.H))

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):
        c = qt_theme.colours(qt_theme.current_dark())
        size = self.sizeHint()
        w, h = size.width(), size.height()
        x, y = (self.width() - w) / 2, (self.height() - h) / 2
        on = self.isChecked()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        track = QColor(c["accent"] if on else c["btn"])
        if not self.isEnabled():
            track = QColor(c["btn_dis"])
        elif self.underMouse() and not on:
            track = QColor(c["btn_hover"])
        p.setPen(QColor(c["accent"] if on else c["border"]))
        p.setBrush(track)
        p.drawRoundedRect(QRectF(x + 0.5, y + 0.5, w - 1, h - 1), (h - 1) / 2, (h - 1) / 2)
        pad = max(2, round(h * 0.17))
        d = h - 2 * pad
        kx = x + w - pad - d if on else x + pad
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["on_accent"] if on else c["dim"]))
        p.drawEllipse(QRectF(kx, y + pad, d, d))
        if self.hasFocus():
            p.setPen(QColor(c["accent"]))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(QRectF(x - 2, y - 2, w + 4, h + 4), (h + 4) / 2, (h + 4) / 2)
        p.end()


class _ElideLabel(QLabel):
    """1.55.7 (audit V-1, 150 % in a small window): a one-line text of the element list ends in "…" when its room is
    narrower – it was cut in the middle of a word. The whole text stays ``text()`` (and the row's accessible name)."""

    def minimumSizeHint(self):
        s = super().minimumSizeHint()
        return QSize(min(s.width(), self.fontMetrics().horizontalAdvance("…") + 2), s.height())

    def paintEvent(self, e):
        r = self.contentsRect()
        fm = self.fontMetrics()
        if fm.horizontalAdvance(self.text()) <= r.width():
            super().paintEvent(e)
            return
        p = QPainter(self)
        self.style().drawItemText(p, r, int(self.alignment()), self.palette(), self.isEnabled(),
                                  fm.elidedText(self.text(), Qt.ElideRight, r.width()), self.foregroundRole())
        p.end()


def _paint_icon(b: QToolButton, glyph: str, on: bool):
    c = qt_theme.colours(qt_theme.current_dark())
    side = qt_theme.icon_px(qt_theme.ICON["m"])
    if b.__dict__.get("_painted") != (glyph, on, c["accent"], c["dim"], side):
        b._painted = (glyph, on, c["accent"], c["dim"], side)
        b.setIcon(qt_icons.icon(glyph, c["accent"] if on else c["dim"], size=side))


class _Row(QFrame):
    """One element in the list: its name and state, a switch (on / off, 1.57.49 – was an eye) and a lock (stays
    where it is)."""

    def __init__(self, rail, name: str):
        super().__init__()
        self.setObjectName("ovrow")
        self.name = name
        self._rail = rail
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 5, 4, 5)
        lay.setSpacing(4)
        texts = QVBoxLayout()
        texts.setSpacing(0)
        self.title = _ElideLabel(_(NAMES.get(name, name)) if name != "general" else _("Allgemein"))
        self.title.setObjectName("ovrowname")
        self.info = _ElideLabel(_(WHAT.get(name, "")) if name != "general" else _("Stil, Abstand, Grenzen"))
        self.info.setObjectName("ovrowinfo")
        self.setAccessibleName(self.title.text())           # 1.55.7: the row is a focus stop of its own
        self.setAccessibleDescription(self.info.text())
        for lbl in (self.title, self.info):
            lbl.setAttribute(Qt.WA_TransparentForMouseEvents)
        texts.addWidget(self.title)
        texts.addWidget(self.info)
        lay.addLayout(texts, 1)
        self.eye = self.lock = None
        self._chip = False
        if name != "general":
            self.eye = SwitchButton(_("Ein oder aus"))
            _set_tip(self.eye, _("Ein oder aus"), self.title.text())
            self.eye.clicked.connect(lambda on: rail.post(("show", name, bool(on))))
            self.lock = _icon_button("lock_open", _("Sperren: im Modus „Anordnen“ nicht mehr verschiebbar"))
            _set_tip(self.lock, self.lock.toolTip(), self.title.text())
            self.lock.clicked.connect(lambda: rail.post(("lock", name, not self.lock.property("on"))))
            lay.addWidget(self.lock)
            lay.addSpacing(4)
            lay.addWidget(self.eye)

    def set_chip(self, on: bool):
        """FSC-0128: in the row above the picture an element is its name and its switch; place and size are in the tooltip
        and above its settings, the lock is there where it is locked (else: the settings' head, or a right click)."""
        self._chip = on
        self.info.setVisible(not on)
        self.setProperty("chip", on)
        self.layout().setContentsMargins(*((10, 7, 8, 7) if on else (8, 5, 4, 5)))
        self._show_lock()

    def _show_lock(self):
        if self.lock is not None:
            self.lock.setVisible(not self._chip or bool(self.lock.property("on")))
        tip = self.info.text() if self._chip else ""
        if self.toolTip() != tip:
            self.setToolTip(tip)

    def chip_width(self) -> int:
        """The width at which nothing of it is cut off."""
        lay, m = self.layout(), self.layout().contentsMargins()
        w = self.title.fontMetrics().horizontalAdvance(self.title.text()) + 4 + m.left() + m.right() + 2
        if self.eye is not None:
            w += self.eye.sizeHint().width() + 4 + 2 * lay.spacing()
            if self.lock.property("on"):
                w += self.lock.sizeHint().width() + lay.spacing()
        return w

    def show_row(self, row: dict, selected: bool):
        if self.property("selected") != selected:
            self.setProperty("selected", selected)
            self.style().unpolish(self)
            self.style().polish(self)
        if self.eye is None:
            return
        shown, locked = bool(row.get("shown")), bool(row.get("locked"))
        off = not shown
        if self.title.property("off") != off:
            self.title.setProperty("off", off)
            self.title.style().unpolish(self.title)
            self.title.style().polish(self.title)
        parts = [_("eigener Platz") if row.get("own") else _("automatisch")] if shown else [_("ausgeblendet")]
        if shown and row.get("size"):
            parts.append(f"{round(row['size'])} %")
        info = " · ".join(parts)
        if self.info.text() != info:
            self.info.setText(info)
            self.setAccessibleDescription(info)
        if self.eye.isChecked() != shown:
            self.eye.setChecked(shown)
        _set_tip(self.eye, _("Ein – zum Ausschalten klicken") if shown else _("Aus – zum Einschalten klicken"),
                 self.title.text())
        self.lock.setProperty("on", locked)
        _paint_icon(self.lock, "lock" if locked else "lock_open", locked)
        _set_tip(self.lock, _("Entsperren: wieder verschiebbar") if locked else
                 _("Sperren: im Modus „Anordnen“ nicht mehr verschiebbar"), self.title.text())
        self._show_lock()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._rail.post(("general",) if self.name == "general" else ("select", self.name))
            e.accept()
            return
        super().mousePressEvent(e)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self._rail.post(("general",) if self.name == "general" else ("select", self.name))
            return
        super().keyPressEvent(e)

    def contextMenuEvent(self, e):
        if self.name != "general":
            gp = e.globalPos()
            self._rail.post(("menu", self.name, gp.x(), gp.y()))


class ElementRail(QWidget):
    """The list of the overlay's elements (control kind "elements", model ``ui.Elements``): a click picks one, the
    eye shows / hides it, the lock keeps it where it is, a right click opens its quick actions. Posts
    ("act", (key, value)) like every control."""

    COMPACT_COLS = 4                # columns of the list on a narrower page
    CHIP_W = 150                    # px (× zoom): FSC-0116 fewer of them before a name is only "Syst…"
    GAP = 8                         # px between two chips

    def __init__(self, key, post):
        super().__init__()
        self._key, self._post = key, post
        self._rows = {}
        self._order = ()
        self._compact, self._cols = False, self.COMPACT_COLS
        self.general = False        # the tab "Allgemein" is open (the editor says so)
        self._data = {}
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(2)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)

    def post(self, value):
        self._post("act", (self._key, value))

    def rows(self) -> dict:
        return dict(self._rows)

    def _names(self) -> list:
        """As they are shown: „Allgemein“ first (user, 31.12.2026), then the elements."""
        return [n for n in ("general", *self._order) if n in self._rows]

    def set_compact(self, on: bool, cols: int | None = None):
        """``cols``: chips per line (default COMPACT_COLS)."""
        cols = int(cols or self.COMPACT_COLS)
        if bool(on) != self._compact or cols != self._cols:
            self._compact, self._cols = bool(on), cols
            self._place()

    def cols_for(self, width: int) -> int:
        """Chips per line: all of them in one, else in two, where no name is cut off; else as many as fit."""
        need = [self._rows[n].chip_width() for n in self._names()]
        for cols in (len(need), -(-len(need) // 2)):
            wide = [max(need[c::cols]) for c in range(cols)]
            if cols > self.COMPACT_COLS and sum(wide) + self.GAP * (cols - 1) <= width:
                return cols
        return max(2, min(self.COMPACT_COLS, width // round(self.CHIP_W * qt_theme.current_zoom())))

    def _place(self):
        for row in self._rows.values():
            self.grid.removeWidget(row)
        names = self._names()
        cols = self._cols if self._compact else 1
        self.grid.setSpacing(self.GAP if self._compact else 2)
        for name in names:
            self._rows[name].set_chip(self._compact)
        need = [self._rows[n].chip_width() if self._compact else 0 for n in names]
        for c in range(max(self.grid.columnCount(), cols)):   # 1.55.7: chips share the width (a long name ends in "…",
            share = max(need[c::cols] or [0]) if c < cols else 0      # it squeezes none); FSC-0128: each by its name
            self.grid.setColumnStretch(c, share)
        for i, name in enumerate(names):
            row = self._rows[name]
            row.setSizePolicy(QSizePolicy.Ignored if self._compact else QSizePolicy.Preferred,
                              row.sizePolicy().verticalPolicy())
            self.grid.addWidget(row, i // cols, i % cols)

    def show_state(self, st):
        self.setVisible(bool(st.get("visible", True)))
        data = st.get("data") or {}
        self._data = data
        order = tuple(data.get("order") or ())
        if order != self._order:
            for name in ("general",) + order:
                if name not in self._rows:
                    self._rows[name] = _Row(self, name)
            for name in set(self._rows) - set(order) - {"general"}:
                self._rows.pop(name).deleteLater()
            self._order = order
            self._place()
        self.refresh()

    def refresh(self):
        data = self._data
        rows = data.get("rows") or {}
        sel = None if self.general else data.get("selected")
        for name, row in self._rows.items():
            if name == "general":
                row.show_row({}, self.general)
            else:
                r = rows.get(name) or {}
                row.show_row(r, name == sel)


class AnchorGrid(QWidget):
    """Quick places for the element picked (control kind "anchors", model ``ui.Anchors``): a small screen of 3×3
    cells – corners, edges, centre – and "Üblicher Platz" (the automatic place). Posts ("cell", col, row) /
    ("auto",)."""

    def __init__(self, key, post):
        super().__init__()
        self._key, self._post = key, post
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)
        self.screen = QFrame()
        self.screen.setObjectName("ovcanvas")
        g = QGridLayout(self.screen)
        g.setContentsMargins(5, 5, 5, 5)
        g.setSpacing(4)
        self.cells = {}
        words = {(0, 0): N_("oben links"), (1, 0): N_("oben Mitte"), (2, 0): N_("oben rechts"),
                 (0, 1): N_("links Mitte"), (1, 1): N_("Mitte"), (2, 1): N_("rechts Mitte"),
                 (0, 2): N_("unten links"), (1, 2): N_("unten Mitte"), (2, 2): N_("unten rechts")}
        for (c, r), word in words.items():
            b = QPushButton()
            b.setObjectName("ovcell")
            b.setCheckable(True)
            b.setFixedSize(CELL)
            b.setCursor(Qt.PointingHandCursor)
            b.setFocusPolicy(Qt.TabFocus)
            _set_tip(b, _("Nach {where} legen (mit Rand)", where=_(word)))   # 1.55.7: also its accessible name
            b.clicked.connect(lambda _c=False, c=c, r=r: self._click(("cell", c, r)))
            g.addWidget(b, r, c)
            self.cells[(c, r)] = b
        lay.addWidget(self.screen)
        side = QVBoxLayout()
        side.setSpacing(6)
        self.title = _label(_("Schnellposition"), "hint")
        self.title.hide()
        side.addWidget(self.title)
        self.auto = QPushButton(_("Üblicher Platz"))
        self.auto.setCheckable(True)
        self.auto.setProperty("class", "toggle")
        self.auto.setFocusPolicy(Qt.TabFocus)
        self.auto.setToolTip(_("Zurück an den automatischen Platz (im schwarzen Balken, neben den anderen)"))
        self.auto.clicked.connect(lambda _c=False: self._click(("auto",)))
        self.note = QLabel("")
        self.note.setProperty("class", "hint")
        self.note.setWordWrap(True)
        side.addWidget(self.auto, 0, Qt.AlignLeft)
        side.addWidget(self.note)
        side.addStretch()
        lay.addLayout(side, 1)
        self._data = {}

    def _click(self, value):
        self._post("act", (self._key, value))
        self._show(self._data)                  # the App's answer sets the real state (no half-checked cell)

    def show_state(self, st):
        self.setVisible(bool(st.get("visible", True)))
        self._data = st.get("data") or {}
        self._show(self._data)

    def _show(self, data):
        cell = data.get("cell")
        on = tuple(cell) if isinstance(cell, (list, tuple)) else None
        for key, b in self.cells.items():
            if b.isChecked() != (key == on):
                b.setChecked(key == on)
        if self.auto.isChecked() != (cell == "auto"):
            self.auto.setChecked(cell == "auto")
        enabled = bool(data.get("enabled", True))
        self.screen.setEnabled(enabled)
        self.auto.setEnabled(enabled)
        text = _("Gesperrt – erst entsperren") if not enabled else data.get("note", "")
        if self.note.text() != text:
            self.note.setText(text)


def picture_least(zoom: float) -> int:
    """The least width of a picture beside its settings (quick place, size and opacity are below it)."""
    return max(PICTURE_W, round(480 * zoom))


def beside_from(zoom: float) -> int:
    """The width from which the settings may stand at the picture's right."""
    return picture_least(zoom) + GAP + round(SETTINGS_W * zoom)


class _Inspector(QFrame):
    """What is in it scrolls: it takes the height it is given and asks for its least one only. (Qt adds up what the parts of
    the page ask for, not their minimum: with nothing asked the page was too short, the settings lay over the picture.)"""

    def hasHeightForWidth(self):
        return False

    def sizeHint(self):
        return QSize(super().sizeHint().width(), self.minimumHeight())


class OverlayEditor(QWidget):
    """The page "Overlay" as an editor (see the module's text). ``item`` = ("editor", toolbar, rail, canvas,
    inspector): lists of spec items, built through the FormPage ``page`` (so every control is in page.controls)."""
    # FSC-0094: what the introduction can point at here (tour.Station, kind "part")
    PARTS = {"bar": "bar", "place": "element_box", "own": "own_box"}

    def part(self, name: str):
        return getattr(self, self.PARTS.get(name, ""), None)

    def __init__(self, page, item, page_key):
        super().__init__()
        from .qt_layouts import FlowRow
        self.page = page
        self._post = page._post
        _kind, toolbar, rail, canvas, inspector = item
        self._focus = False
        self._editing = False
        self._selected = None
        self._mode = None
        self._arranging = False
        self._chips = 0
        self._area = None
        self._screen = None                               # the screen (w, h) the canvas was last fitted to
        # its width is the page's: its parts' minimum must not widen it (each width picks its own arrangement)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(GAP)
        # ---- tool bar: the moving mode first (the main action), the rarer ones after it, focus at the right end
        self.bar = QFrame()
        self.bar.setObjectName("ovbar")
        bl = QVBoxLayout(self.bar)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(4)
        row = FlowRow()
        notes = [c for c in toolbar if c[0] == "hint"]    # FSC-0082: a line of text below the row (the presets')
        toolbar = [c for c in toolbar if c[0] != "hint"]
        cut = next((i for i, c in enumerate(toolbar) if c[0] == "stretch"), len(toolbar))
        row.right = len([c for c in toolbar[cut:] if c[0] != "stretch"])
        for c in toolbar:
            if c[0] != "stretch":
                page._add(c, row)
        from .qt_pages import _link_names                 # 1.55.7: the preset choice is named by its label
        _link_names(page.controls, [c[1] for c in toolbar if c[0] != "stretch"])
        bl.addLayout(row)
        for c in notes:                                   # in a row of its own: the bar's whole width
            line = QHBoxLayout()
            page._add(c, line)
            bl.addLayout(line)
        self.bar.natural_width = lambda: row.sizeHint().width()     # the tools on one line; the line below them wraps
        policy = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        policy.setHeightForWidth(True)
        self.bar.setSizePolicy(policy)
        page.controls["ov.edit"][1].setProperty("main", True)     # the page's main action; filled while it is on
        preset = page.controls.get("ov.preset")
        if preset is not None:                          # the presets' names are long: the bar stays one line
            on_zoom(preset[1], lambda z, w=preset[1]: w.setMaximumWidth(round(PRESET_W * z)))   # 1.55.7: and on a change
        where = page.controls.get("ov.map_screen")
        if where is not None:
            on_zoom(where[1], lambda z, w=where[1]: w.setMaximumWidth(round(PRESET_W * z)))
            _set_tip(where[1], _(
                "Bildschirm: zeigt die Karte mit Timer und Zeilen gross auf einem anderen Bildschirm statt im Spiel (von "
                "links gezählt; läuft DBD selbst dort oder fehlt er, bleibt die Karte beim Spiel). Eigenes Fenster: "
                "alle Elemente stehen in einem normalen Fenster, das du verschieben und in der Grösse ändern kannst – "
                "im Spiel erscheint dann nichts; schliesst du es, steht das Overlay wieder beim Spiel."), _("Anzeigen auf"))
        page.title_controls(self.bar)                     # FSC-0128: at the right end of the page's title
        # ---- body: the elements, the canvas + status, the inspector (a grid: arrange() puts them per width)
        self.body = QGridLayout()
        self.body.setSpacing(GAP)
        self.rail = QFrame()
        self.rail.setObjectName("ovrail")
        self.rail.setAccessibleName(_("Elemente"))
        rl = QVBoxLayout(self.rail)
        rl.setContentsMargins(0, 0, 0, 0)
        page._items(rail, rl, page_key)
        self.canvas_box = QFrame()
        self.canvas_box.setObjectName("ovcanvas")
        cl = QVBoxLayout(self.canvas_box)
        cl.setContentsMargins(8, 8, 8, 6)
        cl.setSpacing(4)
        page._items(canvas, cl, page_key)
        self.canvas = next((w for k, (kind, w, _x) in page.controls.items() if kind == "preview"), None)
        if self.canvas is not None:
            self.canvas.set_fill(True)
            self.canvas.status_changed.connect(self._status)
            cl.setStretchFactor(self.canvas, 1)
        self.status = QLabel("")                       # FSC-0082: the window size whose layout is edited stood
        self.status.setObjectName("ovstatus")          # at its right end – the presets' status line in the tool
        self.status.setWordWrap(True)                  # bar names it now
        cl.addWidget(self.status)
        self.inspector = _Inspector()
        self.inspector.setObjectName("ovinspector")
        il = QVBoxLayout(self.inspector)
        il.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        from .qt_common import steady_scroll
        steady_scroll(self.scroll)
        content = QWidget()
        content.setObjectName("page")
        self.content = content
        cl2 = QVBoxLayout(content)
        cl2.setContentsMargins(*qt_theme.PAD_CARD)
        cl2.setSpacing(6)
        self.head = TitleRow()
        self.subhead = QLabel("")
        self.subhead.setObjectName("ovrowinfo")
        self.lock = _icon_button("lock_open", _("Sperren: im Modus „Anordnen“ nicht mehr verschiebbar"))
        self.lock.clicked.connect(self._lock_picked)      # FSC-0128: the chips have no room for one that is open
        cl2.addWidget(self.head)
        line = QHBoxLayout()
        line.setContentsMargins(0, 0, 0, 0)
        line.addWidget(self.subhead, 1)
        line.addWidget(self.lock)
        cl2.addLayout(line)
        page.align_label_max, page.align_combo_max = ALIGN_LABEL, ALIGN_COMBO   # a narrow column: compact rows
        # the element's own part (quick place, size, opacity): one box the editor hides for "Allgemein" – never
        # the controls themselves (show_control shows them again on every refresh)
        # 1.57.128 (user picked draft D – "die Einstellungen liegen unter dem Falz"): two parts – the quick place,
        # and size / opacity – side by side below the picture, below each other in a column
        self.element_box = QWidget()
        self.element_lay = eb = QBoxLayout(QBoxLayout.TopToBottom, self.element_box)
        eb.setContentsMargins(0, 0, 0, 0)
        eb.setSpacing(6)
        cut = next((i for i, it in enumerate(inspector) if it[0] == "tabs"), len(inspector))
        subs = [i for i, it in enumerate(inspector[:cut]) if it[0] == "sub"]
        half = subs[1] if len(subs) > 1 else cut
        self.place_heads = []
        page._group = []
        for part in (inspector[:half], inspector[half:cut]):
            box = QWidget()
            bl = QVBoxLayout(box)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setSpacing(6)
            page._items(part, bl, page_key)
            bl.addStretch()
            eb.addWidget(box, 1 if part is not inspector[:half] else 0)
            self.place_heads += [w for w in box.findChildren(QLabel) if w.property("class") == "sub"]
        page._align()                                   # sizes and opacity line up (aligned once texts are in)
        # 1.57.87 (user picked the draft "Bühne"): place / size / opacity and the element's own settings side by
        # side under the preview (below each other in a narrow window)
        # 1.57.106 (user picked draft "D" – "zu viele Regler"): place, size and opacity first, the element's own
        # settings below them – until 1.57.156 behind "Mehr Einstellungen (n) ›"; 1.57.157 (user: "bei den Loadouts-
        # Einstellungen, also beim Overlay allgemein, bitte das Aufklappen entfernen"): always shown, no fold
        self.columns = QBoxLayout(QBoxLayout.TopToBottom)
        self.columns.setContentsMargins(0, 0, 0, 0)
        self.columns.setSpacing(GAP)
        self.columns.addWidget(self.element_box)
        self.own_box = QWidget()
        ob = QVBoxLayout(self.own_box)
        ob.setContentsMargins(0, 0, 0, 0)
        ob.setSpacing(6)
        page.block_columns = SETTINGS_W - 60              # FSC-0128: the groups of an element's settings side by side
        page._items(inspector[cut:], ob, page_key)
        ob.addStretch()
        self.columns.addWidget(self.own_box, 1)
        cl2.addLayout(self.columns)
        cl2.addStretch()
        self.scroll.setWidget(content)
        il.addWidget(self.scroll)
        # FSC-0116: a wide editor has the quick place and size (element_box) in a card of their own under the preview
        self.under = QFrame()
        self.under.setObjectName("ovinspector")
        self.under_lay = QVBoxLayout(self.under)
        self.under_lay.setContentsMargins(qt_theme.PAD_CARD[0], 10, qt_theme.PAD_CARD[2], 10)
        self.under.hide()
        outer.addLayout(self.body, 1)
        # the element tabs: the inspector shows the one of the element picked – no tab row (the list is it)
        self.tabs = next((w for k, (kind, w, _x) in page.controls.items() if kind == "tab"), None)
        if self.tabs is not None:
            self.tabs.tabBar().hide()
            self.tabs.currentChanged.connect(self._tab_changed)
        self.rail_view = next((w for k, (kind, w, _x) in page.controls.items() if kind == "elements"), None)
        for body in (b for _k, (kind, _w, b) in page.controls.items() if kind == "tab"):
            body.layout().setContentsMargins(0, 4, 0, 0)    # the inspector has its own padding
        QShortcut(QKeySequence(Qt.Key_Escape), self, activated=self._escape, context=Qt.WidgetWithChildrenShortcut)
        on_zoom(self, lambda _z: self._rezoomed())
        self.arrange(1400)

    # ------------------------------------------------------------ layout
    def mode_for(self, width: int) -> str:
        """FSC-0128 (draft "B"): "below" – the settings under the picture, their groups in columns; "beside" – at its
        right, where a low window would show too little of them there; "narrow": all in one column."""
        z = qt_theme.current_zoom()
        if width < COLUMNS_FROM * z:
            return "narrow"
        if width < beside_from(z):
            return "below"
        need = self._rail_height(width) + self._canvas_need(width) + 2 * GAP + round(BELOW_LEAST * z)
        if need <= self._view_height():
            return "below"
        return "beside" if self._beside_width(width, round(UNDER_H * z)) >= picture_least(z) else "below"

    def _beside_width(self, wide: int, under: int) -> int:
        """The canvas' width beside the settings, with a card ``under`` px tall below it: what their least width leaves,
        less where the window is too low for the picture's height."""
        most = wide - GAP - round(SETTINGS_W * qt_theme.current_zoom())
        sw, sh = self._screen_size()
        side, more = self._canvas_extra(most)
        room = self._view_height() - self._rail_height(wide) - 2 * GAP - under
        return min(most, int((room - more) * sw / max(1, sh)) + side - 1)

    def arrange(self, width: int):
        """The parts where the mode puts them; the canvas is measured by _fit_canvas."""
        mode = self.mode_for(width)
        self._chips = self._chips_for(width)
        if self.rail_view is not None:
            self.rail_view.set_compact(True, self._chips)
        if mode == self._mode:
            self._fit_canvas()                            # resizeEvent left it to this
            return
        self._mode = mode
        z = qt_theme.current_zoom()
        for w in (self.rail, self.canvas_box, self.inspector, self.under):
            self.body.removeWidget(w)
            w.setMinimumSize(0, 0)
            w.setMaximumSize(16777215, 16777215)
        beside = mode == "beside"
        if beside != self.under.isAncestorOf(self.element_box):
            old, new = (self.columns, self.under_lay) if beside else (self.under_lay, self.columns)
            old.removeWidget(self.element_box)
            new.insertWidget(0, self.element_box)
        self.element_lay.setDirection(QBoxLayout.LeftToRight if beside else QBoxLayout.TopToBottom)
        self.element_lay.setSpacing(24 if beside else 6)
        for head in self.place_heads:                     # beside the picture its height is what is short
            head.setVisible(not beside)
        anchors = self.page.controls.get("ov.anchors")
        if anchors is not None:
            anchors[1].title.setVisible(beside)
        below = mode == "below"
        self.columns.setDirection(QBoxLayout.LeftToRight if below else QBoxLayout.TopToBottom)
        self.columns.setSpacing(28 if below else GAP)
        self.columns.setAlignment(self.element_box, Qt.AlignTop if below else Qt.Alignment())
        self.element_box.setMinimumWidth(round(PLACE_W * z) if below else 0)
        self.element_box.setMaximumWidth(round(PLACE_W * z) if below else round(760 * z) if beside else 16777215)
        self._show_under()
        for i in range(3):
            self.body.setColumnStretch(i, 0)
            self.body.setRowStretch(i, 0)
        self.body.addWidget(self.rail, 0, 0, 1, 2 if beside else 1)
        self.body.addWidget(self.canvas_box, 1, 0)
        self.body.setColumnStretch(0, 1)
        self.body.setRowStretch(2, 1)
        if beside:
            self.body.addWidget(self.under, 2, 0, Qt.AlignTop)
            self.body.addWidget(self.inspector, 1, 1, 2, 1)
        else:
            self.body.addWidget(self.inspector, 2, 0)
            self.inspector.setMinimumHeight(SETTINGS_H if below else 420)
        self._fit_canvas()

    def _chips_for(self, width: int) -> int:
        """Elements per line."""
        return self.rail_view.cols_for(width) if self.rail_view is not None else 0

    def _rail_height(self, width: int) -> int:
        """What the elements' row takes at this width (0: hidden)."""
        if self._focus or self.rail_view is None:
            return 0
        rows = [r for r in self.rail_view.rows().values()]
        cols = max(1, self._chips_for(width))
        lines = -(-len(rows) // cols)
        return lines * max((r.sizeHint().height() for r in rows), default=0) + max(0, lines - 1) * self.rail_view.GAP

    def _screen_size(self):
        return (self.canvas._data.get("screen") if self.canvas is not None else None) or (21, 9)

    def _canvas_extra(self, inner: int):
        """(px beside the picture, px above and below it) in a canvas whose inside is ``inner`` px wide."""
        m = self.canvas_box.layout().contentsMargins()
        line = max(self.status.heightForWidth(max(1, inner)), self.status.fontMetrics().height())
        return m.left() + m.right() + 2, line + m.top() + m.bottom() + self.canvas_box.layout().spacing() + 2

    def _canvas_need(self, wide: int) -> int:
        """The height of a canvas ``wide`` px across whose picture leaves nothing empty (before FSC-0116 a share of the
        width: in a small window a band of 60 px stood empty above and below the picture)."""
        sw, sh = self._screen_size()
        side, _more = self._canvas_extra(wide)
        inner = max(1, wide - side)
        return max(CANVAS_MIN_H, round(inner * sh / max(1, sw)) + self._canvas_extra(inner)[1])

    def _fit_canvas(self):
        """The canvas is as wide as its place and as tall as its picture then needs. Beside the settings, a low window has
        too little height for that: the picture gets what height there is, and the settings the width it leaves."""
        z, wide, view = qt_theme.current_zoom(), self.width(), self._view_height()
        if self._focus:
            h = max(CANVAS_MIN_H, view - (GAP if self._mode == "beside" else 0))     # (Qt keeps the gap to the hidden parts)
        elif self._mode == "beside":
            under = max(round(UNDER_H * z), self.under.sizeHint().height())
            canvas = max(self._beside_width(wide, under), picture_least(z))
            settings = wide - GAP - canvas
            if self.inspector.minimumWidth() != settings or self.inspector.maximumWidth() != settings:
                self.inspector.setFixedWidth(settings)
            h = self._canvas_need(canvas)
            self.inspector.setMinimumHeight(h + GAP + under)
        else:
            h = self._canvas_need(wide)
        if self.canvas_box.minimumHeight() != h or self.canvas_box.maximumHeight() != h:
            self.canvas_box.setFixedHeight(h)

    def eventFilter(self, obj, e):
        if e.type() == QEvent.Resize and e.size().height() != e.oldSize().height():
            self._follow()                                # the window is lower and the page, which scrolls, stays as high
        return super().eventFilter(obj, e)

    def moveEvent(self, e):
        super().moveEvent(e)
        self._follow()                                    # the title above it took a line more or less

    def _page_area(self):
        """The scroll area the editor stands in (None: in none); its view is watched from the first look on."""
        if self._area is None:
            w = self.parentWidget()
            while w is not None and not isinstance(w, QScrollArea):
                w = w.parentWidget()
            if w is not None:
                self._area = w
                w.viewport().installEventFilter(self)
        return self._area

    def _view_height(self) -> int:
        """The height the editor has on display: the page scrolls, so its own height is what it asks for – the
        scroll area's view minus what stands above the editor."""
        area = self._page_area()
        if area is None:
            return self.height()
        m = self.parentWidget().layout().contentsMargins()          # the page's own margin below it
        return max(0, area.viewport().height() - self.mapTo(area.widget(), self.rect().topLeft()).y() - m.bottom())

    def mode(self) -> str:
        return self._mode or ""

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._follow()

    def _follow(self):
        """The window has another size, or something above the editor has."""
        if self._mode is None or self._arranging:
            return
        if self.mode_for(self.width()) != self._mode or self._chips_for(self.width()) != self._chips:
            # never re-arrange inside a resize: removing and adding the parts makes the layout resize again (it
            # crashed Qt) – once, right after this event
            self._arranging = True
            QTimer.singleShot(0, self, self._arrange_now)
        else:
            self._fit_canvas()

    def _rezoomed(self):
        """1.55.7: the text zoom changed while the window runs – every measure follows it (arranged again right after,
        never inside the theme switch's own layout pass)."""
        if self._mode is not None and not self._arranging:
            self._mode = None
            self._arranging = True
            QTimer.singleShot(0, self, self._arrange_now)

    def _arrange_now(self):
        self._arranging = False
        self.arrange(self.width())

    # ------------------------------------------------------------ state from the App
    def show_states(self, states):
        st = states.get("ov.focus_mode")
        if st is not None:
            self._set_focus(bool(st.get("pressed")))
        st = states.get("ov.elements")
        if st is not None:
            data = st.get("data") or {}
            screen = self.canvas._data.get("screen") if self.canvas is not None else None
            if screen != self._screen:                          # another screen: another shape of the preview
                self._screen = screen
                self._follow()
            self._editing = bool(data.get("editing"))
            self._selected = data.get("selected")
            if self.canvas_box.property("editing") != self._editing:
                self.canvas_box.setProperty("editing", self._editing)
                self.canvas_box.style().unpolish(self.canvas_box)
                self.canvas_box.style().polish(self.canvas_box)
            self._head(data)
            if self.canvas is not None:
                self._status(self.canvas.__dict__.get("_status") or {})

    def _head(self, data):
        general = self.tabs is not None and self._current_frame() == GENERAL_TAB
        if self.rail_view is not None and self.rail_view.general != general:
            self.rail_view.general = general
            self.rail_view.refresh()
        name = data.get("selected")
        row = (data.get("rows") or {}).get(name) or {}
        if general:
            head, sub = _("Allgemein"), _("Gilt für alle Elemente")
        else:
            head = _(NAMES.get(name, name or ""))
            sub = _("gesperrt") if row.get("locked") else ""
            place = (_("eigener Platz") if row.get("own") else _("automatisch")) if row.get("shown", True) \
                else _("ausgeblendet")
            if row.get("nowhere"):                          # FSC-0088: on, but its place is in a black bar
                place = _("ohne schwarzen Rand nicht zu sehen – Platz wählen")
            sub = " · ".join(p for p in (place, sub) if p)
        if self.head.text() != head:
            self.head.setText(head)
        if not general and row.get("size") and row.get("shown", True):
            sub += f" · {round(row['size'])} %"
        if self.subhead.text() != sub:
            self.subhead.setText(sub)
        self.lock.setVisible(not general)
        if not general:
            on = bool(row.get("locked"))
            self.lock.setProperty("on", on)
            _paint_icon(self.lock, "lock" if on else "lock_open", on)
            _set_tip(self.lock, _("Entsperren: wieder verschiebbar") if on else
                     _("Sperren: im Modus „Anordnen“ nicht mehr verschiebbar"), head)
        if self.element_box.isHidden() != general:
            self.element_box.setVisible(not general)
            self._show_under()

    def _lock_picked(self):
        if self._selected and self.rail_view is not None:
            self._post("act", ("ov.elements", ("lock", self._selected, not self.lock.property("on"))))

    def _current_frame(self):
        if self.tabs is None:
            return None
        cur = self.tabs.currentWidget()
        return next((k for k, (kind, w, body) in self.page.controls.items() if kind == "tab" and body is cur), None)

    def _tab_changed(self, _i):
        """A tab opened by the search / reveal: the list follows (the element of that tab is picked). A tab the App
        opened for its own pick (MainWindow.open_tab) is not reported back – with a stale pick on a page not shown,
        the two picks sent each other back and forth for ever."""
        frame = self._current_frame()
        if self.tabs.__dict__.get("_by_app"):
            pass
        elif frame == GENERAL_TAB:
            self._post("act", ("ov.elements", ("general",)))
        elif frame and TABS.get(self._selected) != frame:
            name = next((n for n, f in TABS.items() if f == frame), None)
            if name:
                self._post("act", ("ov.elements", ("select", name)))
        if self.rail_view is not None:
            self.rail_view.general = frame == GENERAL_TAB
            self.rail_view.refresh()
        self.scroll.verticalScrollBar().setValue(0)

    # ------------------------------------------------------------ focus view, Esc, status line
    def _set_focus(self, on: bool):
        if on == self._focus:
            return
        self._focus = on
        self.rail.setVisible(not on)
        self.inspector.setVisible(not on)
        self._show_under()
        for lbl in self.page.findChildren(QLabel):
            if lbl.property("class") in ("h1", "subtitle") and not self.isAncestorOf(lbl):
                lbl.setVisible(not on)
        self._follow()

    def _show_under(self):
        self.under.setVisible(self._mode == "beside" and not self._focus and not self.element_box.isHidden())

    def focus_on(self) -> bool:
        return self._focus

    def _escape(self):
        if self._focus:
            self._post("act", ("ov.focus_mode", None))
        elif self._editing:
            self._post("act", ("ov.edit", None))

    def _status(self, st: dict):
        name = lambda n: _(NAMES.get(n, n or ""))          # noqa: E731
        editing = bool(st.get("editing", self._editing))
        if st.get("limit"):
            text = _("Grenzlinie: ziehen, bis wohin die Elemente im Balken reichen")
        elif st.get("sizing"):
            text = _("Grösse von {name}: Ecke ziehen", name=name(st["sizing"]))
        elif st.get("grab"):
            text = _("Ziehst: {name}", name=name(st["grab"])) + " · " + \
                (_("eingerastet") if st.get("snapped") else _("rastet an Mitte, Balken und anderen ein (Alt = frei)"))
        elif editing and st.get("hover") and st["hover"] in (st.get("locked") or ()):
            text = _("{name} ist gesperrt – das Schloss in der Liste löst es", name=name(st["hover"]))
        elif editing and st.get("hover"):
            text = _("{name}: ziehen = verschieben · Ecke oder Strg+Mausrad = Grösse · Rechtsklick = Menü",
                     name=name(st["hover"]))
        elif editing:
            text = _("Anordnen aktiv – auch im Spiel: Elemente ziehen · Pfeiltasten = fein (Shift = 10 px) · "
                     "Tab = nächstes Element · Esc = fertig")
            if st.get("limits_off"):
                text += " · " + _("graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein")
        elif st.get("hover"):
            text = _("Klick wählt {name}", name=name(st["hover"]))
        else:
            text = _("Klick wählt ein Element · „Anordnen“ schaltet das Verschieben ein – hier und im Spiel")
        if self.status.text() != text:
            self.status.setText(text)
        if self.status.property("editing") != editing:
            self.status.setProperty("editing", editing)
            self.status.style().unpolish(self.status)
            self.status.style().polish(self.status)


class StageWindow(QWidget):
    """1.57.160 (user: "separates Fenster … wo dann alle Overlays reinkommen"): an ordinary window that shows every
    overlay element instead of the game – to put on another screen, resize, or capture. The elements keep their
    own (click-through) windows, placed far off the desktop in a rectangle as big as this window
    (OverlayPlacement._stage_rect); their pictures are drawn here where they lie in that rectangle. Black like
    the bars beside the game picture. Only ever touched from the window thread."""

    TITLE = "Fog Scout – Overlay"
    SIZE = (960, 540)

    def __init__(self, on_close=None, on_changed=None, icon=None):
        super().__init__(None)
        self.setWindowTitle(self.TITLE)
        if icon is not None:
            self.setWindowIcon(icon)
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)
        self.setMinimumSize(320, 180)
        self.resize(*self.SIZE)
        self._on_close, self._on_changed = on_close, on_changed
        self.closing_from_app = False
        self._items = []                  # (QPixmap, x, y, opacity), in device pixels from the top left
        self._content = None              # (w, h) all of them take: drawn in the middle, as big as the window allows
        self._pixmaps = {}                # id(picture) -> (picture, QPixmap): converted once per picture
        self._key = None

    def device_size(self):
        """The drawing area in device pixels – the size of the rectangle the elements are placed in."""
        r = self.devicePixelRatioF()
        return max(1, round(self.width() * r)), max(1, round(self.height() * r))

    FILL = 0.96                           # share of the window the elements may take (a rim stays free)

    def fit(self) -> float:
        """The factor the elements are drawn with: so that all of them (``size`` of set_elements) just fit."""
        if not self._content or min(self._content) <= 0:
            return 1.0
        w, h = self.device_size()
        return min(w * self.FILL / self._content[0], h * self.FILL / self._content[1])

    def set_elements(self, elements, origin, key=None, size=None) -> bool:
        """``elements``: [(RGBA picture, (x, y), opacity)] as obsoverlay.compose takes them, ``origin`` the top
        left of the rectangle they were placed in. ``size``: (w, h) they take together – then they are drawn in
        the middle of the window, scaled so that they fill it (``fit``); without it where they are, as they are.
        ``key`` says when anything changed; False = nothing to draw anew."""
        size = tuple(size) if size else None
        if key is not None and key == self._key and size == self._content:
            return False
        self._key, self._content = key, size
        kept, items = {}, []
        for pic, (x, y), op in elements:
            if pic is None or pic.width <= 0 or pic.height <= 0 or op <= 0:
                continue
            hit = self._pixmaps.get(id(pic))
            if hit is None or hit[0] is not pic:
                rgba = pic if pic.mode == "RGBA" else pic.convert("RGBA")
                data = rgba.tobytes("raw", "RGBA")
                image = QImage(data, rgba.width, rgba.height, 4 * rgba.width, QImage.Format_RGBA8888)
                hit = (pic, QPixmap.fromImage(image.copy()))
            kept[id(pic)] = hit
            items.append((hit[1], int(x - origin[0]), int(y - origin[1]), min(1.0, float(op))))
        self._pixmaps, self._items = kept, items
        self.update()
        return True

    def shown_items(self):
        """[(x, y, w, h, opacity)] of what is drawn, in device pixels (tests, diagnosis)."""
        return [(x, y, pm.width(), pm.height(), op) for pm, x, y, op in self._items]

    def geometry_b64(self) -> str:
        import base64
        return base64.b64encode(bytes(self.saveGeometry())).decode("ascii")

    def restore_b64(self, text: str) -> bool:
        import base64
        try:
            return bool(text) and self.restoreGeometry(QByteArray(base64.b64decode(text)))
        except (ValueError, TypeError):
            return False

    def paintEvent(self, _e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0))
        r = self.devicePixelRatioF()
        if r != 1.0:
            p.scale(1.0 / r, 1.0 / r)
        f = self.fit()
        if self._content:
            w, h = self.device_size()
            p.translate((w - self._content[0] * f) / 2.0, (h - self._content[1] * f) / 2.0)
            p.scale(f, f)
        p.setRenderHint(QPainter.SmoothPixmapTransform, r != 1.0 or f != 1.0)
        for pm, x, y, op in self._items:
            p.setOpacity(op)
            p.drawPixmap(x, y, pm)
        p.end()

    def _changed(self):
        if self._on_changed is not None:
            self._on_changed()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._changed()

    def moveEvent(self, e):
        super().moveEvent(e)
        self._changed()

    def closeEvent(self, e):
        if not self.closing_from_app and self._on_close is not None:
            self._on_close()
        super().closeEvent(e)
