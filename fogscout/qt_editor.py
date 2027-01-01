"""The clip editor window (1.16, user: "ein durchdachtes, hochwertiges und zeitgemässes Redesign der gesamten
Videoeditor-Oberfläche" – after DaVinci Resolve and CapCut, in Fog Scout's own colours): a compact top bar
(project name, save, undo/redo, export), the media library on the left, the viewer with its transport in the
middle, the inspector on the right (only the properties of what is picked) and the timeline with a video and an
audio track at the bottom – all in two splitters the user can move or fold away.

What it edits is ClipBase's machinery (qt_clip): the recording, its threads, playback and saving; the clips of the
timeline are sequence.py (pure), the undo history sequence.History, projects project.py. Nothing here touches the
game – only the recording files the user picked."""
from __future__ import annotations

import logging
import os
import threading
from dataclasses import replace

from PySide6.QtCore import QEvent, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QAbstractSpinBox, QApplication, QCheckBox, QFrame, QGridLayout,
                               QHBoxLayout, QLabel, QLineEdit, QListWidget, QProgressBar, QPushButton, QScrollArea, QScrollBar, QSizePolicy, QSlider, QSplitter,
                               QToolButton, QVBoxLayout, QWidget)

from . import annotate, clipedit, editorparts, hudnames, imageedit, keptboxes, launch, medialib, obsrec, project, qt_icons, qt_theme
from . import qt_media, qt_tour, sequence, textfind, tour
from .i18n import N_, _
from .editorclaude import ClaudeMixin
from .editorcolumn import FOLDS, SECTIONS, TOOL_PAGE, ColumnMixin, column_qss
from .editorinputs import InputMixin
from .editorinsert import InsertMixin, PictureMenu
from .editorrange import RangeMixin
from .editormoments import MomentsMixin
from .editormontage import MontageMixin
from .editormusic import MusicMixin
from .editorparts import parts_qss
from .editorproject import ProjectMixin
from .qt_clip import (CENSOR_LABELS, CENSOR_SIGNS, CONTENT_LABEL, CROP_LABELS, DRAW_TOOLS, MARK_AFTER_S, MARK_BEFORE_S, MIX_MAX,
                      SHOW_FOR, SIZE_LABELS, SPEED_LABELS, STEP_BIG, STEP_SMALL, ClipBase, PreviewView, Shown, seg_part)
from .qt_common import Menu, drop_sign, guard_wheel
from .qt_layouts import FlowRow, WrapCheck
from .qt_library import MediaLibrary
from .qt_share import COVERS_UPLOADS
from .qt_timeline import MARK_KINDS, MarkLegend, SequenceTimeline

log = logging.getLogger(__name__)
LIB_W, INSP_W = 270, 330            # px: the side panels at first
TL_H = 230                          # px: the timeline panel at first: its three tracks whole, over the scroll bar
MIN_W, MIN_H = 1024, 640
SHUTTLE_MAX = 4.0                   # 1.40: L pressed again doubles the preview's tempo up to this
CENSOR_SHORT = {"retouch": N_("Retusche")}                     # below its symbol; the whole of it is the tip
TOOL_ICONS = {"arrow": "arrow", "line": "line", "rect": "rect", "ellipse": "ellipse", "free": "free", "text": "text"}
MODES = ("select", "crop", "draw", "censor")
WHOLE_MODES = ("draw", "censor")      # FSC-0039: with these the preview shows a zoomed clip's whole picture
KEY_HINT = N_("? alle Tastenkürzel · Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg oder ,/. 1 Bild · ↑/↓ Schnitt · I/O Clip beginnt/endet hier · S Teilen · "
              "Entf Löschen · Strg+Z/Y Rückgängig/Wiederholen · F Vollbild · Strg+S Projekt · Strg+E Export")
LAYOUT_SAVE_MS = 600
_SH, _CT = Qt.ShiftModifier, Qt.ControlModifier
# 1.17.1: the key help (?) – (group, rows): (keys as shown, what they do, checks). A check is (Qt key, modifiers,
# target) for keyPressEvent or (key sequence, target) for a QShortcut; target = a method of the window, "tl:<name>"
# of the timeline, "mode:<tool>" or "help". tests/test_editor.py presses every check and expects the target to run –
# a key listed here works, the help is made from this table only.
SHORTCUTS = (
    (N_("Wiedergabe"), (
        (N_("Leertaste"), N_("Abspielen / Anhalten"), ((Qt.Key_Space, 0, "toggle_play"),)),
        ("← / →", N_("1 Sekunde zurück / vor"), ((Qt.Key_Left, 0, "step"), (Qt.Key_Right, 0, "step"))),
        (N_("Shift+← / →"), N_("5 Sekunden zurück / vor"), ((Qt.Key_Left, _SH, "step"), (Qt.Key_Right, _SH, "step"))),
        (N_("Strg+← / →  ·  , / ."), N_("1 Bild zurück / vor"),
         ((Qt.Key_Left, _CT, "step_frame"), (Qt.Key_Right, _CT, "step_frame"), (Qt.Key_Comma, 0, "step_frame"),
          (Qt.Key_Period, 0, "step_frame"))),
        (N_("Pos1 / Ende"), N_("Zum Anfang / zum Schluss"), ((Qt.Key_Home, 0, "goto"), (Qt.Key_End, 0, "goto"))),
        ("J / K / L", N_("Zurückspringen / Anhalten / Abspielen – L mehrmals: ×2, ×4"),
         ((Qt.Key_J, 0, "shuttle_back"), (Qt.Key_K, 0, "shuttle_stop"), (Qt.Key_L, 0, "shuttle_forward"))),
        ("↑ / ↓", N_("Zum vorherigen / nächsten Schnitt"), ((Qt.Key_Up, 0, "prev_edit"), (Qt.Key_Down, 0, "next_edit"))),
        ("M", N_("Zur nächsten Marke"), ((Qt.Key_M, 0, "next_mark"),)),
        (N_("N / Shift+N"), N_("Zum nächsten / vorigen Spielereignis (Haken, Down …)"),               # 1.57.138
         ((Qt.Key_N, 0, "next_game_event"), (Qt.Key_N, _SH, "prev_game_event"))),
        ("F", N_("Vollbild an / aus"), ((Qt.Key_F, 0, "toggle_fullscreen"),)))),
    (N_("Zeitleiste"), (
        ("I / O", N_("Clip beginnt / endet am Abspielkopf"), ((Qt.Key_I, 0, "set_start"), (Qt.Key_O, 0, "set_end"))),
        (N_("S oder Strg+B"), N_("Clip am Abspielkopf teilen"),
         ((Qt.Key_S, 0, "split_at_playhead"), ("Ctrl+B", "split_at_playhead"))),
        (N_("Entf"), N_("Markierten Clip oder Bereich löschen"), ((Qt.Key_Delete, 0, "delete_selected"),)),
        ("P", N_("Standbild am Abspielkopf einfügen"), ((Qt.Key_P, 0, "insert_hold"),)),
        ("+ / −", N_("Hinein- / herauszoomen"), ((Qt.Key_Plus, 0, "tl:zoom_in"), (Qt.Key_Minus, 0, "tl:zoom_out"))),
        (N_("Strg+0"), N_("Ganze Zeitleiste zeigen"), (("Ctrl+0", "tl:zoom_fit"),)))),
    (N_("Werkzeuge"), (
        ("V", N_("Auswählen"), ((Qt.Key_V, 0, "mode:select"),)),
        ("C", N_("Bildausschnitt"), ((Qt.Key_C, 0, "mode:crop"),)),
        ("D", N_("Zeichnen"), ((Qt.Key_D, 0, "mode:draw"),)),
        ("X", N_("Zensieren"), ((Qt.Key_X, 0, "mode:censor"),)),
        (N_("Strg+F"), N_("Funktion suchen"), ((Qt.Key_F, _CT, "search_functions"),)),                      # FSC-0080
        ("Esc", N_("Abbrechen, Werkzeug oder Auswahl aufheben – schliesst nie"),
         ((Qt.Key_Escape, 0, "mode:select"),)))),
    (N_("Projekt"), (
        (N_("Strg+Z / Strg+Y"), N_("Rückgängig / Wiederholen"), (("Ctrl+Z", "undo"), ("Ctrl+Y", "redo"))),
        (N_("Strg+S"), N_("Projekt speichern"), (("Ctrl+S", "save_project"),)),
        (N_("Strg+E"), N_("Exportieren wie zuletzt"), (("Ctrl+E", "export_last"),)),
        (N_("Strg+W"), N_("Editor schliessen"), (("Ctrl+W", "close"),)),
        ("?", N_("Diese Übersicht ein / aus"), ((Qt.Key_Question, 0, "help"),)))),
)


# 1.18.1: keys that change the cut – ignored while the recording is checked against a saved project
EDIT_KEYS = frozenset((Qt.Key_I, Qt.Key_O, Qt.Key_S, Qt.Key_Delete, Qt.Key_Backspace, Qt.Key_C, Qt.Key_D, Qt.Key_X,
                       Qt.Key_P))


class KeyHelp(QFrame):
    """1.17.1: the editor's key help – a compact panel over the window (no dialog), made from SHORTCUTS only; ?,
    Esc or its × close it."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("keyhelp")
        self.setAttribute(Qt.WA_StyledBackground, True)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 12, 12, 16)
        outer.setSpacing(8)
        top = QHBoxLayout()
        title = QLabel(_("Tastenkürzel"))
        title.setObjectName("keyhelptitle")
        top.addWidget(title)
        top.addStretch()
        self.tour_btn = QPushButton(_("Kurze Einführung"))          # FSC-0094
        self.tour_btn.setToolTip(_("Stellt den Editor in einer Minute vor."))
        self.tour_btn.setFocusPolicy(Qt.NoFocus)
        self.tour_btn.clicked.connect(parent.tour_start)
        top.addWidget(self.tour_btn)
        close = QToolButton()
        close.setObjectName("quietbtn")
        close.setText("×")
        close.setToolTip(_("Schliessen (? oder Esc)"))
        close.clicked.connect(self.hide)
        top.addWidget(close)
        outer.addLayout(top)
        self.texts, self.body = [], QWidget()                       # FSC-0080: the keys scroll where the window has no room for all
        self.body.setObjectName("keyhelpbody")
        grid = QGridLayout(self.body)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(28)
        grid.setVerticalSpacing(14)
        for n, (group, rows) in enumerate(SHORTCUTS):
            box = QGridLayout()                           # keys and texts in two aligned columns per group
            box.setHorizontalSpacing(10)
            box.setVerticalSpacing(4)
            head = QLabel(_(group).upper())
            head.setObjectName("keyhelphead")
            box.addWidget(head, 0, 0, 1, 2)
            for i, (keys, what, _checks) in enumerate(rows, start=1):
                k = QLabel(_(keys))
                k.setObjectName("kbd")
                box.addWidget(k, i, 0, Qt.AlignLeft | Qt.AlignVCenter)
                self.texts.append(QLabel(_(what)))
                box.addWidget(self.texts[-1], i, 1)
            box.setColumnStretch(1, 1)
            box.setRowStretch(len(rows) + 1, 1)
            grid.addLayout(box, n // 2, n % 2)
        self.area = QScrollArea()
        self.area.setObjectName("keyhelpbody")
        self.area.setFrameShape(QFrame.NoFrame)
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.body)
        outer.addWidget(self.area, 1)
        signs = QLabel(_("Zeichen auf der Zeitleiste").upper())
        signs.setObjectName("keyhelphead")
        outer.addWidget(signs)
        outer.addWidget(MarkLegend(parent.colours, parent.ratio, MARK_KINDS, bar=False))
        self.hide()

    def toggle(self):
        if self.isHidden():
            self.tour_btn.setEnabled(self.parentWidget().tour_may())
            self.show()                                             # first: only then the fonts of the sheet are known
            self.place()
            self.raise_()
        else:
            self.hide()

    def place(self):
        p, m, bar = self.parentWidget(), self.layout().contentsMargins(), self.area.verticalScrollBar().sizeHint().width()
        keys = self.body.layout()
        for text in self.texts:
            text.setWordWrap(False)
        for lay in (keys, self.layout()):
            lay.invalidate()
            lay.activate()
        line = self.width() - self.contentsRect().width()                              # the border
        rest = line + self.layout().sizeHint().height() - self.area.sizeHint().height()       # all but the keys
        side, wide, high = line + m.left() + m.right(), p.width() - 40, p.height() - 40
        need = keys.totalSizeHint()
        full = max(need.width() + bar + side, line + self.layout().minimumSize().width())
        if full > wide:                         # too long for one line each
            for text in self.texts:
                text.setWordWrap(True)
            keys.invalidate()
            keys.activate()
            tall = keys.totalHeightForWidth(wide - side - bar)
        else:
            wide, tall = full, need.height()
        w, h = wide, min(tall + rest, high)
        self.setGeometry((p.width() - w) // 2, (p.height() - h) // 2, w, h)


class ClickLabel(QLabel):
    """1.57.108: a label that says when it is clicked (the time display of the transport)."""
    clicked = Signal()

    def minimumSizeHint(self):                              # the time is always read whole, also in a large font
        return super().minimumSizeHint().expandedTo(QSize(self.room(), 0))

    def room(self) -> int:
        """Its width for every time up to 99 minutes, in whatever font: with a longer one the buttons beside it stay where they are."""
        return max(round(130 * qt_theme.current_zoom()), self.fontMetrics().horizontalAdvance("88:88.8 / 88:88.8  ×4") + 2)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()
            e.accept()
        else:
            super().mousePressEvent(e)


class TimeEdit(QLineEdit):
    """1.57.108: the field over the time display – ``left`` when it loses the focus (Enter, Esc, a click elsewhere;
    Qt 6's editingFinished stays silent when nothing was typed)."""
    left = Signal()

    def focusOutEvent(self, e):
        super().focusOutEvent(e)
        self.left.emit()


def editor_qss(c: dict, zoom: float = 1.0) -> str:
    """The editor's own style on top of the window's sheet: flat panels, tool buttons, the viewer's transport."""
    TYPE, RADIUS = qt_theme.TYPE, qt_theme.RADIUS          # 1.23: the window's scales

    def px(size):
        return f"{max(8, round(size * zoom))}px"
    return f"""
QWidget#editor {{ background: {c['bg']}; }}
QFrame#topbar {{ background: {c['panel']}; border-bottom: 1px solid {c['border']}; }}
QFrame#panel {{ background: {c['panel']}; border: none; }}
QFrame#panel QScrollArea, QFrame#panel QScrollArea > QWidget > QWidget {{ background: {c['panel']}; }}
QFrame#viewer {{ background: {c['bg']}; border: none; }}
QFrame#statusbar {{ background: {c['panel']}; border-top: 1px solid {c['border']}; }}
QMenu#insert::item {{ padding-left: 10px; }}
QMenu#insert::icon {{ padding-left: 12px; }}
QFrame#tlbar, QFrame#legend {{ background: {c['panel']}; border-bottom: 1px solid {c['border']}; }}
QLabel[class="section"] {{ color: {c['dim']}; font-size: {px(TYPE['label'])}; font-weight: 700; letter-spacing: 1px; }}
QLabel[class="title"] {{ color: {c['head']}; font-size: {px(TYPE['body'])}; font-weight: 700; }}
QLabel[class="brand"] {{ color: {c['dim']}; font-size: {px(TYPE['small'])}; font-weight: 600; }}
QLabel[class="time"] {{ color: {c['head']}; font-size: {px(TYPE['body'])}; font-weight: 600; }}
QLabel[class="label"] {{ color: {c['dim']}; }}
QLineEdit#projectname {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['m']}px; padding: 4px 8px;
    font-size: {px(TYPE['body'])}; font-weight: 600; color: {c['head']}; }}
QLineEdit#projectname:hover {{ border-color: {c['border']}; background: {c['field']}; }}
QLineEdit#projectname:focus {{ border-color: {c['accent']}; background: {c['field']}; }}
QLineEdit#timeedit {{ background: {c['field']}; border: 1px solid {c['accent']}; border-radius: {RADIUS['m']}px; padding: 2px 6px;
    font-size: {px(TYPE['body'])}; font-weight: 600; color: {c['head']}; }}
QLineEdit#search {{ background: {c['field']}; border: 1px solid {c['border']}; border-radius: {RADIUS['m']}px; padding: 4px 8px; }}
QLineEdit#search:focus {{ border-color: {c['accent']}; }}  /* 1.22.3: the ID rule hid the focus */
QToolButton#toolbtn {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['m']}px; padding: 3px; color: {c['fg']}; }}
QToolButton#toolbtn:hover {{ background: {c['hover']}; }}
QToolButton#toolbtn:pressed {{ background: {c['press']}; }}
QToolButton#toolbtn:checked {{ background: {c['btn']}; border-color: {c['accent']}; }}
QToolButton#toolbtn:disabled {{ background: transparent; color: {c['fg_dis']}; }}
QToolButton#toolbtn[popupMode="2"] {{ padding-right: 18px; }}
QToolButton#toolbtn::menu-indicator {{ image: url("{qt_theme.ui_icon('arrow', c['dim'])}"); width: 10px; height: 10px;
    subcontrol-origin: padding; subcontrol-position: center right; right: 4px; }}
QToolButton#quietbtn {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['m']}px; padding: 3px; }}
QToolButton#quietbtn:hover {{ background: {c['hover']}; }}
QToolButton#quietbtn:checked {{ background: {c['field']}; border-color: {c['border']}; }}
QToolButton#playbtn {{ background: {c['btn']}; border: 1px solid {c['border']}; border-radius: 18px; padding: 0; }}
QToolButton#playbtn:hover {{ background: {c['btn_hover']}; }}
QToolButton#playbtn:disabled {{ background: {c['btn_dis']}; border-color: {c['border']}; }}
QSplitter::handle {{ background: {c['border']}; }}
QSplitter::handle:horizontal {{ width: 1px; }}
QSplitter::handle:vertical {{ height: 1px; }}
QSplitter::handle:hover {{ background: {c['handle']}; }}
QFrame#noticebar {{ background: {c['field']}; border: none; border-bottom: 1px solid {c['border']};
    border-left: 3px solid {c['line']}; }}
QFrame#noticebar QLabel {{ color: {c['head']}; }}
QLabel#savestatus {{ color: {c['dim']}; padding: 0 4px; }}
QFrame#keyhelp {{ background: {c['panel']}; border: 1px solid {c['border']}; border-radius: {RADIUS['xl']}px; }}
QWidget#keyhelpbody {{ background: transparent; }}
QLabel#keyhelptitle {{ font-weight: 700; color: {c['head']}; }}
QLabel#keyhelphead {{ font-size: {px(TYPE['label'])}; font-weight: 700; color: {c['dim']}; letter-spacing: 1px; padding-bottom: 2px; }}
QLabel#kbd {{ background: {c['field']}; border: 1px solid {c['border']}; border-radius: {RADIUS['s']}px; padding: 1px 6px;
    color: {c['head']}; }}
QFrame#inspector QPushButton, QFrame#panel QPushButton {{ padding: 4px 10px; }}
QFrame#inspector QComboBox {{ padding: 3px 26px 3px 8px; }}
QFrame#inspector QLineEdit {{ padding: 4px 8px; }}
QSlider::groove:horizontal {{ height: 4px; background: {c['border']}; border-radius: {RADIUS['xs']}px; }}
QSlider::sub-page:horizontal {{ background: {c['dim']}; border-radius: {RADIUS['xs']}px; }}
QSlider::handle:horizontal {{ width: 14px; height: 14px; margin: -5px 0; border-radius: 7px; background: {c['head']};
    border: 1px solid {c['border']}; }}
QSlider::handle:horizontal:hover {{ background: {c['fg']}; }}
QSlider::sub-page:horizontal:disabled {{ background: {c['border']}; }}
QPushButton[class="seg"] {{ background: {c['btn']}; color: {c['fg']}; border-color: {c['border']}; }}  /* FSC-0080: a button like the others */
QPushButton[class="seg"]:hover {{ background: {c['btn_hover']}; }}
QPushButton[class="seg"]:checked {{ background: {c['btn']}; color: {c['head']}; border-color: {c['accent']}; }}
QPushButton[class="seg"]:disabled {{ background: {c['btn_dis']}; color: {c['fg_dis']}; }}
QFrame#panel QPushButton#primary:enabled, QFrame#noticebar QPushButton#primary:enabled {{ background: {c['btn']}; color: {c['head']};
    border-color: {c['accent']}; }}  /* filled is only the export */
QFrame#panel QPushButton#primary:hover, QFrame#noticebar QPushButton#primary:hover {{ background: {c['btn_hover']}; }}
QCheckBox::indicator:checked:enabled {{ background: transparent; image: url("{qt_theme.ui_icon('check', c['accent'])}"); }}
QListView#media {{ background: transparent; border: none; outline: 0; }}
QListWidget#marks {{ background: {c['field']}; border: 1px solid {c['border']}; border-radius: {RADIUS['m']}px; padding: 2px; outline: 0; }}
QListWidget#marks::item {{ padding: 4px 6px; border-radius: {RADIUS['s']}px; }}
QListWidget#marks::item:selected {{ background: {c['select']}; color: {c['on_select']}; }}
QListWidget#marks::item:hover:!selected {{ background: {c['hover']}; }}
QProgressBar#busy {{ max-height: 4px; min-height: 4px; }}
QFrame#section {{ background: transparent; border: none; border-bottom: 1px solid {c['border']}; }}
QToolButton#sechead {{ background: transparent; border: none; padding: 4px 0; color: {c['dim']}; font-size: {px(TYPE['label'])};
    font-weight: 700; letter-spacing: 1px; text-align: left; }}
QToolButton#sechead:hover {{ color: {c['head']}; }}
""" + column_qss(c, px(TYPE['small']), RADIUS['m']) + parts_qss(c, px(TYPE['small']), zoom)


class Section(QFrame):
    """One block of the inspector: a heading and a body; ``show_if`` hides the whole block. 1.57.108: the heading is
    a button that folds the body away (as the inspectors of DaVinci Resolve and Premiere) – ``folded`` says when
    the user did it. FSC-0080: ``folds`` False = the heading only names it, ``title`` "" = the page has the name."""

    def __init__(self, title: str, icons=None, folds=True):
        super().__init__()
        self.setObjectName("section")
        self._icons = icons if folds else None              # (open, folded) QIcons, None in a bare test
        self.folds = folds
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 8, 14, 10)
        lay.setSpacing(6)
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(4)
        self.head = QToolButton()
        self.head.setObjectName("sechead")
        self.head.setText(title.upper())
        self.head.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.head.setIconSize(QSize(12, 12))
        self.head.setCursor(Qt.PointingHandCursor)
        self.head.setFocusPolicy(Qt.NoFocus)
        if folds:
            self.head.setToolTip(_("Klicken klappt diesen Abschnitt ein oder aus."))
        else:
            self.head.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.head.setVisible(bool(title))
        self.head.clicked.connect(lambda: self.set_folded(not self.is_folded(), by_user=True))
        top.addWidget(self.head)
        top.addStretch()
        lay.addLayout(top)
        self.content = QWidget()
        self.body = QVBoxLayout(self.content)
        self.body.setContentsMargins(0, 2, 0, 4)
        self.body.setSpacing(8)
        lay.addWidget(self.content)
        self.folded = None                                  # callback(section, folded) after a click on the heading
        self._show_icon()

    def is_folded(self) -> bool:
        return self.content.isHidden()

    def set_folded(self, on: bool, by_user: bool = False):
        if bool(on) == self.is_folded() or not self.folds:
            return
        self.content.setVisible(not on)
        self._show_icon()
        if by_user and self.folded is not None:
            self.folded(self, bool(on))

    def _show_icon(self):
        if self._icons:
            self.head.setIcon(self._icons[1 if self.is_folded() else 0])

    def row(self, label: str, widget=None, stretch=True):
        """A form row: dim label left, the widget right – or below it where both do not fit (FSC-0080)."""
        r = self.form_row(label, widget, stretch)
        self.body.addLayout(r)
        return r

    @staticmethod
    def form_row(label: str, widget=None, stretch=True):
        r = FlowRow(spacing=8)
        r.fill_lines = True
        lab = QLabel(label)
        lab.setProperty("class", "label")
        lab.setMinimumWidth(78)
        r.addWidget(lab)
        if widget is not None:
            r.addWidget(widget)
            if stretch:
                widget._grow_to = 16777215
        return r


class EditorWindow(ClaudeMixin, ColumnMixin, InputMixin, InsertMixin, MomentsMixin, MontageMixin, MusicMixin, ProjectMixin, RangeMixin, ClipBase):
    """The full editor – see the module's docstring. ``media`` = the App's list of MediaItems for the library
    (callable), ``on_open(item, window)`` = the App opens another recording (a new window; ``window`` = this one, to
    be replaced when nothing was edited here), ``cache_dir`` = where the library's pictures are kept,
    ``layout`` = the splitter sizes remembered (setting editor_layout). 1.18.1: ``registry`` (projectsave; tests),
    ``autosave`` (setting editor_autosave), ``round_t`` (start of the round – part of the recording's identity)."""

    def __init__(self, path: str, marks: list, clips_dir: str, mode: str = "copy", sound: bool = True, media=None,
                 on_open=None, cache_dir: str | None = None, layout: dict | None = None, registry=None,
                 autosave: bool = True, round_t=None, montage_file: str | None = None, montage_new=None, montage_moved=None,
                 models_dir: str | None = None, **kw):
        self._project_init(registry, autosave, round_t)
        self._finder = textfind.Finder(models_dir) if models_dir else None   # 1.41.1: „Text finden“ (local OCR)
        self._text_busy = False
        self._text_src = None             # FSC-0039: the recording searched last
        self._montage_init(path, montage_file, montage_new, montage_moved)  # 1.22: a montage of several recordings
        self.media, self.on_open, self.cache_dir = media, on_open, cache_dir
        self._layout = dict(layout or {})
        self._lib_kept = self._layout.get("library") is True      # FSC-0080: folded away until it is asked for (a new key: with
        self._legend_tall = 0               # what the timeline's panel has got for the line of the signs
        self._lib_shown = False             # "lib" every layout of before has it open); … opened for a montage once
        self._column_init()                 # FSC-0080: the page of the column on the right (editorcolumn)
        self.parts = []
        self.pos = 0.0
        self.mode = "select"
        self.history = None
        self._content_crop_auto = False
        self._crop_chosen = False
        self._commit_key = None
        self._fullscreen = None             # what to restore when leaving the full screen
        self._layout_timer = None
        self._applying = False
        self._zoom_edit = None              # 1.19: (clip index, 0 start / 1 end) while the zoom frame is edited
        self._when_due = None               # FSC-0068: the drawing whose time was chosen on a picture of a second not known
        self._short = None                  # 1.20: shorts.ShortSpec of this cut (layout, title, subtitles)
        self._music_init()                  # 1.21: the own audio track A2 (editormusic)
        self._claude_init()                 # 1.27: „Mit Claude bearbeiten“ (editorclaude)
        self._inputs_init(path)             # 1.39.1: the input card (editorinputs)
        self._moments_init()                # 1.39.2: moments, idle, loading screen (editormoments)
        self._tour_init()                   # FSC-0094: the short introduction and the question whether to show it
        self._short_view = False            # 1.20: the preview shows the composed short …
        self._suggest_said = ("", "", None)      # FSC-0045: what the status line says of them (_suggest_say)
        self._short_hid = {}                # FSC-0045: … with these boxes (_censor_args)
        self._crop_saved = (None, None, False)
        self._ahead_t, self._ahead_timer = None, None    # 1.57.169: the moment under the mouse (_skim_ahead)
        self._mplayer = None                # 1.57.110: QtMultimedia for the plain stretches (qt_media) …
        self._mseg = False                  # … playing the stretch self._seg right now
        self._media_off = not qt_media.available()   # … or not at all (missing, or a file it could not play)
        super().__init__(path, marks, clips_dir, mode, sound, flags=Qt.Window, **kw)
        self.resize(1480, 900)
        self.setMinimumSize(MIN_W, MIN_H)
        self.setObjectName("editor")
        self.setAttribute(Qt.WA_DeleteOnClose)          # 1.16.1: the Qt side goes with the window (App prunes its list)
        self.setFocus()                                 # 1.18: the keys belong to the window, not to the first text field

    SAVED_MS = 2500                      # how long „Speichern“ says that it is done
    _save_said = None

    # ---- set-up
    def _ready(self, ok: bool):
        self.timeline.set_duration(self.info.duration, self.info.fps)
        self.timeline.set_source(0, name=os.path.splitext(os.path.basename(self.path))[0])   # FSC-0080: its name on the clips
        self.timeline.set_marks(self.marks)
        self._input_timeline(0)                          # 1.39.1: how busy the keys were
        if not ok:
            for w in (self.play_btn, self.split_btn, self.delete_btn, self.project_btn):
                w.setEnabled(False)
            self.history = sequence.History(sequence.EditState([]))
            self._refresh_undo()
            self._pstate = "unbound"                     # 1.18.1: an unreadable file has no project
            self._status_tick()
            return
        first = self.marks[0] if self.marks else None
        if first is not None:                            # a mark: the clip starts 20 s before it, ends 10 s after
            self.parts = [clipedit.Part(max(0.0, first - MARK_BEFORE_S), min(self.info.duration, first + MARK_AFTER_S))]
        else:
            self.parts = [clipedit.Part(0.0, self.info.duration)]
        self._parts_given = list(self.parts)                  # FSC-0080: the cut nobody has edited (_take_range)
        self.history = sequence.History(self._state())
        self.timeline.set_parts(self.parts)
        self._refresh()
        self.goto(0.0)
        self._project_begin()                            # 1.18.1: the project is looked up in a thread
        QTimer.singleShot(self.MEDIA_WARM_MS, self, self._media_warm)     # 1.57.149: the player loads the file now

    def _build(self, mode, sound):
        c = self.colours = qt_theme.colours(self.dark)
        self.setStyleSheet((self.styleSheet() or "") + editor_qss(c, qt_theme.current_zoom()))   # 1.22.3: zoom
        self.ratio = self.devicePixelRatioF() if hasattr(self, "devicePixelRatioF") else 1.0
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.topbar = self._build_topbar(c)
        outer.addWidget(self.topbar)
        top = self.topbar.layout()
        self._project_widgets(top, top.indexOf(self.name_edit) + 1)      # 1.18.1: save status and the notice bar
        outer.addWidget(self.notice)
        self.notice.on_show = self.tour_stop
        self._status_timer.timeout.connect(self._tour_tick)
        self.vsplit = QSplitter(Qt.Vertical)
        self.vsplit.setChildrenCollapsible(False)
        self.hsplit = QSplitter(Qt.Horizontal)
        self.hsplit.setChildrenCollapsible(False)
        self.library = MediaLibrary(self.dark, self.cache_dir, self.ffmpeg, self.ratio)
        self.library.setMinimumWidth(200)
        self.library.opened.connect(self._open_media)
        self.library.shown.connect(lambda it: self._show_file(it.path))
        self.hsplit.addWidget(self.library)
        self.hsplit.addWidget(self._build_viewer(c))
        self.inspector = self._build_inspector(c, mode)
        self.hsplit.addWidget(self.inspector)
        self.hsplit.setStretchFactor(0, 0)
        self.hsplit.setStretchFactor(1, 1)
        self.hsplit.setStretchFactor(2, 0)
        self.vsplit.addWidget(self.hsplit)
        self.vsplit.addWidget(self._build_timeline(c))
        self.vsplit.setStretchFactor(0, 1)
        self.vsplit.setStretchFactor(1, 0)
        outer.addWidget(self.vsplit, 1)
        outer.addWidget(self._build_statusbar(c))
        self._shortcuts()
        sizes = self._layout.get("h") or [LIB_W, 900, INSP_W]
        vsizes = self._layout.get("v") or [640, TL_H]
        self.hsplit.setSizes([int(v) for v in sizes][:3])
        self.vsplit.setSizes([int(v) for v in vsizes][:2])
        self.lib_btn.setChecked(self._lib_kept)
        self.insp_btn.setChecked(self._layout.get("insp", True))
        self.legend_btn.setChecked(self._layout.get("legend") is not False)
        self._toggle_panel(self.library, self.lib_btn.isChecked())
        self._toggle_panel(self.inspector, self.insp_btn.isChecked())
        for sp in (self.hsplit, self.vsplit):
            sp.splitterMoved.connect(self._layout_changed)
        self._set_mode("select")
        self._mode_changed(self.mode_box.currentIndex(), save=False)
        self.gif_box.currentIndexChanged.connect(lambda _i: self._changed())
        self.bridge.library.connect(self._library_scanned)
        self._fill_library()

    def _tool(self, name, tip, slot=None, checkable=False, size=18, quiet=False):
        """A flat icon button; ``quiet`` = a toggle whose "on" is a tinted icon, not a filled button (the panel
        switches, mute)."""
        c = self.colours
        b = QToolButton()
        b.setObjectName("quietbtn" if quiet else "toolbtn")
        b.setIcon(qt_icons.icon(name, c["fg"], c["head"], c["fg_dis"], c["head"],
                                size=size, ratio=self.ratio))
        b.setIconSize(QSize(size, size))
        b.setToolTip(tip)
        b.setAutoRaise(True)
        b.setFocusPolicy(Qt.NoFocus)
        b.setCheckable(checkable)
        if slot is not None:
            b.clicked.connect(slot)
        return b

    def _wide(self, row, sign, text, slot, tip="", name=None):
        """A button of the column's grid: symbol, then the word; ``name`` = the whole of it where the word is short."""
        c = self.colours
        b = self._btn(row, text, slot, tip)
        b.setProperty("class", "wide" if sign else "wide mid")
        b.setAccessibleName(name or text)
        if sign:
            size = editorparts.px(16)
            b.setIconSize(QSize(size, size))
            b.setIcon(qt_icons.icon(sign, c["fg"], c["head"], c["fg_dis"], c["head"], size=size, ratio=self.ratio))
        return b

    @staticmethod
    def _group(sec, text, right=None):
        """A small heading above a group, with a line above it where it is not the first; ``right`` at its end."""
        if sec.body.count():
            rule = QFrame()
            rule.setObjectName("rule")
            sec.body.addSpacing(2)
            sec.body.addWidget(rule)
        head = editorparts.heading(text)
        if right is None:
            sec.body.addWidget(head)
        else:
            line = QHBoxLayout()
            line.setSpacing(8)
            line.addWidget(head, 1)
            line.addWidget(right)
            sec.body.addLayout(line)
        return head

    def _switch(self, sec, text, tip):
        box = editorparts.Switch(tip)
        box.setText(text)
        line = WrapCheck(box, right=True)
        line.setText(text)
        line.setToolTip(tip)
        sec.body.addWidget(line)
        return box

    NAME_MIN, NAME_ROOM = 140, 220           # px of the project's name: at least, before the words beside the logo

    def _build_topbar(self, c):
        bar = QFrame()
        bar.setObjectName("topbar")
        bar.setFixedHeight(46)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(12, 0, 12, 0)
        lay.setSpacing(6)
        logo = QLabel()
        logo.setPixmap(qt_icons.pixmap("compass", c["head"], 20, self.ratio))
        logo.setFixedSize(22, 22)
        lay.addWidget(logo)
        self.brand = QLabel(_("Fog Scout · Editor"))
        self.brand.setProperty("class", "brand")
        lay.addWidget(self.brand)
        lay.addSpacing(10)
        self.name_edit = QLineEdit()
        self.name_edit.setObjectName("projectname")
        self.name_edit.setToolTip(_("Name des Projekts – auch der Name des exportierten Clips."))
        self.name_edit.setMinimumWidth(self.NAME_MIN)
        self.name_edit.setMaximumWidth(460)
        self.name_edit.setClearButtonEnabled(False)
        self.name_edit.returnPressed.connect(self.setFocus)
        lay.addWidget(self.name_edit, 3)                         # its text before empty room
        self.undo_btn = self._tool("undo", _("Rückgängig (Strg+Z)."), self.undo)
        self.redo_btn = self._tool("redo", _("Wiederholen (Strg+Y)."), self.redo)
        lay.addWidget(self.undo_btn)
        lay.addWidget(self.redo_btn)
        lay.addStretch(1)
        self.busy = QProgressBar()
        self.busy.setObjectName("busy")
        self.busy.setRange(0, 0)
        self.busy.setTextVisible(False)
        self.busy.setFixedWidth(90)
        self.busy.setVisible(False)
        lay.addWidget(self.busy)
        self.lib_btn = self._tool("panel_left", _("Bibliothek ein-/ausblenden."), checkable=True, quiet=True)
        self.lib_btn.toggled.connect(lambda on: self._toggle_panel(self.library, on))
        self.lib_btn.clicked.connect(self._lib_picked)
        self.insp_btn = self._tool("panel_right", _("Inspector ein-/ausblenden."), checkable=True, quiet=True)
        self.insp_btn.toggled.connect(lambda on: self._toggle_panel(self.inspector, on))
        self.all_btn = self._tool("more", _("Alle übrigen Funktionen"), self.show_more)       # FSC-0080: while the column is folded away
        self.insp_btn.toggled.connect(lambda on: self.all_btn.setVisible(not on))
        lay.addWidget(self.all_btn)
        self.tl_btn = self._tool("panel_bottom", _("Zeitleiste ein-/ausblenden."), checkable=True, quiet=True)
        self.tl_btn.setChecked(True)
        self.tl_btn.toggled.connect(lambda on: self._toggle_panel(self.tl_panel, on))
        for b in (self.lib_btn, self.insp_btn, self.tl_btn):
            lay.addWidget(b)
        lay.addSpacing(8)
        self.project_btn = QPushButton(_("Speichern"))           # FSC-0110: a word, and beside the export – they are two things
        self._save_look()
        self.project_btn.setToolTip(_("Speichern = das Projekt zum Weiterbearbeiten (Strg+S): Schnitt, Ausschnitt, Zeichnungen, Zensur "
                                      "und Export-Einstellungen dieser Aufnahme.") + "\n" + _("Exportieren = das fertige Video."))
        self.project_btn.setFocusPolicy(Qt.NoFocus)
        self.project_btn.clicked.connect(self.save_project)
        lay.addWidget(self.project_btn)
        self.save_btn = QPushButton(_("Exportieren"))
        self.save_btn.setObjectName("primary")
        drop_sign(self.save_btn, primary=True)
        self.save_btn.setToolTip(_("Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Strg+E nimmt die letzte Wahl. "
                                   "Der Clip kommt in den Ordner „Clips“ neben den Aufnahmen."))
        self.save_btn.setFocusPolicy(Qt.NoFocus)
        self.save_btn.clicked.connect(self._export_menu)
        lay.addWidget(self.save_btn)
        return bar

    def _save_look(self, done=False):
        """„Speichern“ – or, for a moment after it, that it is done."""
        c = self.colours
        self.project_btn.setText(_("Gespeichert") if done else _("Speichern"))
        self.project_btn.setIcon(qt_icons.icon("check" if done else "save", c["ok"] if done else c["fg"], c["ok"] if done else c["head"],
                                               c["fg_dis"], size=16, ratio=self.ratio))

    def _brand_room(self):
        """The words beside the logo are there while everything else of the bar has its room."""
        lay = self.topbar.layout()
        lay.activate()
        need = lay.minimumSize().width() + (0 if self.busy.isVisibleTo(self.topbar) else self.busy.width() + lay.spacing())
        need += self.save_status.sizeHint().width() - self.save_status.minimumSizeHint().width()       # it is read whole first
        need += self.NAME_ROOM - self.NAME_MIN                                                          # … and so is most of the name
        if self.brand.isHidden():
            need += self.brand.sizeHint().width() + lay.spacing()
        self.brand.setVisible(need <= self.width())

    def _save_wide(self):
        """As wide as the longer of its two words: nothing beside it moves."""
        done = self.project_btn.text() == _("Gespeichert")
        wide = 0
        for on in (not done, done):
            self._save_look(on)
            wide = max(wide, self.project_btn.sizeHint().width())
        self.project_btn.setMinimumWidth(wide)
        self._brand_room()

    def _saved_now(self):
        """The user's own saving is through (editorproject)."""
        self._save_look(True)
        if self._save_said is None:
            self._save_said = QTimer(self)
            self._save_said.setSingleShot(True)
            self._save_said.timeout.connect(self._save_look)
        self._save_said.start(self.SAVED_MS)

    def _build_viewer(self, c):
        box = QFrame()
        box.setObjectName("viewer")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self.preview = PreviewView(self.dark)
        self.preview.plain = True
        self.preview.setMinimumSize(320, 180)
        self.preview.boxes_changed.connect(lambda: self._claude_cover())     # FSC-0040: first of all
        self.preview.boxes_changed.connect(self._boxes_changed)
        self.preview.boxes_changed.connect(lambda: self._commit())
        self.preview.boxes_changed.connect(self._only_done)                      # FSC-0080
        self.preview.limit = self._only_here
        self.preview.crop_changed.connect(self._crop_moved)
        self.preview.shapes_changed.connect(self._shapes_changed)
        self.preview.shape_picked.connect(self._draw_picked)
        self.preview.source_changed.connect(self._censor_hint)               # FSC-0039: do the suggestions belong to it?
        self.preview.source_changed.connect(self._suggest_follow)
        self.preview.new_times = self._times_from_here
        self.preview.new_src = lambda: self._picture_at()[1]                 # 1.22: drawn on that recording
        self.preview.accepts = lambda: not self._edit_locked() and self._picture_fits()
        self.preview.box_click = True                                        # FSC-0080: a click on a box takes the tool
        self.preview.box_pressed.connect(self._box_pressed)
        self.preview.one_box = True                                          # … and „Kasten zeichnen“ draws one, then it ends
        self.preview.drawing_ended.connect(lambda: self.tool_btn.setChecked(False))
        self.preview.also = self._boxes_also
        self.preview.rate = self._range_fps                                  # FSC-0045: the edges of a drawing's times
        self.preview.beside_boxes.connect(lambda: self._set_mode("select"))
        self.preview.box_menu.connect(self._box_menu)
        self._insert_init()                                                  # FSC-0080: a click on free picture
        lay.addWidget(self.preview, 1)
        lay.addWidget(self._build_transport(c))
        return box

    def _build_transport(self, c):
        bar = self.transport = QFrame()
        bar.setObjectName("panel")
        bar.setFixedHeight(52)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(12, 0, 12, 0)
        lay.setSpacing(4)
        self.pos_label = ClickLabel("0:00.0 / 0:00.0")
        self.pos_label.setProperty("class", "time")
        self.pos_label.setCursor(Qt.IBeamCursor)            # 1.57.108: click, type a time, Enter (as in Resolve)
        self.pos_label.setToolTip(_("Klicken und eine Zeit eintippen, Enter springt hin – z. B. 1:23.5, 83, +5 "
                                    "oder -2 (relativ). Esc bricht ab."))
        self.pos_label.clicked.connect(self.edit_time)
        lay.addWidget(self.pos_label)
        self.pos_edit = TimeEdit()
        self.pos_edit.setObjectName("timeedit")
        self.pos_edit.setPlaceholderText("1:23.5")
        self.pos_edit.setToolTip(self.pos_label.toolTip())
        self.pos_edit.returnPressed.connect(self._time_typed)
        self.pos_edit.left.connect(self._time_edit_done)
        self.pos_edit.hide()
        lay.addWidget(self.pos_edit)
        lay.addStretch(1)
        self.b_start = self._tool("to_start", _("Zum Anfang (Pos1)."), lambda: self.goto(0.0))
        self.b_back5 = self._tool("rewind", _("5 Sekunden zurück (Shift+←)."), lambda: self.step(-STEP_BIG))
        self.play_btn = QToolButton()
        self.play_btn.setObjectName("playbtn")
        self.play_btn.setFixedSize(36, 36)
        self.play_btn.setIconSize(QSize(20, 20))
        self.play_btn.setFocusPolicy(Qt.NoFocus)
        self.play_btn.setToolTip(_("Abspielen / Pause (Leertaste)"))
        self.play_btn.clicked.connect(self.toggle_play)
        self._play_icons = (qt_icons.icon("play", c["head"], size=20, ratio=self.ratio),
                            qt_icons.icon("pause", c["head"], size=20, ratio=self.ratio))
        self.play_btn.setIcon(self._play_icons[0])
        self.b_fwd5 = self._tool("forward", _("5 Sekunden vor (Shift+→)."), lambda: self.step(STEP_BIG))
        self.b_end = self._tool("to_end", _("Zum Ende (Ende)."), lambda: self.goto(self.timeline.total()))
        for b in (self.b_start, self.b_back5):
            lay.addWidget(b)
        lay.addSpacing(4)
        lay.addWidget(self.play_btn)
        lay.addSpacing(4)
        for b in (self.b_fwd5, self.b_end):
            lay.addWidget(b)
        lay.addSpacing(14)
        self.in_btn = self._tool("mark_in", _("Der Clip unter dem Abspielkopf beginnt hier (Taste I)."), self.set_start)
        self.out_btn = self._tool("mark_out", _("Der Clip unter dem Abspielkopf endet hier (Taste O)."), self.set_end)
        self.watch_btn = self._tool("clip", _("Spielt den ganzen Schnitt von vorn ab und springt danach zurück."),
                                    self.watch_clip)
        for b in (self.in_btn, self.out_btn, self.watch_btn):
            lay.addWidget(b)
        lay.addStretch(1)
        self.mute_btn = self._tool("volume", _("Ton der Vorschau an/aus (Windows)."), checkable=True, quiet=True)
        self._vol_icons = (qt_icons.icon("volume", c["fg"], c["head"], c["fg_dis"], c["fg"], ratio=self.ratio),
                           qt_icons.icon("mute", c["dim"], c["head"], c["fg_dis"], c["dim"], ratio=self.ratio))
        self.mute_btn.setChecked(not self.sound_box.isChecked())
        self.mute_btn.setIcon(self._vol_icons[1 if self.mute_btn.isChecked() else 0])
        self.mute_btn.toggled.connect(self._mute_toggled)
        self.sound_box.toggled.connect(lambda on: self.mute_btn.setChecked(not on))
        # 1.38.5: the box is never shown here (the mute button stands for it) – without a Qt parent its C++ object
        # outlived the window, and its two lambdas (this one, ClipBase's setting) kept every closed editor alive
        self.sound_box.setParent(self)
        self.sound_box.hide()
        lay.addWidget(self.mute_btn)
        self.volume = guard_wheel(QSlider(Qt.Horizontal))
        self.volume.setRange(0, 100)
        self.volume.setValue(100)
        self.volume.setMinimumWidth(30)                     # it gives way where the bar is narrow
        self.volume.setMaximumWidth(90)
        self.volume.setFocusPolicy(Qt.NoFocus)
        self.volume.setToolTip(_("Lautstärke der Vorschau (nicht des Clips)."))
        self.volume.valueChanged.connect(self._volume_changed)
        lay.addWidget(self.volume)
        lay.addSpacing(8)
        self.fs_btn = self._tool("fullscreen", _("Vollbild – nur die Vorschau (F, Esc beendet)."), self.toggle_fullscreen)
        lay.addWidget(self.fs_btn)
        return bar

    def _build_inspector(self, c, mode):
        panel = QFrame()
        panel.setObjectName("panel")
        panel.setMinimumWidth(max(260, round(244 * qt_theme.current_zoom())))      # FSC-0080: no button cut off at 150 %
        pl = QVBoxLayout(panel)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(0)
        for part in self._column_head(c):
            pl.addWidget(part)
        area = self.insp_area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        body = QFrame()
        body.setObjectName("inspector")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)
        self._column_body(bl)
        self.sections = {}
        icons = (qt_icons.icon("chevron_down", c["dim"], c["head"], size=12, ratio=self.ratio),
                 qt_icons.icon("chevron_right", c["dim"], c["head"], size=12, ratio=self.ratio))
        self._user_folded = {k for k in FOLDS if k in (self._layout.get("folded") or ())}              # 1.57.108
        titles = {"marks": _("Marken (F8)"), "moments": _("Momente"), "draw": _("Zeichnen"), "zoom": _("Zoom")}
        for key in (sec for secs in SECTIONS.values() for sec in secs):
            build = getattr(self, "_section_" + key)
            sec = Section(titles.get(key, ""), icons, key in FOLDS)
            sec.key = key
            build(sec, mode)
            sec.set_folded(key in self._user_folded)
            sec.folded = self._section_folded
            self.sections[key] = sec
            bl.addWidget(sec)
        self._page_show()
        bl.addStretch()
        area.setWidget(body)
        pl.addWidget(area, 1)
        from PySide6.QtWidgets import QComboBox
        for box in body.findChildren(QComboBox):               # a long entry never widens the panel; FSC-0080: where there
            box.setSizeAdjustPolicy(QComboBox.AdjustToContents)                                 # is room it is read whole
            box.setMinimumWidth(100)
        return panel

    def _section_clip(self, sec, mode):
        self.clip_title = QLabel("")
        self.clip_title.setTextFormat(Qt.PlainText)
        self.clip_title.setProperty("class", "title")
        sec.body.addWidget(self.clip_title)
        self.clip_facts = QLabel("")
        self.clip_facts.setProperty("class", "dim")
        self.clip_facts.setWordWrap(True)
        sec.body.addWidget(self.clip_facts)
        self.speed_box = self._combo(None, [(v, _(SPEED_LABELS[v]) if v == 1.0 else SPEED_LABELS[v])
                                            for v in clipedit.SPEEDS], 1.0,
                                     _("Zeitlupe oder Zeitraffer für den markierten Clip. Der Ton läuft mit."),
                                     self._speed_picked)
        sec.row(_("Tempo"), self.speed_box, stretch=False)
        self.reverse_box = QCheckBox(_("Rückwärts"))
        self.reverse_box.toggled.connect(self._reverse_toggled)
        sec.body.addWidget(self.reverse_box)
        self.reverse_hint = QLabel("")
        self.reverse_hint.setProperty("class", "dim")
        self.reverse_hint.setWordWrap(True)
        sec.body.addWidget(self.reverse_hint)
        row = FlowRow(spacing=6)
        self.split_btn = self._btn(row, _("Teilen"), self.split_at_playhead,
                                   _("Teilt den Clip unter dem Abspielkopf in zwei (Taste S)."))
        self.delete_btn = self._btn(row, _("Löschen"), self.delete_selected,
                                    _("Entfernt den markierten Clip von der Zeitleiste (Entf) – die Aufnahme bleibt."))
        self.delete_btn.setObjectName("danger")
        sec.body.addLayout(row)

    # ---- 1.19: effects of the marked clip
    FX_SLIDERS = (("brightness", N_("Helligkeit"), -50, 50, 0), ("contrast", N_("Kontrast"), 50, 200, 100),
                  ("saturation", N_("Sättigung"), 0, 200, 100))

    def _clip_for(self, sec):
        """FSC-0080: which clip the controls below are about."""
        lab = QLabel("")
        lab.setTextFormat(Qt.PlainText)
        lab.setProperty("class", "dim")
        lab.setWordWrap(True)
        sec.body.addWidget(lab)
        return lab

    def _section_colour(self, sec, mode):
        self.colour_for = self._clip_for(sec)
        self.fx_sliders, self.fx_values = {}, {}
        tips = {"brightness": _("Heller oder dunkler – nur dieser Clip."),
                "contrast": _("Mehr oder weniger Kontrast – nur dieser Clip."),
                "saturation": _("Kräftigere oder blassere Farben, ganz links schwarz-weiss – nur dieser Clip.")}
        for key, label, lo, hi, zero in self.FX_SLIDERS:
            sl = guard_wheel(QSlider(Qt.Horizontal))
            sl.setRange(lo, hi)
            sl.setValue(zero)
            sl.setToolTip(tips[key])
            sl.setFocusPolicy(Qt.NoFocus)
            val = QLabel("")
            val.setProperty("class", "dim")
            val.setMinimumWidth(38)
            box = QHBoxLayout()
            box.setSpacing(6)
            box.addWidget(sl, 1)
            box.addWidget(val)
            holder = QWidget()
            holder.setLayout(box)
            box.setContentsMargins(0, 0, 0, 0)
            sec.row(_(label), holder)
            sl.valueChanged.connect(self._color_changed)
            self.fx_sliders[key], self.fx_values[key] = sl, val
        row = FlowRow(spacing=6)
        self.fx_reset_btn = self._btn(row, _("Farbe zurücksetzen"), self._color_reset,
                                      _("Helligkeit, Kontrast und Sättigung dieses Clips wieder wie aufgenommen."))
        self.fx_all_btn = self._btn(row, _("Auf alle Clips"), self._color_to_all,
                                    _("Übernimmt Helligkeit, Kontrast und Sättigung dieses Clips für alle Clips auf der "
                                      "Zeitleiste (ein Schritt, Strg+Z macht ihn rückgängig)."))
        sec.body.addLayout(row)

    def _section_zoom(self, sec, mode):
        self.zoom_for = self._clip_for(sec)
        row = editorparts.grid(2)
        self.zoom_btns = {}
        for which, sign, text, tip in ((0, "zoom_in", _("Start-Ausschnitt"),
                                        _("Den Ausschnitt am Anfang des Clips in der Vorschau "
                                          "ziehen – dazwischen fährt die Kamera gleichmässig.")),
                                       (1, "zoom_out", _("End-Ausschnitt"), _("Den Ausschnitt am Ende des Clips in der Vorschau ziehen."))):
            b = self._wide(row, sign, text, lambda _c=False, w=which: self._zoom_tool(w), tip)
            b.setCheckable(True)
            self.zoom_btns[which] = b
        self.zoom_clear_btn = self._wide(row, "trash", _("Zoom entfernen"), self._zoom_clear,
                                         _("Der Clip zeigt wieder das ganze Bild."))
        sec.body.addLayout(row)
        self.zoom_still = self._switch(sec, _("Ohne Bewegung"),
                                       _("Ein fester Ausschnitt: Start und Ende gleich – der End-Ausschnitt folgt dem Start."))
        self.zoom_still.toggled.connect(self._zoom_still_toggled)

    def _section_hold(self, sec, mode):
        holds = [(v, f"{v:g} s") for v in clipedit.HOLDS]
        self.hold_box = self._combo(None, holds, 2.0, _("Wie lange ein Standbild steht – für ein neues, oder für das "
                                                        "markierte Standbild."), self._hold_picked)
        sec.row(_("Dauer"), self.hold_box, stretch=False)
        row = FlowRow(spacing=6)
        self.hold_btn = self._btn(row, _("Standbild einfügen"), self.insert_hold,
                                  _("Hält das Bild am Abspielkopf so lange an wie eingestellt (Taste P) – ohne Ton."))
        self.still_btn = self._btn(row, _("Bild als Foto speichern"), lambda: self.save_still(self._src_pos(), self._part_now()),
                                   _("Standbild am Abspielkopf als PNG neben den Clips speichern."))
        sec.body.addLayout(row)
        row = FlowRow(spacing=6)                             # FSC-0080: to the very picture that is meant
        self.b_back1 = self._btn(row, _("1 Bild zurück"), lambda: self.step_frame(-1), _("Ein Bild zurück (Strg+←); ← eine Sekunde."))
        self.b_fwd1 = self._btn(row, _("1 Bild vor"), lambda: self.step_frame(1), _("Ein Bild vor (Strg+→); → eine Sekunde."))
        sec.body.addLayout(row)

    def _fx_part(self):
        """(index, clip) of the marked clip, else (None, None)."""
        i = self.timeline.selection
        if i is None or not 0 <= i < len(self.parts):
            return None, None
        return i, self.parts[i]

    def _fx_show(self):
        """The section shows the marked clip's effects (without firing their handlers)."""
        i, p = self._fx_part()
        color = (p.color if p is not None and p.color else clipedit.COLOR_NONE)
        for (key, _label, _lo, _hi, _zero), v in zip(self.FX_SLIDERS, color):
            sl = self.fx_sliders[key]
            sl.blockSignals(True)
            sl.setValue(int(round(v * 100)))
            sl.blockSignals(False)
            self.fx_values[key].setText(f"{int(round(v * 100)):+d}" if key == "brightness" else f"{int(round(v * 100))} %")
        self.colour_for.setText("" if p is None else _("Gilt für Clip {n}.", n=i + 1))
        self.zoom_for.setText(_("Gilt für Clip {n}.", n=i + 1) if p is not None else
                              _("Gilt für den Clip unter dem Abspielkopf.") if self.parts else _("Keine Clips auf der Zeitleiste."))
        for b in self.zoom_btns.values():                       # FSC-0080: without a marked clip they mark one
            b.setEnabled(bool(self.parts))
        self.hold_btn.setEnabled(bool(self.parts))
        if p is None:
            self.zoom_clear_btn.setEnabled(False)
            self.zoom_still.setEnabled(False)
            return
        still = p.hold > 0
        for w in (*self.fx_sliders.values(), self.fx_reset_btn, self.fx_all_btn):
            w.setEnabled(True)
        self.fx_reset_btn.setEnabled(bool(p.color))
        self.zoom_still.setEnabled(True)
        self.zoom_clear_btn.setEnabled(bool(p.zoom))
        self.zoom_still.blockSignals(True)
        self.zoom_still.setChecked(bool(p.zoom) and p.zoom[0] == p.zoom[1])
        self.zoom_still.blockSignals(False)
        limit = clipedit.reverse_max_s(self._src_info(p))
        too_long = (p.end - p.start) > limit + 1e-6
        self.reverse_box.blockSignals(True)
        self.reverse_box.setChecked(p.reverse)
        self.reverse_box.blockSignals(False)
        self.reverse_box.setEnabled(not still and (p.reverse or not too_long))
        self.reverse_box.setToolTip(_("Spielt den Clip rückwärts ab, auch den Ton. Bei dieser Aufnahme höchstens "
                                      "{n} s je Clip (sonst braucht ffmpeg zu viel Arbeitsspeicher).", n=f"{limit:g}"))
        self.reverse_hint.setText(_("Rückwärts geht bis {n} s je Clip – diesen Clip vorher teilen.", n=f"{limit:g}")
                                  if too_long and not still and not p.reverse else "")
        self.reverse_hint.setVisible(bool(self.reverse_hint.text()))
        self.hold_box.blockSignals(True)
        if still:
            idx = self.hold_box.findData(p.hold)
            if idx < 0:
                self.hold_box.addItem(f"{p.hold:g} s", p.hold)
                idx = self.hold_box.count() - 1
            self.hold_box.setCurrentIndex(idx)
        self.hold_box.blockSignals(False)

    def _fx_set(self, i, key, **fields):
        """Change clip ``i`` and commit (``key`` merges a slider's drag into one undo step)."""
        self.parts = sequence.with_effects(self.parts, i, **fields)
        self.timeline.set_parts(self.parts)
        self._commit(key)
        self.goto(self.pos)

    def _color_changed(self, _v=None):
        i, p = self._fx_part()
        if p is None:
            return
        vals = [self.fx_sliders[k].value() / 100 for k, *_r in self.FX_SLIDERS]
        self._fx_set(i, ("color", i), color=clipedit.clean_color(vals))

    def _color_reset(self):
        i, p = self._fx_part()
        if p is not None and p.color:
            self._fx_set(i, None, color=None)

    def _color_to_all(self):
        _i, p = self._fx_part()
        if p is None:
            return
        self.parts = [replace(q, color=p.color) for q in self.parts]
        self.timeline.set_parts(self.parts)
        self._commit()
        self.goto(self.pos)
        self.status.setText(_("Farbe auf alle {n} Clips übernommen.", n=len(self.parts)))

    def _reverse_toggled(self, on):
        i, p = self._fx_part()
        if p is None or p.hold > 0:
            return
        if on and (p.end - p.start) > clipedit.reverse_max_s(self._src_info(p)) + 1e-6:
            self._fx_show()
            return
        self._fx_set(i, None, reverse=bool(on))

    def _hold_picked(self, _i=None):
        i, p = self._fx_part()
        if p is not None and p.hold > 0:
            self.parts = sequence.set_hold(self.parts, i, float(self.hold_box.currentData() or 2.0))
            self.timeline.set_parts(self.parts)
            self._commit()
            self.goto(self.pos)

    def insert_hold(self):
        """1.19 (P): a still of the picture at the playhead, as long as the box says."""
        self._hold_at(self.pos)

    def _hold_at(self, at: float):
        if not self.parts:
            return
        seconds = float(self.hold_box.currentData() or 2.0)
        parts, j = sequence.insert_hold(self.parts, at, seconds)
        if j is None:
            return
        self.parts = parts
        self.timeline.set_parts(self.parts)
        self.timeline.select(j)
        self._commit()
        self.goto(sequence.starts(self.parts)[j])
        self.status.setText(_("Standbild eingefügt: {n} s ohne Ton.", n=f"{seconds:g}"))

    def _fx_clear(self, i):
        if 0 <= i < len(self.parts) and clipedit.has_effects(self.parts[i]):
            self._zoom_leave()
            self._fx_set(i, None, color=None, zoom=None, reverse=False)

    # ---- 1.19: the zoom tool (the crop frame of the preview, borrowed for the clip's start/end box)
    def _zoom_tool(self, which):
        i, p = self._mark_here()
        if p is None:
            return
        if self._zoom_edit == (i, which):
            self._zoom_leave()
            return
        self._zoom_leave()
        if self._short_view:                                  # 1.20: the frame belongs on the recording's picture
            self.short_view_box.setChecked(False)
        if self.mode != "select":
            self._set_mode("select")
        pv = self.preview
        self._crop_saved = (pv.crop, pv.crop_ratio, pv.zoom_crop)
        self._zoom_edit = (i, which)
        for k, b in self.zoom_btns.items():
            b.setChecked(k == which)
        box = p.zoom[which] if p.zoom else (0.0, 0.0, 1.0, 1.0)
        pv.set_zoom_crop(False)
        pv.set_crop(box, (self.info.width or 16) / max(1, self.info.height or 9))
        pv.set_crop_edit(True)
        st = sequence.starts(self.parts)
        self.goto(st[i] if which == 0 else max(st[i], st[i + 1] - 0.05))
        self.status.setText(_("Zoom: Ausschnitt in der Vorschau ziehen oder an den Ecken grösser/kleiner ziehen – "
                              "Esc beendet."))

    def _zoom_leave(self) -> bool:
        """End the zoom tool: the preview's crop frame is the clip crop again. False when it was not on."""
        if getattr(self, "_zoom_edit", None) is None:
            return False
        self._zoom_edit = None
        crop, ratio, zc = self._crop_saved
        pv = self.preview
        pv.set_crop_edit(False)
        pv.set_crop(crop, ratio)
        pv.set_zoom_crop(zc)
        for b in self.zoom_btns.values():
            b.setChecked(False)
        if self.status.text().startswith(_("Zoom")):
            self.status.setText("")
        if not self._closed:
            self.goto(self.pos)
        return True

    def _zoom_moved(self):
        """The zoom frame was drawn or moved: the clip's start/end box (both with "Ohne Bewegung")."""
        i, which = self._zoom_edit
        if not 0 <= i < len(self.parts):
            self._zoom_leave()
            return
        p = self.parts[i]
        box = clipedit.clean_box(self.preview.crop)
        full = (0.0, 0.0, 1.0, 1.0)
        z = list(p.zoom) if p.zoom else [full, full]
        z[which] = box
        if self.zoom_still.isChecked():
            z = [box, box]
        self.parts = sequence.with_effects(self.parts, i, zoom=clipedit.clean_zoom(z))
        self.timeline.set_parts(self.parts)
        self._commit(("zoom", i, which))
        self._fx_show()

    def _zoom_still_toggled(self, on):
        i, p = self._fx_part()
        if p is None or not p.zoom:
            return
        if on:
            self._fx_set(i, None, zoom=clipedit.clean_zoom((p.zoom[0], p.zoom[0])))

    def _zoom_clear(self):
        i, p = self._fx_part()
        if p is not None and p.zoom:
            self._zoom_leave()
            self._fx_set(i, None, zoom=None)

    # ---- 1.20: the vertical short (export format "Short / TikTok")
    def _section_short(self, sec, mode):
        from . import shorts
        self.short_layout = self._combo(None, [("blur", _("Unscharfer Hintergrund")), ("crop", _("Zuschnitt 9:16"))],
                                        "blur", _("Unscharfer Hintergrund: das ganze Spielbild in der Mitte, oben und "
                                                  "unten dasselbe Bild unscharf. Zuschnitt: die Mitte (oder der "
                                                  "9:16-Ausschnitt unter Bild) füllt das Hochformat."),
                                        self._short_layout_picked)
        sec.row(_("Vorlage"), self.short_layout)
        self.short_view_box = QCheckBox(_("Als Short anzeigen"))
        self.short_view_box.setToolTip(_("Die Vorschau zeigt das fertige Hochformat mit Titel und Untertiteln – "
                                         "Zeichnungen und Zensur sind im Export drin, hier nicht zu sehen."))
        self.short_view_box.toggled.connect(self._short_view_toggled)
        sec.body.addWidget(self.short_view_box)
        self.short_title = QLineEdit()
        self.short_title.setPlaceholderText(_("Titel oben (leer = keiner)"))
        self.short_title.setMaxLength(shorts.MAX_TEXT)
        self.short_title.textEdited.connect(self._short_title_edited)
        self.short_title.returnPressed.connect(self.setFocus)
        sec.row(_("Titel"), self.short_title)
        self.short_size = self._combo(None, [(0, _("klein")), (1, _("mittel")), (2, _("gross"))], 1,
                                      _("Schriftgrösse des Titels."), self._short_size_picked)
        sec.row(_("Grösse"), self.short_size, stretch=False)
        lbl = QLabel(_("Untertitel"))
        lbl.setProperty("class", "label")
        sec.body.addWidget(lbl)
        self.sub_text = QLineEdit()
        self.sub_text.setPlaceholderText(_("Text eingeben, dann „Untertitel am Abspielkopf“"))
        self.sub_text.setMaxLength(shorts.MAX_TEXT)
        self.sub_text.returnPressed.connect(self._sub_add)
        sec.body.addWidget(self.sub_text)
        row = FlowRow(spacing=6)
        self.sub_add_btn = self._btn(row, _("Untertitel am Abspielkopf"), self._sub_add,
                                     _("Der Text erscheint ab dem Abspielkopf {n} s lang unten im Short.",
                                       n=f"{shorts.SUB_DEFAULT_S:g}"))
        sec.body.addLayout(row)
        self.sub_list = QListWidget()
        self.sub_list.setObjectName("marks")
        self.sub_list.setMaximumHeight(130)
        self.sub_list.setFocusPolicy(Qt.NoFocus)
        self.sub_list.itemClicked.connect(self._sub_picked)
        sec.body.addWidget(self.sub_list)
        row = FlowRow(spacing=6)
        self.sub_start_btn = self._btn(row, _("Beginnt hier"), lambda: self._sub_edge(0),
                                       _("Der markierte Untertitel beginnt am Abspielkopf."))
        self.sub_end_btn = self._btn(row, _("Endet hier"), lambda: self._sub_edge(1),
                                     _("Der markierte Untertitel endet am Abspielkopf."))
        self.sub_del_btn = self._btn(row, _("Entfernen"), self._sub_remove, _("Entfernt den markierten Untertitel."))
        sec.body.addLayout(row)

    def _mode_changed(self, _i, save=True):
        super()._mode_changed(_i, save)
        if getattr(self, "sections", None) is None:
            return
        if self.mode_box.currentData() != "shorts" and self._short_view:
            self.short_view_box.setChecked(False)
        self._inspector_refresh()

    def _short_spec(self):
        from . import shorts
        return self._short.copy() if self._short is not None else shorts.ShortSpec()

    def _short_set(self, spec, key=None):
        """The short changed: one undo step (``key`` merges typing), the preview and the timeline follow."""
        self._short = None if spec.empty() else spec
        self._commit(key)
        self._short_show()
        if self._short_view:
            self.goto(self.pos)

    def _short_show(self):
        """The section shows the short (without firing its handlers)."""
        spec = self._short_spec()
        for box, value in ((self.short_layout, spec.layout), (self.short_size, spec.title_size)):
            box.blockSignals(True)
            box.setCurrentIndex(max(0, box.findData(value)))
            box.blockSignals(False)
        if self.short_title.text() != spec.title and not self.short_title.hasFocus():
            self.short_title.setText(spec.title)
        row = self.sub_list.currentRow()
        self.sub_list.blockSignals(True)
        self.sub_list.clear()
        for sub in spec.subs:
            self.sub_list.addItem(f"{clipedit.fmt_pos(sub.t0)}–{clipedit.fmt_pos(sub.t1)}  {sub.text}")
        if 0 <= row < self.sub_list.count():
            self.sub_list.setCurrentRow(row)
        self.sub_list.blockSignals(False)
        has = self.sub_list.currentRow() >= 0
        for b in (self.sub_start_btn, self.sub_end_btn, self.sub_del_btn):
            b.setEnabled(has)
        self.timeline.set_subs([(s.t0, s.t1) for s in spec.subs])

    def _short_layout_picked(self, _i=None):
        spec = self._short_spec()
        spec.layout = self.short_layout.currentData() or "blur"
        self._short_set(spec)

    def _short_size_picked(self, _i=None):
        spec = self._short_spec()
        spec.title_size = int(self.short_size.currentData() or 0)
        self._short_set(spec)

    def _short_title_edited(self, text):
        from . import shorts
        spec = self._short_spec()
        spec.title = shorts.clean_text(text)
        self._short_set(spec, key="short_title")

    def _sub_add(self):
        from . import shorts
        text = shorts.clean_text(self.sub_text.text())
        if not text or not self.parts:
            self.status.setText(_("Erst den Text des Untertitels eingeben."))
            return
        spec = self._short_spec()
        if len(spec.subs) >= shorts.MAX_SUBS:                 # 1.57.174: gone after the next opening
            self.status.setText(_("Mehr als {n} Untertitel gehen nicht.", n=shorts.MAX_SUBS))
            return
        t0 = round(self.pos, 2)
        t1 = round(min(self.timeline.total(), t0 + shorts.SUB_DEFAULT_S), 2)
        if t1 - t0 < 0.1:
            t0 = max(0.0, t1 - shorts.SUB_DEFAULT_S)
        spec.subs.append(shorts.Sub(t0, t1, text))
        spec.subs.sort(key=lambda s: s.t0)
        self.sub_text.clear()
        self._short_set(spec)
        self.sub_list.setCurrentRow(next(i for i, s in enumerate(spec.subs) if s.t0 == t0 and s.text == text))
        self._short_show()

    def _sub_picked(self, _item=None):
        spec = self._short_spec()
        i = self.sub_list.currentRow()
        if 0 <= i < len(spec.subs):
            self.goto(spec.subs[i].t0)
        self._short_show()

    def _sub_edge(self, which):
        spec = self._short_spec()
        i = self.sub_list.currentRow()
        if not 0 <= i < len(spec.subs):
            return
        s = spec.subs[i]
        if which == 0:
            s.t0 = round(min(self.pos, s.t1 - 0.1), 2)
        else:
            s.t1 = round(max(self.pos, s.t0 + 0.1), 2)
        self._short_set(spec)

    def _subs_dragged(self, k, spans):
        """1.42.1: subtitle ``k`` moved or trimmed in the ruler – the new times, one undo step; the list keeps it
        marked (it may change its place in the time order)."""
        spec = self._short_spec()
        if len(spans) != len(spec.subs) or not 0 <= k < len(spec.subs):
            return
        for sub, (a, b) in zip(spec.subs, spans):
            sub.t0, sub.t1 = round(float(a), 2), round(float(b), 2)
        moved = spec.subs[k]
        spec.subs.sort(key=lambda s: s.t0)
        self._short_set(spec)
        self.sub_list.setCurrentRow(next(i for i, s in enumerate(spec.subs) if s is moved))
        self._short_show()
        self.status.setText(_("Untertitel {a}–{b}.", a=clipedit.fmt_pos(moved.t0), b=clipedit.fmt_pos(moved.t1)))

    def _sub_remove(self):
        spec = self._short_spec()
        i = self.sub_list.currentRow()
        if 0 <= i < len(spec.subs):
            del spec.subs[i]
            self._short_set(spec)

    def _short_view_toggled(self, on):
        if on and self.mode != "select":
            self._set_mode("select")
        if on:
            self._zoom_leave()
        self._short_view = bool(on)
        self.preview.overlays = not on
        self.goto(self.pos)

    def _short_canvas(self) -> tuple:
        _w, h = clipedit.scaled(self.info, clipedit.PREVIEW_H)
        return h * 9 // 16 // 2 * 2, h // 2 * 2

    def _play_size(self, part=None):
        return self._short_canvas() if self._short_view else self._fit_size(part)

    def _short_vf(self) -> list:
        """1.20: the clip crop and the short's canvas on the preview picture (only while it shows the short)."""
        if not self._short_view:
            return []
        from . import shorts
        cw, ch = self._short_canvas()
        out = []
        crop = self.edit_plan().crop
        if crop:
            x, y, w_, h_ = crop
            out.append(f"crop=iw*{w_:.5f}:ih*{h_:.5f}:iw*{x:.5f}:ih*{y:.5f}")
        spec = self._short_spec()
        out.append(shorts.canvas_filters(spec.layout, cw, ch, label="p"))
        return out

    def _play_vf(self, part, t0, still: bool = False, at: float = 0.0) -> list:
        return self._picture_vf(part, self._shown_part(part), t0, still, at)

    def _picture_vf(self, part, shown, t0, still: bool, at: float = 0.0) -> list:
        """FSC-0045: every filter of a preview picture, in the order of the export: what is hidden (on a short – else the
        preview draws it; what is played: _play_hides), the effects of ``shown`` (``part`` as it is shown), the black bars of a montage, the short."""
        if part is None:
            return self._short_vf()
        w, h = clipedit.scaled(self._src_info(part), clipedit.PREVIEW_H)
        return clipedit.preview_filters(shown, w, h, t0=t0, still=still, at=at, fit=self._fit_size(part),
                                        hide=self._short_hides(part, t0, True) if still else "") + self._short_vf()

    def _play_hides(self, part, t0) -> str:
        return self._short_hides(part, t0) if part is not None else ""

    def _short_hides(self, part, t0, single: bool = False) -> str:
        """FSC-0045: the censor boxes on the picture a short is made of, only to be seen: never more, nor longer, than the
        export hides. A picture that is played has its own time, a ``single`` one is that of ``t0``."""
        if not self._short_view:
            return ""
        self._short_hid = args = self._censor_args()
        info = self._src_info(part)
        fps = info.fps or 30.0
        w, h = clipedit.scaled(info, clipedit.PREVIEW_H)
        boxes = keptboxes.on_picture(args.get("censor") or (), self.info, info)
        if single or part.hold > 0:
            boxes = [b[:4] for b in boxes if clipedit.picture_hides(b, t0, fps, part.hold > 0)]
        boxes = [b for b in (clipedit.box_inside(b, (info.width, info.height), (w, h)) for b in boxes) if b]
        if not boxes:
            return ""
        return clipedit.censor_graph(boxes, args["censor_style"], w, h, src="", out="", tag="_h", base=round(t0, 3), fps=fps)

    def _shown_part(self, part):
        """FSC-0039: a box or drawing is placed on the whole picture of the recording – with a tool on, no zoom."""
        return replace(part, zoom=None) if part is not None and part.zoom and self.preview.whole else part

    def _whole_follow(self) -> bool:
        """The tool or the cut changed (goto comes after each): whether the preview shows whole pictures now. True when
        that is new."""
        whole = self.mode in WHOLE_MODES and any(p.zoom for p in self.parts)
        if whole == self.preview.whole:
            return False
        self.preview.set_whole(whole)
        return True

    def _picture_at(self) -> tuple:
        """FSC-0045: (second, recording) of the picture on display – not the playhead's: the next one takes a moment to be
        read, and a moment outside every clip is shown without the playhead."""
        shown = self.preview.shown
        return (shown.t, shown.src) if shown is not None else (self._src_pos(), getattr(self._part_now(), "src", 0))

    def _picture_fits(self) -> bool:
        """FSC-0045: whether a place on the picture on display is one for the tool that is on: never on a composed short, the
        zoom frame only on the recording's whole picture, the crop frame on the clip's own (zoomed when the clip is)."""
        shown = self.preview.shown
        if shown is None or shown.short:
            return False
        if self.preview.shape_tool and shown.t is None and self.draw_when_box.currentData() is not None:
            return False                                      # a drawing for a while: from a second not known yet
        if not self.preview.crop_edit:
            return True                                       # _to_frac knows the picture's part
        if self._zoom_edit is not None:                       # FSC-0068: that clip's frame, on a picture of its recording
            i = self._zoom_edit[0]
            if sequence.index_at(self.parts, self.pos) != i or shown.src != self.parts[i].src:
                return False
        if shown.fit != self._fit_shown(clipedit.Part(0.0, 0.0, src=shown.src)):        # FSC-0045: with the bars, or without
            return False
        part = self._part_now()
        zoomed = self._zoom_edit is None and part is not None and bool(part.zoom)
        return (shown.seen is not None) == zoomed

    def _paint(self, img, path=None, shown=None):
        if self._short_view and self._short is not None:          # the title and subtitles at the playhead
            from . import shorts
            img = shorts.paste_texts(img, self._short, self.pos)
        img = self._input_paint(img)                              # 1.39.1: the input card at the playhead
        super()._paint(img, path, shown)
        if self._when_due is not None and shown is not None and shown.t is not None:
            due, self._when_due = self._when_due, None
            if due is self.preview.shape_marked():
                self._draw_when(0)

    def _section_marks(self, sec, mode):
        self.mark_list = QListWidget()
        self.mark_list.setObjectName("marks")
        self.mark_list.setMaximumHeight(120)
        self.mark_list.setFocusPolicy(Qt.NoFocus)           # the window keeps the keys (arrows seek, M = next mark)
        self._fill_marks()
        self.mark_list.itemClicked.connect(lambda _it: self._goto_mark(self._picked_mark()))
        self.mark_list.itemDoubleClicked.connect(lambda _it: self.clip_around_mark())
        sec.body.addWidget(self.mark_list)
        row = FlowRow(spacing=6)
        self.around_btn = self._btn(row, _("Clip um Marke"), self.clip_around_mark,
                                    _("Der Clip beginnt {before} s vor der markierten Marke (ohne Auswahl: der "
                                      "nächsten am Abspielkopf) und endet {after} s danach.",
                                      before=f"{MARK_BEFORE_S:g}", after=f"{MARK_AFTER_S:g}"))
        self.around_btn.setEnabled(bool(self.marks))
        self.mark_btn = self._btn(row, _("Zur Marke ▸"), self.next_mark, _("Springt zur nächsten F8-Marke (Taste M)."))
        self.mark_btn.setEnabled(bool(self.marks))
        sec.body.addLayout(row)

    def _fill_marks(self):
        """The marks list: the recording's F8 marks (1.22: a montage's of every recording, with its name)."""
        self.mark_list.clear()
        tl = getattr(self, "timeline", None)
        for s, m in self._mark_rows():
            name = tl.src_names.get(s, "") if self._montage and tl is not None else ""
            self.mark_list.addItem(f"⚑  {name + ' · ' if name else ''}{clipedit.fmt_pos(m)}")
        rows = bool(self._mark_rows())
        for b in (getattr(self, "around_btn", None), getattr(self, "mark_btn", None)):
            if b is not None:
                b.setEnabled(rows)
        if getattr(self, "around_btn", None) is not None and self._montage:
            self.around_btn.setEnabled(False)               # it replaces every clip – not in a montage

    def _goto_mark(self, row):
        if row is not None:
            self.goto_src(row[1], row[0] if self._montage else None)

    def _section_picture(self, sec, mode):
        self.crop_box = self._combo(None, [(k, _(v) if k in ("none", "free", "9:16") else v)
                                           for k, v in CROP_LABELS.items()], "none",
                                    _("Schneidet einen Bereich aus dem Bild – 9:16 für YouTube Shorts und TikTok, 1:1 "
                                      "für Instagram. Den Rahmen in der Vorschau verschieben und an den Ecken ziehen."),
                                    self._crop_picked)
        sec.row(_("Ausschnitt"), self.crop_box)
        row = FlowRow(spacing=6)
        self.crop_btn = self._btn(row, _("Rahmen bearbeiten"), self._crop_tool,
                                  _("Rahmen in der Vorschau verschieben oder an den Ecken grösser/kleiner ziehen. "
                                    "Nochmal drücken beendet das Werkzeug."))
        self.crop_btn.setCheckable(True)
        self.crop_btn.setProperty("class", "seg")
        sec.body.addLayout(row)
        self.content_hint = QLabel(_("Die Aufnahme hat schwarze Ränder: „Ohne schwarze Ränder“ speichert nur das "
                                     "Spielbild, „Kein Ausschnitt“ das ganze Bild."))
        self.content_hint.setProperty("class", "dim")
        self.content_hint.setWordWrap(True)
        self.content_hint.setVisible(False)              # 1.12.6: once black borders were found
        sec.body.addWidget(self.content_hint)
        fades = [(v, _("aus") if v == 0 else f"{v:g} s") for v in clipedit.FADES]
        self.fade_in_box = self._combo(None, fades, 0.0, _("Der Clip beginnt aus Schwarz und mit leisem Ton."),
                                       lambda _i: self._commit())
        self.fade_out_box = self._combo(None, fades, 0.0, _("Der Clip endet in Schwarz, der Ton wird leiser."),
                                        lambda _i: self._commit())
        sec.row(_("Am Anfang einblenden"), self.fade_in_box, stretch=False)
        sec.row(_("Am Ende ausblenden"), self.fade_out_box, stretch=False)

    def _section_draw(self, sec, mode):
        tr = editorparts.grid(6)
        self.draw_btns = {}
        for kind, label in DRAW_TOOLS:
            b = self._tool(TOOL_ICONS[kind], _(label) + " – " + _("Im Bild ziehen (Text: klicken). Eine Zeichnung "
                                                                   "anklicken markiert sie, ziehen verschiebt sie, am "
                                                                   "gestrichelten Rand ziehen ändert die Grösse, Entf "
                                                                   "löscht sie."), checkable=True)
            b.setObjectName("tile")
            b.setAccessibleName(_(label))
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            b.toggled.connect(lambda on, k=kind: self._draw_tool(k, on))
            self.draw_btns[kind] = b
            tr.addWidget(b)
        sec.body.addLayout(tr)
        self.draw_text = QLineEdit()
        self.draw_text.setPlaceholderText(_("Text für das Text-Werkzeug"))
        self.draw_text.textEdited.connect(self._draw_text_edited)
        self.draw_text.returnPressed.connect(self.setFocus)
        sec.body.addWidget(self.draw_text)
        sec.body.addWidget(editorparts.heading(_("Farbe")))
        self.colour_row = editorparts.ColourRow()
        self.colour_btns = self.colour_row.btns
        self.colour_row.chosen.connect(self._draw_colour)
        self.colour_row.free_changed.connect(lambda colour: self._setting("clip_draw_colour", colour))
        self.colour_row.pick.number.returnPressed.connect(self.setFocus)
        sec.body.addWidget(self.colour_row)
        sec.body.addWidget(editorparts.heading(_("Stärke")))
        self.draw_size_box = editorparts.Tiles(self.colours, self.ratio, 4)
        for i, text in enumerate(SIZE_LABELS):
            self.draw_size_box.addItem(_(text), i, tip=_("Strichstärke bzw. Textgrösse."))
        self.draw_size_box.setCurrentIndex(1)
        self.draw_size_box.again.connect(self._draw_size)        # a drawing may have been pulled to a size in between
        self.draw_size_box.currentIndexChanged.connect(self._draw_size)
        sec.body.addWidget(self.draw_size_box)
        sec.body.addWidget(editorparts.heading(_("Sichtbar")))
        self.draw_when_box = self._combo(None, [(v, _(lbl)) for v, lbl in SHOW_FOR], 3.0,
                                         _("Wie lange die Zeichnung im Clip zu sehen ist – ab der Stelle des "
                                           "Abspielkopfs. Gilt für neue und für die markierte Zeichnung."),
                                         self._draw_when)
        self.draw_when_box.setAccessibleName(_("Sichtbar"))
        sec.body.addWidget(self.draw_when_box)
        xr = editorparts.grid(2)
        self.draw_del_btn = self._wide(xr, "trash", _("Entfernen"), self._draw_remove,
                                       _("Entfernt die markierte Zeichnung (Entf)."), name=_("Zeichnung entfernen"))
        self.draw_clear_btn = self._wide(xr, "trash", _("Alle entfernen"), self._draw_clear, _("Alle Zeichnungen entfernen"),
                                         name=_("Alle Zeichnungen entfernen"))
        sec.body.addLayout(xr)

    def _section_censor(self, sec, mode):
        self.censor_box = self._switch(sec, _("Beim Speichern anwenden"),
                                       _("Die Kästen werden im gespeicherten Clip unkenntlich gemacht (dafür wird das "
                                         "Bild neu kodiert, auch im Format „Schnell“).") + " " + _(COVERS_UPLOADS))
        self.censor_box.setChecked(self._censor_on)
        self.censor_box.toggled.connect(self._censor_toggled)
        self.censor_off = QLabel(_("Zensur ist aus: Die Kästen sind im fertigen Clip nicht drin."))
        self.censor_off.setProperty("class", "off")
        self.censor_off.setWordWrap(True)
        sec.body.addWidget(self.censor_off)
        self._group(sec, _("Art"))
        self.style_box = editorparts.Tiles(self.colours, self.ratio, 4)
        for key in clipedit.CENSOR_STYLES:
            self.style_box.addItem(_(CENSOR_SHORT.get(key, CENSOR_LABELS[key])), key, CENSOR_SIGNS[key], _(CENSOR_LABELS[key]))
        self.style_box.setCurrentIndex(self.style_box.findData(self._censor_style))
        self.style_box.currentIndexChanged.connect(self._censor_style_changed)
        sec.body.addWidget(self.style_box)
        self._group(sec, _("Hinzufügen"))
        zb = editorparts.grid(2)
        self.tool_btn = self._wide(zb, "rect_add", _("Kasten zeichnen"), self._tool_toggled,
                                   _("Im Bild einen Bereich aufziehen; Kästen lassen sich verschieben und am "
                                     "Rand grösser oder kleiner ziehen. Nochmal drücken beendet das Werkzeug."))
        self.tool_btn.setCheckable(True)
        self.names_btn = self._wide(zb, "people", _("Namen"), self._add_names_box,
                                    _("Setzt einen Kasten dorthin, wo DBD die Namen der Survivor zeigt (links unten "
                                      "im Spielbild) – bei Bedarf verschieben."), name=_("Namen links unten"))
        self.spectate_btn = self._wide(zb, "eye", _("Zuschauen"), self._add_spectate_boxes,
                                       _("Setzt Kästen auf die Namen, wie DBD sie beim Zuschauen zeigt: die Liste "
                                         "links weiter oben und den Namen oben in der Mitte – bei Bedarf verschieben."),
                                       name=_("Namen beim Zuschauen"))
        self.text_find_btn = self._wide(zb, "text_find", _("Text finden"), self.find_text,     # 1.41.1: on the still, found locally
                                        _("Sucht auf dem Bild am Abspielkopf nach Text (Namen, Chat) – auf diesem "
                                          "PC, nichts wird gesendet. Die Fundstellen erscheinen nummeriert."))
        sec.body.addLayout(zb)
        self.text_group = QWidget()                             # what „Text finden“ found, until it is taken or thrown away
        tl = QVBoxLayout(self.text_group)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(editorparts.GAP)
        tl.addWidget(editorparts.heading(_("Gefundener Text")))
        tb = editorparts.grid(2)
        self.text_take_btn = self._wide(tb, "check", _("Übernehmen"), self.take_text,
                                        _("Macht aus den nummerierten Fundstellen Zensurkästen (ein Schritt zum "
                                          "Rückgängigmachen)."), name=_("Vorschläge übernehmen"))
        self.text_drop_btn = self._wide(tb, "close", _("Verwerfen"), self.drop_text, name=_("Vorschläge verwerfen"))
        self.cl_names_btn = self._wide(tb, "names", _("{ki}: nur Namen"), self.claude_text_names,
                                       _("Schickt das Standbild (zensierte Bereiche bleiben zensiert) mit den "
                                         "nummerierten Fundstellen an {ki}; {ki} nennt nur die Nummern, die "
                                         "Namen oder Chat zeigen – die übrigen Vorschläge fallen weg."))
        tl.addLayout(tb)
        sec.body.addWidget(self.text_group)
        self.clear_btn = QPushButton(_("Alle entfernen"))
        self.clear_btn.setObjectName("quietlink")
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.setFocusPolicy(Qt.NoFocus)
        self.clear_btn.setToolTip(_("Entfernt alle Kästen dieses Clips (Strg+Z holt sie zurück)."))
        self.clear_btn.clicked.connect(self._clear_boxes)
        self._group(sec, _("Kästen in diesem Clip"), self.clear_btn)
        tools = QWidget()                                       # 1.41: a box only for a while (seconds of the recording)
        wb = editorparts.grid(3)
        tools.setLayout(wb)
        self.box_from_btn = self._wide(wb, None, _("Ab hier"), lambda: self.box_from_here(self._card_box()),
                                       _("Der markierte Kasten gilt erst ab dem Bild am Abspielkopf – z. B. wenn ein "
                                         "Name erst später erscheint."), name=_("Kasten ab hier"))
        self.box_until_btn = self._wide(wb, None, _("Bis hier"), lambda: self.box_until_here(self._card_box()),
                                        _("Der markierte Kasten gilt nur bis zum Bild am Abspielkopf."), name=_("Kasten bis hier"))
        self.box_always_btn = self._wide(wb, None, _("Immer"), lambda: self.box_always(self._card_box()),
                                         _("Der markierte Kasten gilt wieder für die ganze Aufnahme."), name=_("Kasten immer"))
        self.remove_btn = editorparts.bin_button(self.colours, self.ratio)
        self.remove_btn.setToolTip(_("Entfernt den markierten Kasten (Taste Entf)."))
        self.box_cards = editorparts.BoxCards(self.colours, self.ratio, tools, self.remove_btn)
        self.box_cards.picked.connect(self._card_picked)
        self.box_cards.removed.connect(self._card_removed)
        sec.body.addWidget(self.box_cards)
        self.censor_hint = QLabel("")
        self.censor_hint.setProperty("class", "dim")
        self.censor_hint.setWordWrap(True)
        sec.body.addWidget(self.censor_hint)
        self.preview.box_marked.connect(self._boxes_show)

    def _section_sound(self, sec, mode):
        self._group(sec, _("Aufnahme"))
        sec.body.addLayout(self._mix_row(stacked=True))
        self.mix_label.setVisible(False)                     # the group has the heading
        self._section_music(sec, mode)                       # 1.21: the own audio track A2

    def _section_export(self, sec, mode):
        self._mode_boxes(mode)
        fmt = FlowRow(spacing=6)
        fmt.addWidget(self.mode_box)
        fmt.addWidget(self.target_box)
        fmt.addWidget(self.gif_box)
        sec.row(_("Format"))
        sec.body.addLayout(fmt)
        enc = self._encoding_row()
        self.enc_label.setVisible(False)
        self.enc_widgets = self.enc_widgets[1:]                 # the section row names it; _mode_changed leaves it hidden
        sec.row(_("Kodierung"))
        sec.body.addLayout(enc)
        self.size_label = QLabel("")
        self.size_label.setProperty("class", "dim")
        self.size_label.setWordWrap(True)
        sec.body.addWidget(self.size_label)
        row = FlowRow(spacing=6)
        self.export_btn = self._btn(row, _("Exportieren"), lambda: self.export_for("set"),
                                    _("Schreibt den Schnitt als Clip in den Ordner „Clips“ neben den Aufnahmen – in dem "
                                      "Format, das hier eingestellt ist."))
        self.show_btn = self._btn(row, _("Im Explorer zeigen"), self._show_saved,
                                  _("Zeigt den zuletzt gespeicherten Clip im Explorer."))
        self.show_btn.setEnabled(False)
        self.open_btn = self._btn(row, _("Clips-Ordner öffnen"), self._open_clips, _("Öffnet den Ordner „Clips“ im Explorer."))
        sec.body.addLayout(row)

    def _build_timeline(self, c):
        self.tl_panel = QFrame()
        self.tl_panel.setObjectName("panel")
        self.tl_panel.setMinimumHeight(150)
        lay = QVBoxLayout(self.tl_panel)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        bar = QFrame()
        bar.setObjectName("tlbar")
        bar.setFixedHeight(34)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(10, 0, 10, 0)
        bl.setSpacing(2)
        title = QLabel(_("Zeitleiste"))
        title.setProperty("class", "section")
        bl.addWidget(title)
        bl.addSpacing(12)
        self.tl_split_btn = self._tool("split", _("Teilt den Clip unter dem Abspielkopf in zwei (Taste S)."),
                                       self.split_at_playhead)
        self.tl_delete_btn = self._tool("trash", _("Entfernt den markierten Clip von der Zeitleiste (Entf) – die "
                                                   "Aufnahme bleibt."), self.delete_selected)
        self.tl_speed_btn = self._tool("speed", _("Zeitlupe oder Zeitraffer für den markierten Clip. Der Ton läuft mit."))
        menu = Menu(self.tl_speed_btn)
        menu.aboutToShow.connect(self._speed_menu)
        self.tl_speed_btn.setMenu(menu)
        self.tl_speed_btn.setPopupMode(QToolButton.InstantPopup)
        for b, word in ((self.tl_split_btn, _("Teilen")), (self.tl_delete_btn, _("Löschen")), (self.tl_speed_btn, _("Tempo")),
                        (self._range_button(), _("Bereich|Zeitleiste").split("|")[0])):     # „Bereich“ alone is the calculator's
            b.setText(word)
            b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            bl.addWidget(b)
        bl.addSpacing(8)
        self.seq_label = QLabel("")
        self.seq_label.setProperty("class", "dim")
        bl.addWidget(self.seq_label)
        bl.addStretch()
        self.legend_btn = self._tool("info", _("Zeichen auf der Zeitleiste erklären, ein/aus."), checkable=True, quiet=True)
        self.legend_btn.toggled.connect(self._legend_show)
        self.legend_btn.toggled.connect(self._layout_changed)
        bl.addWidget(self.legend_btn)
        bl.addSpacing(8)
        self.zoom_out_btn = self._tool("zoom_out", _("Zeitleiste herauszoomen (−, Strg+Mausrad)."), lambda: self.timeline.zoom_out())
        self.zoom_in_btn = self._tool("zoom_in", _("Zeitleiste hineinzoomen (+, Strg+Mausrad)."), lambda: self.timeline.zoom_in())
        self.zoom_fit_btn = self._tool("zoom_fit", _("Den ganzen Schnitt einpassen (Strg+0)."), lambda: self.timeline.zoom_fit())
        for b in (self.zoom_out_btn, self.zoom_in_btn, self.zoom_fit_btn):
            bl.addWidget(b)
        lay.addWidget(bar)
        self.legend = MarkLegend(c, self.ratio)
        self.legend.hide()
        lay.addWidget(self.legend)
        self.timeline = SequenceTimeline(self.dark)
        self.timeline.seek.connect(self.goto)
        self.timeline.subs_edited.connect(self._subs_dragged)         # 1.42.1: subtitles moved in the ruler
        self.timeline.scrubbed.connect(self._scrub_edge)
        self.timeline.skimmed.connect(self._skim_ahead)               # 1.57.169: the picture under the mouse, ahead
        self.timeline.selected.connect(self._clip_selected)
        self.timeline.edited.connect(self._timeline_edited)
        self.timeline.picked.connect(self._timeline_pick)
        self.timeline.dropped.connect(self._dropped)
        self._range_wire(self.timeline)                      # FSC-0080
        self._music_wire(self.timeline)                      # 1.21: the own audio track A2
        self.timeline.viewed.connect(self._sync_scroll)
        lay.addWidget(self.timeline)
        self.tl_scroll = QScrollBar(Qt.Horizontal)
        self.tl_scroll.setFocusPolicy(Qt.NoFocus)
        self.tl_scroll.valueChanged.connect(lambda v: self.timeline.set_offset(v / 1000.0))
        lay.addWidget(self.tl_scroll)
        return self.tl_panel

    def _build_statusbar(self, c):
        bar = QFrame()
        bar.setObjectName("statusbar")
        bar.setFixedHeight(26)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(12, 0, 12, 0)
        lay.setSpacing(12)
        self.status = editorparts.StatusLine()               # FSC-0022 (F07): names of files and errors stand here
        self.status.setProperty("class", "dim")
        lay.addWidget(self.status, 1)
        self.hint = editorparts.ShortLine()                  # the keys, as many as there is room for
        self.hint.setProperty("class", "dim")
        self.hint.setText(_(KEY_HINT))
        self.hint.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.hint.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lay.addWidget(self.hint, 2)
        return bar

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._brand_room()
        if getattr(self, "key_help", None) is not None and not self.key_help.isHidden():
            self.key_help.place()

    def _shortcuts(self):
        def editing(fn):                                 # 1.18.1: nothing is edited while the recording is checked
            return lambda: None if self._edit_locked() else fn()
        for std, extra, slot in ((QKeySequence.Undo, (), editing(self.undo)),
                                 (QKeySequence.Redo, ("Ctrl+Y",), editing(self.redo)),
                                 (QKeySequence.Save, (), self.save_project), (None, ("Ctrl+E",), self.export_last),
                                 (None, ("Ctrl+0",), lambda: self.timeline.zoom_fit()),
                                 (None, ("Ctrl+B",), editing(self.split_at_playhead)),
                                 (None, ("Ctrl+W",), self.close)):             # 1.18: Esc no longer closes
            keys = list(QKeySequence.keyBindings(std)) if std is not None else []
            keys += [QKeySequence(k) for k in extra if QKeySequence(k) not in keys]
            sc = QShortcut(self)
            sc.setKeys(keys)
            sc.activated.connect(slot)

    # ---- panels and layout
    def _section_folded(self, sec, on: bool):
        """1.57.108: a heading clicked – remembered with the panels (setting editor_layout, key folded); a section
        that folds or opens by itself (a tool, Claude off) is not the user's choice and is not remembered."""
        (self._user_folded.add if on else self._user_folded.discard)(sec.key)
        self._layout_changed()

    def _lib_picked(self, on: bool):
        """FSC-0080: only the user's own click on the switch is remembered – a montage opens the library for its window."""
        self._lib_kept = bool(on)
        self._layout_changed()

    def _legend_show(self, *_a):
        """The signs of this recording and their words, right above the ruler that shows them."""
        found = {kind for game in (getattr(self, "_game_events", None) or {}).values() for _t, kind, _row in game}
        if self.timeline.marks or any(self.timeline.src_marks.values()):
            found.add("mark")
        self.legend.show_kinds([k for k in MARK_KINDS if k in found])
        self.legend_btn.setVisible(bool(found))
        on = bool(found) and self.legend_btn.isChecked()
        if on == self.legend.isHidden():                          # its line is no part of the room the tracks have
            self.legend.setVisible(on)
            self._legend_room()

    def showEvent(self, e):
        super().showEvent(e)
        self._save_wide()                                         # the sheet of the window has set the font by now
        self._sound_align()
        self._legend_room()

    def _legend_room(self):
        """The timeline's panel is as much taller as the line needs – while it is laid out, else as soon as it is."""
        if not self.tl_panel.isVisible() or self._fullscreen is not None:
            return
        more = (0 if self.legend.isHidden() else self.legend.sizeHint().height()) - self._legend_tall
        if more:
            up, down = self.vsplit.sizes()
            self.vsplit.setSizes([up - more, down + more])
            self._legend_tall += more

    def _speed_menu(self):
        """„Tempo“ above the timeline: the choice of the column for the marked clip, else the one under the playhead."""
        menu, part = self.tl_speed_btn.menu(), self._mark_here()[1]
        menu.clear()
        for i in range(self.speed_box.count()):
            act = menu.addAction(self.speed_box.itemText(i))
            act.setCheckable(True)
            act.setChecked(part is not None and part.hold <= 0 and i == self.speed_box.currentIndex())
            act.setEnabled(part is not None and part.hold <= 0)
            act.triggered.connect(lambda _c=False, n=i: self.speed_box.setCurrentIndex(n))
        menu.addSeparator()
        back = menu.addAction(self.reverse_box.text())
        back.setCheckable(True)
        back.setChecked(self.reverse_box.isChecked())
        back.setEnabled(part is not None and self.reverse_box.isEnabled())
        back.triggered.connect(lambda on=False: self.reverse_box.setChecked(on))

    def _toggle_panel(self, panel, on: bool):
        panel.setVisible(bool(on))
        if panel is self.tl_panel:
            self._legend_room()
        self._layout_changed()

    def _layout_changed(self, *_a):
        if self._layout_timer is None:
            self._layout_timer = QTimer(self)
            self._layout_timer.setSingleShot(True)
            self._layout_timer.setInterval(LAYOUT_SAVE_MS)
            self._layout_timer.timeout.connect(self._layout_save)
        self._layout_timer.start()

    def _layout_save(self):
        if self._fullscreen is not None or self._closed or self._tour_runs():
            return
        up, down = self.vsplit.sizes()
        if down:
            up, down = up + self._legend_tall, down - self._legend_tall      # without the line of the signs
        data = {"h": self.hsplit.sizes(), "v": [up, down], "library": self._lib_kept,
                "insp": self.insp_btn.isChecked(), "legend": self.legend_btn.isChecked(),
                "folded": sorted(self._user_folded), "page": self.page, "pins": list(self.pins),
                "game_filter": getattr(self.timeline, "game_filter", "")}                     # 1.57.138
        if all(v > 0 for v in data["v"]) and data != self._layout:
            self._layout = data
            self._setting("editor_layout", data)

    def toggle_fullscreen(self):
        """Only the viewer: the panels fold away and the window fills the screen (F / Esc back)."""
        if self._fullscreen is None:
            self._fullscreen = (self.topbar.isVisible(), self.library.isVisible(), self.inspector.isVisible(),
                                self.tl_panel.isVisible(), self.isMaximized())
            for w in (self.topbar, self.library, self.inspector, self.tl_panel):
                w.setVisible(False)
            self.showFullScreen()
            self.fs_btn.setIcon(qt_icons.icon("fullscreen_exit", self.colours["fg"], self.colours["head"], ratio=self.ratio))
        else:
            top, lib, insp, tl, maxed = self._fullscreen
            self._fullscreen = None
            self.showMaximized() if maxed else self.showNormal()
            self.topbar.setVisible(top)
            self.library.setVisible(lib)
            self.inspector.setVisible(insp)
            self.tl_panel.setVisible(tl)
            self._legend_room()
            self.fs_btn.setIcon(qt_icons.icon("fullscreen", self.colours["fg"], self.colours["head"], ratio=self.ratio))

    def _sync_scroll(self):
        tl = self.timeline
        self.tl_scroll.blockSignals(True)
        self.tl_scroll.setRange(0, int(tl.max_offset() * 1000))
        self.tl_scroll.setPageStep(int(tl._track_width() / tl.scale * 1000))
        self.tl_scroll.setValue(int(tl.offset * 1000))
        self.tl_scroll.blockSignals(False)

    # ---- the library
    def _fill_library(self):
        items = []
        if callable(self.media):
            try:
                items = list(self.media() or [])
            except Exception:                           # the list is a convenience: never breaks the editor
                items = []
        # 1.18.1: the project files' heads (format 1 and 2, cached by mtime and size) say which rows have one.
        # CR-011 (code review): read in a thread – every activation of the window read every project file of the
        # folder in the window's thread; the rows show the names known so far and are marked again when it is done
        self._lib_items = items
        self._mark_library(getattr(self, "_lib_names", None) or set())
        folder, b = os.path.join(self.clips_dir, project.PROJECT_DIR), self.bridge

        def scan():
            try:
                names = {e.source.get("file") for e in project.scan(folder) if e.ok}
            except Exception:                           # a convenience: never breaks the editor
                names = set()
            b.library.emit(names)
        threading.Thread(target=scan, name="library-scan", daemon=True).start()

    def _mark_library(self, names):
        items = getattr(self, "_lib_items", None) or []
        for it in items:
            it.project = os.path.basename(it.path) in names
        self.library.set_items(items, current=self.path)

    def _library_scanned(self, names):
        if self._closed or names == getattr(self, "_lib_names", None):
            return
        self._lib_names = names
        self._mark_library(names)

    def _open_media(self, item):
        """A library row (double click, drop on the timeline): the App opens it – in place of this window when
        nothing was cut here yet, else in a window of its own so the cut stays."""
        if item is None:
            return
        if item.key == os.path.normcase(os.path.abspath(self.path)):
            self.status.setText(_("Diese Aufnahme ist schon auf der Zeitleiste."))
            return
        if self.on_open is None:
            self.status.setText(_("Öffnen aus der Bibliothek ist hier nicht verfügbar."))
            return
        self.on_open(item, self if self.pristine() else None)

    def pristine(self) -> bool:
        return self.history is None or not self.history.can_undo()

    def _dropped(self, path):
        """1.22: a recording dropped on V1 joins the timeline (the window becomes a montage); opening one is a
        double click in the library."""
        item = self.library.item_for(path)
        if item is None and os.path.isfile(path) and medialib.is_video(path):
            item = self.library.add_files([path])
        if item is None or getattr(item, "kind", "") == "montage":
            self.status.setText(_("Keine Videodatei: {file}", file=os.path.basename(path)))
            return
        self._montage_add(item.path, list(getattr(item, "marks", None) or []))

    def _show_file(self, path):
        if os.name == "nt" and os.path.exists(path):
            launch.show_in_folder(path)
        else:
            self.status.setText(path)

    def event(self, e):
        if e.type() == QEvent.WindowActivate and getattr(self, "music_recent_row", None) is not None \
                and not self._closed:
            self._music_recent_fill()                    # 1.22.1: a sound file just downloaded in the browser
        if e.type() == QEvent.WindowActivate and getattr(self, "previews_now", None) is not None and not self._closed:
            for seen in self.previews_now():
                self.boxes_from(seen)
        if e.type() == QEvent.WindowActivate and getattr(self, "library", None) is not None and self._pumping_ok():
            self._fill_library()
        elif e.type() == QEvent.WindowDeactivate and not self._closed:
            self._submit(view_event=True)                # 1.18.1: focus away – the state with its view
        return super().event(e)

    def _pumping_ok(self) -> bool:
        if self._closed or self.history is None:
            return False
        import time
        now = time.monotonic()
        if now - getattr(self, "_lib_filled", 0.0) < 5.0:         # at most every few seconds
            return False
        self._lib_filled = now
        return True

    def _extra_threads(self):
        self.bridge.wave.connect(self._wave_arrived)
        self.bridge.textfind.connect(self._text_arrived)
        if self.info.audio_tracks > 0:
            path, duration, ffmpeg, b, cancel = self.path, self.info.duration, self.ffmpeg, self.bridge, self._cancel
            cache = self._analysis_dir

            def wave():                         # 1.16.2: ends with the window (cancel), emits nothing after it
                self._strip_wait()              # 1.57.167: the strip first
                bins = clipedit.waveform(path, duration, ffmpeg, cancel=cancel, cache_dir=cache)
                if not cancel.is_set():
                    b.wave.emit(bins)
            threading.Thread(target=wave, name="clip-wave", daemon=True).start()

    def _drain(self):
        super()._drain()
        if not self._closed and getattr(self, "library", None) is not None:
            self.library.pump()

    # ---- the state, undo and redo
    def _crop_now(self):
        crop = self.preview.crop if self._zoom_edit is None else self._crop_saved[0]   # 1.19: the zoom tool borrows it
        return tuple(crop) if crop and self.crop_box.currentData() != "none" else None

    def _state(self) -> sequence.EditState:
        return sequence.EditState([replace(p) for p in self.parts], self._crop_now(),
                                  str(self.crop_box.currentData() or "none"),
                                  [replace(s, pts=list(s.pts)) for s in self.preview.shapes],
                                  float(self.fade_in_box.currentData() or 0), float(self.fade_out_box.currentData() or 0),
                                  [list(b) for b in self.preview.boxes], self._censor_on, self._censor_style,
                                  self._short.copy() if self._short is not None else None, self._music_state(),
                                  list(self.sources) if self._montage else [], self._input_state())

    def _apply(self, state: sequence.EditState):
        """Show ``state`` (undo/redo, a loaded project) without writing history."""
        self._claude_cover(state)
        self._zoom_leave()
        self._short = state.short.copy() if getattr(state, "short", None) is not None else None
        self._applying = True
        try:
            self._music_apply(getattr(state, "music", None))     # 1.21
            self._input_apply(getattr(state, "inputs", None))     # 1.39.1
            self._parts_show([replace(p) for p in state.parts])
            self.timeline.set_subs([(x.t0, x.t1) for x in (self._short.subs if self._short else [])])  # 1.42.1: the
            key = state.crop_key if state.crop else "none"                    # bars show in every mode
            if key == "content" and self.crop_box.findData("content") < 0:
                key = "free"
            self.crop_box.blockSignals(True)
            self.crop_box.setCurrentIndex(max(0, self.crop_box.findData(key)))
            self.crop_box.blockSignals(False)
            ratio = dict(clipedit.ASPECTS).get(key)
            self.preview.set_zoom_crop(key == "content")
            self.preview.set_crop(state.crop, ratio)
            if key == "none":
                self.crop_btn.setChecked(False)
                self.preview.set_crop_edit(False)
            self.preview.set_shapes([replace(s, pts=list(s.pts)) for s in state.shapes])
            for box, value in ((self.fade_in_box, state.fade_in), (self.fade_out_box, state.fade_out)):
                box.blockSignals(True)
                if value > 0 and box.findData(value) < 0:        # FSC-0039: half a short clip (project.validate), no choice
                    box.addItem(f"{round(value, 2):g} s", value)     # of the list – it became „aus“ and was saved as that
                box.setCurrentIndex(max(0, box.findData(value)))
                box.blockSignals(False)
            self.preview.set_boxes(state.boxes)
            self._boxes_seen = [list(b) for b in self.preview.boxes]
            self._censor_on, self._censor_style = bool(state.censor_on), state.censor_style
            self.censor_box.blockSignals(True)
            self.censor_box.setChecked(self._censor_on)
            self.censor_box.blockSignals(False)
            self.style_box.blockSignals(True)
            self.style_box.setCurrentIndex(max(0, self.style_box.findData(self._censor_style)))
            self.style_box.blockSignals(False)
            self.preview.set_look(self._censor_on, self._censor_style)
            if not self._censor_on or self.preview.boxes:
                self._hiding_answered()
        finally:
            self._applying = False
        self.pos = min(self.pos, self.timeline.total())
        self.goto(self.pos)
        self._refresh()

    def _parts_show(self, parts):
        """Another cut. FSC-0080: a clip stays marked only where it still is that one – Entf is for what the user marked."""
        old, i, self.parts = self.parts, self.timeline.selection, parts
        if i is not None and i < len(parts) and not sequence.same_clip(old, parts, i):
            self.timeline.select(None)
        self.timeline.set_parts(parts)

    def _mode_step(self, modes):
        """FSC-0080: a step that changed the format too takes it along, unless the user has picked another since."""
        if modes and self.mode_box.currentData() == modes[1]:
            self.mode_box.setCurrentIndex(max(0, self.mode_box.findData(modes[0])))

    def _commit(self, key=None, modes=()):
        """After a change: into the history, the window follows. ``modes`` = (before, now), the format it changed as well."""
        if self._applying or self.history is None:
            return
        self._claude_cover()                             # FSC-0040: first of all
        if self.history.push(self._state(), key, modes):
            self._only_unsaid()
            self._refresh_undo()
            self._changed()
        self._refresh()
        if self._short_view and self._short_hid != self._censor_args():      # FSC-0045: other boxes on the short
            self.goto(self.pos)

    def _refresh_undo(self):
        if self.history is None:
            return
        self.undo_btn.setEnabled(self.history.can_undo())
        self.redo_btn.setEnabled(self.history.can_redo())

    def undo(self):
        if self.history is not None and self.history.can_undo():
            before, modes = [list(b) for b in self.preview.boxes], self.history.current.modes
            self._apply(self.history.undo())
            self._mode_step(modes)
            self._boxes_went(before, True)
            self._refresh_undo()
            self._changed()
            self.status.setText(_("Rückgängig."))

    def redo(self):
        if self.history is not None and self.history.can_redo():
            before = [list(b) for b in self.preview.boxes]
            self._apply(self.history.redo())
            self._mode_step(self.history.current.modes[::-1])
            self._boxes_went(before, False)
            self._refresh_undo()
            self._changed()
            self.status.setText(_("Wiederholt."))

    def _refresh(self):
        """Labels and sections after any change."""
        if self.history is None and not self.info.ok:
            return
        self._tracks_follow()                                     # FSC-0076: before anything asks for the mix
        self._show_pos()
        self._show_size()
        self._inspector_refresh()
        total = self.timeline.total()
        n = len(self.parts)
        self.seq_label.setText(_("{n} Clip(s) · {length} s", n=n, length=f"{total:.1f}") if n else _("Keine Clips auf der Zeitleiste."))
        if not self.name_edit.isModified() or not self.name_edit.text():
            self.name_edit.setText(self._default_name())
            self.name_edit.setCursorPosition(0)
            self.name_edit.setModified(False)
        self._censor_hint()

    def _inspector_refresh(self):
        sel = self.timeline.selection
        self._claude_refresh()                                    # 1.27: the App may switch Claude meanwhile
        self._fit("clip", sel is not None)
        self._fit("colour", sel is not None)
        self._fit("short", self.mode_box.currentData() == "shorts")              # 1.20
        if self._fits["short"]:                                                   # its texts are on the timeline too
            self._short_show()
        self._fit("marks", bool(self._mark_rows()))
        self._fit("inputs", self._input_has())                                  # 1.39.1
        if self._montage and not self._lib_shown:                                # FSC-0080: its other recordings come from there
            self._lib_shown = True
            self.lib_btn.setChecked(True)
        self._legend_show()
        self._moments_refresh()                                                  # 1.39.2
        if sel is not None and sel < len(self.parts):
            p = self.parts[sel]
            st = sequence.starts(self.parts)
            self.clip_title.setText(_("Clip {n} von {total}", n=sel + 1, total=len(self.parts)))
            self.clip_facts.setText(_("Aufnahme {start} – {end} · auf der Zeitleiste ab {at} · {length} s",
                                      start=clipedit.fmt_pos(p.start), end=clipedit.fmt_pos(p.end),
                                      at=clipedit.fmt_pos(st[sel]), length=f"{sequence.length(p):.1f}"))
            self._select_speed(p.speed)
            self.speed_box.setEnabled(p.hold <= 0)              # 1.19: a still has no tempo
            if p.hold > 0:
                self.clip_title.setText(_("Standbild – Clip {n} von {total}", n=sel + 1, total=len(self.parts)))
                self.clip_facts.setText(_("Bild bei {at} der Aufnahme · {length} s ohne Ton",
                                          at=clipedit.fmt_pos(p.start), length=f"{p.hold:g}"))
        self._fx_show()
        if self.mode == "draw":                                 # 1.57.108: a tool's section is never folded away
            self.sections["draw"].set_folded(False)
        self.delete_btn.setEnabled(sel is not None)
        self.tl_delete_btn.setEnabled(sel is not None or self.timeline.range is not None)
        self.tl_range_btn.setEnabled(bool(self.parts))
        self.split_btn.setEnabled(bool(self.parts))
        self.tl_split_btn.setEnabled(bool(self.parts))
        self.tl_speed_btn.setEnabled(bool(self.parts))
        self.save_btn.setEnabled(bool(self.parts) and self.info.ok         # 1.42.2: while one runs, a click queues
                                 and not self._export_blocked())
        self.export_btn.setEnabled(self.save_btn.isEnabled())
        self.still_btn.setEnabled(not self._project_awaited())

    # ---- modes (the tools)
    def _set_mode(self, mode: str):
        if mode not in MODES:
            return
        if mode != self.mode:
            self.preview.cancel_gesture()                     # FSC-0080: what the other tool was drawing ends with it
        if mode != "censor":
            self._only_end()
        if mode != "select":
            self._zoom_leave()
            if self._short_view:                              # 1.20: tools work on the recording's picture
                self.short_view_box.setChecked(False)
        if mode == "select" != self.mode:
            self.preview.mark_shape(None)                     # FSC-0080: with the pointer only what is taken there is marked
        self.mode = mode
        if mode != "crop" and self.crop_btn.isChecked():
            self.crop_btn.setChecked(False)
            self.preview.set_crop_edit(False)
        if mode != "draw":
            for b in self.draw_btns.values():
                if b.isChecked():
                    b.setChecked(False)
            self.preview.set_shape_tool(None)
        if mode != "censor" and self.preview.editing:
            self.tool_btn.setChecked(False)
            self.preview.set_editing(False)
        if mode == "crop" and not self.crop_btn.isChecked():
            self.crop_btn.setChecked(True)
            self._crop_tool()
        elif mode == "draw" and not any(b.isChecked() for b in self.draw_btns.values()):
            self.draw_btns[getattr(self, "_last_draw", "arrow")].setChecked(True)
        elif mode == "censor" and not self.tool_btn.isChecked():
            self.tool_btn.setChecked(True)
            self._tool_toggled()
        if mode in TOOL_PAGE and self.page != TOOL_PAGE[mode]:      # FSC-0080: a key, a box in the picture
            self.set_page(TOOL_PAGE[mode])
        self._inspector_refresh()
        # FSC-0039; FSC-0068: or a moment outside every clip is shown, no picture for the crop frame of a zoomed one
        if self._whole_follow() or mode == "crop" and self.preview.crop_edit and not self._picture_fits():
            self.goto(self.pos)

    # ---- the playhead (output time)
    def _src_pos(self) -> float:
        return sequence.source_at(self.parts, self.pos)[1]

    def _part_now(self):
        """The clip under the playhead (None without clips)."""
        i = sequence.source_at(self.parts, self.pos)[0]
        return self.parts[i] if i is not None else None

    def goto(self, t: float):
        """The playhead to output second ``t``: stops a playback, asks for the picture of that moment."""
        if self.playing:
            self._stop_player()
        self._whole_follow()
        total = self.timeline.total()
        self.pos = min(max(0.0, float(t)), total)
        if self._zoom_edit is not None and sequence.index_at(self.parts, self.pos) != self._zoom_edit[0]:
            self._zoom_leave()                                # FSC-0068: into another clip: the frame is not that one's (it
            return                                            # comes back here)
        self.timeline.set_playhead(self.pos)
        self.timeline.ensure_visible(self.pos)
        i, src = sequence.source_at(self.parts, self.pos)
        part = self.parts[i] if i is not None else None
        self._show_pos()
        self._names_follow()
        drag = self.timeline.gesture_active() or None   # 1.40.1: while dragging the key frame at once, exact at rest
        self._scrub(src, quick=drag, vf=self._effects_vf(i, src, self.pos), part=part, seen=self._effects_seen(i, src, self.pos))

    AHEAD_MS = 120                      # the mouse rests this long on the timeline before its moment is read ahead

    def _skim_ahead(self, t):
        """1.57.169 (user: a click should change the picture at once): the mouse rests on the timeline – the exact
        pictures of that moment are read into the cache (ClipBase._read_ahead), so the click there shows it without
        an ffmpeg run in between. Not while playing or dragging, one read at a time, the newest moment only."""
        self._ahead_t = t
        if self._ahead_timer is None:
            self._ahead_timer = QTimer(self)
            self._ahead_timer.setSingleShot(True)
            self._ahead_timer.timeout.connect(self._skim_read)
        if t is None:
            self._ahead_timer.stop()
        else:
            self._ahead_timer.start(self.AHEAD_MS)

    def _skim_read(self):
        t = self._ahead_t
        if t is None or self._closed or self.playing or self.timeline.gesture_active() or not self.parts:
            return
        t = min(max(0.0, float(t)), self.timeline.total())
        i, src = sequence.source_at(self.parts, t)
        if i is None:
            return
        self._read_ahead(src, self._effects_vf(i, src, t), self.parts[i])

    def _effects_vf(self, i, src, pos: float) -> list:
        """1.19: the effects of clip ``i`` on the still at ``src``, the playhead at ``pos``."""
        p = self._still_part(i)
        return [] if p is None else self._picture_vf(p, p, src, True, self._held_at(i, pos))

    def _held_at(self, i, pos: float) -> float:
        """FSC-0045: how long clip ``i``, a still, is held already at output second ``pos``."""
        return max(0.0, pos - sequence.starts(self.parts)[i]) if self.parts[i].hold > 0 else 0.0

    def _still_part(self, i):
        """Clip ``i`` as its still shows it – the zoom tool shows the whole picture (its boxes are drawn over it)."""
        if i is None or not 0 <= i < len(self.parts):
            return None
        p = self.parts[i]
        return replace(p, zoom=None) if self._zoom_edit is not None else self._shown_part(p)

    def _effects_seen(self, i, src, pos: float):
        """FSC-0039: the part of the recording's picture that _effects_vf leaves, None = all of it."""
        p = self._still_part(i)
        return clipedit.preview_seen(p, *clipedit.scaled(self._src_info(p), clipedit.PREVIEW_H), src, still=True,
                                     at=self._held_at(i, pos)) if p else None

    def goto_src(self, src, source: int | None = None):
        """The playhead to the output moment at which source second ``src`` plays (the nearest one when the
        moment is used more than once); a moment outside every clip only shows its picture. 1.22: ``source`` = the
        montage recording (None: the first one's moment in any)."""
        if src is None:
            return
        where = sequence.occurrences(self.parts, src, source=source)
        if where:
            self.goto(min(where, key=lambda t: abs(t - self.pos)))
        else:
            self.status.setText(_("{at} liegt in keinem Clip der Zeitleiste.", at=clipedit.fmt_pos(src)))
            part = clipedit.Part(src, src, src=source or 0)
            self._scrub(src, vf=self._picture_vf(part, part, src, True), part=part)

    def _scrub_edge(self, src, source: int = 0, hold: float = 0.0):
        """A trimmed edge: show that picture (the playhead stays) – FSC-0068: of a still (``hold``) as one."""
        part = clipedit.Part(src, src, src=source, hold=hold)
        self._scrub(src, quick=True, vf=self._picture_vf(part, part, src, True), part=part)

    def _apply_take_over(self, start: float, end: float, pos: float):
        """1.8.8: the compact editor hands over its range and position (source seconds). 1.18.1: called by
        ProjectMixin.take_over – once the project is known and the user agreed to replace its clips (F1)."""
        if not self.info.ok:
            return
        if self._differs(start, end):                         # FSC-0080: the same range – the clip stays what was made of it
            self.timeline.select(None)                        # the marked clip is gone
            self._parts_show([clipedit.Part(max(0.0, start), min(self.info.duration, max(start + 0.1, end)))])
            self._parts_given = list(self.parts)
            self._commit()
        self.goto_src(min(max(start, pos), end))

    def step(self, seconds: float):
        self.goto(self.pos + seconds)

    def step_frame(self, n: int):
        self.goto(self.pos + n / max(1.0, self.info.fps))

    def edit_time(self):
        """1.57.108: the time display becomes a field – a typed time (sequence.parse_time) moves the playhead."""
        if not self.parts:
            return
        self.pos_edit.setFixedWidth(self.pos_label.width())      # in its place, the buttons beside it stay
        self.pos_label.hide()
        self.pos_edit.setText(clipedit.fmt_pos(self.pos))
        self.pos_edit.show()
        self.pos_edit.setFocus()
        self.pos_edit.selectAll()

    def _time_typed(self):
        t = sequence.parse_time(self.pos_edit.text(), self.pos)
        if t is None:
            self.status.setText(_("„{text}“ ist keine Zeit – z. B. 1:23.5, 83 oder +5.", text=self.pos_edit.text()[:20]))
        else:
            self.goto(t)
        self.setFocus()                                  # → TimeEdit.left: the label comes back
        self._time_edit_done()

    def _time_edit_done(self):
        if self.pos_edit.isHidden():
            return
        self.pos_edit.hide()
        self.pos_label.show()

    def _show_pos(self):
        fast = getattr(self, "_shuttle", 1.0)
        tag = f"  ×{fast:g}" if self.playing and fast > 1 else ""
        self.pos_label.setText(f"{clipedit.fmt_pos(self.pos)} / {clipedit.fmt_pos(self.timeline.total())}{tag}")

    def _segments(self) -> list:
        i, src = sequence.source_at(self.parts, self.pos)
        if i is None:
            return []
        st = sequence.starts(self.parts)
        if i == len(self.parts) - 1 and self.pos >= st[-1] - 0.05:       # at the very end: from the start
            self.pos = 0.0
            i = 0
        segs = [self._segment(i, st[i], self.pos)]
        segs += [self._segment(k, st[k], st[k]) for k in range(i + 1, len(self.parts))]
        return segs

    def _segment(self, i, start_out, at):
        """1.19: the playback stretch of clip ``i`` from output time ``at`` on – (source from, source to, tempo,
        output time at its start, the clip[, seconds a still has left])."""
        p = self.parts[i]
        if p.hold > 0:
            return (p.start, p.start, 1.0, at, p, max(0.0, p.hold - (at - start_out)))
        fast = getattr(self, "_shuttle", 1.0)              # 1.40: L pressed again plays ×2 / ×4
        _k, src = sequence.source_at(self.parts, at) if at > start_out else (i, p.end if p.reverse else p.start)
        if p.reverse:                                   # backwards: the source up to here, played from its end
            return (p.start, src, p.speed * fast, at, p)
        return (src, p.end, p.speed * fast, at, p)

    # ---- 1.57.110: plain stretches through QtMultimedia (qt_media; measured in tools/bench_editor.py)
    MEDIA_RATE = 1.0                    # CI (windows): Media Foundation showed no picture of a ×4 stretch – tempo
    #                                     and J/K/L spooling stay with ffmpeg, Qt plays at the file's own pace

    def _media_player(self):
        if not self._media_off and qt_media.too_slow(self.info.width, self.info.height):
            self._media_off = True                           # 1.57.167: pictures of this size froze the window
        if self._mplayer is None and not self._media_off:
            m = qt_media.MediaView(self, to_height=clipedit.PREVIEW_H, fps_cap=clipedit.FPS_CAP)
            m.hide()                                         # only its sound and its pictures: the preview draws them
            m.picture.connect(self._media_picture)
            m.position.connect(self._media_position)            # also without a picture: the end of each stretch
            m.ended.connect(self._media_seg_end)
            m.failed.connect(self._media_failed)
            self._mplayer = m
        return self._mplayer

    MEDIA_WARM_MS = 1000                # after the first picture and the start of the strip

    def _media_warm(self):
        """1.57.149 (measured on a recording of the user's, 3440×1440 at 60, 412 MB): the first press on play took
        2.0 s with QtMultimedia – 1.5 s of it Media Foundation loading the file – against 0.2 s the ffmpeg way; every
        later start 0.5 s. The file is loaded once the clip is on screen, so the first start costs what the later
        ones do. Not while something plays, and never a second player."""
        if self._media_off or self.playing or self._mplayer is not None or not self.parts or not self.isVisible():
            return
        try:
            path = self._src_path(self.parts[0])
            if os.path.isfile(path) and self._media_player() is not None:
                self._mplayer.open(path)
        except Exception:
            log.debug("Spieler vorab laden", exc_info=True)

    def _media_fits(self, seg) -> bool:
        """A stretch Qt can play as the file is: no effect, the file's own tempo, no short canvas, no zoom frame being edited,
        no black bars beside it (a montage), no music on A2 and no input card under it, and – with sound – the sources at their
        full volume (Qt plays the recording's track 1, the mix of all). Everything else goes the ffmpeg way, which knows all of it."""
        if self._media_off:
            return False
        part = seg_part(seg)
        if part is None or clipedit.has_effects(part) or self._short_view or self._zoom_edit is not None \
                or self._fit_size(part) is not None:
            return False
        if abs(seg[2] - self.MEDIA_RATE) > 1e-6 or self._play_music(seg) is not None:
            return False
        spec = getattr(self, "_input_spec", None)
        if spec is not None and spec.on and self._input_has():
            return False
        if self._sound_wanted():
            mix = self.mix()
            if mix and any(abs(v - 1.0) > 1e-6 for v in mix.values()):
                return False
        return os.path.isfile(self._src_path(part)) and self._media_player() is not None

    def _next_segment(self):
        if self._queue and self._media_fits(self._queue[0]):
            self._seg = seg = self._queue.pop(0)
            start, end, speed = seg[:3]
            m = self._mplayer
            if not m.open(self._src_path(seg_part(seg))):
                self._queue.insert(0, seg)
                self._media_off = True
                return super()._next_segment()
            m.set_sound(self._sound_wanted(), self._volume)
            m.set_rate(speed)
            self._mseg = True
            m.play(start, end)
            return
        self._media_pause()
        super()._next_segment()

    def _media_picture(self, t, img):
        if not (self.playing and self._mseg and self._seg is not None):
            return
        self._played_at(t)
        part = seg_part(self._seg)
        self.preview.set_now(t, getattr(part, "src", 0))
        self._show_pos()
        self.preview.set_frame(img, self._src_path(part), Shown(t, getattr(part, "src", 0)))

    def _media_position(self, t):
        if self.playing and self._mseg and self._seg is not None:
            self._played_at(t)
            self._show_pos()

    def _media_seg_end(self):
        if not (self.playing and self._mseg):
            return
        self._mseg = False
        if self._queue:
            self._next_segment()
        else:
            self._finish_playing()

    def _media_pause(self):
        self._mseg = False
        if self._mplayer is not None:
            self._mplayer.pause()

    def _media_failed(self, _reason):
        """Qt cannot play this file: the ffmpeg way for this window, from where the playhead is."""
        m, self._mplayer, self._media_off = self._mplayer, None, True
        was = self.playing and self._mseg
        self._mseg = False
        if m is not None:
            m.dispose()                                      # 1.57.137: deleted once it let the file go
        if was:
            back, fast = self._play_to, getattr(self, "_shuttle", 1.0)
            self._stop_player()
            self._play_to, self._shuttle = back, fast
            self.toggle_play()

    def _stop_player(self):
        self._media_pause()
        super()._stop_player()

    def _release(self):
        if self._mplayer is not None:                        # the file is let go before the window goes – 1.57.137:
            m, self._mplayer = self._mplayer, None           # and the player outlives the window until it has
            m.dispose()
        super()._release()

    def _show_played(self, t, img, path=None, shown=None):
        super()._show_played(t, img, path, shown)
        if self.playing and self.preview.shown is not None:     # FSC-0039: the player's picture, not the playhead's own
            self.preview.shown = self.preview.shown._replace(head=self._src_pos())

    def toggle_play(self):
        """FSC-0039: a pause shows the playhead's own picture – the player's is up to two frames beside it, and a box limited
        there („Bis hier“) left the picture it was set on bare in the file."""
        if not self.playing:
            super().toggle_play()
            return
        self._play_to = None
        self._asked_t = self._src_pos()                     # no jump: the key picture before it is not shown first
        self.goto(self.pos)

    def _played_at(self, t):
        if self._seg is None:
            return
        start, _end, speed, out0 = self._seg[:4]
        part = seg_part(self._seg)
        if part is not None and part.hold <= 0:         # 1.40: output time runs at the part's tempo, not the shuttle's
            speed = part.speed
        self.pos = out0 + max(0.0, t - start) / max(0.01, speed)
        self.timeline.set_playhead(self.pos)
        self.timeline.ensure_visible(self.pos)
        self._names_follow()

    def _after_playing(self, back):
        self.goto(back if back is not None else self.pos)

    def _sound_wanted(self) -> bool:
        return super()._sound_wanted() and getattr(self, "_shuttle", 1.0) == 1.0    # 1.40: spooling plays no sound

    # ---- 1.40: J / K / L
    def shuttle_forward(self):
        """L: play; pressed again while playing ×2, then ×4 (the picture only, the cut's tempo times the factor)."""
        if not self.playing:
            self._shuttle = 1.0
            self.toggle_play()
            return
        fast = min(SHUTTLE_MAX, getattr(self, "_shuttle", 1.0) * 2)
        back = self._play_to
        self._stop_player()
        self._shuttle, self._play_to = fast, back
        self.toggle_play()
        self._show_pos()

    def shuttle_stop(self):
        """K: stop where the playhead is."""
        if self.playing:
            self.toggle_play()

    def shuttle_back(self):
        """J: stop and jump back (no backwards playback – ffmpeg's reverse would hold every frame in memory)."""
        self.shuttle_stop()
        self.step(-STEP_BIG)

    def _show_playing(self, on: bool):
        if not on:
            self._shuttle = 1.0
        self.play_btn.setIcon(self._play_icons[1 if on else 0])
        self.play_btn.setToolTip(_("Pause (Leertaste)") if on else _("Abspielen / Pause (Leertaste)"))

    def watch_clip(self):
        """Play the whole cut from its start, then back to the start."""
        self.goto(0.0)
        self._play_to = 0.0
        self.toggle_play()

    def _mute_toggled(self, muted):
        self.mute_btn.setIcon(self._vol_icons[1 if muted else 0])
        if self.sound_box.isChecked() == muted:
            self.sound_box.setChecked(not muted)
        if self.playing:
            self._restart_playing()

    def _volume_changed(self, v):
        self._volume = max(0.0, min(1.0, v / 100.0))
        if self.playing and self._sound_wanted():
            self._restart_playing()

    def _restart_playing(self):
        back, fast = self._play_to, getattr(self, "_shuttle", 1.0)
        self._stop_player()
        self._play_to, self._shuttle = back, fast       # 1.40: a sound change keeps the J/K/L tempo
        self.toggle_play()

    # ---- editing the sequence
    def _clip_at_playhead(self):
        return sequence.source_at(self.parts, self.pos)

    def split_at_playhead(self):
        new, j = sequence.split(self.parts, self.pos)
        if j is None:
            self.status.setText(_("Hier lässt sich nichts teilen – der Abspielkopf steht auf einer Clip-Grenze."))
            return
        self.parts = new
        self.timeline.set_parts(self.parts)
        self.timeline.select(j)
        self._commit()
        self.status.setText(_("Clip geteilt – jetzt {n} Clips.", n=len(self.parts)))

    def delete_selected(self):
        if self.timeline.music_sel is not None and self._music_remove():   # 1.21: a clip on A2
            return
        if self.range_cut():                                               # FSC-0080: a marked stretch
            return
        i = self.timeline.selection
        if i is None:
            return
        self.parts = sequence.remove(self.parts, i)
        self.timeline.selection = None
        self.timeline.set_parts(self.parts)
        self.timeline.selected.emit(None)
        self._commit()
        self.goto(min(self.pos, self.timeline.total()))
        self.status.setText(_("Clip entfernt – die Aufnahme bleibt, wie sie ist."))

    def set_start(self):
        """I: the clip under the playhead begins here (the earlier part of it goes)."""
        i, src = self._clip_at_playhead()
        if i is None or self._still_untrimmable(i):
            return
        # CR-012 (code review): a clip played backwards begins (on the timeline) at its source end – as dragging its
        # left edge does (qt_timeline), I trims that end; before, the wrong half of a backwards clip went
        edge = "end" if self.parts[i].reverse else "start"
        self.parts = sequence.trim(self.parts, i, edge, src, self._src_info(self.parts[i]).duration)
        self.timeline.set_parts(self.parts)
        self._commit()
        self.goto(sequence.starts(self.parts)[i])

    def set_end(self):
        i, src = self._clip_at_playhead()
        if i is None or self._still_untrimmable(i):
            return
        edge = "start" if self.parts[i].reverse else "end"          # CR-012: see set_start
        self.parts = sequence.trim(self.parts, i, edge, src, self._src_info(self.parts[i]).duration)
        self.timeline.set_parts(self.parts)
        self._commit()
        self.goto(sequence.starts(self.parts)[i + 1])

    def _still_untrimmable(self, i) -> bool:
        """1.55.8: I/O on a still would move its picture (sequence.trim leaves it alone) – say so instead."""
        if self.parts[i].hold <= 0:
            return False
        self.status.setText(_("Ein Standbild hat keinen Anfang und kein Ende zum Schneiden – seine Länge stellst "
                              "du unter „Standbild“ ein oder ziehst seinen Rand."))
        return True

    def _speed_picked(self, _i):
        i = self.timeline.selection
        if i is None or self._applying:
            return
        speed = float(self.speed_box.currentData() or 1.0)
        if abs(self.parts[i].speed - speed) < 1e-6:
            return
        self.parts = sequence.with_speed(self.parts, i, speed)
        self.timeline.set_parts(self.parts)
        self._commit()
        self.goto(self.pos)

    def _select_speed(self, speed):
        i = self.speed_box.findData(speed)
        if i >= 0 and i != self.speed_box.currentIndex():
            self.speed_box.blockSignals(True)
            self.speed_box.setCurrentIndex(i)
            self.speed_box.blockSignals(False)

    def _timeline_edited(self, what, new_parts):
        self.parts = list(new_parts)
        self.timeline.set_parts(self.parts)
        self._commit()
        self.goto(self.pos)

    def _clip_selected(self, i):
        if self._zoom_edit is not None and self._zoom_edit[0] != i:
            self._zoom_leave()                          # 1.19: the zoom frame belongs to the clip it was opened on
        if i is not None and self.mode == "select":
            self.preview.mark_shape(None)               # FSC-0080: Entf means the clip now
        if i is not None and self.preview.selected is not None:
            self.preview.selected = None                # … and never a box, which would leave a name bare
            self.preview.update()
        self._inspector_refresh()

    def _timeline_pick(self, ident, t, i):
        if self._music_pick(ident, t, i):                        # 1.21: the menu of A2
            return
        if ident == "seek":
            self.goto(t)
        elif ident == "split":
            self.goto(t)
            self.split_at_playhead()
        elif ident == "delete" and i is not None:
            self.timeline.select(i)
            self.delete_selected()
        elif ident in ("start", "end") and i is not None:
            self.goto(t)
            self.set_start() if ident == "start" else self.set_end()
        elif ident == "speed" and i is not None:
            self.timeline.select(i)
            self.parts = sequence.with_speed(self.parts, i, float(t))
            self.timeline.set_parts(self.parts)
            self._commit()
            self.goto(self.pos)                                  # as _speed_picked: a playback goes by the cut before
        elif ident == "still":
            k, src = sequence.source_at(self.parts, t)
            self.save_still(src, self.parts[k] if k is not None else None)
        elif ident == "hold":                                    # 1.19
            self.goto(t)
            self.insert_hold()
        elif ident == "fx_clear" and i is not None:
            self._fx_clear(i)

    # ---- marks
    def _picked_mark(self):
        """(recording, source second) of the mark picked in the list – else the nearest one of the recording under
        the playhead."""
        rows = self._mark_rows()
        if not rows:
            return None
        row = self.mark_list.currentRow()
        if 0 <= row < len(rows):
            return rows[row]
        src, cur = self._src_pos(), getattr(self._part_now(), "src", 0)
        return min([r for r in rows if r[0] == cur] or rows, key=lambda r: abs(r[1] - src))

    def next_mark(self):
        rows = self._mark_rows()                        # 1.22: the next mark on the timeline, of any recording
        times = sorted(t for s, m in rows for t in sequence.occurrences(self.parts, m, source=s))
        if times:                                       # one that was cut out is passed over: the playhead would stay before it
            later = [t for t in times if t > self.pos + 0.05]
            self.goto(later[0] if later else times[0])
            return
        if self._montage:
            if rows:
                self.goto_src(rows[0][1], rows[0][0])
            return
        src = self._src_pos()
        later = [m for m in self.marks if m > src + 0.05]
        if later or self.marks:
            self.goto_src(later[0] if later else self.marks[0])

    def next_edit(self):
        """1.57.108: ↓ – the playhead to the next cut (a clip's start or the end of the sequence)."""
        t = sequence.next_edit(self.parts, self.pos)
        if t is not None:
            self.goto(t)

    def prev_edit(self):
        """1.57.108: ↑ – the playhead to the cut before it (the start of the clip, or of the one before)."""
        t = sequence.prev_edit(self.parts, self.pos)
        if t is not None:
            self.goto(t)

    def _wave_arrived(self, bins):
        self.timeline.set_wave(bins, clipedit.WAVE_PER_S)
        self._moments_refresh()                          # 1.39.2: the game sound counts for the moments

    def clip_around_mark(self):
        row = self._picked_mark()
        if row is None or self._montage:                # a montage keeps its clips
            return
        m = row[1]
        self.parts = [clipedit.Part(max(0.0, m - MARK_BEFORE_S), min(self.info.duration, m + MARK_AFTER_S))]
        self.timeline.set_parts(self.parts)
        self._commit()
        self.goto(0.0)

    # ---- the plan
    def edit_plan(self) -> clipedit.Edit:
        """What will be saved: the clips in play order, crop, drawings (copies), fades."""
        frame = self.preview.crop if self._zoom_edit is None else self._crop_saved[0]   # 1.19: the zoom tool borrows it
        crop = frame if self.crop_box.currentData() != "none" else None
        shapes = [replace(s, pts=list(s.pts)) for s in self.preview.shapes if s.kind != "text" or s.text.strip()]
        return clipedit.Edit([replace(p) for p in self.parts], crop, shapes,
                             float(self.fade_in_box.currentData() or 0), float(self.fade_out_box.currentData() or 0),
                             self._short.copy() if self._short is not None else None, self._music_state(),
                             list(self.sources) if self._montage and len(self.sources) > 1 else [],
                             self._input_burn())

    def _saving(self, on: bool):
        self.busy.setRange(0, 0)
        self.busy.setVisible(on)                      # 1.42.2: the buttons stay – another export queues

    def _save_progress(self, out, percent):
        super()._save_progress(out, percent)
        if not self._closed:
            self.busy.setRange(0, 100)
            self.busy.setValue(percent)

    # ---- FSC-0080: what the export is for (ClipBase asks)
    def _menu_more(self, menu):
        menu.addSeparator()
        menu.addAction(_("Vorher prüfen lassen: KI und Vorlagen …")).triggered.connect(lambda _c=False: self.show_ai())

    def _purposes_set(self):
        return True

    def _menu_btn(self):
        return self.save_btn

    def export_last(self):
        """Ctrl+E: once more for what the last export was for – the first time the menu asks."""
        last = self._last_purpose()
        if last:
            self.export_for(last)
        elif self.save_btn.isEnabled():
            self._export_menu()

    # ---- picture: crop (1.12) and black borders (1.12.6)
    def _content_found(self, box):
        """The recording has black borders around the game: the strip shows the game part, the crop „Ohne schwarze
        Ränder“ is offered and picked while no crop was chosen by hand."""
        super()._content_found(box)
        if self.crop_box.findData("content") < 0:
            self.crop_box.insertItem(1, _(CONTENT_LABEL), "content")
        self.content_hint.setVisible(True)
        if self.crop_box.currentData() == "none" and not self._crop_chosen:
            self._content_crop_auto = True
            try:
                self.crop_box.setCurrentIndex(self.crop_box.findData("content"))
            finally:
                self._content_crop_auto = False

    def _crop_picked(self, _i):
        key = self.crop_box.currentData()
        ratio = dict(clipedit.ASPECTS).get(key)
        if not self._content_crop_auto and not self._applying:
            self._crop_chosen = True
        self.preview.set_zoom_crop(key == "content")
        if key == "none":
            self.preview.set_crop(None)
            self.crop_btn.setChecked(False)
            self.preview.set_crop_edit(False)
        elif key == "content":
            self.crop_btn.setChecked(False)
            self.preview.set_crop_edit(False)
            self.preview.set_crop(self._content or (0.0, 0.0, 1.0, 1.0), None)
        else:
            base = self.preview.crop or (0.0, 0.0, 1.0, 1.0)
            box = imageedit.aspect_box(base if key == "free" else (0.0, 0.0, 1.0, 1.0), ratio,
                                       (self.info.width or 16, self.info.height or 9))
            self.preview.set_crop(box, ratio)
            self._claude_cover()                                # FSC-0040: before the tools follow
            self.crop_btn.setChecked(True)
            self.preview.set_crop_edit(True)
            if self.mode != "crop":
                self._set_mode("crop")
        if self._content_crop_auto and self.history is not None and not self.history.can_undo():
            self.history = sequence.History(self._state())      # found borders are the starting point, no step
            self._baseline_moved()                              # 1.18.1: … and no change worth a project file
            self._refresh()
        else:
            self._commit()

    def _crop_tool(self):
        on = self.crop_btn.isChecked()
        if on and self.crop_box.currentData() == "none":
            self.crop_box.setCurrentIndex(self.crop_box.findData("free"))      # draws a full box, tool on
            return
        self.preview.set_crop_edit(on)
        if on != (self.mode == "crop"):
            self._set_mode("crop" if on else "select")

    def _crop_moved(self):
        """The crop frame was drawn or moved by hand: „Ohne schwarze Ränder“ becomes „Frei“."""
        if self._zoom_edit is not None:                  # 1.19: the frame is the clip's zoom box just now
            self._zoom_moved()
            return
        if self.crop_box.currentData() == "content":
            self.crop_box.blockSignals(True)
            self.crop_box.setCurrentIndex(self.crop_box.findData("free"))
            self.crop_box.blockSignals(False)
            self._crop_chosen = True
            self.preview.set_zoom_crop(False)
        self._commit()

    # ---- drawings (1.12)
    def _draw_tool(self, kind, on):
        if on:
            self._last_draw = kind
            for k, b in self.draw_btns.items():
                if k != kind and b.isChecked():
                    b.setChecked(False)
            self.preview.set_shape_tool(kind)
            self.preview.pen["text"] = self.draw_text.text()
            if self.mode != "draw":
                self._set_mode("draw")
        elif not any(b.isChecked() for b in self.draw_btns.values()):
            self.preview.set_shape_tool(None)
            if self.mode == "draw":
                self._set_mode("select")

    def _draw_colour(self, colour):
        self.colour_row.show_colour(colour)
        self.preview.pen["colour"] = colour
        sel = self.preview.shape_marked()
        if sel is not None:
            sel.colour = colour
            self.preview.replace_selected_shape(sel)

    def _draw_size(self, _i):
        i = int(self.draw_size_box.currentData() or 0)
        self.preview.pen["size"] = annotate.SIZES[i]
        self.preview.pen["text_size"] = annotate.TEXT_SIZES[i]
        sel = self.preview.shape_marked()
        if sel is not None:
            sel.size = annotate.TEXT_SIZES[i] if sel.kind == "text" else annotate.SIZES[i]
            self.preview.replace_selected_shape(sel)

    def _times_from_here(self):
        dur = self.draw_when_box.currentData()
        t, src = self._picture_at()
        sdur = self._src_info(clipedit.Part(t, t, src=src)).duration
        return (None, None) if dur is None else (t, min(sdur or t + dur, t + float(dur)))

    def _draw_when(self, _i):
        sel, (t, src) = self.preview.shape_marked(), self._picture_at()
        always = self.draw_when_box.currentData() is None
        self._when_due = sel if t is None and not always else None               # FSC-0068: once the second is known (_paint)
        if sel is not None and (always or t is not None and src == sel.src):      # … and never one of another recording
            sel.t0, sel.t1 = self._times_from_here()
            self.preview.replace_selected_shape(sel)

    def _draw_text_edited(self, text):
        self.preview.pen["text"] = text
        sel = self.preview.shape_marked()
        if sel is not None and sel.kind == "text":
            sel.text = text or " "
            self._commit_key = ("text", self.preview.shape_sel)
            self.preview.replace_selected_shape(sel)

    def _draw_picked(self, i):
        sel = self.preview.shape_marked()
        if sel is not None and sel.kind == "text":
            self.draw_text.setText(sel.text)

    def _draw_remove(self):
        if self.preview.shape_marked() is not None:                 # FSC-0080: never one that is not seen
            self.preview.remove_selected_shape()

    def _draw_clear(self):
        if self.preview.shapes:
            self.preview.set_shapes([])
            self.preview.shapes_changed.emit()

    def _shapes_changed(self):
        key, self._commit_key = self._commit_key, None
        self._commit(key)

    # ---- censoring (1.7.2)
    _own_boxes = False

    def _censor_toggled(self, on):
        self._censor_on = bool(on)
        self.preview.set_look(self._censor_on, self._censor_style)
        self._boxes_show()
        self._setting("clip_censor_on", self._censor_on)
        if on and not (self._applying or self._own_boxes) and self._names_free():      # test round 1.65: off and on again brought no box back
            self.preview.add_box(clipedit.names_box(self.info.width, self.info.height))
        if not on:
            self._hiding_answered()
        self._commit()

    def _censor_style_changed(self, _i):
        self._censor_style = self.style_box.currentData() or "pixel"
        self._claude_cover()
        self.preview.set_look(self._censor_on, self._censor_style)
        self._setting("clip_censor_style", self._censor_style)
        self._commit()

    def _tool_toggled(self):
        on = self.tool_btn.isChecked()
        self.preview.set_editing(on)
        if on != (self.mode == "censor"):
            self._set_mode("censor" if on else "select")
        self._censor_hint()

    def _censor_for_boxes(self):
        """On, for the boxes that were just added: these are the ones that are wanted, no other comes with it."""
        if not self.censor_box.isChecked():
            self._own_boxes = True
            try:
                self.censor_box.setChecked(True)
            finally:
                self._own_boxes = False

    def _add_names_box(self):
        self._box_tool()
        info = self._only_info()
        box = clipedit.names_box(info.width, info.height)
        if self._only is None and clipedit.has_box(self.preview.boxes, box):      # 1.62.11: pressed again – the box that is there is
            self.preview.selected = next(i for i, b in enumerate(self.preview.boxes)       # marked, none added
                                         if clipedit.has_box([b], box))
            self.preview.update()
        else:
            self.preview.add_box(box)
        self._censor_for_boxes()

    def _add_spectate_boxes(self):
        """1.38: the name boxes of the spectating HUD (hudnames, measured on the user's screenshot)."""
        self._box_tool()
        info = self._only_info()
        new = hudnames.boxes("spectate", (info.width, info.height))
        if self._only is not None:
            self.preview.add_boxes(new)                                     # for the same stretch, one step
        else:
            for box in new:
                if not clipedit.has_box(self.preview.boxes, box):           # FSC-0080: pressed again – none twice
                    self.preview.add_box(box)
        self._censor_for_boxes()

    def _box_pressed(self, _i):
        """A box in the picture: its tool, but nothing is drawn beside it."""
        self._set_mode("censor")
        self.preview.end_drawing()

    def _box_tool(self):
        """FSC-0080: a marked box comes with its tool – it is seen, and Entf is for it."""
        if not self.preview.editing:
            self._set_mode("censor")

    def _remove_box(self):
        i = self._box_target()
        if i is not None:
            self.preview.selected = i
            self.preview.remove_selected()

    def _remove_box_here(self):
        """FSC-0080: gone in this clip, and there again in the next one."""
        self._this_clip_only = True
        try:
            self.preview.remove_selected()
        finally:
            self._this_clip_only = False

    def _clear_boxes(self):
        self.preview.clear_boxes()

    # ---- 1.41: a censor box for a while – seconds of the recording, like the drawings' times
    def _box_target(self):
        """The marked box, else the last one – only one that is seen."""
        pv = self.preview
        seen = pv.boxes_seen()
        if not seen and pv.boxes:
            self.status.setText(_("In diesem Bild ist kein Kasten zu sehen."))
        return pv.selected if pv.selected in seen else seen[-1] if seen else None

    def _box_now(self) -> tuple | None:
        """The second a box begins („Ab hier“) and the one it ends („Bis hier“): that of the picture on display – the playhead
        may be further by the time the next one is read; None while it is not known. FSC-0039: while the player's picture is
        on the screen wider by a picture of the preview and, before it, one of the recording – so far beside the playhead that
        one is (measured, 24 to 120 pictures a second); after it the export adds the latter."""
        shown = self.preview.shown
        if shown is None or shown.t is None:
            return None
        if shown.head is None:
            return shown.t, shown.t
        now = shown.head
        fps = self._src_info(clipedit.Part(now, now, src=shown.src)).fps or 30.0
        beside = 1.0 / min(clipedit.FPS_CAP, fps)
        return max(0.0, now - beside - 1.0 / fps), now + beside

    def _set_box_window(self, i, window):
        if self.page == "censor":
            self._box_tool()
        self.preview.selected = i
        self.preview.set_box_window(i, window)
        if window:
            self.status.setText(_("Kasten {n} gilt von {a} bis {b} der Aufnahme.", n=i + 1,
                                  a=clipedit.fmt_pos(window[0]), b=clipedit.fmt_pos(window[1])))
        else:
            self.status.setText(_("Kasten {n} gilt für die ganze Aufnahme.", n=i + 1))
        self._censor_hint()

    def box_from_here(self, i=None):
        i, here = self._box_target() if i is None else i, self._box_now()
        if i is None or here is None:
            return
        now, win = here[0], clipedit.box_window(self.preview.boxes[i])
        length = float(getattr(self._src_info(clipedit.Part(now, now, src=self.preview.now_src)), "duration", 0) or 0)
        end = win[1] if win and win[1] > now + 0.05 else max(length, now + 0.1)
        self._set_box_window(i, (now, end))

    def box_until_here(self, i=None):
        i, here = self._box_target() if i is None else i, self._box_now()
        if i is None or here is None:
            return
        now, win = here[1], clipedit.box_window(self.preview.boxes[i])
        if now <= 0.05:
            self.status.setText(_("Am Anfang der Aufnahme gibt es kein „bis hier“."))
            return
        self._set_box_window(i, (win[0] if win and win[0] < now - 0.05 else 0.0, now))

    def box_always(self, i=None):
        i = self._box_target() if i is None else i
        if i is not None:
            self._set_box_window(i, None)

    # ---- FSC-0110: the list of the boxes in the column
    def _card_box(self):
        """The box whose card has the buttons: they are for that one, seen in the picture or not."""
        i = self.preview.selected
        return i if i is not None and 0 <= i < len(self.preview.boxes) else None

    def _card_picked(self, i):
        if 0 <= i < len(self.preview.boxes):
            self._box_tool()                                      # the tool shows every box, whatever its time
            self.preview.end_drawing()
            self.preview.selected = i
            self.preview.update()

    def _card_removed(self, i):
        self.preview.selected = i
        self.preview.remove_selected()

    def _boxes_show(self):
        """The list, by the boxes as they are now. A name of its own has only a box that lies where its button put it."""
        if getattr(self, "box_cards", None) is None:
            return
        pv, size = self.preview, (self.info.width, self.info.height)
        names, watching = [clipedit.names_box(*size)], hudnames.boxes("spectate", size)
        rows = []
        for n, box in enumerate(pv.boxes, 1):
            place, window = list(box[:4]), clipedit.box_window(box)
            sign, name = (("people", _("Namen")) if clipedit.has_box(names, place) else
                          ("eye", _("Zuschauen")) if clipedit.has_box(watching, place) else ("rect", _("Kasten {n}", n=n)))
            rows.append((sign, name, _("Ganze Aufnahme") if window is None else
                         f"{clipedit.fmt_pos(window[0])} – {clipedit.fmt_pos(window[1])}"))
        self.box_cards.show_boxes(rows, pv.selected, self._censor_on)
        self.censor_off.setVisible(bool(rows) and not self._censor_on)

    # ---- FSC-0080: the menu of a box – the section's own functions, where the box is
    def _box_menu(self, i: int, at):
        """Right click on box ``i``: the tool comes on with the box marked, a playback stops – „hier“ is the picture seen."""
        if self.playing:
            self._play_to = None
            self._stop_player()
        self._set_mode("censor")
        self.preview.selected = i
        self.preview.update()
        self._censor_hint()
        box, menu = list(self.preview.boxes[i]), PictureMenu(self)

        def entry(label, run, on=True):
            def act(_c=False):
                if i < len(self.preview.boxes) and list(self.preview.boxes[i]) == box:       # still the one clicked
                    self.preview.selected = i
                    run()
            line = menu.addAction(label)
            line.setEnabled(on)
            line.triggered.connect(act)
        here = self._box_now() is not None
        entry(_("Löschen"), self._remove_box)
        if self._keep.near(self._keep.known, box[:4]) and self._keep.near(self._kept_list(), box[:4]):
            entry(_("Nur in diesem Clip löschen"), self._remove_box_here)
        menu.addSeparator()
        entry(_("Gilt ab hier"), self.box_from_here, here)
        entry(_("Gilt bis hier"), self.box_until_here, here)
        entry(_("Gilt immer"), self.box_always, clipedit.box_window(box) is not None)
        menu.addSeparator()
        looks = menu.addMenu(_("Art (alle Kästen)"))
        for n in range(self.style_box.count()):
            line = looks.addAction(self.style_box.itemText(n))
            line.setCheckable(True)
            line.setChecked(n == self.style_box.currentIndex())
            line.triggered.connect(lambda _c=False, n=n: self.style_box.setCurrentIndex(n))
        self._menu = menu
        menu.popup(at)

    # ---- 1.41.1: „Text finden“ – the local detector (textfind) on the picture at the playhead
    def find_text(self):
        if self._text_busy:
            return
        if self._finder is None or not self._finder.available():
            self.status.setText(_("Die Texterkennung ist in dieser Installation nicht vorhanden."))
            return
        i, src_t = sequence.source_at(self.parts, self.pos)
        part = self.parts[i] if i is not None else None
        if part is None:
            return
        path, info, ffmpeg, finder = self._src_path(part), self._src_info(part), self.ffmpeg, self._finder
        # 1.57.174: at this moment. FSC-0107: without what they hide besides in another format – a name that is covered there in part or for
        # some seconds would not be suggested any more
        existing = [list(b) for b in self.preview.boxes if clipedit.box_active(b, src_t)]
        emit, cancel = self.bridge.textfind.emit, self._cancel
        self._text_busy = True
        self._text_src = path                            # FSC-0039: the playhead may be on another recording by then
        self._names_over()
        self.preview.set_suggest([])
        self.status.setText(_("Suche Text im Bild …"))
        self._censor_hint()

        def work():
            try:
                img = clipedit.frame_at(path, src_t, min(int(getattr(info, "height", 0) or 1080), 1440), info, ffmpeg,
                                        held=part.hold > 0)
                found = finder.find(img, existing) if img is not None else None
            except Exception as e:                       # only the kind – nothing of the picture
                log.warning("Text finden: unerwarteter Fehler %s", e.__class__.__name__)
                found = None
            if not cancel.is_set():
                emit(found)
        threading.Thread(target=work, name="clip-textfind", daemon=True).start()

    def _text_arrived(self, found):
        self._text_busy = False
        if self._closed:
            return
        if found is None:
            self.status.setText(_("Das Bild liess sich nicht nach Text durchsuchen."))
        elif not found:
            self.status.setText(_("Kein Text gefunden, der nicht schon verdeckt ist."))
        self.preview.set_suggest(found or [], src=self._text_src)
        if found:
            self._suggest_say(_("{n} Textstellen gefunden – „Übernehmen“ verdeckt sie.", n=len(found))
                              if self.page == "censor" else       # FSC-0080: a result never changes the page
                              _("{n} Textstellen gefunden – übernehmen oder verwerfen unter „Zensieren“.", n=len(found)))
        if found and self.mode != "censor" and self.page == "censor":
            self._set_mode("censor")
        self._censor_hint()

    def _suggest_say(self, text, owner=None):
        """FSC-0045: ``text`` tells to take the suggestions – over the picture of another recording that cannot be done, and the
        line says of which one they are."""
        if not self.preview.suggest_fits():
            shown = _("Die Vorschläge gehören zu {file} – übernehmen geht nur auf einem Bild dieser Aufnahme.",
                      file=os.path.basename(self.preview.suggest_src))
        else:
            shown = text
        self._suggest_said = shown, text, owner
        self.status.setText(shown, owner)

    def _suggest_follow(self):
        """Another recording's picture is on display now: what the line says of the suggestions goes by it."""
        shown, text, owner = self._suggest_said
        if shown and self.preview.suggest and self.status.text() == shown:
            self._suggest_say(text, owner)

    def take_text(self):
        """The suggestions become censor boxes – one change, one undo step. FSC-0039: only over a picture of the recording
        they were found in; over another one nobody sees what they would hide."""
        seen = self.preview.suggest
        self._claude_outdated()                          # FSC-0028 (8): not those of an answer that is over
        self._claude_follow()                            # Codex 02: or about another picture – what stands there since was
        new = [list(b) for b in seen]                    # not what the click was for
        if not new or self.preview.suggest is not seen or not self.preview.suggest_fits():
            return
        self._names_over()
        self.preview.set_suggest([])
        self._boxes_add(new)
        self.status.setText(_("{n} Kästen gesetzt.", n=len(new)))
        self._censor_hint()

    def _boxes_add(self, new, on: bool = True):
        """Several boxes, and with ``on`` „anwenden“: one change, one step back."""
        if on and not self.censor_box.isChecked():
            self.censor_box.blockSignals(True)
            self.censor_box.setChecked(True)
            self.censor_box.blockSignals(False)
            self._censor_on = True
            self.preview.set_look(True, self._censor_style)
            self._setting("clip_censor_on", True)
        self.preview.boxes.extend(new)
        self.preview.boxes_changed.emit()

    def drop_text(self):
        if self.status.owner is not None and self.status.owner in (self.preview.suggest_of, self._claude_permit):
            self.status.setText("")                      # FSC-0028 (Codex 07): what was said or awaited about them goes too
        self._names_over()
        self.preview.set_suggest([])
        self._censor_hint()

    def _censor_hint(self):
        n = len(self.preview.boxes)
        timed = sum(1 for b in self.preview.boxes if clipedit.box_window(b) is not None)
        if not n:
            text = _("Noch kein Kasten. „Namen“ setzt einen auf die Survivor-Namen, „Kasten zeichnen“ "
                     "lässt dich einen aufziehen.")
        elif self.preview.editing or timed == n:             # (one with a window is of this clip only)
            text = _("{n} Kasten/Kästen – ziehen = verschieben, Rand ziehen = Grösse, Klick = markieren.", n=n)
        else:
            text = _("{n} Kasten/Kästen gemerkt – sie gelten auch für den nächsten Clip.", n=n - timed)
        if timed:
            text += " " + _("{n} davon nur zeitweise.", n=timed)
        self.censor_hint.setText(text)
        self._boxes_show()
        for b in (self.remove_btn, self.clear_btn, self.box_from_btn, self.box_until_btn, self.box_always_btn):
            b.setEnabled(n > 0)
        hits = bool(self.preview.suggest)
        self.text_group.setVisible(hits)
        self.text_find_btn.setEnabled(not self._text_busy and self._finder is not None)
        self.text_take_btn.setVisible(hits)
        self.text_take_btn.setEnabled(self.preview.suggest_fits())           # FSC-0039
        self.text_drop_btn.setVisible(hits)
        self.cl_names_btn.setVisible(hits and not self._found_shown() and bool(self.claude_key())
                                     and bool(self.claude_frame()))
        self.cl_names_btn.setEnabled(not self._claude_busy and self.preview.suggest_fits())

    # ---- projects (1.16)
    def _project_extra(self) -> dict:
        name = self.name_edit.text() if self.name_edit.isModified() else ""     # 1.18.1: the derived name is no work
        return {"name": name, "mode": self.mode_box.currentData(), "target_mb": self._target_mb,
                "gif_h": int(self.gif_box.currentData() or clipedit.DEFAULT_GIF_H),
                "encoding": {"codec": self._encoding.codec, "quality": self._encoding.quality,
                             "height": int(self._encoding.height), "hw": self._encoding.hw},
                "mix_on": dict(self._mix_on), "mix_vol": dict(self._mix_vol),
                **({"muted": True} if self._muted else {})}             # FSC-0080: only then – the older ones have no such key

    def _apply_project_extra(self, extra: dict):
        name = str(extra.get("name") or "")
        if name:
            self.name_edit.setText(name)
            self.name_edit.setModified(True)
        mode = extra.get("mode")
        if mode in clipedit.MODES:
            self.mode_box.setCurrentIndex(self.mode_box.findData(mode))
        if extra.get("target_mb") in clipedit.TARGETS_MB:
            self.target_box.setCurrentIndex(self.target_box.findData(int(extra["target_mb"])))
        if extra.get("gif_h") in clipedit.GIF_HEIGHTS:
            self.gif_box.setCurrentIndex(self.gif_box.findData(int(extra["gif_h"])))
        enc = extra.get("encoding") if isinstance(extra.get("encoding"), dict) else None
        if enc:
            from . import encoders
            try:
                self._encoding = encoders.Encoding(str(enc.get("codec") or "h264"), str(enc.get("quality") or "balanced"),
                                                   int(enc.get("height") or 0), str(enc.get("hw") if enc.get("hw") is not None else "auto"))
                self._encoding_fill()
            except (TypeError, ValueError, OverflowError):
                pass
        for key, store in (("mix_on", self._mix_on), ("mix_vol", self._mix_vol)):
            val = extra.get(key)
            if isinstance(val, dict):
                for k in obsrec.EVERY_SOURCE:
                    if k in val:
                        if key == "mix_on":
                            store[k] = bool(val[k])
                            continue
                        try:                         # CR-018: a project file's broken level is not a crash
                            store[k] = max(0, min(MIX_MAX, int(val[k] or 0)))
                        except (TypeError, ValueError, OverflowError):
                            pass
        if isinstance(extra.get("mix_on"), dict) and obsrec.PC not in extra["mix_on"]:
            self._mix_on.pop(obsrec.PC, None)            # FSC-0099: never chosen in this project
        self._muted = extra.get("muted") is True
        self._lost = False                               # FSC-0099: other switches – _tracks_follow looks again
        self._mix_fill()

    # ---- keys and closing
    def toggle_help(self):
        """1.17.1: ? – the key help over the window (KeyHelp, made from SHORTCUTS)."""
        if getattr(self, "key_help", None) is None:
            self.key_help = KeyHelp(self)
        self.key_help.toggle()

    # ---- FSC-0094: the chapter of this window (tour.EDITOR)
    def _tour_init(self):
        self.tour = self.tour_card = None       # qt_tour.EditorTour and EditorCard, made when they are wanted
        self._tour_asks = True                  # once per window, when it has loaded
        self.tour_offer = lambda: None          # the App's: the chapter to ask about now
        self.tour_busy = lambda: False          # … a round or DBD runs
        self.tour_motion = lambda: True         # … the pictures may move
        self.tour_told = lambda _action, _arg: None       # … what happened, as the main window posts it

    def _tour_runs(self) -> bool:
        return self.tour is not None and self.tour.running()

    def tour_may(self) -> bool:
        """The recording is there and no question stands above it."""
        return not self._closed and self.info.ok and self.notice.key is None and (self.loading is None or self.loading.finished)

    def tour_start(self, *_a) -> bool:
        self._tour_unask()
        if getattr(self, "key_help", None) is not None:
            self.key_help.hide()
        if self.tour is None:
            self.tour = qt_tour.EditorTour(self, self, self._tour_post)
            self.tour.motion = lambda: self.tour_motion()
        return self.tour.begin(tour.EDITOR)

    def tour_stop(self):
        """Something goes first: the window closes, a question came, another clip was opened."""
        self._tour_unask()
        if self._tour_runs():
            self.tour.end()

    def _tour_unask(self):
        if self.tour_card is not None and self.tour_card.chapter is not None:
            self.tour_card.close_card()

    def _tour_post(self, action, arg):
        self.tour_told(action, arg)
        if action == "chapter" and arg[1] == "show":
            self.tour_start()

    def _tour_tick(self):
        """The question: asked once the recording and its project are there, gone when a round begins."""
        if getattr(self, "key_help", None) is not None and not self.key_help.isHidden():
            self.key_help.tour_btn.setEnabled(self.tour_may())
        if self.tour_card is not None and self.tour_card.chapter is not None:
            if self.tour_busy() or self._fullscreen is not None:
                self._tour_unask()
        elif self._tour_asks and self.loading is not None and self.loading.finished and self._pstate != "loading" and self.isVisible() and not self.isMinimized():
            self._tour_asks = False
            chapter = self.tour_offer() if self.tour_may() and self._fullscreen is None and not self._tour_runs() else None
            if chapter is not None:
                self.tour_card = qt_tour.EditorCard(self, self, self._tour_post)
                self.tour_card.ask(chapter)

    def tour_part(self, name: str):
        """(widget, function -> its QRect) a station points at; where a panel is folded away, the button that brings it back."""
        if name == "picture":
            return self.preview, lambda: self.preview.picture_rect().toRect()
        if name == "buttons":
            return self.transport, lambda: self.b_start.geometry().united(self.watch_btn.geometry())
        w = {"timeline": self.tl_panel if self.tl_btn.isChecked() else self.tl_btn, "export": self.save_btn,
             "more": self.all_btn if not self.insp_btn.isChecked() else self.inspector if self.page == "more" else self.page_bar}[name]
        return w, w.rect

    def keyPressEvent(self, e):
        k, mods = e.key(), e.modifiers()
        big, frame = bool(mods & Qt.ShiftModifier), bool(mods & Qt.ControlModifier)
        help_on = getattr(self, "key_help", None) is not None and not self.key_help.isHidden()
        if k in EDIT_KEYS and self._edit_locked():
            e.accept()                                     # 1.18.1: the recording is checked (editorproject)
        elif k == Qt.Key_Question or e.text() == "?":
            self.toggle_help()
        elif k == Qt.Key_Escape and help_on:
            self._claude_stop()
            self.key_help.hide()
        elif k == Qt.Key_Space:
            self.toggle_play()
        elif k == Qt.Key_Left:
            self.step_frame(-1) if frame else self.step(-(STEP_BIG if big else STEP_SMALL))
        elif k == Qt.Key_Right:
            self.step_frame(1) if frame else self.step(STEP_BIG if big else STEP_SMALL)
        elif k in (Qt.Key_Comma, Qt.Key_Period):          # 1.17: one frame back / on, as in most players
            self.step_frame(-1 if k == Qt.Key_Comma else 1)
        elif k == Qt.Key_I:
            self.set_start()
        elif k == Qt.Key_O:
            self.set_end()
        elif k == Qt.Key_Up and not frame:                        # 1.57.108: cut points, as in Premiere/Resolve
            self.prev_edit()
        elif k == Qt.Key_Down and not frame:
            self.next_edit()
        elif k == Qt.Key_M:
            self.next_mark()
        elif k == Qt.Key_N and not frame:                         # 1.57.138: the game's events (editormoments)
            self.prev_game_event() if big else self.next_game_event()
        elif k == Qt.Key_J:                                       # 1.40: shuttle as in most editors
            self.shuttle_back()
        elif k == Qt.Key_K:
            self.shuttle_stop()
        elif k == Qt.Key_L:
            self.shuttle_forward()
        elif k == Qt.Key_S and not frame:
            self.split_at_playhead()
        elif k == Qt.Key_P and not frame:                         # 1.19: a still at the playhead
            self.insert_hold()
        elif k == Qt.Key_Home:
            self.goto(0.0)
        elif k == Qt.Key_End:
            self.goto(self.timeline.total())
        elif k == Qt.Key_F and frame:                             # FSC-0080: it was the full screen, by mistake
            self.search_functions()
        elif k == Qt.Key_F:
            self.toggle_fullscreen()
        elif k == Qt.Key_V:
            self._set_mode("select")
        elif k == Qt.Key_C and not frame:
            self._set_mode("crop")
        elif k == Qt.Key_D:
            self._set_mode("draw")
        elif k == Qt.Key_X:
            self._set_mode("censor")
        elif k in (Qt.Key_Plus, Qt.Key_Equal):
            self.timeline.zoom_in()
        elif k in (Qt.Key_Minus, Qt.Key_Underscore):
            self.timeline.zoom_out()
        elif k in (Qt.Key_Delete, Qt.Key_Backspace):
            if self.timeline.gesture_active():
                pass                                                # FSC-0080: during a drag what it marks is not marked yet
            elif self.preview.shape_marked() is not None:
                self.preview.remove_selected_shape()                # 1.12: a drawing
            elif self.preview.editing and self.preview.selected is not None:
                self.preview.remove_selected()
            else:
                self.delete_selected()
        elif k == Qt.Key_Escape:
            self._escape()
        else:
            super().keyPressEvent(e)

    def _escape(self):
        """1.18 (user: „Esc darf den Editor nie schliessen“): one step per press – the focus leaves a text field, else
        a drag under way is cancelled (nothing of it stays, no undo step), else the tool goes back to select, else the
        selection goes, else the full screen ends. Nothing closes the window but × and Strg+W. FSC-0040: with any of them a
        question on its way ends."""
        stopped = self._claude_stop()
        fw = QApplication.focusWidget()
        if isinstance(fw, (QLineEdit, QAbstractSpinBox)) and self.isAncestorOf(fw):
            if fw is self.more_search:
                fw.clear()                                       # FSC-0080: the whole list again
            fw.clearFocus()
            self.setFocus()
            return
        if self.preview.cancel_gesture():
            self.status.setText(_("Abgebrochen."))
            return
        if self.timeline.cancel_gesture():
            self.goto(self.pos)                                  # a trim showed its edge: back to the playhead
            self.status.setText(_("Abgebrochen."))
            return
        if self._range_leave() or self._zoom_leave():            # 1.19: the zoom frame counts as a tool
            return
        if self.mode != "select":
            self._set_mode("select")
            return
        if self._clear_selection():
            return
        if self._fullscreen is not None:
            self.toggle_fullscreen()
            return
        if not stopped and not getattr(self, "_esc_hinted", False):
            self._esc_hinted = True
            self.status.setText(_("Esc schliesst den Editor nicht – schliessen mit × oder Strg+W."))

    def _clear_selection(self) -> bool:
        """1.18: the marked clip, drawing, censor box and mark are unmarked; False when nothing was marked."""
        done = self.timeline.range is not None
        self.timeline.set_range(None)
        if self.timeline.selection is not None:
            self.timeline.select(None)
            done = True
        if self.timeline.music_sel is not None:                  # 1.21
            self.timeline.select_music(None)
            done = True
        pv = self.preview
        if pv.selected is not None:
            pv.selected = None
            pv.update()
            done = True
        if pv.shape_sel is not None:
            pv.shape_sel = None
            pv.update()
            pv.shape_picked.emit(-1)
            done = True
        if self.mark_list.currentRow() >= 0 or self.mark_list.selectedItems():
            self.mark_list.clearSelection()
            self.mark_list.setCurrentRow(-1)
            done = True
        return done

    def closeEvent(self, e):
        self.tour_stop()                                 # FSC-0094: also when the bar asks
        self._claude_leave()                             # also when the bar asks: whoever closes waits for no answer
        if not self._project_close_ok():                 # 1.18.1: the notice bar asks first (never a modal dialog)
            e.ignore()
            return
        self._project_release()
        self._layout_save()
        lib = getattr(self, "library", None)
        if lib is not None:
            lib.loader.stop()
            lib.model.thumbs.clear()
            lib.model.set_items([])
        super().closeEvent(e)

