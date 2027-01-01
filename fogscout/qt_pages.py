"""The pages of the control window: the overview, the hand-made pages (SPECS) with their controls, the pages built from
a tab's structure (AutoPage), dialogs and the setup assistant.
"""
from __future__ import annotations

import itertools
import time

from PIL import Image, ImageDraw
from PySide6.QtCore import QEvent, QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QGuiApplication, QIcon, QPainter, QPen
from PySide6.QtWidgets import (QAbstractItemView, QBoxLayout, QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QProgressBar,
                               QPushButton, QRadioButton, QScrollArea, QSizePolicy, QSlider, QSpacerItem, QStackedWidget,
                               QStyle, QStyleOptionSlider, QTabWidget, QVBoxLayout, QWidget)

from . import qt_icons, qt_theme, scope
from .qt_layouts import BlockColumns, FlowRow, HeadRows, RowBlock, TileGrid, WrapCheck, _natural, forget_items
from .i18n import N_, _
from .qt_common import OVERVIEW_MINIMAL, PAGE_SUBTITLES, SLIDER_MAX, _beside_title, be_bare, guard_wheel, on_zoom, pixmap_from_pil, steady_scroll, _label, _tip, _card, _set, _scroll_page, page_head, set_glyph, TitleRow
from .qt_views import ElideLabel, FactBox, Table, LogView, HotkeyButton, Chart, SwatchView, TilesView, DashboardView
from .qt_views import HeatmapView, Heatmap, MapBars, CountBars
from .overview import CHART_DAYS
from .qt_preview import PreviewView
from .pictures import open_picture


THUMB_H = 170                     # px (logical) of the map picture on the overview
THUMB_MINIMAL = 300, 900          # FSC-0081: … with "Minimal": at least, and as far as it grows with the window


SETUP_W = 820                     # px (logical): widest step of the setup assistant


# The setup assistant on the first start (1.60, user's wish): steps of controls that are also on the pages
# (same keys – the same widgets of the UI model). ("note", text) = an explaining line of the step itself.
GAME_LANGS = ("en", "de", "fr", "es", "es-MX", "it", "pl", "pt-BR", "tr",   # app.LANGS (test: the same)
              "ru", "zh-Hans", "zh-Hant", "ja", "ko")


SETUP_HOTKEYS = ("toggle_overlay", "rotate_map", "edit_position", "scan_now", "reject_map")


SETUP = (
    (N_("Sprache"), (
        ("note", N_("Das Programm liest beim Match-Start den Map-Namen aus dem Bild. Hake die Sprache an, in der "
                    "du Dead by Daylight spielst (mehrere gehen).")),
        ("grid", 5, tuple(("check", f"det.lang.{code}") for code in GAME_LANGS), "fewer"),
        ("note", N_("Sprache dieses Programms:")),
        ("row", (("combo", "st.lang"), ("stretch",))), ("hint", "st.lang_note"))),
    (N_("Umfang"), (                        # FSC-0081: nothing is chosen for the user
        ("choices", (("st.scope_minimal", N_("Nur Karte, Map-Name und Rundenzeit. Loadouts kannst du dazuschalten.")),
                     ("st.scope_all", N_("Dazu Statistik, Aufnahmen, Rechner, Timer, 1v1, Server und mehr im Spiel.")))),
        ("hint", "st.scope_note"),
        ("hint", "st.scope_open"),
        ("note", N_("Umschalten geht jederzeit: oben auf der Übersicht oder unter Einstellungen → Allgemein → Umfang.")))),
    (N_("Overlay"), (
        ("note", N_("Die Karte erscheint beim Match-Start von selbst und verschwindet nach der Runde. „automatisch“ "
                    "legt sie in den schwarzen Rand neben dem Spielbild (Ultrawide) bzw. neben das DBD-Fenster.")),
        # 1.8.45: in exclusive fullscreen no window can show above the game – said only in the README before
        ("note", N_("Wichtig: In DBD unter Einstellungen → Grafik den Anzeigemodus „Fenster-Vollbild“ wählen. Im "
                    "exklusiven Vollbild kann Windows kein Fenster über dem Spiel zeigen – die Karte bliebe "
                    "unsichtbar.")),
        ("preview", "ov.preview"),                   # 1.2.19: the live preview of the overlay page here too
        ("row", (("label", "ov.anchor.label"), ("combo", "ov.anchor"), ("stretch",))),
        ("slider", "ov.size"),
        ("row", (("button", "ov.test"), ("button", "ov.edit"), ("stretch",))),
        ("note", N_("„Overlay testen“ zeigt die Karte sofort, mit „Anordnen“ ziehst du sie hin.")),
        ("scope", False, (
            ("sub", N_("Systemwerte")),          # 1.8.2: "Position" alone did not say what it places
            ("row", (("label", "ov.sysinfo.label"), ("combo", "ov.sysinfo"), ("stretch",))),
            ("check", "ov.today"), ("check", "ov.media"))))),
    (N_("Hotkeys"), (                       # 1.38.10: the name of the settings tab (was „Tasten“)
        ("note", N_("Die wichtigsten Tasten – zum Ändern draufklicken und die neue Kombination drücken. Alle "
                    "Tasten findest du später unter Einstellungen.")),
        ("grid", 1, tuple(("row", (("label", f"st.hk.{k}.label"), ("stretch",), ("hotkey", f"st.hk.{k}")))
                          for k in SETUP_HOTKEYS)))),
    # 1.30 (user: "bei erstmaliger Installation soll man angewiesen werden, alles einzurichten"): start, recording,
    # connections and server got steps of their own – the same controls as on the settings/server pages
    (N_("Start und Meldungen"), (
        ("scope", False, (
            ("note", N_("Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD "
                        "läuft. Die Lobby-Meldung sagt dir mit einem Ton, wenn ein Match gefunden wurde.")),)),
        ("scope", True, (
            ("note", N_("Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft.")),)),
        ("check", "st.autostart"), ("hint", "st.autostart_info"), ("check", "st.tray"),
        ("scope", False, (("check", "st.lobby_notify"), ("check", "st.notify_background_only"))))),
    # FSC-0094: what is not needed at once is one page of ways (App._setup_go) – match data, recordings, connections and server
    # were steps of their own (1.2.15, 1.30), with controls that all stand at the places it leads to
    (N_("Weiteres einrichten"), (
        ("note", N_("Alles hier ist freiwillig und geht auch später.")),
        ("ways", (
            ("download", N_("Match-Daten"), N_("Für genaue Kills, Escapes und Bloodpoints. Eine Anleitung führt dich hin."),
             (("match", N_("Anleitung öffnen …"), N_("Öffnet die Anleitung für die Match-Daten.")),)),
            ("video", N_("Aufnahmen"), N_("Jede Runde von selbst aufnehmen, mit OBS oder mit Fog Scout allein."),
             (("rec", N_("Auswählen …"), N_("Zu den Einstellungen für Aufnahmen: womit, wohin und wie viel.")),
              ("obs", N_("Mit OBS verbinden …"), N_("Ein Fenster führt durch alles: Ordner, Ton, Verbindung und eine Probeaufnahme.")))),
            ("link", N_("Verbindungen"), N_("Spotify, YouTube und ein KI-Dienst."),
             (("links", N_("Ansehen …"), N_("Zu den Diensten in den Einstellungen.")),)),
            ("globe", N_("Server"), N_("In welchen Regionen DBD nach Matches sucht. Nur dafür fragt Windows nach "
                                       "Administratorrechten."),
             (("server", N_("Regionen wählen …"), N_("Öffnet die Seite Server.")),)))))),
)


class QuestionLine(QFrame):
    """FSC-0097: one line about a round whose result is not sure (overview.Question): the round, up to three answers,
    how many more there are, "Alle ansehen" and "Rückgängig". The buttons go below the text in a narrow window; without
    a question it takes no room."""
    SETTLE_S = 0.5                   # the next round moves up under the mouse: the second half of a double click is not
                                     # its answer

    def __init__(self, post):
        super().__init__()
        self.setProperty("class", "card")
        self._post, self._question, self._since = post, None, 0.0
        box = QVBoxLayout(self)
        box.setContentsMargins(*qt_theme.PAD_CARD)
        line = FlowRow(spacing=12)
        box.addLayout(line)
        self.text = _label(wrap=True)
        line.addWidget(self.text)
        self.buttons = QWidget()                 # they stay together: beside the text, or all below it
        line.addWidget(self.buttons)
        row = FlowRow(self.buttons, spacing=8)
        self.answers = []
        for i in range(3):
            b = QPushButton()
            b.clicked.connect(lambda _c=False, i=i: self._answer(i))
            row.addWidget(b)
            self.answers.append(b)
        self.more = _label(cls="dim")
        row.addWidget(self.more)
        self.every = QPushButton(_("Alle ansehen"))
        self.every.setToolTip(_("Zeigt alle offenen Runden markiert unter Statistik → Letzte Runden."))
        self.every.clicked.connect(lambda _c=False: self._send("tile_open", self._question.every))
        row.addWidget(self.every)
        self.undo = QPushButton(_("Rückgängig"))
        self.undo.clicked.connect(lambda _c=False: self._send("ask_undo"))
        row.addWidget(self.undo)
        self.setVisible(False)

    def _answer(self, i):
        self._send("ask_answer", (self._question.t, self._question.answers[i][1]))

    def _send(self, action, arg=None):
        if time.monotonic() - self._since >= self.SETTLE_S:
            self._post(action, arg)

    def show_question(self, q):
        if q == self._question:
            return
        if q is None or self._question is None or q.t != self._question.t:
            self._since = time.monotonic() if self._question is not None else 0.0
        self._question = q
        if q is not None:
            _set(self.text, q.text)
            for i, b in enumerate(self.answers):
                b.setVisible(i < len(q.answers))
                if i < len(q.answers):
                    _set(b, q.answers[i][0])
                    b.setToolTip(q.answers[i][2])
            _set(self.more, q.more)
            self.more.setVisible(bool(q.more))
            self.every.setVisible(bool(q.every))
            self.undo.setToolTip(q.undo)
            self.undo.setVisible(bool(q.undo))
        self.setVisible(q is not None)


class HintLine(QFrame):
    """FSC-0094: the match data or the introduction, offered in one line at the top (overview.Hint), with a button to go there and
    one to be asked no more. The buttons go below the words in a narrow window."""
    SIGNS = {"match": "download", "tour": "play"}
    WORDS_W = 760                    # px at 100 %: a line of words runs no longer

    def __init__(self, post):
        super().__init__()
        self.setProperty("class", "card")
        self._post, self._hint, self._pressed, self._since = post, None, None, 0.0
        box = QHBoxLayout(self)
        box.setContentsMargins(*qt_theme.PAD_CARD)
        box.setSpacing(12)
        self.sign = QLabel()
        box.addWidget(self.sign, alignment=Qt.AlignTop)
        line = FlowRow(spacing=16)
        line.right = 1
        box.addLayout(line, 1)
        words = QWidget()
        col = QVBoxLayout(words)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(2)
        self.title, self.text = _label(cls="h2", wrap=True), _label(cls="dim", wrap=True)
        col.addWidget(self.title)
        col.addWidget(self.text)
        line.addWidget(words)
        line.fill_lines = True
        self.buttons = QWidget()
        row = FlowRow(self.buttons, spacing=8)
        self.yes, self.no = QPushButton(), QPushButton(_("Nicht mehr zeigen"))
        self.yes.setObjectName("primary")
        self.no.setFlat(True)
        for b, answer in ((self.yes, True), (self.no, False)):
            b.pressed.connect(self._press)
            b.clicked.connect(lambda _c=False, answer=answer: self._answer(answer))
            row.addWidget(b)
        line.addWidget(self.buttons)
        on_zoom(self, lambda z: (setattr(words, "_grow_to", round(self.WORDS_W * z)), self._paint_sign()))
        self.setVisible(False)

    def _press(self):
        self._pressed = self._hint

    def _answer(self, yes):
        # the next hint takes the place of this one under the mouse: neither the second half of a double click is for it nor
        # a button held down since before
        if self._hint is not None and self._pressed is self._hint and time.monotonic() - self._since >= QuestionLine.SETTLE_S:
            self._post("hint", (self._hint.key, yes))

    def _paint_sign(self):
        if self._hint is not None:
            c = qt_theme.colours(qt_theme.current_dark())
            self.sign.setPixmap(qt_icons.pixmap(self.SIGNS[self._hint.key], c["accent"], qt_theme.icon_px(qt_theme.ICON["m"]),
                                                self.devicePixelRatioF() or 1.0))

    def show_hint(self, h):
        if h == self._hint:
            return
        if self._hint is not None:
            self._since = time.monotonic()
        self._hint = h
        if h is not None:
            _set(self.title, h.title)
            _set(self.text, h.text)
            _set(self.yes, h.yes)
            self.yes.setToolTip(h.yes_tip)
            self.no.setToolTip(h.no_tip)
            self._paint_sign()
        self.setVisible(h is not None)


class ScopeSwitch(QWidget):
    """FSC-0081: "Minimal | Alles" beside the overview's title – the same choice as the row "Umfang" of the settings."""

    def __init__(self, post):
        super().__init__()
        from .qt_rows import Segment
        self.seg = Segment()
        self.seg.addItems([_("Minimal"), _("Alles")])
        for b, name in zip(self.seg.findChildren(QPushButton), ("Minimal", "Alles")):
            b.setToolTip(_tip(name))
        self.seg.setAccessibleName(_("Umfang"))
        self.seg.activated.connect(lambda i: post("scope", scope.MINIMAL if i == 0 else scope.ALL))
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.seg)
        row.addStretch(1)

    def natural_width(self) -> int:
        return self.seg.natural_width()

    def show_scope(self, mode: str):
        self.seg.setCurrentIndex({scope.MINIMAL: 0, scope.ALL: 1}.get(mode, -1))


class ScopeNote(QFrame):
    """Below the title while the switch waits for the end of the round, or when it could not be saved. Test round 2.0 ("kommt nur
    dieser kleiner hinweis"): a card with a sign – as a small grey line it was overlooked."""

    def __init__(self):
        super().__init__()
        self.setProperty("class", "card")
        self.setProperty("found", "true")              # the card's edge in the accent
        row = QHBoxLayout(self)
        row.setContentsMargins(*qt_theme.PAD_CARD)
        row.setSpacing(12)
        self.sign, self.words = QLabel(), _label(cls="h2", wrap=True)
        row.addWidget(self.sign, alignment=Qt.AlignTop)
        row.addWidget(self.words, 1)
        self._waits = True
        on_zoom(self, lambda _z: self._paint_sign())
        self.setVisible(False)

    def text(self) -> str:
        return self.words.text()

    def _paint_sign(self):
        c = qt_theme.colours(qt_theme.current_dark())
        self.sign.setPixmap(qt_icons.pixmap("timer" if self._waits else "warning", c["accent" if self._waits else "warn"],
                                            qt_theme.icon_px(qt_theme.ICON["m"]), self.devicePixelRatioF() or 1.0))

    def show_note(self, text: str, waits: bool):
        if text and (text != self.text() or waits != self._waits):
            self._waits = waits
            _set(self.words, text)
            self._paint_sign()
        elif not text:
            _set(self.words, "")
        self.setVisible(bool(text))


class OverviewPage(QWidget):
    PAIR_W = 1100                    # px (× zoom): FSC-0116 from this width of each on, two cards stand side by side
    # FSC-0094: what the introduction can point at here (tour.Station, kind "part"); None while it is not made
    PARTS = {"map": "map_card", "ops": "ops_card", "switches": "switch_card", "today": "today_box"}

    def part(self, name: str):
        return getattr(self, self.PARTS.get(name, ""), None)

    def _pairs(self) -> TileGrid:
        """The parts of the page above the charts: below each other, in a full-screen window in two columns."""
        grid = TileGrid(min_width=self.PAIR_W, columns=2, spacing=12)
        grid.last_spans = True

        def fit(zoom):
            grid.min_width = round(self.PAIR_W * zoom)
            grid.invalidate()
        on_zoom(self, fit)
        return grid

    def __init__(self, post):
        super().__init__()
        self.setObjectName("page")
        self._post = post
        self._thumb_rev = None
        self._thumb_h, self._thumb_pic, self._minimal = THUMB_H, None, False
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = self.scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        steady_scroll(scroll)
        outer.addWidget(scroll)
        body = QWidget()
        body.setObjectName("page")
        scroll.setWidget(body)
        page = QVBoxLayout(body)
        page.setContentsMargins(22, 18, 22, 18)
        page.setSpacing(12)                       # 1.11.14: like every other page (_scroll_page), was 14

        # 1.24 (phase 2): title and purpose like every page – the state went to the foot of the navigation
        # (MainWindow.show_status), where every page shows it; the pill here showed it on the overview only
        head = page_head(_("Übersicht"), "overview")
        self.subtitle = head.itemAt(1).widget()
        forget_items(head)
        self.scope_switch = ScopeSwitch(post)      # FSC-0081 (user): to "Minimal" and back from the first page
        page.addLayout(_beside_title(head, self.scope_switch))
        self.scope_note = ScopeNote()
        page.addWidget(self.scope_note)
        # 1.24.5 (review): narrow window – the navigation shows only the state's sign; here the words again
        self.status_line = _label(cls="dim", wrap=True)
        self.status_line.setVisible(False)
        self._status_now = ("idle", "")
        page.addWidget(self.status_line)

        self.ask = QuestionLine(post)             # FSC-0097: above the cards, hidden while there is nothing to ask
        page.addWidget(self.ask)
        self.hint = HintLine(post)                # FSC-0094: the same place – never both (overview.one_card)
        page.addWidget(self.hint)

        # the map on display: picture, name, values, actions
        card = self.map_card = _card()
        cl = self._map_lay = QHBoxLayout(card)
        cl.setContentsMargins(16, 16, 16, 16)
        cl.setSpacing(18)
        self.thumb = QLabel()
        self.thumb.setObjectName("thumb")
        self.thumb.setFixedSize(THUMB_H + 12, THUMB_H + 12)
        self.thumb.setAlignment(Qt.AlignCenter)
        cl.addWidget(self.thumb, alignment=Qt.AlignTop)
        info = QVBoxLayout()
        info.setSpacing(4)
        self.map_title = TitleRow(_("Aktuelle Map"))     # 1.57.76: only above a map's name
        info.addWidget(self.map_title)
        self.map_name = _label(cls="map", wrap=True)
        info.addWidget(self.map_name)
        self.map_line = _label(cls="dim", wrap=True)
        info.addWidget(self.map_line)
        self.queue = _label(cls="dim", wrap=True)
        info.addWidget(self.queue)
        info.addSpacing(8)
        grid = TileGrid(min_width=110, columns=4, spacing=20)    # the values side by side
        self.facts = [FactBox(post=post) for _i in range(2)]     # round time and role (overview.overview_model)
        for box in self.facts:
            grid.addWidget(box)
        info.addLayout(grid)
        self.note = _label(cls="note", wrap=True)
        info.addWidget(self.note)
        self.unknown = QWidget()
        ul = QHBoxLayout(self.unknown)
        ul.setContentsMargins(0, 0, 0, 0)
        self.unknown_text = _label(cls="note", wrap=True)
        ul.addWidget(self.unknown_text, 1)
        for text, action in ((N_("Zuordnen …"), "assign"), (N_("Bild hinzufügen …"), "picture"),
                             ("", "dismiss_unknown")):
            ub = QPushButton(_(text) if text else "")
            if action == "dismiss_unknown":       # 1.24: a drawn cross, not "✕"
                set_glyph(ub, "close")
                ub.setToolTip(_("Hinweis ausblenden."))
                ub.setAccessibleName(_("Hinweis ausblenden."))
            else:
                ub.setToolTip(_tip(text))
            ub.clicked.connect(lambda _c=False, a=action: self._post(a))
            ul.addWidget(ub)
        info.addWidget(self.unknown)
        self._room = QSpacerItem(0, 0, QSizePolicy.Minimum, QSizePolicy.Expanding), QSpacerItem(0, 0)     # set_minimal
        info.addSpacerItem(self._room[0])
        btns = FlowRow(spacing=6)                 # the buttons wrap instead of running out of the card
        self.buttons = {}
        for key in ("scan", "choose", "rotate", "toggle", "reject", "confirm", "layout", "floor", "power"):
            b = QPushButton()
            b.clicked.connect(lambda _c=False, k=key: self._post(k))
            btns.addWidget(b)
            self.buttons[key] = b
        info.addLayout(btns)
        info.addSpacerItem(self._room[1])
        cl.addLayout(info, 1)
        self._map_words = info
        cards = self._cards = self._pairs()
        page.addLayout(cards)
        cards.addWidget(card)

        # 1.57.76 (user picked the drafts B and C): "Betrieb" – detection, recording, PC and connection side by side,
        # each a word on how it is, a few values and one button (overview.ops)
        self.ops_card = _card()
        ol = QVBoxLayout(self.ops_card)
        ol.setContentsMargins(*qt_theme.PAD_CARD)
        self.ops_row = TileGrid(min_width=220, columns=3, spacing=22)
        self.ops_row.whole_words = True           # FSC-0116: fewer columns before a button or a value is cut (150 %)
        ol.addLayout(self.ops_row)
        self.op_views = []
        self.ops_card.setVisible(False)
        cards.addWidget(self.ops_card)

        # 1.14: "Schnell ein/aus" – one tick box per feature (overview.switches), made as the model names them
        self.switch_card = _card()
        swl = QVBoxLayout(self.switch_card)
        swl.setContentsMargins(*qt_theme.PAD_CARD)
        swl.setSpacing(8)
        # 1.24 (phase 2): "Funktionen" – each box with what it does now below it (overview.switch_state)
        self.switch_title = TitleRow(_("Funktionen"))
        swl.addWidget(self.switch_title)
        # 1.28.3 (user: "nicht alles sauber in einer Reihe"): equal columns
        # 1.57.128 (draft E): a grid per group (overview.Switch.group) under its heading – the same columns in each
        self.switch_box = QVBoxLayout()
        self.switch_box.setSpacing(8)
        swl.addLayout(self.switch_box)
        swl.addStretch()                          # FSC-0116: beside a higher card the boxes stay at the top
        self.switch_grids = []                    # (heading label, TileGrid) per group on display, in order
        self._switch_groups = None                # the group of every box when the grids were last filled
        self.switches = []
        self.switch_items = []
        self.switch_states = []                   # the words under each box (QLabel, property "state")
        self.switch_card.setVisible(False)
        cards.addWidget(self.switch_card)


        # 1.57.132: one feature not used yet (overview.discover) – "Ansehen", "Ausblenden", "Keine Tipps mehr"
        self.disc_card = _card()
        dl = QVBoxLayout(self.disc_card)
        dl.setContentsMargins(*qt_theme.PAD_CARD)
        self.disc_head = TitleRow(_("Schon ausprobiert?"))
        dl.addWidget(self.disc_head)
        self.disc_title = _label(wrap=True)
        self.disc_text = _label(cls="dim", wrap=True)
        dl.addWidget(self.disc_title)
        dl.addWidget(self.disc_text)
        dl.addStretch()
        db = QHBoxLayout()
        self._disc_key = None
        for label, action in ((N_("Ansehen"), "discover_open"), (N_("Ausblenden"), "discover_hide")):
            b = QPushButton(_(label))
            b.setToolTip(_tip(label))
            b.clicked.connect(lambda _c=False, a=action: self._post(a, self._disc_key))
            db.addWidget(b)
        db.addStretch()
        off = QPushButton(_("Keine Tipps mehr"))
        off.setToolTip(_tip("Keine Tipps mehr"))
        off.setFlat(True)
        off.clicked.connect(lambda _c=False: self._post("discover_off"))
        db.addWidget(off)
        dl.addLayout(db)
        self.disc_card.setVisible(False)
        cards.addWidget(self.disc_card)

        # today, the week, the system card, the last rounds and the charts – 1.57.76 below a fold, 1.57.92 always
        # open again (user: "gefällt mir nicht das man es aufklappen muss … die option soll weg")
        page_top = page
        # today
        days = self._pairs()
        page.addLayout(days)
        today, week = QWidget(), QWidget()
        self.today_box = today
        parts = []
        for w in (today, week):
            v = QVBoxLayout(w)
            v.setContentsMargins(0, 0, 0, 0)
            v.setSpacing(12)
            parts.append(v)
            days.addWidget(w)
        self._week_part = week
        head = TitleRow(_("Heute"))
        self.today_note = _label(cls="dim")
        head.row.addWidget(self.today_note)
        parts[0].addWidget(head)
        self.today_grid = TileGrid(min_width=170, columns=5)
        self.tiles, self.tile_cards = [], []
        for _i in range(4):                       # 1.24.7: more on demand (_today_tile) – up to seven facts
            self._today_tile().setVisible(True)
        parts[0].addLayout(self.today_grid)
        parts[0].addStretch()

        # 1.8.83: this week against the last one – shown only once a week has rounds
        self.week_title = TitleRow(_("Diese Woche"), wrap=False)
        self.week_note = _label(cls="dim", wrap=True)
        self.week_title.row.addSpacing(6)
        self.week_title.row.addWidget(self.week_note, 1)
        parts[1].addWidget(self.week_title)
        wgrid = TileGrid(min_width=170, columns=5, stretch=False)   # 1.24.7: two tiles not half the page wide
        self.week_tiles, self.week_cards = [], []
        for _i in range(5):
            t = _card()
            tl = QVBoxLayout(t)
            tl.setContentsMargins(*qt_theme.PAD_CARD)
            box = FactBox(post=post)
            box.sub.setWordWrap(True)
            tl.addWidget(box)
            wgrid.addWidget(t)
            self.week_tiles.append(box)
            self.week_cards.append(t)
            t.setVisible(False)
        self.week_title.setVisible(False)
        self.week_note.setVisible(False)
        parts[1].addLayout(wgrid)
        parts[1].addStretch()
        week.setVisible(False)

        # system values and the last rounds
        row = TileGrid(min_width=300, columns=2)  # side by side, below each other in a narrow window
        sysc = self.sys_card = _card()
        self.sys_lay = QVBoxLayout(sysc)
        self.sys_lay.setContentsMargins(*qt_theme.PAD_CARD)
        self.sys_lay.addWidget(TitleRow(_("System")))
        self.sys_rows = []
        self.sys_note = _label(cls="dim", wrap=True)
        self.sys_lay.addWidget(self.sys_note)
        self.sys_lay.addStretch()
        row.addWidget(sysc)
        last = self.last_card = _card()
        self.last_lay = QVBoxLayout(last)
        self.last_lay.setContentsMargins(*qt_theme.PAD_CARD)
        self.last_lay.addWidget(TitleRow(_("Letzte Runden")))
        self.last_rows = []
        self.last_empty = _label(_("Noch keine Runden gespeichert."), "dim", wrap=True)
        self.last_lay.addWidget(self.last_empty)
        self.last_lay.addStretch()
        row.addWidget(last)
        page.addLayout(row)
        # 1.11.14: rounds per day over the last two weeks (the room below the cards was empty)
        self.days_card = _card()
        dl = QVBoxLayout(self.days_card)
        dl.setContentsMargins(14, 8, 14, 8)
        self.days_chart = Chart()
        dl.addWidget(self.days_chart)
        self.days_card.setVisible(False)
        # 1.57.92 (user: "Bau verschiedene Diagramme ein"): when, where, as what and how well – overview.Charts
        self.chart_grid = TileGrid(min_width=380, columns=2)
        self.chart_grid.last_spans, self.chart_grid.more = True, (900, 3)
        self.chart_grid.addWidget(self.days_card)            # FSC-0116: one of them (a line of its own before)
        self.times_card, self.times_chart = self._chart_card(_("Wann du spielst – letzte {n} Tage", n=CHART_DAYS),
                                                             Heatmap(None))
        self.maps_card, self.maps_chart = self._chart_card(_("Häufigste Maps – letzte {n} Tage", n=CHART_DAYS),
                                                           MapBars(None))
        self.roles_card, self.roles_chart = self._chart_card(_("Rollen – letzte {n} Tage", n=CHART_DAYS),
                                                             MapBars(None))
        self.kills_card, self.kills_chart = self._chart_card(_("Kills der letzten Killer-Runden"), CountBars())
        page.addLayout(self.chart_grid)
        edge = 2 * qt_theme.PAD_CARD[0] + 2          # side by side only where the heatmap's hours have their room
        self.chart_grid.least_of = lambda: self.times_chart.wants() + edge if not self.times_card.isHidden() else 0
        self._charts_shown = None
        page_top.addStretch()

    # ------------------------------------------------------------- "Minimal" (FSC-0081)
    def set_minimal(self, on: bool):
        """Only the map, large, and three switches; what the model does not send then is not there either."""
        if on == self._minimal:
            return
        self._minimal, self._thumb_h, self._thumb_rev = on, THUMB_MINIMAL[0] if on else THUMB_H, None
        self.thumb.setFixedSize(self._thumb_h + 12, self._thumb_h + 12)
        self._map_side(False)
        self.switch_title.setText(_("Im Spiel") if on else _("Funktionen"))
        self.subtitle.setText(_(OVERVIEW_MINIMAL if on else PAGE_SUBTITLES["overview"]))
        for w in (self.today_box, self.sys_card, self.last_card):
            w.setVisible(not on)
        # the switches stand under the words beside the large picture: one card fills the page, no second one below it
        card, cards, words = self.switch_card, self._cards, self._map_words
        if on:
            cards.removeWidget(card)
            words.insertWidget(words.count() - 1, card)              # below the buttons; the free room comes last then
        else:
            words.removeWidget(card)
            cards.removeWidget(self.disc_card)
            cards.addWidget(card)
            cards.addWidget(self.disc_card)                          # the order from before
        for room, free in zip(self._room, (not on, on)):
            room.changeSize(0, 0, QSizePolicy.Minimum, QSizePolicy.Expanding if free else QSizePolicy.Fixed)
        words.invalidate()
        card.setProperty("class", "" if on else "card")
        card.layout().setContentsMargins(*((0, 14, 0, 14) if on else qt_theme.PAD_CARD))
        card.style().unpolish(card)
        card.style().polish(card)

    def _map_side(self, below: bool):
        way = QBoxLayout.TopToBottom if below else QBoxLayout.LeftToRight
        if self._map_lay.direction() != way:
            self._map_lay.setDirection(way)
            self._map_lay.setAlignment(self.thumb, Qt.AlignTop | (Qt.AlignHCenter if below else Qt.AlignLeft))

    def _fit_map(self):
        """"Minimal": the picture as large as the window has room for – beside the words while those keep their width, above
        them in a narrow window."""
        if not self._minimal:
            return
        m, view = self._map_lay.contentsMargins(), self.scroll.viewport().size()
        inner = view.width() - 2 * 22 - m.left() - m.right() - 12                # (the card itself may still be wider than the page)
        words = max(round(240 * qt_theme.current_zoom()), self._map_words.minimumSize().width())
        high = view.height() - self.map_card.y() - m.top() - m.bottom() - 12 - 18
        beside = inner - self._map_lay.spacing() - words
        least, most = THUMB_MINIMAL
        below = beside < least                                   # smaller the words would be higher than the picture
        side = min(inner, least) if below else max(least, min(high, most, beside, inner // 2))
        side = max(THUMB_H, side) // 4 * 4                       # not anew for every pixel
        self._map_side(below)
        if side != self._thumb_h:
            self._thumb_h = side
            self._paint_thumb()

    def _paint_thumb(self):
        """The map's picture at its size; with "Minimal" its frame is as large as the picture, whatever its shape."""
        pic, h = self._thumb_pic, self._thumb_h
        if pic is None:
            self.thumb.clear()
            return
        h = h if pic.height >= pic.width else round(h * pic.height / pic.width)
        pm = pixmap_from_pil(pic, max(1, h), self.devicePixelRatioF())                      # fits both ways
        self.thumb.setPixmap(pm)
        if self._minimal:
            size = pm.deviceIndependentSize().toSize()
            self.thumb.setFixedSize(size.width() + 12, size.height() + 12)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._fit_map()

    def _chart_card(self, title, widget):
        card = _card()
        cl = QVBoxLayout(card)
        cl.setContentsMargins(*qt_theme.PAD_CARD)
        cl.setSpacing(8)
        head = TitleRow(title)
        b = QPushButton(_("Details"))                        # 1.57.96: to the statistics, where the full view is
        b.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        b.setCursor(Qt.PointingHandCursor)
        b.setToolTip(_("Öffnet die Statistik."))
        b.clicked.connect(lambda _c=False: self._post("tile_open", "page:stats"))
        head.row.addWidget(b)
        self.chart_details = getattr(self, "chart_details", []) + [b]
        cl.addWidget(head)
        cl.addWidget(widget)
        cl.addStretch()
        card.setVisible(False)
        self.chart_grid.addWidget(card)
        return card, widget

    def _show_charts(self, c, dark):
        if self._charts_shown is not None and self._charts_shown[0] is c and self._charts_shown[1] == dark:
            return
        self._charts_shown = (c, dark)
        times = getattr(c, "times", None)
        maps, roles, kills = (getattr(c, k, None) or [] for k in ("maps", "roles", "kills"))
        if times is not None:
            self.times_chart.set_data(times, dark)
        self.maps_chart.set_rows(maps, getattr(c, "maps_max", 1), dark)
        self.roles_chart.set_rows(roles, getattr(c, "roles_max", 1), dark)
        self.kills_chart.set_rows(kills, dark)
        self.times_card.setVisible(times is not None)
        self.maps_card.setVisible(bool(maps))
        self.roles_card.setVisible(len(roles) > 1)             # one role alone is no chart
        self.kills_card.setVisible(len(kills) > 1)

    # ------------------------------------------------------------- update
    def show_status_line(self, on: bool):
        """1.24.5: the state in words under the title while the navigation is narrow (MainWindow._compact_nav)."""
        if self.status_line.isHidden() == bool(on):
            self.status_line.setVisible(bool(on))
        if on:
            self._status_paint()

    def _status_paint(self):
        kind, text = self._status_now
        level = {"ok": "ok", "warn": "warn", "err": "err"}.get(kind, "")
        if self.status_line.__dict__.get("_level") != level:
            self.status_line._level = level
            self.status_line.setProperty("state", level)
            self.status_line.style().unpolish(self.status_line)
            self.status_line.style().polish(self.status_line)
        _set(self.status_line, text)

    def update_page(self, o, thumb=None, tips=None):
        self._status_now = (o.status_kind, o.status_text)
        if not self.status_line.isHidden():
            self._status_paint()
        self.ask.show_question(getattr(o, "ask", None))
        self.hint.show_hint(getattr(o, "hint", None))
        self.scope_switch.show_scope(getattr(o, "scope", ""))
        self.scope_note.show_note(getattr(o, "scope_note", ""), getattr(o, "scope_waits", True))
        _set(self.map_name, getattr(o, "headline", "") or o.map_label or _("Noch keine Map"))
        self.map_title.setVisible(bool(o.map_label))
        self._show_ops(getattr(o, "ops", None) or [])
        _set(self.map_line, o.map_line)
        _set(self.queue, o.queue)
        self.queue.setVisible(bool(o.queue))
        # 1.66.3: without a map no empty picture box and no row of dashes – only the line how one comes
        self.thumb.setVisible(bool(o.map_label))
        empty = not o.map_label and all(f.value == "–" for f in o.facts)
        for box in self.facts:
            box.setVisible(not empty)
        if o.thumb_rev != self._thumb_rev:
            self._thumb_rev = o.thumb_rev
            self._thumb_pic = thumb
            self._paint_thumb()
        for box, f in zip(self.facts, o.facts):
            box.show_fact(f)
        _set(self.note, o.note)
        self.note.setVisible(bool(o.note))
        _set(self.unknown_text, o.unknown)
        self.unknown.setVisible(bool(o.unknown))
        for key, b in self.buttons.items():
            a = o.actions.get(key)
            b.setVisible(a is not None)
            if a is not None:
                _set(b, a[1])
                b.setEnabled(a[0])
                name = "primary" if key == o.primary else ""      # 1.24: the main action follows the state
                if b.objectName() != name:
                    b.setObjectName(name)
                    b.style().unpolish(b)
                    b.style().polish(b)
                set_glyph(b, OVERVIEW_GLYPHS.get(key), primary=key == o.primary)
                if tips:
                    tip = tips(key, a[1]) or ""
                    if b.toolTip() != tip:
                        b.setToolTip(tip)
        _set(self.today_note, o.today_note)
        while len(self.tiles) < len(o.today):
            self._today_tile()
        for i, (box, card) in enumerate(zip(self.tiles, self.tile_cards)):
            if i < len(o.today):
                box.show_fact(o.today[i])
            if card.isVisible() != (i < len(o.today)):
                card.setVisible(i < len(o.today))
        self._week_part.setVisible(bool(o.week))
        self.week_title.setVisible(bool(o.week))
        self.week_note.setVisible(bool(o.week))
        _set(self.week_note, o.week_note)
        for i, (box, card) in enumerate(zip(self.week_tiles, self.week_cards)):
            if i < len(o.week):
                box.show_fact(o.week[i])
            card.setVisible(i < len(o.week))
        self._show_switches(getattr(o, "switches", None) or [])
        self._fit_map()
        self._show_discover(o)
        self._show_system(o)
        self._show_rounds(o.rounds)
        days = getattr(o, "days", None) or {}
        if days:
            self.days_chart.show_state({"data": days, "dark": getattr(o, "dark", True), "panels": ("rounds",)})
        self.days_card.setVisible(bool(days))
        self._show_charts(getattr(o, "charts", None), getattr(o, "dark", True))

    def _today_tile(self) -> QWidget:
        """One tile of „Heute“ (1.24.7: made when needed – five fixed widgets dropped the sixth and seventh fact)."""
        t = _card()
        tl = QVBoxLayout(t)
        tl.setContentsMargins(*qt_theme.PAD_CARD)
        box = FactBox(bar=True, post=self._post)
        box.sub.setWordWrap(True)
        tl.addWidget(box)
        self.today_grid.addWidget(t)
        self.tiles.append(box)
        self.tile_cards.append(t)
        t.setVisible(False)
        return t

    def _show_switches(self, switches):
        """The boxes follow the model: text, tooltip (by the German label, tooltip.TIPS), state – setChecked
        does not emit clicked, so only the user's click posts ("switch", (key, on))."""
        from .tooltip import tip_for_label
        while len(self.switches) < len(switches):
            item = QWidget()
            col = QVBoxLayout(item)
            col.setContentsMargins(0, 0, 0, 0)
            col.setSpacing(0)
            from .qt_overlay import SwitchButton               # 1.57.76: the same on / off switch as the overlay's list
            w = WrapCheck(SwitchButton())
            w.key = ""
            w.clicked.connect(lambda on, w=w: self._post("switch", (w.key, bool(on))))
            state = _label(cls="dim", wrap=True)               # under the box's text, not under the box
            pol = state.sizePolicy()                           # a box with nothing to say keeps the line: the
            pol.setRetainSizeWhenHidden(True)                  # row's boxes stay on one height
            state.setSizePolicy(pol)
            col.addWidget(w)
            col.addWidget(state)
            col.addStretch(1)                                  # top-aligned when a neighbour wraps to two lines
            self.switches.append(w)
            self.switch_items.append(item)                     # kept: it has no parent until it is in a grid
            self.switch_states.append(state)
            self._switch_groups = None                         # a new box: fill the grids again
        groups = [getattr(sw, "group", "") for sw in switches]
        if groups != self._switch_groups:
            self._group_switches(groups)
        look = (qt_theme.look_key(), qt_theme.current_zoom())
        for i, w in enumerate(self.switches):
            shown = i < len(switches)
            item = w.parentWidget()
            if item.isHidden() == shown:
                item.setVisible(shown)
            if w.isHidden() == shown:                 # the box too: callers ask the box (isHidden)
                w.setVisible(shown)
            if not shown:
                continue
            sw = switches[i]
            label = self.switch_states[i]
            if label.__dict__.get("_look") != look:   # 1.24.7 (visual QA): the indent of the box's own text
                label._look = look                      # (indicator + spacing of WrapCheck), not a fixed 27 px
                label.setContentsMargins(w.box.sizeHint().width() + w.layout().spacing(), 0, 0, 0)
            level = getattr(sw, "level", "")
            if label.__dict__.get("_level") != level:            # 1.24.5: a Python attribute, not a property read
                label._level = level
                label.setProperty("state", level)
                label.style().unpolish(label)
                label.style().polish(label)
            _set(label, getattr(sw, "state", ""))
            if label.isHidden() == bool(getattr(sw, "state", "")):
                label.setVisible(bool(getattr(sw, "state", "")))
            w.key = sw.key
            if w.text() != sw.label:
                w.setText(sw.label)
                w.setToolTip(tip_for_label(sw.label) or "")
            if w.isChecked() != sw.on:
                w.setChecked(sw.on)
            if w.isEnabled() != sw.enabled:
                w.setEnabled(sw.enabled)
        self.switch_card.setVisible(bool(switches))

    def _group_switches(self, groups):
        """1.57.128: every box into the grid of its group, in the model's order; a heading above each named group.
        Boxes the model does not name now rest (hidden) in the last grid."""
        self._switch_groups = list(groups)
        items = self.switch_items
        for _head, grid in self.switch_grids:
            for it in items:
                grid.removeWidget(it)
        names = list(dict.fromkeys(groups)) or [""]
        while len(self.switch_grids) < len(names):
            head = _label("", "sub")
            grid = TileGrid(min_width=SWITCH_W, columns=6, spacing=18, stretch=bool(len(names) == 1))
            grid.least_of = self._switch_least
            self.switch_box.addWidget(head)
            self.switch_box.addLayout(grid)
            self.switch_grids.append((head, grid))
        for i, (head, grid) in enumerate(self.switch_grids):
            name = names[i] if i < len(names) else ""
            grid.stretch = len(names) == 1             # one group: rows evened out (3 × 3); more: the same columns
            _set(head, name)
            if head.isHidden() == bool(name):
                head.setVisible(bool(name))
        for i, it in enumerate(items):
            at = names.index(groups[i]) if i < len(groups) else len(names) - 1
            self.switch_grids[at][1].addWidget(it)

    def _switch_least(self) -> int:
        """FSC-0116: px the longest word of all the boxes needs – one width, so that every group has the same columns."""
        return max((it.minimumSizeHint().width() for it in self.switch_items if not it.isHidden()), default=0)

    def _op_clicked(self, op):
        if op is None or not op.action:
            return
        if op.arg:
            self._post(op.action, op.arg)
        else:
            self._post(op.action)

    def _show_ops(self, ops):
        """1.57.76: the columns of "Betrieb" follow the model (overview.Op): made once, then only their texts change."""
        from .tooltip import tip_for_label
        while len(self.op_views) < len(ops):
            box = QWidget()
            col = QVBoxLayout(box)
            col.setContentsMargins(0, 0, 0, 0)
            col.setSpacing(4)
            title, state = TitleRow(), _label(cls="opstate", wrap=True)
            col.addWidget(title)
            col.addWidget(state)
            rows = []
            for _i in range(3):
                r = QHBoxLayout()
                name, value = _label(cls="dim"), _label()
                value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
                r.addWidget(name)
                r.addWidget(value, 1)
                col.addLayout(r)
                rows.append((name, value))
            col.addSpacing(4)
            btn = QPushButton()
            br = QHBoxLayout()
            br.addWidget(btn)
            br.addStretch(1)
            col.addLayout(br)
            col.addStretch(1)
            view = {"title": title, "state": state, "rows": rows, "button": btn, "op": None}
            btn.clicked.connect(lambda _c=False, v=view: self._op_clicked(v["op"]))
            self.ops_row.addWidget(box)
            self.op_views.append(view)
        for view, op in zip(self.op_views, ops):
            view["op"] = op
            _set(view["title"], op.title)
            _set(view["state"], op.state)
            state = view["state"]
            if state.__dict__.get("_level") != op.level:
                state._level = op.level
                state.setProperty("state", op.level)
                state.style().unpolish(state)
                state.style().polish(state)
            for i, (name, value) in enumerate(view["rows"]):
                shown = i < len(op.rows)
                name.setVisible(shown)
                value.setVisible(shown)
                if shown:
                    _set(name, op.rows[i][0])
                    _set(value, op.rows[i][1])
            _set(view["button"], op.action_label)
            view["button"].setVisible(bool(op.action))
            tip = tip_for_label(op.action_label) or ""
            if view["button"].toolTip() != tip:
                view["button"].setToolTip(tip)
        self.ops_card.setVisible(bool(ops))

    def _show_discover(self, o):
        d = getattr(o, "discover", None)
        self._disc_key = d[0] if d else None
        if d:
            _set(self.disc_title, d[1])
            _set(self.disc_text, d[2])
        self.disc_card.setVisible(bool(d))

    def _show_system(self, o):
        while len(self.sys_rows) < len(o.system):
            r = QHBoxLayout()
            name, value = _label(cls="dim"), _label()
            r.addWidget(name)
            r.addStretch()
            r.addWidget(value)
            bar = QProgressBar()
            bar.setTextVisible(False)
            bar.setRange(0, 1000)
            pos = 1 + 2 * len(self.sys_rows)
            self.sys_lay.insertLayout(pos, r)
            self.sys_lay.insertWidget(pos + 1, bar)
            self.sys_rows.append((name, value, bar, [None]))
        for i, (name, value, bar, colour) in enumerate(self.sys_rows):
            shown = i < len(o.system)
            for w in (name, value):
                w.setVisible(shown)
            if not shown:
                bar.setVisible(False)
                continue
            label, text, frac, level = o.system[i]
            _set(name, label)
            _set(value, text)
            bar.setVisible(frac is not None)
            bar.setValue(round(1000 * min(1.0, max(0.0, frac or 0.0))))
            c = qt_theme.colours(qt_theme.current_dark())     # never the accent: a red one looked like an alarm (1.65)
            if value.__dict__.get("_level", "") != level:     # a hot spot has no bar: its number says it
                value._level = level
                value.setProperty("state", level)
                value.style().unpolish(value)
                value.style().polish(value)
            want = qt_theme.bar_style(c[level or "handle"])
            if want != colour[0]:
                colour[0] = want
                bar.setStyleSheet(want)
        _set(self.sys_note, o.system_note)
        self.sys_note.setVisible(bool(o.system_note))

    def _show_rounds(self, rounds):
        while len(self.last_rows) < len(rounds):
            row = RoundRowView(self._post)
            self.last_lay.insertWidget(1 + len(self.last_rows), row)
            self.last_rows.append(row)
        for i, row in enumerate(self.last_rows):
            shown = i < len(rounds)
            row.setVisible(shown)
            if shown:
                row.show_round(rounds[i])
        self.last_empty.setVisible(not rounds)


class RoundRowView(QFrame):
    """1.17.1: one row of the overview's "Letzte Runden" – a click opens the round in Statistik → Letzte Runden,
    ▶ (only with a recording of it) opens it on the page Aufnahmen. Rows are made once and refilled."""

    def __init__(self, post):
        super().__init__()
        self._post, self._t = post, None
        self.setObjectName("roundrow")
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(_("In der Statistik zeigen"))
        lay = QHBoxLayout(self)
        lay.setContentsMargins(4, 1, 2, 1)
        lay.setSpacing(6)
        self.left, self.right = ElideLabel(), _label(cls="dim")
        lay.addWidget(self.left, 1)
        lay.addWidget(self.right)
        self.play = QPushButton()
        set_glyph(self.play, "play", tone="dim")  # 1.24: a drawn sign, not "▶"; 1.24.5: quiet like #rowplay was
        self.play.setAccessibleName(_("Aufnahme dieser Runde öffnen"))
        self.play.setObjectName("rowplay")
        self.play.setCursor(Qt.PointingHandCursor)
        self.play.setFocusPolicy(Qt.TabFocus)
        self.play.setToolTip(_("Aufnahme dieser Runde öffnen"))
        self.play.clicked.connect(lambda: self._t is not None and self._post("ov_recording", self._t))
        lay.addWidget(self.play)

    def show_round(self, r):
        self.left.set_full_text(r[0])                # FSC-0116: a long name ends in "…", it was cut in a letter
        _set(self.right, r[1])
        self._t = r[2] if len(r) > 2 else None
        has = len(r) > 3 and bool(r[3])
        if self.play.isHidden() == has:              # its own flag – isVisible() is False before the window shows
            self.play.setVisible(has)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self._t is not None:
            self._post("ov_round", self._t)
            e.accept()
            return
        super().mousePressEvent(e)


class HintLabel(QLabel):
    """1.17.1: a hint text. Standing on a line of its own (in a vertical layout) it wraps at about HINT_CHARS
    characters instead of running across a 1400-px card; beside controls (a row) it takes the room as before. The
    cap is part of heightForWidth – the page's own layouts ask with the full width and would cut the last lines."""

    def __init__(self, cls="hint"):
        super().__init__("")
        self.setTextFormat(Qt.PlainText)          # 1.57.62 (security review): never HTML (qt_common._label)
        self.setProperty("class", cls)
        self.setWordWrap(True)
        self._capped = None                       # None = not decided yet (first show), then True/False
        self._heights, self._heights_of = {}, None    # 1.55: width -> height of the text they were worked out for

    def _cap(self) -> int:
        return self.fontMetrics().averageCharWidth() * HINT_CHARS

    def _decide(self):
        p = self.parentWidget()
        holder = _holder(p.layout(), self) if p is not None and p.layout() is not None else None
        if holder is not None:
            forget_items(p.layout())
        self._capped = isinstance(holder, QBoxLayout) and holder.direction() in (QBoxLayout.TopToBottom,
                                                                                QBoxLayout.BottomToTop)
        self.setMaximumWidth(self._cap() if self._capped else 16777215)
        self.updateGeometry()

    def showEvent(self, e):
        if self._capped is None:
            self._decide()
        super().showEvent(e)

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() in (QEvent.FontChange, QEvent.StyleChange):
            self._heights = {}                         # another font or sheet: other heights
            if self._capped:
                self.setMaximumWidth(self._cap())      # zoom: the cap follows the font

    def event(self, e):
        if e.type() in (QEvent.Polish, QEvent.DynamicPropertyChange, QEvent.ContentsRectChange):
            self._heights = {}                         # the sheet's font and margins arrive with these
        return super().event(e)

    def heightForWidth(self, w: int) -> int:
        # 1.55 (measured: Qt lays the text out anew for every question, 75 µs for a long hint – the calculator's
        # page asked 1 700 times while it was first shown): kept per width for the text and font of now
        w = min(w, self._cap()) if self._capped else w
        text = self.text()
        if text != self._heights_of:
            self._heights, self._heights_of = {}, text
        h = self._heights.get(w)
        if h is None:
            if len(self._heights) > 8:                 # a window being dragged asks for many widths
                self._heights.clear()
            h = self._heights[w] = super().heightForWidth(w)
        return h


def _holder(layout, w):
    """The layout (nested ones included) that holds widget ``w``, or None."""
    for i in range(layout.count()):
        it = layout.itemAt(i)
        if it.widget() is w:
            return layout
        if it.layout() is not None:
            found = _holder(it.layout(), w)
            if found is not None:
                return found
    return None


SWITCH_W = 180                              # 1.28.3: width of a column in the card „Funktionen“ (one line for most labels)
HINT_CHARS = 100                            # 1.17.1: a hint line wraps at about this many characters

NOTE_KEYS = {"ov.size_cap"}                 # 1.8.24: hints that warn (amber) instead of explaining (grey)


class CapSlider(QSlider):
    """A slider that marks ``cap`` (1.8.24, user: "Map mit der Scrollbar grösser – ändert sich nicht"): from that
    value on the element does not grow any more (the black bar is full) – a line there, the rest of the groove
    tinted."""
    cap = None

    def set_cap(self, cap):
        if cap != self.cap:
            self.cap = cap
            self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        lo, hi = self.minimum(), self.maximum()
        if self.cap is None or hi <= lo or not lo <= self.cap < hi:
            return
        opt = QStyleOptionSlider()
        self.initStyleOption(opt)
        groove = self.style().subControlRect(QStyle.CC_Slider, opt, QStyle.SC_SliderGroove, self)
        handle = self.style().subControlRect(QStyle.CC_Slider, opt, QStyle.SC_SliderHandle, self)
        span = max(1, groove.width() - handle.width())
        x = groove.x() + handle.width() / 2 + QStyle.sliderPositionFromValue(lo, hi, round(self.cap), span)
        colour = QColor(qt_theme.dot_colour("warn"))
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        tint = QColor(colour)
        tint.setAlpha(70)
        cy = groove.center().y()
        p.fillRect(QRectF(x, cy - 3, groove.right() - x, 6), tint)
        p.setPen(QPen(colour, 2))
        p.drawLine(round(x), self.rect().top() + 3, round(x), self.rect().bottom() - 3)
        p.end()


SWITCH_PAGES = ("settings", "overlay")     # 1.57.88 (draft B of the settings): on these pages a tick box is an on / off switch
ROW_COLUMN_W = 760               # 1.57.89: … and the cards are at most this wide (px × zoom): a row's name and its
                                 # control at the right end stay within one glance


SLOT_W, SLOT_H, SLOT_ICON, SLOT_MAX = 104, 92, 44, 190   # px at 100 %: a place of a build, its picture, its most


class SlotCombo(QComboBox):
    """1.57.95 (user picked draft B "Build-Karten" for the calculator): a choice drawn as a place of a build – a
    tile with the entry's picture and its name below; empty (the first entry, "—"), a dashed tile that says what
    goes there. The list, the keyboard and the wheel guard are the choice's own."""

    def __init__(self, what: str):
        super().__init__()
        self._what = what
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self._grow_to = 0
        on_zoom(self, self._rezoom)

    def _rezoom(self, zoom: float):
        self.setMinimumWidth(round(SLOT_W * zoom))
        self.setMaximumWidth(round(SLOT_MAX * zoom))
        self.setFixedHeight(round(SLOT_H * zoom))
        self._grow_to = self.maximumWidth()
        self.view().setMinimumWidth(round(260 * zoom))
        self.updateGeometry()

    def sizeHint(self):
        return QSize(self.minimumWidth(), self.minimumHeight())

    def minimumSizeHint(self):
        return self.sizeHint()

    def empty(self) -> bool:
        return self.currentIndex() <= 0

    def showPopup(self):
        """1.57.96: the list with a search field on top – up to 87 perks were only to be scrolled through."""
        self.picker = SlotPicker(self)
        self.picker.open_below()

    def hidePopup(self):
        picker = self.__dict__.get("picker")
        if picker is not None:
            picker.close()
        super().hidePopup()

    def pick(self, index: int):
        """An entry was chosen in the picker: as if picked in the plain list (``activated`` tells the page)."""
        if 0 <= index < self.count():
            self.setCurrentIndex(index)
            self.activated.emit(index)
            self.update()

    def paintEvent(self, _e):
        c = qt_theme.colours(qt_theme.current_dark())
        zoom = qt_theme.current_zoom()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        empty = self.empty()
        hot = self.underMouse() or self.hasFocus()
        pen = QPen(QColor(c["accent"] if hot else c["border"]), 1)
        if empty and not hot:
            pen.setStyle(Qt.DashLine)
        p.setPen(pen)
        p.setBrush(QColor(c["hover"] if hot else c["field"]))
        p.drawRoundedRect(r, 7, 7)
        side = round(SLOT_ICON * zoom)
        top = r.top() + round(10 * zoom)
        spot = QRectF(r.center().x() - side / 2, top, side, side)
        icon = self.itemIcon(self.currentIndex()) if not empty else QIcon()
        if not icon.isNull():
            icon.paint(p, spot.toRect())
        else:                                                # no picture (or no perk): the outline of a perk
            p.save()
            p.translate(spot.center())
            p.rotate(45)
            half = side * 0.33
            p.setPen(QPen(QColor(c["border"] if empty else c["dim"]), 1.5))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(QRectF(-half, -half, 2 * half, 2 * half), 3, 3)
            p.restore()
        text = self._what if empty else self.currentText()
        f = QFont(self.font())
        if f.pixelSize() > 0:
            f.setPixelSize(max(9, round(f.pixelSize() * 0.86)))
        elif f.pointSizeF() > 0:
            f.setPointSizeF(max(7.0, f.pointSizeF() * 0.86))
        p.setFont(f)
        p.setPen(QColor(c["dim"] if empty else c["fg"]))
        room = QRectF(r.left() + 5, spot.bottom() + round(5 * zoom), r.width() - 10, r.bottom() - spot.bottom() - round(7 * zoom))
        lines = _two_lines(p.fontMetrics(), text, int(room.width()))
        p.drawText(room, Qt.AlignHCenter | Qt.AlignTop, lines)

    def enterEvent(self, e):
        super().enterEvent(e)
        self.update()

    def leaveEvent(self, e):
        super().leaveEvent(e)
        self.update()


class SlotPicker(QFrame):
    """The choice of a place (SlotCombo) as a popup: a search field, below it the entries with their pictures.
    Typing narrows the list (any part of the name, upper or lower case), Enter takes the first one shown, the
    arrow keys walk the list, Esc or a click elsewhere closes. Not modal, no second event loop."""

    ROWS = 11

    def __init__(self, combo):
        super().__init__(combo, Qt.Popup)
        self.setObjectName("slotpicker")
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.combo = combo
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(6)
        self.search = QLineEdit()
        self.search.setPlaceholderText(_("Suchen …"))
        self.search.setClearButtonEnabled(True)
        self.list = QListWidget()
        self.list.setIconSize(combo.iconSize())
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        for i in range(combo.count()):
            item = QListWidgetItem(combo.itemIcon(i), combo.itemText(i))
            item.setData(Qt.UserRole, i)
            self.list.addItem(item)
        self.list.setCurrentRow(max(0, combo.currentIndex()))
        lay.addWidget(self.search)
        lay.addWidget(self.list, 1)
        self.search.textChanged.connect(self.narrow)
        self.search.returnPressed.connect(self.take)
        self.list.itemClicked.connect(lambda item: self.take(item))
        self.list.itemActivated.connect(lambda item: self.take(item))
        self.search.installEventFilter(self)

    def open_below(self):
        zoom = qt_theme.current_zoom()
        w = max(self.combo.width(), round(280 * zoom))
        row = max(20, self.list.sizeHintForRow(0))
        h = self.search.sizeHint().height() + row * min(self.ROWS, max(1, self.list.count())) + 26
        self.resize(w, h)
        self.move(self.combo.mapToGlobal(self.combo.rect().bottomLeft()))
        self.show()
        self.search.setFocus()

    def shown(self) -> list:
        """The entries on display now, top to bottom."""
        return [self.list.item(r).text() for r in range(self.list.count()) if not self.list.item(r).isHidden()]

    def narrow(self, text: str):
        want = text.casefold().split()
        first = None
        for r in range(self.list.count()):
            item = self.list.item(r)
            name = item.text().casefold()
            hide = bool(want) and not all(word in name for word in want)
            item.setHidden(hide)
            if not hide and first is None and (not want or item.data(Qt.UserRole) > 0):
                first = item                                   # typed: the first perk, not "—"
        if first is not None:
            self.list.setCurrentItem(first)

    def take(self, item=None):
        item = item or self.list.currentItem()
        if item is None or item.isHidden():
            return
        index = item.data(Qt.UserRole)
        self.close()
        self.combo.pick(index)

    def eventFilter(self, obj, e):
        if obj is self.search and e.type() == QEvent.KeyPress and e.key() in (Qt.Key_Down, Qt.Key_Up):
            rows = [r for r in range(self.list.count()) if not self.list.item(r).isHidden()]
            if rows:
                now = self.list.currentRow()
                at = rows.index(now) if now in rows else -1
                at = min(len(rows) - 1, at + 1) if e.key() == Qt.Key_Down else max(0, at - 1)
                self.list.setCurrentRow(rows[at])
            return True
        return super().eventFilter(obj, e)


def _two_lines(fm, text: str, width: int) -> str:
    """``text`` on two lines at most ``width`` px wide: words to the first line while they fit, the rest cut."""
    words, first = str(text).split(), ""
    for i, word in enumerate(words):
        t = f"{first} {word}" if first else word
        if first and fm.horizontalAdvance(t) > width:
            return first + "\n" + fm.elidedText(" ".join(words[i:]), Qt.ElideRight, width)
        first = t
    return fm.elidedText(first, Qt.ElideRight, width)


class ChipButton(QPushButton):
    """1.57.187 (Saru: "sehr unübersichtlich hier mit all den checkboxen"): one of several choices in a row – ✓ on,
    + off (never colour alone, the same width either way); the text belongs to its own button, unlike switches in a
    row. The same calls as a tick box (text, checked, clicked)."""

    def __init__(self):
        super().__init__()
        self.setProperty("class", "chip")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.toggled.connect(self._sign)
        self._sign(False)

    def _sign(self, on):
        set_glyph(self, "check" if on else "plus")


def make_control(kind, key, post, switch=False, slot=None):
    """(widget, extra) of one control of the UI model; clicks go out as post("act", (key, value)). ``switch``: a
    tick box as the on / off switch of the overlay's list and the overview (the same state, another look)."""
    extra = None
    if kind == "check" and switch:
        from .qt_overlay import SwitchButton
        # 1.57.89: a row – the name left, the switch right; 1.57.128 ``switch="left"``: the switch before its name
        w = WrapCheck(SwitchButton(), right=switch != "left")
        w.clicked.connect(lambda checked: post("act", (key, checked)))
    elif kind == "check":
        w = WrapCheck()                           # its text wraps in a narrow window (QCheckBox's does not)
        w.clicked.connect(lambda checked: post("act", (key, checked)))
    elif kind == "button":
        w = QPushButton()
        # Tab only, no focus by click (1.62.2): a button that disables itself on click passed its focus on and
        # the page scrolled to whatever came next in the tab order
        w.setFocusPolicy(Qt.TabFocus)
        w.clicked.connect(lambda _c=False: post("act", (key, None)))
    elif kind == "combo":
        w = guard_wheel(SlotCombo(slot) if slot else QComboBox())
        if not slot:
            w.setMinimumWidth(140)
            w.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        w.activated.connect(lambda i: post("act", (key, w.itemText(i))))
        w.editTextChanged.connect(lambda text: w.isEditable() and w.hasFocus() and post("act", (key, text)))
    elif kind == "slider":
        w = QWidget()
        r = QHBoxLayout(w)
        r.setContentsMargins(0, 0, 0, 0)
        name, value = _label(), _label()
        name.setMinimumWidth(110)
        value.setMinimumWidth(56)
        value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        s = guard_wheel(CapSlider(Qt.Horizontal))
        s.setMaximumWidth(SLIDER_MAX)              # a wide window: no slider across the whole page
        s.valueChanged.connect(lambda v: post("act", (key, v)))
        r.addWidget(name)
        r.addWidget(s, 1)
        r.addWidget(value)
        r.addStretch()
        extra = (name, s, value)
    elif kind == "table":
        w = Table(key, post)
    elif kind == "chart":
        w = Chart()
    elif kind == "dashboard":
        w = DashboardView(key, post)
    elif kind == "heatmap":
        w = HeatmapView()
    elif kind == "course":                        # 1.57.176: the round report's timeline
        from .qt_views import CourseView
        w = CourseView(key, post)
    elif kind == "tiles":
        w = TilesView(post)                       # 1.38.54: clickable tiles (Tile.open)
    elif kind == "regions":                       # 1.57.105: the server regions as cards with ping bars
        from .qt_views import RegionCards
        w = RegionCards(key, post)
    elif kind == "preview":
        w = PreviewView(key, post)
    elif kind in ("elements", "anchors"):                  # 1.46: the overlay editor's list and quick places
        from .qt_overlay import AnchorGrid, ElementRail
        w = (ElementRail if kind == "elements" else AnchorGrid)(key, post)
    elif kind == "swatches":
        w = SwatchView(key, post)
    elif kind == "host":
        w = HostView()
    elif kind == "log":
        w = LogView()
    elif kind == "radio":
        w = QRadioButton()
        w.setAutoExclusive(False)                 # the model decides which one is on
        w.clicked.connect(lambda _c=False: post("act", (key, None)))
    elif kind == "entry":
        w = QLineEdit()
        w.setMinimumWidth(220)
        w.textEdited.connect(lambda text: post("act", (key, text)))
    elif kind == "image":
        w = QLabel()
        w.setAlignment(Qt.AlignCenter)
        w.setMinimumSize(200, 120)
    elif kind == "hotkey":
        w = HotkeyButton(key, post)
    elif kind == "hint":                     # 1.17.1: a hint on a line of its own keeps a readable line length
        w = HintLabel(cls="note" if key in NOTE_KEYS else "hint")
    elif kind == "plain":
        w = _label(cls="dim", wrap=True)
    elif kind == "big":
        w = _label(cls="big", wrap=True)
    elif kind == "value":
        w = _label()
        w.setStyleSheet("font-weight: 600;")
    else:                                                     # label, entry (shown, not edited)
        w = _label(wrap=True)
    return w, extra


# 1.24 (phase 2): the overview's buttons with a sign of their own (rotate, step on to the next layout/floor)
INDENT_W = 28                       # 1.29.1: options under the one they depend on (about the tick box + gap)
OVERVIEW_GLYPHS = {"rotate": "rotate", "layout": "chevron_right", "floor": "chevron_right", "scan": "search"}


ICON_PX = 22                        # 1.52: a picture before a choice's entry (the calculator's perks)
ICON_TILE = 64                      # the picture is drawn on a dark tile this large (the game's icons are white)
ICON_BACK = (38, 34, 48, 255)
_FILE_ICONS = {}


def _file_icon(path: str) -> QIcon:
    """The QIcon of a picture file, made once (many choices list the same perks): the picture on a dark rounded
    tile – perk icons are white on nothing and would vanish in the light theme. Read with PIL (PNG and WebP,
    whatever Qt plugins the build has); a file that is no picture gives an empty icon."""
    icon = _FILE_ICONS.get(path)
    if icon is None:
        try:
            with open_picture(path) as im:
                im = im.convert("RGBA")
                im.thumbnail((ICON_TILE - 4, ICON_TILE - 4), Image.LANCZOS)
            tile = Image.new("RGBA", (ICON_TILE, ICON_TILE), (0, 0, 0, 0))
            ImageDraw.Draw(tile).rounded_rectangle((0, 0, ICON_TILE - 1, ICON_TILE - 1), radius=14, fill=ICON_BACK)
            tile.alpha_composite(im, ((ICON_TILE - im.width) // 2, (ICON_TILE - im.height) // 2))
            icon = QIcon(pixmap_from_pil(tile, ICON_TILE))
        except (OSError, ValueError, Image.DecompressionBombError):
            icon = QIcon()
        _FILE_ICONS[path] = icon
    return icon


def show_control(kind, w, extra, st):
    """Put a model widget's state (app_qt.ui_state) into its Qt control – never sends anything back."""
    if kind == "tab":                    # a tab of a hand-made page: hidden with its frame (extra = its body widget)
        idx = w.indexOf(extra)
        if idx >= 0 and w.isTabVisible(idx) != bool(st.get("visible", True)):
            w.setTabVisible(idx, bool(st.get("visible", True)))
        return
    if kind == "title":                  # 1.66.3: a card whose model frame is hidden is not shown
        card, shown = w.parentWidget(), bool(st.get("visible", True))
        if card is not None and card.isHidden() == shown:
            card.setVisible(shown)
    else:
        shown = bool(st.get("visible", True))
        if kind in ("hint", "plain", "big", "label"):
            shown = shown and bool(st.get("text"))            # empty lines take no room
        if w.isHidden() == shown:                             # 1.57.19: only a change – setVisible on a widget not
            w.setVisible(shown)                               # shown yet costs 0.3 ms (calculator: 600 per visit)
    if "enabled" in st:
        w.setEnabled(st["enabled"])
    if st.get("danger") and w.objectName() != "danger":       # 1.12.3: the warning colour (style sheet)
        w.setObjectName("danger")
        w.style().unpolish(w)
        w.style().polish(w)
    if st.get("primary") and w.objectName() != "primary":     # 1.24: the main action (ui.primary)
        w.setObjectName("primary")
        for part in [w] + w.findChildren(QWidget):            # (FSC-0113: a button's words and key are parts of it)
            part.style().unpolish(part)
            part.style().polish(part)
    elif w.objectName() == "primary" and not st.get("primary"):   # 1.57.172: it can move on (the connection window)
        w.setObjectName("")
        w.style().unpolish(w)
        w.style().polish(w)
    # 1.24.5 (measured): the caches are read from the widget's own __dict__ – getattr() of a name a PySide widget
    # lacks searches Qt's meta data first (3.7 µs, every control on every refresh), a dict lookup costs 0.17 µs
    if "pressed" in st and isinstance(w, QPushButton):      # 1.46: ui.pressed – stays down while on
        if not w.isCheckable():
            w.setCheckable(True)
            w.setProperty("class", "toggle")
            w.style().unpolish(w)
            w.style().polish(w)
        if w.isChecked() != bool(st["pressed"]):
            w.setChecked(bool(st["pressed"]))                  # setChecked does not emit clicked
    if not isinstance(w, ChipButton) and ("glyph" in st or w.__dict__.get("_glyph_key")):
        set_glyph(w, st.get("glyph"), primary=bool(st.get("primary")))
    row = w.__dict__.get("_status_row")
    if row is not None:                                       # FSC-0111: in the status row of the recordings
        st = row.look(w, st)
    if st.get("bare"):                                        # … only the sign, its words in the tooltip
        words = st.get("text", "")
        be_bare(w, True, words)
        st = {**st, "tip": st.get("tip") or words, "text": ""}
    if "level" in st and w.__dict__.get("_level", "") != st["level"]:   # 1.24.3: ui.level – state colour
        w._level = st["level"]                            # 1.24.5: compared in Python, not via a Qt property read
        w.setProperty("state", st["level"])
        w.style().unpolish(w)
        w.style().polish(w)
    if st.get("tip") is not None and w.toolTip() != st["tip"]:
        w.setToolTip(st["tip"])
    if kind in ("check", "radio"):
        _set(w, st.get("text", ""))
        _name_from(w, st.get("text", ""))                         # 1.55.7: a choice right after a tick box
        if w.isChecked() != bool(st.get("value")):
            w.setChecked(bool(st.get("value")))                 # setChecked does not emit clicked
    elif kind == "entry":
        if not w.hasFocus() and w.text() != st.get("value", ""):     # never overwrite while typing
            w.setText(st.get("value", ""))
        if st.get("placeholder", "") != w.placeholderText():
            w.setPlaceholderText(st.get("placeholder", ""))
        if not w.accessibleName() and w.placeholderText():           # 1.55.7: no label – its placeholder names it
            w.setAccessibleName(_accessible(w.placeholderText().rstrip("… .")))
        if st.get("secret") and w.echoMode() != QLineEdit.Password:   # 1.4: the OBS password
            w.setEchoMode(QLineEdit.Password)
    elif kind == "image":
        pil = st.get("pil")
        if hasattr(type(w), "show_pil"):
            w.show_pil(pil)
        elif pil is not getattr(w, "_pil", None):
            w._pil = pil
            if pil is None:
                w.setText(st.get("text", ""))
            else:
                w.setPixmap(pixmap_from_pil(pil, getattr(w, "_px", 0) or pil.height, w.devicePixelRatioF()))
    elif kind == "combo":
        if w.isEditable() != bool(st.get("editable")):
            w.setEditable(bool(st.get("editable")))
        values = st.get("values", [])
        if [w.itemText(i) for i in range(w.count())] != values:
            w.blockSignals(True)
            w.clear()
            w.addItems(values)
            w.blockSignals(False)
            w.__dict__.pop("_icons", None)
        icons = st.get("icons")
        if icons and w.__dict__.get("_icons") != icons:           # 1.52: a picture per entry (the calculator's perks)
            w._icons = list(icons)
            for i, path in enumerate(icons[:w.count()]):
                w.setItemIcon(i, _file_icon(path) if path else QIcon())
        if icons:                                                 # 1.55.7: at the zoom of now (a switch while running)
            side = round(ICON_PX * qt_theme.current_zoom())
            if w.iconSize().width() != side:
                w.setIconSize(QSize(side, side))
        if w.currentText() != st.get("value") and not (w.isEditable() and w.hasFocus()):
            w.blockSignals(True)
            i = w.findText(st.get("value", ""))
            if i >= 0:
                w.setCurrentIndex(i)
            elif w.isEditable():
                w.setEditText(st.get("value", ""))
            else:
                w.setCurrentIndex(-1)
            w.blockSignals(False)
    elif kind == "slider":
        name, s, value = extra
        _set(name, st.get("label", ""))
        if s.accessibleName() != _accessible(name.text()):          # 1.55.7 (a11y): the slider is named by its label
            s.setAccessibleName(_accessible(name.text()))
        _set(value, st.get("text", ""))
        if not s.isSliderDown():                                  # the user is dragging: no pull back
            s.blockSignals(True)
            s.setRange(round(st.get("lo", 0)), round(st.get("hi", 100)))
            s.setValue(round(st.get("value", 0)))
            s.blockSignals(False)
        s.set_cap(st.get("cap"))
    elif kind in ("table", "chart", "log", "dashboard", "heatmap", "course", "tiles", "regions", "preview", "swatches", "host",
                  "elements", "anchors", "rounds", "view"):
        w.show_state(st)
    elif kind == "hotkey":
        w.show_text(st.get("text", ""))
        w.show_recording(bool(st.get("recording")))
    elif kind in ("box", "card"):
        if "fill" in st:
            w.set_fill(*st["fill"])
    else:                                                         # button, label, hint, value, title, big
        text = st.get("text", "")
        _set(w, text)
        _name_from(w, text)                                       # 1.55.7: the choices/entries this label names


class Grip(QWidget):
    """The handle at the right of a card's title: six dots; dragging it moves the card (CardColumn)."""

    def __init__(self, column, card):
        super().__init__()
        self._column, self._card = column, card
        self.setFixedSize(16, 18)
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip(_("Ziehen, um den Kasten zu verschieben"))
        self._hover = False                       # 1.17: quiet until the pointer is on it

    def enterEvent(self, e):
        self._hover = True
        self.update()

    def leaveEvent(self, e):
        self._hover = False
        self.update()

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        c = qt_theme.colours(qt_theme.current_dark())       # 1.25: the theme's grip colour (>= 3:1), not Mid (1.3:1)
        p.setBrush(QColor(c["dim"] if self._hover else c["handle"]))
        for x in (5, 11):
            for y in (4, 9, 14):
                p.drawEllipse(x - 1.5, y - 1.5, 3, 3)
        p.end()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.setCursor(Qt.ClosedHandCursor)
            self._column.begin(self._card)

    def mouseMoveEvent(self, e):
        self._column.drag_to(e.globalPosition().toPoint())

    def mouseReleaseEvent(self, _e):
        self.setCursor(Qt.OpenHandCursor)
        self._column.end()


class CardColumn(QWidget):
    """Cards below each other that the user can put in their own order (1.59, user's wish: "Updates nach oben
    schieben"): drag a card at its grip, the others make room as it passes them; the page scrolls at its edges.
    No QDrag – that runs a second event loop. ``on_order(ids)`` gets the new order (saved by the App)."""

    GAP = 12

    def __init__(self, on_order=None, row_w: int = 0, columns: int = 2):
        super().__init__()
        # 1.57.93 (user, on the settings in a wide window: "ich mag es nicht das es nicht ausgefüllt wird und soviel
        # schwarz bleibt"): with ``row_w`` (px, the most a card is wide) the cards stand in two columns once two
        # fit – the first cards on the left, the rest on the right, about equally high; else one column as before.
        # FSC-0116: up to ``columns`` of them (a full-screen window), never more than there are cards
        self._row_w = int(row_w)
        self._most = max(2, int(columns)) if row_w else 1
        self.count = 1                    # the columns in use
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(self.GAP)
        self._cols = []
        for _i in range(max(2, self._most)):
            w = QWidget()
            v = QVBoxLayout(w)
            v.setContentsMargins(0, 0, 0, 0)
            v.setSpacing(self.GAP)
            _height_follows_width(w)
            outer.addWidget(w, 1, Qt.AlignTop)
            self._cols.append((w, v))
        self._lay = self._cols[0][1]
        for w, _v in self._cols[1:]:
            w.hide()
        if self._row_w:
            outer.addStretch(0)
            for w, _v in self._cols:
                w.setMaximumWidth(self._row_w)
            self.setMaximumWidth(self._most * self._row_w + (self._most - 1) * self.GAP)
        self.cards = []                   # [(id, card)] in the order shown
        self._grips = []
        self._default = []
        self._drag = None
        self._before = None
        self.on_order = on_order
        self._scroll = None
        self._timer = QTimer(self)        # scrolls the page while the card is held at its top/bottom edge
        self._timer.setInterval(30)
        self._timer.timeout.connect(self._autoscroll)

    def add(self, card_id, card, head_row):
        """``head_row``: the card's title layout – the grip goes to its right end."""
        grip = Grip(self, card)
        head_row.addWidget(grip, 0, Qt.AlignVCenter)
        self._grips.append(grip)
        self.cards.append((card_id, card))
        for g in self._grips:                     # 1.57.197: a single card has nowhere to go
            g.setVisible(len(self.cards) > 1)
        self._default.append(card_id)
        self._lay.addWidget(card)
        self._place()

    TWO_FROM = 0.72        # two columns once each gets this share of ``row_w`` (below, a row's name would wrap)

    @property
    def two(self) -> bool:
        return self.count > 1

    def _fit(self) -> int:
        """The columns for this width."""
        fit = int((self.width() + self.GAP) // (self._row_w * self.TWO_FROM + self.GAP)) if self._row_w else 1
        return max(1, min(self._most, fit))

    def _split(self) -> list:
        """Where a column ends (places in the order of the cards, the last one always the end): the cuts that leave the
        highest column lowest, then the columns closest in height."""
        shown = [n for n, (_i, c) in enumerate(self.cards) if not c.isHidden()]
        columns = min(self.count, len(shown))
        if columns < 2:
            return [len(self.cards)]
        def tall(c):                       # as high as it is now; before it was ever laid out, its size hint
            laid_out = c.testAttribute(Qt.WA_WState_Created) and c.height() > 1
            return c.height() if laid_out else max(c.sizeHint().height(), c.minimumHeight())
        heights = [tall(c) + self.GAP if not c.isHidden() else 0 for _i, c in self.cards]
        best = None
        for cuts in itertools.combinations(shown[1:], columns - 1):
            ends = [*cuts, len(self.cards)]
            tops = [sum(heights[a:b]) for a, b in zip([0, *cuts], ends)]
            score = (max(tops), max(tops) - min(tops))
            if best is None or score < best[0]:
                best = (score, ends)
        return best[1]

    def _place(self):
        """The cards into the column(s), in their order."""
        ends = self._split()
        for n, (_i, card) in enumerate(self.cards):
            col = next(j for j, end in enumerate(ends) if n < end)
            lay = self._cols[col][1]
            at = n - (ends[col - 1] if col else 0)
            if lay.indexOf(card) != at:
                hidden = card.isHidden()               # a move to the other column reparents the card, and Qt
                for _w, other in self._cols:           # shows a reparented widget only on the next turn of the loop
                    other.removeWidget(card)
                lay.insertWidget(at, card)
                card.setVisible(not hidden)
        for j, (w, _v) in enumerate(self._cols[1:], 1):
            w.setVisible(j < len(ends))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        count = self._fit()
        if count != self.count:
            self.count = count
            self._place()

    def ids(self) -> list:
        return [i for i, _c in self.cards]

    def apply(self, ids):
        """Show the cards in this order; ids it does not know, or a missing card (another version), = default."""
        if not ids or sorted(ids) != sorted(self._default):
            ids = self._default
        if ids == self.ids():
            return
        by_id = dict(self.cards)
        self.cards = [(i, by_id[i]) for i in ids]
        self._place()
        self._tab_order()

    def _tab_order(self):
        """Tab order = the order shown (1.62.2): Qt keeps the order the widgets were made in. A button that
        disables itself on click ("Jetzt nach Updates suchen") hands its focus to the next one in that chain –
        a card that now sits far below – and the page scrolled down to it."""
        def focusable(card):
            return [w for w in card.findChildren(QWidget) if w.focusPolicy() & Qt.TabFocus]
        widgets = [w for _i, card in self.cards for w in focusable(card)]
        if len(widgets) < 2:
            return
        inside = set(map(id, widgets))
        by_id = dict(self.cards)
        first = next((w for i in self._default for w in focusable(by_id[i])), None)
        prev = first.previousInFocusChain() if first is not None else None
        seen = set()                                  # CR-018: Qt's focus chain is a ring – never round it forever
        while prev is not None and id(prev) in inside and id(prev) not in seen:
            seen.add(id(prev))
            prev = prev.previousInFocusChain()
        if prev is not None and id(prev) in inside:   # the whole ring is the page's own widgets
            prev = None
        chain = ([prev] if prev is not None else []) + widgets
        for a, b in zip(chain, chain[1:]):
            QWidget.setTabOrder(a, b)

    def begin(self, card):
        self._drag = card
        self._before = self.ids()
        card.setProperty("dragging", True)
        card.style().unpolish(card)
        card.style().polish(card)
        w = self.parentWidget()
        while w is not None and not isinstance(w, QScrollArea):
            w = w.parentWidget()
        self._scroll = w
        self._timer.start()

    def drag_to(self, global_pos):
        card = self._drag
        if card is None:
            return
        at = self.mapFromGlobal(global_pos)
        y = at.y()
        others = [(i, c) for i, c in self.cards if c is not card]
        columns = [w for w, _v in self._cols if not w.isHidden()]                # the column under the pointer
        under = max((j for j, w in enumerate(columns) if j == 0 or at.x() > w.x() - self.GAP // 2), default=0)
        pos = None
        last = -1
        for n, (_i, c) in enumerate(others):
            if self.two and c.parentWidget() is not self._cols[under][0]:
                continue
            last = n
            if c.isVisible() and y < c.mapTo(self, c.rect().center()).y():
                pos = n
                break
        if pos is None:                    # below the column's last card: after it (an empty right column: the end)
            pos = last + 1 if last >= 0 else (len(others) if under else 0)
        me = next(e for e in self.cards if e[1] is card)
        if self.cards.index(me) != pos:
            others.insert(pos, me)
            self.cards = others
            self._place()

    def _autoscroll(self):
        from PySide6.QtGui import QCursor
        sa = self._scroll
        if self._drag is None or sa is None:
            return
        y = sa.viewport().mapFromGlobal(QCursor.pos()).y()
        h = sa.viewport().height()
        step = -18 if y < 40 else 18 if y > h - 40 else 0
        if step:
            bar = sa.verticalScrollBar()
            bar.setValue(bar.value() + step)
            self.drag_to(QCursor.pos())

    def end(self):
        card, self._drag = self._drag, None
        self._timer.stop()
        if card is None:
            return
        card.setProperty("dragging", False)
        card.style().unpolish(card)
        card.style().polish(card)
        if self.ids() != self._before:
            self._tab_order()
            if self.on_order is not None:
                self.on_order(self.ids())


def _card_head(card_layout):
    """Title row of a card: (TitleRow, its layout) – CardColumn puts its grip at the end of the row."""
    head = TitleRow()
    card_layout.addWidget(head)
    return head, head.row


class _Arranged:
    """Pages whose cards the user can put in order: one CardColumn per run of cards (a run ends at anything
    else, e.g. Settings' "Mehr" button). ``post("card_order", (page, run, ids))`` saves; ``apply_order``."""

    def _column(self, page_key):
        n = len(self.columns)
        # 1.57.89: on the settings a card is at most ROW_COLUMN_W wide (rows, not a page-wide form); 1.57.93: two
        # such columns side by side in a wide window
        row_w = round(ROW_COLUMN_W * qt_theme.current_zoom()) if page_key in SWITCH_PAGES else 0
        col = CardColumn(lambda ids, n=n: self._post("card_order", (page_key, n, ids)), row_w=row_w, columns=3)
        self.columns.append(col)
        return col

    def apply_order(self, saved: dict):
        for n, col in enumerate(self.columns):
            col.apply((saved or {}).get(str(n)))

    # ---- 1.7.6 (user: "move the tab rows as I like"): the tabs of a row can be dragged; the order is remembered
    _tabsets = ()                          # [(tabs id, QTabWidget, {tab id: its widget})], set by the page
    _front = ()                            # tab ids an older saved order does not know and that come first
    _applying = False                      # apply_tab_order is moving tabs: no posts

    @staticmethod
    def _tab_ids(tw, ids: dict) -> list:
        """The tab ids in the order the row shows them now."""
        by_widget = {w: i for i, w in ids.items()}
        return [by_widget.get(tw.widget(k)) for k in range(tw.count())]

    def _movable(self, tabs_id, tw, ids: dict, page_key):
        """Let the user drag the tabs of ``tw``; a move posts ("tab_order", (page, tabs id, [ids]))."""
        self._tabsets = list(self._tabsets) + [(tabs_id, tw, ids)]
        tw.tabBar().setMovable(True)
        # 1.8.46: many tabs (statistics: eleven, 1.8.48 twelve) – less padding, so they fit side by side again
        tw.tabBar().setProperty("dense", len(ids) >= DENSE_TABS)
        if page_key:
            tw.tabBar().tabMoved.connect(lambda *_a, t=tw, i=ids, tid=tabs_id: self._applying or self._post(
                "tab_order", (page_key, tid, self._tab_ids(t, i))))

    def apply_tab_order(self, saved: dict):
        """{tabs id: [ids]} (setting tab_order[page]); none means the built-in order. 1.8.46: a tab the saved order
        does not know yet (a new version's tab) goes to the end and ids no longer there are dropped – the
        user's order stays (before, any such list fell back to the built-in order)."""
        for tabs_id, tw, ids in self._tabsets:
            want = list(dict.fromkeys(str(i) for i in (saved or {}).get(tabs_id, []) if str(i) in ids))
            want = [i for i in self._front if i in ids and i not in want] + want
            want += [i for i in ids if i not in want]
            if want == self._tab_ids(tw, ids):
                continue
            # not blockSignals: the QTabWidget moves its pages along only from the bar's tabMoved signal
            self._applying = True
            try:
                for pos, i in enumerate(want):
                    now = self._tab_ids(tw, ids).index(i)
                    if now != pos:
                        tw.tabBar().moveTab(now, pos)
            finally:
                self._applying = False


class TabList(QListWidget):
    """The tabs of a QTabWidget as a list beside it (1.57.78, user picked draft B "Liste links" for the settings):
    one row per tab, the open one selected; hidden tabs have no row. The tab bar itself is hidden and stays the
    truth – a click sets the tab, dragging a row moves the tab (FormPage._movable posts the order as before)."""

    def __init__(self, tabs):
        super().__init__()
        self.setObjectName("tablist")
        self._tabs, self._syncing, self._across = tabs, False, 0
        tabs.tabBar().hide()
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setDragDropMode(QAbstractItemView.InternalMove)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.currentRowChanged.connect(self._picked)
        self.model().rowsMoved.connect(self._moved)
        tabs.currentChanged.connect(lambda _i: self.sync())
        tabs.tabBar().tabMoved.connect(lambda *_a: self.sync())
        tabs.installEventFilter(self)
        self.sync()

    def eventFilter(self, obj, e):
        if obj is self._tabs and e.type() == QEvent.LayoutRequest:       # a tab shown / hidden / renamed
            self.sync()
        return False

    def sync(self):
        if self._syncing:
            return
        self._syncing = True
        try:
            bar = self._tabs.tabBar()
            texts = [bar.tabText(i).replace("&&", "&") for i in range(bar.count())]
            if texts != [self.item(i).text() for i in range(self.count())]:
                self.clear()
                self.addItems(texts)
            for i in range(self.count()):
                self.item(i).setHidden(not bar.isTabVisible(i))
            self._size()
            if self.currentRow() != self._tabs.currentIndex():
                self.setCurrentRow(self._tabs.currentIndex())
        finally:
            self._syncing = False

    def list_width(self) -> int:
        """How wide the list is beside the open tab."""
        fm = self.fontMetrics()
        return max(150, max((fm.horizontalAdvance(self.item(i).text()) for i in range(self.count())), default=0) + 48)

    def set_across(self, width: int):
        """1.57.200: 0 = the list beside the tab; else above it, ``width`` px wide – the names side by side, on as
        many lines as they need."""
        if width != self._across:
            self._across = width
            self.setFlow(QListWidget.LeftToRight if width else QListWidget.TopToBottom)
            self.setWrapping(bool(width))
            self._size()

    def _size(self):
        """As tall as its rows: the list never scrolls."""
        sizes = [self.sizeHintForIndex(self.model().index(i, 0)) for i in range(self.count())
                 if not self.item(i).isHidden()]
        frame = 2 * self.frameWidth()
        if self._across:
            lines, x = 1, 0
            for sz in sizes:
                if x and x + sz.width() > self._across - frame:
                    lines, x = lines + 1, 0
                x += sz.width()
            rows, width = lines * max((sz.height() for sz in sizes), default=0), self._across
        else:
            rows, width = sum(sz.height() for sz in sizes), self.list_width()
        if self.width() != width:
            self.setFixedWidth(width)
        if self.height() != rows + frame + 4:
            self.setFixedHeight(rows + frame + 4)

    def _picked(self, row):
        if not self._syncing and 0 <= row < self._tabs.count():
            self._tabs.setCurrentIndex(row)

    def _moved(self, _parent, start, _end, _dest, row):
        if self._syncing:
            return
        self._tabs.tabBar().moveTab(start, row - 1 if row > start else row)    # tabMoved → sync: the bar's order
        self._tabs.setCurrentIndex(row - 1 if row > start else row)


class ListBeside(QWidget):
    """1.57.200: the list of tabs (TabList and the links under it) beside the open tab – above it while the page is
    too narrow for both (a small window, large text): the right edge of the settings was cut off there."""

    GAP = 12
    TOP = 8                             # px above the list beside the tab: its first row level with the first card's title

    def __init__(self, side, tab_list, tabs):
        super().__init__()
        self._side, self._list, self._tabs = side, tab_list, tabs
        self.box = QBoxLayout(QBoxLayout.LeftToRight, self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(self.GAP)
        self.box.addWidget(side, 0, Qt.AlignTop)
        self.box.addWidget(tabs, 1, Qt.AlignTop)           # a tab lower than the list stood in its middle
        _height_follows_width(self)

    def beside(self) -> bool:
        return self.box.direction() == QBoxLayout.LeftToRight

    def _tabs_need(self) -> int:
        return max((self._tabs.widget(i).minimumSizeHint().width() for i in range(self._tabs.count())), default=0)

    def minimumSizeHint(self):
        """Only what the tabs need: else the page could never get narrow enough for the list to go above them."""
        return QSize(self._tabs_need(), super().minimumSizeHint().height())

    def resizeEvent(self, e):
        self.arrange(self.width())
        super().resizeEvent(e)

    def arrange(self, width: int):
        beside = width >= self._list.list_width() + self.GAP + self._tabs_need()
        if beside != self.beside():
            self.box.setDirection(QBoxLayout.LeftToRight if beside else QBoxLayout.TopToBottom)
            self.updateGeometry()
        self._list.set_across(0 if beside else width)
        top = self.TOP if beside else 0                    # FSC-0116: above it the rows and the links stand close
        if self._side.layout().contentsMargins().top() != top:
            self._side.layout().setContentsMargins(0, top, 0, 0)


DENSE_TABS = 11                        # from this many tabs in a row the bar gets less padding (qt_theme)


class HostView(QWidget):
    """1.8.8: holds one widget the App puts in (``set_content``); the old one is closed and deleted."""

    def __init__(self):
        super().__init__()
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.content = None

    def set_content(self, w):
        old, self.content = self.content, w
        if old is not None:
            self.box.removeWidget(old)
            old.close()
            old.deleteLater()
        if w is not None:
            self.box.addWidget(w)
            if self.parentWidget() is not None:              # FSC-0125: who shares out the room does it before w is laid out and
                QGuiApplication.sendEvent(self.parentWidget(), QEvent(QEvent.LayoutRequest))    # shown, not after (PlayerSplit)
            w.show()

    def show_state(self, st):
        pass


SPLIT_FROM = 840                  # px (logical): from this page width a "split" page shows its two columns beside
                                  # 1.24.2 (phase 2): was 1080 – a 1280-px window (page ~1036) had the tabs below the fold


NAMED_BY_LABEL = ("combo", "entry", "hotkey")


def _link_names(controls: dict, keys):
    """1.55.7 (a11y audit: 86 of 100 choices and 17 of 18 entries had no accessible name): choices, entries and
    hotkeys after a label (or a tick box) in the same row (or grid line) are named by it – show_control keeps the
    names in step with its text (``_dbdms_names``)."""
    run = None                                    # the label and the controls after it, up to the next label
    for key in keys:
        c = controls.get(key)
        if c is None:
            continue
        if c[0] in ("label", "check"):
            run = (c[1], [])
            c[1]._dbdms_names = run[1]
        elif c[0] in NAMED_BY_LABEL and run is not None:
            run[1].append(c[1])                   # several (the calculator's perks): "Survivor 1 (2)"
        elif c[0] not in ("hint", "plain", "value"):
            run = None


def _name_from(w, text: str):
    """The controls a label (or tick box) names: its text, numbered when it names several (show_control)."""
    named = w.__dict__.get("_dbdms_names")
    base = _accessible(text) if named else ""
    if base:                                      # an empty label (a line the App fills later) names nothing
        named = [c for c in named if not c.__dict__.get("_dbdms_fixed")]     # the model's own name stays
        for i, c in enumerate(named):
            name = f"{base} ({i + 1})" if len(named) > 1 else base
            if c.accessibleName() != name:
                c.setAccessibleName(name)


def _accessible(text: str) -> str:
    return " ".join(text.split()).rstrip(":").strip()


def _combo_px(w, zoom: float, px: int, top: int):
    """A model choice ``px`` wide at 100 % (1.51), up to ``top`` where the row has room (1.55: FlowRow); 1.55.7: again
    on every zoom change (qt_common.on_zoom)."""
    w.setFixedWidth(round(px * zoom))
    if top > px:                                  # a long name is cut less often
        w.setMaximumWidth(round(top * zoom))
        w._grow_to = w.maximumWidth()
    w.view().setMinimumWidth(round(260 * zoom))


def _height_follows_width(w):
    """A widget that a box layout aligns (AlignTop) gets its size hint as height – unless its size policy says that
    its height follows its width; only then Qt asks heightForWidth. A column of cards with wrapping lines was
    given the height of its widest form: too little, the rows inside were squeezed and drawn over each other
    (1.57.95: the calculator's result table under its text)."""
    sp = w.sizePolicy()
    sp.setHeightForWidth(True)
    w.setSizePolicy(sp)


class SideBySide(QWidget):
    """1.8.2: two cards next to each other while the page is wide enough (the overlay preview and the tools of the
    picked element), one below the other on a narrow page. The first card takes the larger share."""

    BESIDE_FROM = 820                 # px (logical): from this width the cards sit side by side

    def __init__(self, beside_from=None, weights=(3, 2), side_max=0, over=False):
        super().__init__()
        self.over = over                     # FSC-0080: narrow, the second card is above the first and only as high as it needs
        if beside_from:
            self.BESIDE_FROM = beside_from
        self.weights = weights               # share of the width: first card, the others
        self.side_max = side_max             # 1.55: beside, the others are at most this wide (0 = no limit)
        self.box = QBoxLayout(QBoxLayout.BottomToTop if over else QBoxLayout.TopToBottom, self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(10)
        self.cards = []

    def add(self, card):
        self.cards.append(card)
        _height_follows_width(card)
        self.box.addWidget(card, self.weights[0] if len(self.cards) == 1 else self.weights[1] if not self.over or self.beside() else 0)

    def beside(self) -> bool:
        return self.box.direction() == QBoxLayout.LeftToRight

    def set_limits(self, beside_from: int, side_max: int):
        """1.55.7: new limits (the text zoom changed while the window runs) – laid out again at once."""
        self.BESIDE_FROM, self.side_max = beside_from, side_max
        for i, card in enumerate(self.cards):
            if i and side_max:
                card.setMaximumWidth(side_max if self.beside() else 16777215)
        if self.width() > 0:
            self.arrange(self.width())

    def resizeEvent(self, e):
        self.arrange(self.width())
        super().resizeEvent(e)

    def arrange(self, width: int):
        """Side by side from BESIDE_FROM px on, else below each other (1.11.14: apart from resizeEvent, so a test
        does not depend on the screen size – a Windows runner's screen is smaller than a wide page)."""
        want = QBoxLayout.LeftToRight if width >= self.BESIDE_FROM else QBoxLayout.BottomToTop if self.over else QBoxLayout.TopToBottom
        if self.box.direction() != want:
            self.box.setDirection(want)
            if self.over:
                self.box.setStretch(1, self.weights[1] if self.beside() else 0)
            for i, card in enumerate(self.cards):       # beside: the short card hangs at the top, not stretched
                self.box.setAlignment(card, Qt.AlignTop if want == QBoxLayout.LeftToRight and i else Qt.Alignment())
                if i and self.side_max:
                    card.setMaximumWidth(self.side_max if want == QBoxLayout.LeftToRight else 16777215)   # QWIDGETSIZE_MAX
            self.updateGeometry()


class FitTabs(QTabWidget):
    """Tabs as tall as the open tab, not the tallest one (QStackedLayout asks every page): no empty room below
    a short tab."""

    DENSE_SAVES = 2 * (16 - 9)             # px a tab gets narrower with the dense padding (qt_theme)

    def __init__(self):
        super().__init__()
        self._auto_dense = False
        self.currentChanged.connect(lambda _i: self._fit())

    def addTab(self, page, label):
        page.installEventFilter(self)            # 1.8.8: rows shown/hidden in a tab → its height again
        return super().addTab(page, label)

    def eventFilter(self, obj, e):
        if e.type() == QEvent.LayoutRequest and obj is self.currentWidget():
            QTimer.singleShot(0, self, self._fit)    # 1.11.14: bound to self – dropped once the tabs are deleted
        return False

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._dense_fit()
        self._fit()

    def _dense_fit(self):
        """1.39: a row of tabs wider than its page (the overlay page's six tabs beside the preview on a small
        window) gets the dense padding instead of scroll arrows that hide the first tab; the normal one again once
        it fits. A row made dense for its number of tabs (DENSE_TABS) stays as it is."""
        bar = self.tabBar()
        if bar.count() < 2 or (bar.property("dense") and not self._auto_dense):
            return
        need = bar.sizeHint().width() + (bar.count() * self.DENSE_SAVES if self._auto_dense else 0)
        dense = need > self.width()
        if dense != self._auto_dense:
            self._auto_dense = dense
            bar.setProperty("dense", dense)
            bar.style().unpolish(bar)
            bar.style().polish(bar)
            bar.updateGeometry()
        # 1.55.7 (audit V-2, 150 % in a 1100-px window): even dense the settings' six tabs were wider than the page and
        # the last one sat cut behind scroll arrows – then the titles end in "…" instead (Qt shares the width out)
        squeeze = dense and not bar.isHidden() and need - bar.count() * self.DENSE_SAVES > self.width()
        if squeeze == bar.usesScrollButtons():
            bar.setUsesScrollButtons(not squeeze)
            bar.setElideMode(Qt.ElideRight if squeeze else Qt.ElideNone)
            for i in range(bar.count()):           # the whole title on hover while it may be cut
                bar.setTabToolTip(i, bar.tabText(i).replace("&&", "&") if squeeze else "")

    def _fit(self):
        """1.8.8: the parent kept the height of the tab shown before (an empty band below a short tab, e.g.
        "Heute") – at most as tall as the open tab needs at this width."""
        h = self.heightForWidth(max(1, self.width()))
        if self.maximumHeight() != h:
            self.setMaximumHeight(h)
        self.updateGeometry()

    def _extra(self):
        bar = self.tabBar()                              # 1.46: the overlay editor hides its tab row
        return (bar.sizeHint().height() if not bar.isHidden() else 0) + 2

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        page = self.currentWidget()
        if page is None:
            return super().heightForWidth(w)
        return self._extra() + (page.heightForWidth(w - 2) if page.hasHeightForWidth() else page.sizeHint().height())

    def sizeHint(self):
        hint = super().sizeHint()
        page = self.currentWidget()
        return hint if page is None else QSize(hint.width(), self._extra() + page.sizeHint().height())

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        page = self.currentWidget()
        return hint if page is None else QSize(hint.width(), self._extra() + page.minimumSizeHint().height())


class FormPage(QWidget, _Arranged):
    """A hand-made page (SPECS): one control per widget of the UI model, which does the work."""

    def __init__(self, post, title, spec, page_key=""):
        super().__init__()
        self._post = post
        self._page_key = page_key
        self.controls = {}                 # key -> (kind, widget, extra)
        self.columns = []
        self._tabsets = []
        self.areas = None
        if len(spec) == 1 and spec[0][0] == "tabs" and spec[0][2:] == ("areas",):      # the settings: rows in areas
            from .qt_settings import SettingsPage
            self.tab_links = {}
            self.areas = SettingsPage(self, spec[0], page_key)
            self.tab_list = self.areas.list
            outer = QVBoxLayout(self)
            outer.setContentsMargins(0, 0, 0, 0)
            outer.addWidget(self.areas)
            return
        self._beside_title = None
        if spec and spec[0][0] == "editor":                   # FSC-0128: its tools stand beside the page's title
            self._beside_title = QWidget()
            QVBoxLayout(self._beside_title).setContentsMargins(0, 0, 0, 0)
        page, lay = _scroll_page(title, page_key=page_key, controls=self._beside_title)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(page)
        self._items(spec, lay, page_key)
        if self._beside_title is None:                        # an editor takes all the room itself
            lay.addStretch()

    def set_minimal(self, on: bool):
        """FSC-0081: the lines of the scope in effect ("scope" in the spec)."""
        for minimal, box in self.__dict__.get("scoped", ()):
            box.setVisible(minimal == bool(on))

    def set_title(self, text: str):
        _set(next(w for w in self.findChildren(QLabel) if w.property("class") == "h1"), text)

    def title_controls(self, bar):
        """The part an editor puts at the right end of the page's title (below it where both do not fit)."""
        holder = self._beside_title
        holder.setSizePolicy(bar.sizePolicy())
        holder.natural_width = bar.natural_width
        holder.layout().addWidget(bar)

    def _items(self, spec, lay, page_key):
        """The items of a page spec (or of one column of a "split") into ``lay``."""
        col = None
        for item in spec:
            kind = item[0]
            if kind != "card":
                col = None
            if kind == "card":
                if col is None:
                    col = self._column(page_key)
                    lay.addWidget(col)
                card, hrow = self._card_widget(item)
                col.add(item[1], card, hrow)
            elif kind == "panel":
                lay.addWidget(self._panel(item[1]))
            elif kind == "side":
                side = SideBySide()
                for panel in item[1]:
                    side.add(self._panel(panel[1]))
                lay.addWidget(side)
            elif kind == "tabs":
                tabs = FitTabs()
                tabs.setObjectName("formtabs")
                bodies = {}
                for frame, label, rows in item[1]:
                    body = QWidget()
                    body.setObjectName("page")
                    bl = QVBoxLayout(body)
                    if rows and all(r[0] == "card" for r in rows):    # 1.8.90: a tab of cards (the settings page)
                        bl.setContentsMargins(0, 8, 0, 0)             # – the cards bring their own padding
                    else:
                        bl.setContentsMargins(*qt_theme.PAD_CARD)
                    bl.setSpacing(6)
                    self._group = []
                    if self.__dict__.get("block_columns"):
                        self._blocks(rows, bl, page_key)
                    else:
                        self._place(rows, bl, page_key)
                    self._align()
                    bl.addStretch()
                    tabs.addTab(body, _(label).replace("&", "&&"))
                    self.controls[frame] = ("tab", tabs, body)
                    bodies[frame] = body
                self._movable(item[1][0][0], tabs, bodies, page_key)     # id = the first tab's frame key
                if len(item) > 2 and item[2] == "list":        # 1.57.78: the tabs as a list on the left (settings)
                    self.tab_list = TabList(tabs)
                    tabs.setProperty("list", True)             # 1.57.86: no box around the open area (qt_theme)
                    side = QWidget()
                    left = QVBoxLayout(side)
                    left.setContentsMargins(0, 0, 0, 0)
                    left.setSpacing(2)
                    left.addWidget(self.tab_list)
                    self.tab_links = {}
                    for key, label in (item[3] if len(item) > 3 else ()):     # 1.57.81: pages reached from here
                        b = QPushButton(_(label) + "  ›")
                        b.setObjectName("tablistlink")
                        b.setCursor(Qt.PointingHandCursor)
                        b.setToolTip(_("Öffnet die Seite {page}.", page=_(label)))
                        b.clicked.connect(lambda _c=False, b=b, k=key:
                                          getattr(b.window(), "show_page", lambda _k: None)(k))
                        left.addWidget(b)
                        self.tab_links[key] = b
                    lay.addWidget(ListBeside(side, self.tab_list, tabs))
                else:
                    lay.addWidget(tabs)
            elif kind == "links":
                row = QHBoxLayout()
                for c in item[1]:
                    self._add(c, row)
                row.addStretch()
                lay.addLayout(row)
            elif kind == "editor":
                # 1.46: the overlay page as an editor (qt_overlay) – tool bar, list, canvas, inspector
                from .qt_overlay import OverlayEditor
                self.editor = OverlayEditor(self, item, page_key)
                lay.addWidget(self.editor, 1)
            elif kind == "split":
                # 1.11.14 (user picked "Vorschau links, Einstellungen rechts"): two columns of items side by side
                # from SPLIT_FROM px on (the overlay page: preview + tools | the tabs), below each other when narrow
                split = SideBySide(SPLIT_FROM, weights=(1, 1))
                split.setObjectName("split")
                for items in item[1:]:
                    w = QWidget()
                    w.setObjectName("page")
                    wl = QVBoxLayout(w)
                    wl.setContentsMargins(0, 0, 0, 0)
                    wl.setSpacing(12)
                    self._items(items, wl, page_key)
                    wl.addStretch()
                    split.add(w)
                lay.addWidget(split)
            else:
                self._add(item, lay)

    def _card_widget(self, item):
        """("card", key, rows) → (card, its head row): a titled card whose title is the "title" control of ``key``
        (shown/hidden with the model's frame)."""
        card = _card()
        cl = QVBoxLayout(card)
        cl.setContentsMargins(*qt_theme.PAD_CARD)
        cl.setSpacing(6)
        head, hrow = _card_head(cl)
        self.controls[item[1]] = ("title", head, None)
        self._group = []
        for row in item[2]:
            self._add(row, cl)
        self._align()
        return card, hrow

    def _place(self, rows, lay, page_key):
        """1.8.90: rows of a tab body – cards standing together go into one draggable column (CardColumn, like on
        the page itself), everything else straight into ``lay``."""
        col = None
        for item in rows:
            if item[0] == "card":
                if col is None:
                    col = self._column(page_key)
                    lay.addWidget(col)
                card, hrow = self._card_widget(item)
                col.add(item[1], card, hrow)
            else:
                col = None
                self._add(item, lay)

    def _blocks(self, rows, lay, page_key):
        """FSC-0128: the groups of a tab ("sub" begins one) side by side where the tab is wide enough."""
        columns = BlockColumns(self.block_columns)
        cuts = [i for i, r in enumerate(rows) if r[0] == "sub" and i]
        if not cuts and len(rows) > 1 and rows[-1][0] == "hint":        # a few settings and what they are about
            cuts = [len(rows) - 1]
        cuts.append(len(rows))
        at = 0
        for end in cuts:
            block = RowBlock()
            self._place(rows[at:end], block.layout(), page_key)
            columns.addWidget(block)
            at = end
        lay.addLayout(columns)

    def _panel(self, rows):
        card = _card()
        cl = QVBoxLayout(card)
        cl.setContentsMargins(*qt_theme.PAD_CARD)
        self._group = []
        for row in rows:
            self._add(row, cl)
        self._align()
        return card

    def _align(self):
        """1.8.8: in one card / tab the controls after a row's label start at the same x and choice boxes there
        are equally wide (they were ragged: 'Preset' 140 px next to 'Map style' 300 px, each at its own x)."""
        group, self._group = getattr(self, "_group", []), []
        if len(group) > 1:
            if not hasattr(self, "_groups"):
                self._groups = {}
            self._groups[id(group)] = [group, None]       # aligned once the texts are in (show_states)

    def _align_group(self, entry):
        group, done = entry
        key = (qt_theme.current_zoom(),          # 1.55.7: measured again after a zoom change while running
               tuple((lbl.text(), w.count() if isinstance(w, QComboBox) else 0) for lbl, w in group))
        if key == done:
            return
        entry[1] = key
        labels = [lbl for lbl, _w in group]
        if len(labels) > 1:
            width = min(self.__dict__.get("align_label_max", ALIGN_LABEL_MAX), max(_one_line_width(lbl) for lbl in labels))
            for lbl in labels:
                lbl.setMinimumWidth(width)
        combos = [w for _l, w in group if isinstance(w, QComboBox)]
        if len(combos) > 1:
            width = min(self.__dict__.get("align_combo_max", ALIGN_COMBO_MAX), max(c.sizeHint().width() for c in combos))
            for c in combos:
                c.setMinimumWidth(width)

    def _add(self, item, lay):
        note, self._note = self.__dict__.get("_note"), None       # 1.55.7: a fixed text right above (setup)
        kind = item[0]
        if kind == "row":
            kids = item[1]
            if any(c[0] in ("hint", "slider") for c in kids):    # text that wraps beside controls: a plain row
                row = QHBoxLayout()
                row.setSpacing(8)
                for c in kids:
                    self._add(c, row)
            elif (self._page_key in SWITCH_PAGES and len(kids) == 3 and kids[0][0] == "label"
                  and kids[1][0] == "combo" and kids[2][0] == "stretch"):
                row = FlowRow()                       # 1.57.89: a row of the settings – name left, choice right;
                row.right = 1                         # 1.57.200: the choice below the name where both do not fit
                self._add(kids[0], row)
                self._add(kids[1], row)
            else:                                     # controls only: they wrap when the window is narrow
                row = FlowRow()
                cut = next((i for i, c in enumerate(kids) if c[0] == "stretch"), len(kids))
                row.right = len([c for c in kids[cut:] if c[0] != "stretch"])
                for c in kids:
                    if c[0] != "stretch":
                        self._add(c, row)
            parts = [c for c in kids if c[0] != "stretch"]
            _link_names(self.controls, [c[1] for c in parts if len(c) > 1])
            if note and parts and parts[0][0] in NAMED_BY_LABEL:   # "Sprache dieses Programms:" + its choice
                self.controls[parts[0][1]][1].setAccessibleName(_accessible(note))
            if len(parts) >= 2 and parts[0][0] == "label" and hasattr(self, "_group"):
                self._group.append((self.controls[parts[0][1]][1], self.controls[parts[1][1]][1]))
            lay.addLayout(row)
            return
        if kind == "grid":                          # ("grid", columns, rows): the rows side by side (hotkeys)
            fewer = _CellGrid(item[1]) if item[3:] else None     # FSC-0061: "fewer" columns in a narrow window
            g = QGridLayout()
            g.setHorizontalSpacing(24)
            g.setVerticalSpacing(6)
            cols = item[1]
            per = -(-len(item[2]) // cols)            # down the first column, then the next
            for i, c in enumerate(item[2]):
                box = _GridCell()                     # 1.8.8: GRID_CELL_W wide at most – a hotkey stays by its name
                cell = QVBoxLayout(box)
                cell.setContentsMargins(0, 0, 0, 0)
                self._add(c, cell)
                if fewer is not None:
                    fewer.cells.append(box)
                else:
                    g.addWidget(box, i % per, i // per)
            if fewer is not None:
                fewer.arrange(None)
                lay.addWidget(fewer)
                return
            g.setColumnStretch(cols, 1)               # the free room goes to the right, not between name and key
            lay.addLayout(g)
            return
        if kind == "stretch":
            lay.addStretch()
            return
        if kind == "sub":                           # a small heading inside a card (1.66.3: groups of tick boxes)
            lay.addWidget(_label(_(item[1]), "sub"))
            return
        if kind == "indent":                        # 1.29.1: options that only count with the one above them
            box = QWidget()
            box.setProperty("class", "indent")
            il = QVBoxLayout(box)
            il.setContentsMargins(INDENT_W, 0, 0, 0)
            il.setSpacing(6)
            for c in item[1]:
                self._add(c, il)
            lay.addWidget(box)
            return
        if kind == "ways":                          # FSC-0094: lines that lead to where something is set up (last page of the setup)
            from .qt_rows import column
            box = QWidget()
            column(box, *(self._way(sign, _(name), _(what), buttons) for sign, name, what, buttons in item[1]))
            lay.addWidget(box)
            return
        if kind == "scope":                         # FSC-0081: ("scope", minimal, items) – there with this scope only
            box = QWidget()
            inner = QVBoxLayout(box)
            inner.setContentsMargins(0, 0, 0, 0)
            inner.setSpacing(lay.spacing())
            for c in item[2]:
                self._add(c, inner)
            lay.addWidget(box)
            self.__dict__.setdefault("scoped", []).append((item[1], box))
            if item[1]:
                box.hide()
            return
        if kind == "choices":                       # FSC-0081: ((key, what it means), …) – one of them, side by side where there is room
            box = ChoiceBox()
            for key, what in item[1]:
                w = ChoiceCard(_(what), key == "st.scope_all")
                w.clicked.connect(lambda _c=False, key=key: self._post("act", (key, True)))
                box.grid.addWidget(w)
                self.controls[key] = ("radio", w, None)
            lay.addWidget(box)
            return
        if kind == "chips":                         # 1.57.187: ("chips", keys) – several choices side by side
            row = FlowRow()
            for key in item[1]:
                w = ChipButton()
                w.clicked.connect(lambda checked, key=key: self._post("act", (key, checked)))
                row.addWidget(w)
                self.controls[key] = ("check", w, None)
            lay.addLayout(row)
            return
        if kind == "note":                          # a fixed text of the page itself (setup assistant)
            lay.addWidget(_label(_(item[1]), wrap=True))
            self._note = _(item[1])
            return
        w, extra = make_control(kind, item[1], self._post, switch=self._page_key in SWITCH_PAGES)
        if isinstance(lay, FlowRow):
            lay.addWidget(w)
        else:
            lay.addWidget(w, 1 if kind == "hint" and isinstance(lay, QHBoxLayout) else 0)  # text beside: takes the room
        self.controls[item[1]] = (kind, w, extra)
        if kind == "slider" and hasattr(self, "_group"):   # 1.8.8: its name lines up with the row labels
            self._group.append((extra[0], extra[1]))

    def _way(self, sign, name, what, buttons):
        from .qt_rows import Row
        row = Row(name, what, icon=sign, bare=True)
        for key, words, tip in buttons:
            b = QPushButton(_(words))
            b.setProperty("class", "quiet")
            b.setFocusPolicy(Qt.TabFocus)
            b.setToolTip(_(tip))
            b.setAccessibleName(f"{name}: {_(words)}")
            b.clicked.connect(lambda _c=False, key=key: self._post("setup_go", key))
            row.ctl.add(b)
            self.__dict__.setdefault("ways", {})[key] = b
        return row

    def show_states(self, states):
        if self.areas is not None:
            self.areas.show_states(states)
            return
        for key, (kind, w, extra) in self.controls.items():
            st = states.get(key)
            if st is not None:
                show_control(kind, w, extra, st)
        for entry in getattr(self, "_groups", {}).values():   # 1.8.8: after the texts are in
            self._align_group(entry)
        editor = self.__dict__.get("editor")
        if editor is not None:                                # 1.46: the overlay editor's own parts
            editor.show_states(states)


def make_fold(title: str, lay) -> QVBoxLayout:
    """A shut fold in ``lay``: a flat button "› title" and below it a body that it opens and shuts; returns the
    body's layout for the content. 1.29.1 in FormPage, 1.38.13 also for AutoPage (a model label with ``_dbdms_fold``).
    The search finds the content and opens it (qt_window: property "fold_body" + the button's ``_dbdms_fold``)."""
    btn = QPushButton(_(title))
    btn.setObjectName("fold")
    btn.setFlat(True)
    btn.setCursor(Qt.PointingHandCursor)
    body = QWidget()
    body.setProperty("fold_body", True)
    bl = QVBoxLayout(body)
    bl.setContentsMargins(0, 0, 0, 0)
    bl.setSpacing(4)
    body.hide()

    def flip(_checked=False, b=btn, w=body):
        w.setVisible(not w.isVisibleTo(w.parentWidget()))
        set_glyph(b, "chevron_down" if w.isVisibleTo(w.parentWidget()) else "chevron_right")
    set_glyph(btn, "chevron_right")
    btn.clicked.connect(flip)
    btn._dbdms_fold = body
    row = QHBoxLayout()
    row.addWidget(btn)
    row.addStretch(1)
    lay.addLayout(row)
    lay.addWidget(body)
    return bl


class _GridCell(QWidget):
    """A cell of a FormPage grid: wants GRID_CELL_W (a wide window does not pull name and key apart), shrinks in a
    narrow one."""

    def __init__(self):
        super().__init__()
        self.setMaximumWidth(GRID_CELL_W)

    def sizeHint(self):
        s = super().sizeHint()
        return QSize(max(s.width(), GRID_CELL_W), s.height())


class _CellGrid(QWidget):
    """FSC-0061: the cells of a FormPage grid marked "fewer", down the first column, then the next: a page too narrow
    for all the columns takes fewer – the last of the five of the game languages was cut off in a small window."""

    GAP = 24

    def __init__(self, columns: int):
        super().__init__()
        self.columns = columns                # at most
        self.cells = []
        self.shown = 0                        # columns now
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(self.GAP)
        self.grid.setVerticalSpacing(6)
        _height_follows_width(self)

    def _need(self, columns: int) -> int:
        """The least width for that many columns; a tick box counts with its text on one line."""
        per = -(-len(self.cells) // columns)
        wide = []
        for box in self.cells:
            item = box.layout().itemAt(0)
            wide.append(max(box.minimumSizeHint().width(), _natural(item) if isinstance(item.widget(), WrapCheck) else 0))
            forget_items(box.layout())
        return sum(max(wide[i:i + per]) for i in range(0, len(wide), per)) + self.GAP * columns

    def minimumSizeHint(self):
        """Only what one column needs: else the page could never get narrow enough for fewer."""
        return QSize(self._need(1), super().minimumSizeHint().height())

    def resizeEvent(self, e):
        self.arrange(self.width())
        super().resizeEvent(e)

    def arrange(self, width):
        """As many columns as fit into ``width`` (None: all of them)."""
        columns = next((n for n in range(self.columns, 1, -1) if width is None or self._need(n) <= width), 1)
        if columns == self.shown:
            return
        for box in self.cells:
            self.grid.removeWidget(box)
        self.grid.setColumnStretch(self.shown, 0)
        self.shown = columns
        per = -(-len(self.cells) // columns)
        for i, box in enumerate(self.cells):
            self.grid.addWidget(box, i % per, i // per)
        self.grid.setColumnStretch(columns, 1)        # the free room goes to the right, not between name and key
        self.updateGeometry()


ALIGN_LABEL_MAX = 220            # 1.8.8: a longer row label does not push the controls of its card further right
ALIGN_COMBO_MAX = 320


def _one_line_width(label) -> int:
    fm = label.fontMetrics()
    return max(fm.horizontalAdvance(t) for t in (label.text() or " ").split("\n")) + 4


GRID_CELL_W = 520                # 1.8.8: a cell of a FormPage grid (hotkeys: name … key) is not wider
HOST_BESIDE_FROM = 1000          # 1.8.8: table + clip preview side by side from this page width

BESIDE_MAX = 920                  # 1.55: width of the second column of a "beside" box at most (the calculator's
                                  # breakdown shows all its columns at this width)
FLOW_KINDS = ("button", "combo", "check", "radio", "label", "entry", "value", "big", "image", "hotkey")   # rows of these may wrap


def _grows(node) -> bool:
    """A table, chart or the log below this node: it may take the free height of the page."""
    return (node.get("kind") in ("table", "chart", "log") and not node.get("fit")) or \
        (node.get("kind") == "host" and bool(node.get("grow"))) or (node.get("board") or ("",))[0] in ("plan", "desk") or \
        any(_grows(c) for c in node.get("children", ()))


def _tall(node) -> bool:
    return bool(node.get("grow_row")) or any(_tall(c) for c in node.get("children", ()))


def _fills(node) -> bool:
    """A notebook below this node fills the page (packed with expand): the page does not scroll as a whole."""
    return (node.get("kind") == "tabs" and bool(node.get("fill"))) or any(_fills(c) for c in node.get("children", ()))


class AutoPage(QWidget, _Arranged):
    """A page built from the structure of a tab of the UI model (app_qt.ui_layout): frames → cards/rows,
    notebooks → tabs, tables, charts and controls like FormPage (Statistik, Server, Erkennung, Log, dialogs)."""

    def __init__(self, post, title, node, page_key=""):
        super().__init__()
        self._post = post
        self._page_key = page_key
        self.controls = {}                 # key -> (kind, widget, extra)
        self._tabs = []                    # (key, QTabWidget, [keys of each page], [widget of each page])
        self._tabsets = []
        self._all = []
        self._low = False
        self.columns = []
        fill = _fills(node) if node else False
        page, lay = _scroll_page(title, scroll=not fill or _tall(node), page_key=page_key, controls=self._title_controls(node))
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(page)
        if node:
            self._build(node, lay, self._all, top=True)
        if not fill:
            lay.addStretch()

    def _title_controls(self, node):
        """FSC-0125: the row of the page that belongs beside its title (ui: ``_dbdms_titlerow``), taken out of the page."""
        kids = node.get("children", []) if node else []
        n = next((c for c in kids if c.get("titlerow")), None)
        if n is None:
            return None
        kids.remove(n)
        lay = QVBoxLayout()
        self._build(n, lay, self._all)
        w = lay.itemAt(0).widget()
        lay.removeWidget(w)
        forget_items(lay)
        return w

    def _build(self, n, lay, keys, top=False, column=None):
        kind, key = n["kind"], n["key"]
        if n.get("board"):                             # FSC-0113: the pages "1v1" and "Timer"
            from . import qt_boards
            lay.addWidget(qt_boards.Builder(self, keys).make(n), 0 if n["board"][0] == "panel" else 1)      # a panel: as high as it needs
            return
        keys.append(key)
        if kind in ("box", "card"):
            holder = _card() if kind == "card" or n.get("bar") else QWidget()
            v = QVBoxLayout(holder)
            v.setContentsMargins(*((14, 12, 14, 12) if kind == "card" else (12, 8, 8, 8) if n.get("bar") else (0, 0, 0, 0)))
            v.setSpacing(6)
            if kind == "card":
                head, hrow = _card_head(v)
                self.controls[key + "#title"] = ("title", head, None)
            kids = n.get("children", [])
            if n.get("head"):                         # FSC-0116: the filters, the links and the way back (statistics)
                rows = HeadRows(spacing=8)
                for c in kids:
                    self._build(c, rows, keys)
                v.addLayout(rows)
                lay.addWidget(holder, 0)
                self.controls[key] = (kind, holder, None)
                return
            if n.get("grid"):                         # e.g. the game languages
                g = QGridLayout()
                g.setHorizontalSpacing(14)
                wide = set()
                for c in kids:
                    cell = QVBoxLayout()
                    self._build(c, cell, keys)
                    r, col = c.get("cell", (0, 0))
                    g.addLayout(cell, r, col, 1, int(c.get("span", 1)))
                    if c.get("wide"):                  # 1.8.8: an entry/choice stretched to the right edge
                        wide.add(col)
                        for i in range(cell.count()):
                            w = cell.itemAt(i).widget()
                            if w is not None:
                                w.setSizePolicy(QSizePolicy.Expanding, w.sizePolicy().verticalPolicy())
                                cell.setAlignment(w, Qt.Alignment())     # a choice box sits left otherwise
                        forget_items(cell)
                _link_names(self.controls, [c["key"] for c in sorted(kids, key=lambda c: tuple(c.get("cell", (0, 0))))])
                for col in wide:
                    g.setColumnStretch(col, 1)
                if not wide:
                    g.setColumnStretch(g.columnCount(), 1)
                v.addLayout(g)
                if column is not None:
                    column[0].add(column[1], holder, hrow)
                else:
                    lay.addWidget(holder, *(() if isinstance(lay, FlowRow) else (1 if top and _grows(n) else 0,)))
                self.controls[key] = (kind, holder, None)
                return
            if n.get("beside"):
                # 1.55 (user: the result beside the choices): two columns of cards side by side from this page
                # width on (times the text zoom – the choices grow with it), below each other on a narrower page
                # the first column as wide as its rows are in one line, the second takes the rest up to
                # BESIDE_MAX; what is left after that goes to the first (its choices grow, FlowRow)
                sb = SideBySide(weights=(0, 1))
                sb.setObjectName("beside")
                for c in kids:
                    wrap = QWidget()
                    wl = QVBoxLayout(wrap)
                    wl.setContentsMargins(0, 0, 0, 0)
                    self._build(c, wl, keys, top=True)
                    wl.addStretch()
                    sb.add(wrap)
                on_zoom(sb, lambda z, sb=sb, at=n["beside"]: sb.set_limits(round(at * z), round(BESIDE_MAX * z)))
                v.addWidget(sb)
                lay.addWidget(holder, 0)
                self.controls[key] = (kind, holder, None)
                return
            if n.get("player"):
                # FSC-0080: tiles and the player of the marked one: beside them where the window has room (FSC-0111), else above. Without
                # a player the tiles have the whole width
                from .qt_recpage import PlayerSplit
                sb = PlayerSplit()
                for c in kids:
                    hw, _x = make_control("host", c["key"], self._post)
                    self.controls[c["key"]] = ("host", hw, None)
                    keys.append(c["key"])
                    sb.add(hw)
                v.addWidget(sb, 1)
                lay.addWidget(holder, 1 if top and (_grows(n) or n.get("grow_row")) else 0)
                self.controls[key] = (kind, holder, None)
                return
            if n.get("row") and any(c["kind"] == "host" for c in kids):
                # 1.8.8: a table with a host beside it (recordings + clip preview): side by side on a wide page,
                # below each other on a narrow one; the host is hidden until the App fills it
                sb = SideBySide(HOST_BESIDE_FROM)
                for c in kids:
                    if c["kind"] == "host":
                        hw, _x = make_control("host", c["key"], self._post)
                        self.controls[c["key"]] = ("host", hw, None)
                        keys.append(c["key"])
                        sb.add(hw)
                        continue
                    wrap = QWidget()
                    wl = QVBoxLayout(wrap)
                    wl.setContentsMargins(0, 0, 0, 0)
                    self._build(c, wl, keys, top=True)
                    sb.add(wrap)
                v.addWidget(sb, 1)
                lay.addWidget(holder, 1 if top else 0)
                self.controls[key] = (kind, holder, None)
                return
            first = [c for c in kids if c.get("side") != "right"]
            last = list(reversed([c for c in kids if c.get("side") == "right"]))
            if n.get("steady"):                       # FSC-0111: one line whatever is said in it
                from .qt_recpage import StatusRow
                row = StatusRow()
                words = [c for c in kids if c["kind"] != "button"]
                order = words + [c for c in reversed(kids) if c not in words]       # packed to the right one after the other
                for c in order:
                    self._build(c, row.box, keys)
                row.take([(self.controls[c["key"]][1], c) for c in order])
                v.addWidget(row)
                lay.addWidget(holder)
                self.controls[key] = (kind, holder, None)
                return
            flow = n.get("row") and (n.get("wrap") or all(c["kind"] in FLOW_KINDS for c in kids))   # controls: they wrap
            inner = (FlowRow() if flow else QHBoxLayout()) if n.get("row") else v
            if inner is not v:
                inner.setSpacing(8)
                v.addLayout(inner)
                if flow:
                    inner.right = len(last)
            arrange = bool(self._page_key) and top and kind == "box" and inner is v and not _grows(n)  # own order
            col, run = None, 0
            for c in first:
                if arrange and c["kind"] == "card":
                    if col is None:
                        col, run = self._column(self._page_key), 0
                        v.addWidget(col)
                    self._build(c, v, keys, column=(col, f"#{run}"))
                    run += 1
                    continue
                col = None
                self._build(c, inner, keys, top=top and inner is v)    # a table further down still gets the height
            if n.get("row") and not flow:
                inner.addStretch()
            for c in last:
                self._build(c, inner, keys, top=top and inner is v)
            if n.get("row"):
                _link_names(self.controls, [c["key"] for c in first + last])
            if inner is v and top and _grows(n):
                v.addStretch()     # 1.11.14: the growing child hidden (empty statistics) – the rest stays on top
            if n.get("corner"):                        # FSC-0111: right of the tabs' names while its tab is open
                self._corner = holder
            elif column is not None:
                column[0].add(column[1], holder, hrow)
            else:
                lay.addWidget(holder, *(() if isinstance(lay, FlowRow) else (1 if top and _grows(n) else 0,)))
            self.controls[key] = (kind, holder, None)
            return
        if kind == "tabs":
            tw = QTabWidget()
            if n.get("segments"):                      # 1.11.14: groups as a segment switch (statistics)
                tw.setObjectName("segments")
                tw.tabBar().setObjectName("segbar")
                tw.tabBar().setDrawBase(False)
            if n.get("nobar"):                         # 1.57.99 (draft H): the statistics without tab rows – the
                tw.tabBar().hide()                     # App switches the pages ("Details", "‹ Übersicht")
                tw.setDocumentMode(True)
            fill = bool(n.get("fill"))
            tall = fill and _tall(n)                   # FSC-0111: in a small window the page scrolls, not the tab in it
            pages = []
            ids = {}                                   # model tab index (str) -> the tab's widget
            corners = {}
            for j, c in enumerate(n.get("children", [])):
                pw = QWidget()
                pl = QVBoxLayout(pw)
                pl.setContentsMargins(*((0, 0, 0, 0) if n.get("segments") else (8, 8, 8, 8)))   # segments: no frame
                ks = []
                self._corner = None
                self._build(c, pl, ks, top=fill)       # filling tabs: a table takes the height of its page
                if not _tall(c):
                    pl.addStretch()
                if fill:                               # each page scrolls on its own, the filters stay on top
                    pw.setObjectName("page")
                    if tall:
                        from .qt_recpage import TabArea
                    sa = TabArea() if tall else QScrollArea()
                    sa.setWidgetResizable(True)
                    sa.setFrameShape(QFrame.NoFrame)
                    if tall:
                        sa.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)       # it is as high as what it holds
                    else:
                        steady_scroll(sa)
                    sa.setWidget(pw)
                    tw.addTab(sa, "")
                    ids[str(j)] = sa
                else:
                    tw.addTab(pw, "")
                    ids[str(j)] = pw
                # 1.8.82: every tab is a search hit by its name (like the hand-made pages' tabs) – the statistics'
                # groups and parts; going there opens the tab, the App's model follows through currentChanged
                self.controls[f"{key}#tab{j}"] = ("tab", tw, ids[str(j)])
                if self._corner is not None:
                    corners[ids[str(j)]] = self._corner
                pages.append(ks)
                keys.extend(ks)
            if corners:
                from .qt_recpage import TabCorners
                tw._dbdms_corners = TabCorners(tw, corners)
            if tall:
                areas = [sa for sa in ids.values()]
                tw.currentChanged.connect(lambda _i, areas=areas: [sa.follow() for sa in areas])
            by_widget = {w: int(i) for i, w in ids.items()}
            tw.currentChanged.connect(lambda i, k=key, t=tw, b=by_widget: self._post("act", (k, b.get(t.widget(i), i))))
            self._movable(key, tw, ids, self._page_key)
            lay.addWidget(tw, 1 if fill else 0)
            self._tabs.append((key, tw, pages, [ids[str(j)] for j in range(len(pages))]))
            self.controls[key] = ("tabs", tw, None)
            return
        if n.get("fold") and not isinstance(lay, (QHBoxLayout, FlowRow)):
            lay = make_fold(n["fold"], lay)               # 1.38.13: a long explanation shut behind "Erklärung"
        w, extra = make_control(kind, key, self._post, slot=n.get("slot") if kind == "combo" else None,
                                switch="left" if n.get("switch") else False)
        if kind == "image" and n.get("px"):               # 1.57.128: a small symbol in a row (the timers' perks)
            w.setMinimumSize(0, 0)
            w._px = int(n["px"])
            on_zoom(w, lambda z, w=w, px=n["px"]: w.setFixedSize(round(px * z), round(px * z)))
        if kind == "combo" and n.get("px"):               # 1.51: as wide as the model says, whatever its longest
            w.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)   # entry (the list shows all of it:
            w.view().setTextElideMode(Qt.ElideNone)                                  # view at its own width)
            on_zoom(w, lambda z, w=w, px=n["px"], top=n.get("px_max", 0): _combo_px(w, z, px, top))
        if n.get("short"):                                # FSC-0111: one line that ends in „…“
            from .editorparts import ShortLine
            w.deleteLater()
            cls, w = w.property("class"), ShortLine()
            w.setProperty("class", cls)
        if kind == "label" and n.get("px"):               # 1.52: names of one width – the choices beside them line up
            on_zoom(w, lambda z, w=w, px=n["px"]: w.setFixedWidth(round(px * z)))     # 1.55.7: and with the zoom
        if n.get("name"):                                 # 1.55.7: a choice without a label is named by the model
            w.setAccessibleName(n["name"])
            w._dbdms_fixed = True
        if n.get("note"):                                 # 1.23: a warning line of the model ("Note.TLabel")
            w.setProperty("class", "note")
        if kind == "table" and n.get("fit"):
            w.fit_rows()
        grow = kind in ("table", "chart", "log") or (kind == "hint" and isinstance(lay, QHBoxLayout)) or \
            (kind == "host" and bool(n.get("grow")))
        if isinstance(lay, FlowRow):
            lay.addWidget(w)
        elif kind in ("button", "combo") and not isinstance(lay, QHBoxLayout):
            lay.addWidget(w, 0, Qt.AlignLeft)             # a button on a line of its own keeps its size
        else:
            lay.addWidget(w, 1 if grow else 0)
        self.controls[key] = (kind, w, extra)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        low = self.height() < Table.LOW_H
        if low != self._low:                           # FSC-0116: the window's height, never what the page holds
            self._low = low
            for kind, w, _extra in self.controls.values():
                if kind == "table":
                    w.set_low(low)

    def visible_keys(self) -> set:
        """Keys to read now: everything except the pages of tabs that are not on display. 1.8.70: by the page's
        widget – after a tab was dragged (tab_order) the position in the row is not the model's index; comparing them
        left the tab on display out, its content came only with the next page switch."""
        hidden = set()
        for _key, tw, pages, widgets in self._tabs:
            shown = tw.currentWidget()
            for ks, w in zip(pages, widgets):
                if w is not shown:
                    hidden.update(ks)
        return set(self._all) - hidden

    def show_states(self, states):
        for key, (kind, w, extra) in self.controls.items():
            if kind == "tabs":
                st = states.get(key)
                if st:
                    tw = w
                    ids = next((i for tid, t, i in self._tabsets if t is tw), {})
                    order = self._tab_ids(tw, ids)                   # 1.7.6: model index per shown position
                    texts = [t.replace("&", "&&") for t in st.get("tabs", [])]   # 1.8.76: "&" is no mnemonic
                    for qi in range(tw.count()):
                        mi = int(order[qi]) if qi < len(order) and order[qi] is not None else qi
                        if mi < len(texts) and tw.tabText(qi) != texts[mi]:
                            tw.setTabText(qi, texts[mi])
                    want = str(st.get("index", 0))
                    qi = order.index(want) if want in order else st.get("index", 0)
                    if tw.currentIndex() != qi:
                        tw.blockSignals(True)
                        tw.setCurrentIndex(qi)
                        tw.blockSignals(False)
                    if "visible" in st and tw.isHidden() == bool(st["visible"]):    # 1.11.14: hidden notebooks
                        tw.setVisible(bool(st["visible"]))
                continue
            if key.endswith("#title"):
                st = states.get(key[:-6])
                if st is not None:
                    show_control("title", w, extra, st)
                continue
            st = states.get(key)
            if st is not None:
                show_control(kind, w, extra, st)


class DialogWindow(QDialog):
    """A dialog of the UI model (Zuordnen, Kartenbild hinzufügen): built like AutoPage, not modal; closing it
    (X, Esc) destroys the model's dialog too."""

    def __init__(self, parent, post, key, title, node):
        super().__init__(parent)
        self._post, self._key = post, key
        self.closing_from_app = False
        self.setWindowTitle(title)
        self.setModal(False)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.page = AutoPage(post, title, node)
        lay.addWidget(self.page)
        # 1.8.8: as tall as its content (the "Zuordnen" dialog was mostly empty at a fixed 560 px); 1.8.91: the content's
        # own size up to the screen (the export dialog is 750 px tall – capped at 560 it needed a scrollbar), wider too
        self._fit()
        QTimer.singleShot(0, self, self._fit)     # once laid out (wrapped labels report their real height then)

    def _fit(self):
        """Size the window to its content, up to the screen; it only grows (the content scrolls anyway)."""
        area = self.page.findChild(QScrollArea)
        body = area.widget() if area is not None and area.widget() is not None else self.page
        lay = body.layout()
        hint = lay.sizeHint() if lay is not None else body.sizeHint()
        screen = QGuiApplication.primaryScreen()
        avail = screen.availableGeometry() if screen is not None else None
        max_w, max_h = (avail.width() - 80, avail.height() - 80) if avail is not None else (1000, 900)
        w = max(self.width(), 640, min(max_w, hint.width() + 48))
        h = max(self.height() if self.isVisible() else 0, 220, min(max_h, hint.height() + 72))
        if (w, h) != (self.width(), self.height()):
            self.resize(w, h)

    def done(self, r):                            # Esc / X: the model's dialog goes too
        if not self.closing_from_app:
            self._post("dlg_close", self._key)
        super().done(r)


class MessageBox(QDialog):
    """1.8.44: a note, an error or an OK/Cancel question (App._ask/_inform) as a small window of its own that has
    to be answered (user: instead of the bar at the top of the window). Application-modal, but opened with show(),
    never exec(): no second message loop, the timers keep running. OK -> post("answer", True); Cancel, Esc and X
    -> post("answer", False) (a note has nothing to run, so that is its OK too)."""

    WIDTH = 460

    def __init__(self, parent, post):
        super().__init__(parent)
        self._post = post
        self._open = False                        # shown and not answered yet
        self.setObjectName("message")
        self.setWindowTitle("Fog Scout")
        self.setWindowModality(Qt.ApplicationModal)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 18, 22, 16)
        lay.setSpacing(10)
        self.heading = _label(cls="big", wrap=True)
        self.heading.setTextFormat(Qt.PlainText)
        self.text = _label(wrap=True)
        self.text.setTextFormat(Qt.PlainText)
        self.text.setTextInteractionFlags(Qt.TextSelectableByMouse)      # an error can be copied
        lay.addWidget(self.heading)
        lay.addWidget(self.text)
        row = QHBoxLayout()
        row.addStretch(1)
        self.ok = QPushButton(_("OK"))
        self.ok.setObjectName("primary")
        self.ok.setDefault(True)
        self.ok.clicked.connect(lambda: self._answer(True))
        self.cancel = QPushButton(_("Abbrechen"))
        self.cancel.clicked.connect(lambda: self._answer(False))
        row.addWidget(self.ok)
        row.addWidget(self.cancel)
        lay.addSpacing(6)
        lay.addLayout(row)
        self.setFixedWidth(self.WIDTH)

    def ask(self, title: str, text: str, ask: bool, activate: bool = True, ok_text: str | None = None,
            danger: bool = False, cancel_text: str | None = None, unasked: bool = False):
        """Show it; ``activate`` False = without taking the focus (DBD in front). 1.23 (audit, prompt.md): the
        button says what it does (``ok_text``), and a question that deletes or replaces data (``danger``) has a red
        button and Cancel as its default – Enter and the focus keep the data. 1.57.181: Cancel is the default of an
        ``unasked`` question as well – Enter meant for something else must not start an update."""
        self.heading.setText(title)
        self.text.setText(text)
        self.cancel.setText(cancel_text or _("Abbrechen"))
        self.cancel.setVisible(ask)
        risky = bool(danger and ask)
        self.ok.setText(ok_text or _("OK"))
        name = "danger" if risky else "primary"
        if self.ok.objectName() != name:
            self.ok.setObjectName(name)
            self.ok.style().unpolish(self.ok)
            self.ok.style().polish(self.ok)
        careful = risky or bool(unasked and ask)
        self.ok.setDefault(not careful)
        self.cancel.setDefault(careful)
        # 1.23.1 (CI Windows): unactivated (DBD in front) the focus may stay on the red button – a focused
        # autoDefault button takes Enter; without autoDefault Enter goes to the default, Cancel
        self.ok.setAutoDefault(not careful)
        self._open = True
        self.setAttribute(Qt.WA_ShowWithoutActivating, not activate)
        self.setFixedWidth(self.WIDTH)
        self.adjustSize()
        # 1.29 (offscreen screenshot of the quality steps): adjustSize took the wrapped text's height for a wider
        # line than WIDTH leaves it – the last line of a long text was cut off; the layout's height for the width
        lay = self.layout()
        lay.activate()
        width, high = self.WIDTH, lay.totalHeightForWidth(self.WIDTH)
        room = self.screen().availableGeometry()
        while high > room.height() - 40 and width + 120 <= room.width():      # FSC-0099: a long note in large text on a small screen –
            width += 120                                                      # wider, so that its buttons are there
            high = lay.totalHeightForWidth(width)
        if width > self.WIDTH:
            self.setFixedWidth(width)
            self.resize(width, high)
        else:
            self.resize(width, max(self.height(), high))
        self.show()
        self.raise_()
        if careful:
            # 1.57.181 (CI Windows): in a window that is not active setFocus() alone left the focus on this button
            # from the last question – Space would have pressed it
            self.ok.clearFocus()
        (self.cancel if careful else self.ok).setFocus()   # 1.23.1: also unactivated – Enter later = this button
        if activate:
            self.activateWindow()

    def withdraw(self):
        """The program took the question back: closed without an answer."""
        self._open = False
        self.hide()

    def _answer(self, ok: bool):
        if self._open:
            self._open = False
            self._post("answer", ok)
        self.hide()

    def done(self, r):                            # Esc / X
        if self._open:
            self._open = False
            self._post("answer", False)
        super().done(r)


SETUP_OPTIONAL = ("Weiteres einrichten",)   # what one can leave out
SETUP_TITLES = {"Umfang": N_("Wie viel soll Fog Scout zeigen?")}      # a title of its own above the step
SETUP_MINIMAL = {"Start und Meldungen": N_("Programmstart"), "Weiteres einrichten": ""}      # FSC-0081: with "Minimal"; "" = not there
SETUP_SIDE_W = 190                # px (logical) of the step list beside the assistant, at least (its longest name)


class StepRow(QPushButton):
    """1.57.98 (user chose "B"): one step in the list beside the assistant – a ring (open), an accent ring (here)
    or a green dot with a tick (seen), then the step's name; optional steps a little smaller and dimmer."""

    def __init__(self, text: str, optional: bool):
        super().__init__(text)
        self.setObjectName("setupstep")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.optional = optional
        self.done = False
        self.setProperty("optional", "true" if optional else "false")

    def set_done(self, done: bool):
        if done != self.done:
            self.done = done
            self.update()

    def _bold(self) -> QFont:
        f = QFont(self.font())
        f.setBold(True)
        return f

    def sizeHint(self):
        # FSC-0061: as wide as the name in bold (the step on display) – the list then takes the width it needs and
        # keeps it from step to step; the name ended in "…" with large text
        wide = max(self.fontMetrics().horizontalAdvance(self.text()), QFontMetrics(self._bold()).horizontalAdvance(self.text()))
        return QSize(wide + 37, max(28, self.fontMetrics().height() + 12))

    def paintEvent(self, _event):
        c = qt_theme.colours(qt_theme.current_dark())
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect()
        if self.isChecked():
            p.fillRect(r, QColor(c["hover"]))
            p.fillRect(QRectF(0, 0, 3, r.height()), QColor(c["accent"]))
        elif self.underMouse():
            p.fillRect(r, QColor(c["hover"]))
        d = 12.0
        box = QRectF(12, (r.height() - d) / 2, d, d)
        if self.done and not self.isChecked():
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(c["ok"]))
            p.drawEllipse(box)
            pen = QPen(QColor(c["bg"]), 1.6)
            pen.setCapStyle(Qt.RoundCap)
            p.setPen(pen)
            x, y = box.left(), box.top()
            p.drawPolyline([QPointF(x + 3.2, y + 6.3), QPointF(x + 5.3, y + 8.4), QPointF(x + 9, y + 4)])
        else:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(c["accent"] if self.isChecked() else c["dim"]), 2 if self.isChecked() else 1.2))
            p.drawEllipse(box.adjusted(1, 1, -1, -1))
        p.setFont(self._bold() if self.isChecked() else self.font())
        p.setPen(QColor(c["fg"] if self.isChecked() or not self.optional else c["dim"]))
        p.drawText(QRectF(32, 0, r.width() - 36, r.height()), Qt.AlignVCenter | Qt.AlignLeft | Qt.TextSingleLine,
                   p.fontMetrics().elidedText(self.text(), Qt.ElideRight, r.width() - 36))
        p.end()


class ChoiceScene(QWidget):
    """What a choice shows in the game, without words: the map, a real one (show_map), its name and the time – ``more``: and what else
    there is. Dark in every look, as the game is: the names in the maps are white. Where the cards stand below each other (ChoiceBox)
    it is not there: both choices are seen at once."""
    W, H = 320, 144                                  # its units

    def __init__(self, more: bool):
        super().__init__()
        self.more, self.pic, self._pm = more, None, None
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return round(w * self.H / self.W)

    def sizeHint(self):
        return QSize(0, 0)

    def paintEvent(self, _e):
        c, s = qt_theme.colours(True), self.width() / self.W
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["bg"]))
        p.drawRoundedRect(self.rect(), qt_theme.RADIUS["m"], qt_theme.RADIUS["m"])
        p.scale(s, s)

        def bar(x, y, w, h=4.0, alpha=.55):
            q = QColor(c["dim"])
            q.setAlphaF(alpha)
            p.setPen(Qt.NoPen)
            p.setBrush(q)
            p.drawRoundedRect(QRectF(x, y, w, h), min(h / 2, 2), min(h / 2, 2))
        side = 84.0
        box = QRectF(14, 14, side, side)
        if self.pic is None:
            bar(box.x(), box.y(), side, side, .18)
        else:
            if self._pm is None or self._pm.height() != round(side * s * self.devicePixelRatioF()):
                self._pm = pixmap_from_pil(self.pic, round(side * s), self.devicePixelRatioF())
            w = side * self._pm.width() / max(1, self._pm.height())
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            p.drawPixmap(QRectF(14, 14, w, side), self._pm, QRectF(self._pm.rect()))
        bar(14, 106, 58, 5)                                         # its name, the time
        bar(14, 117, 30, 4, .35)
        if self.more:
            for i, w in enumerate((46, 38, 42)):                    # the system values
                bar(262 - w + 44, 16 + i * 9, w, 4, .4)
            pen = QPen(QColor(c["dim"]), 2.4)
            pen.setCapStyle(Qt.RoundCap)
            for i, part in enumerate((.8, .55, .3)):                # the timers
                p.setBrush(Qt.NoBrush)
                p.setPen(pen)
                p.drawArc(QRectF(276, 54 + i * 24, 15, 15), 90 * 16, -round(360 * 16 * part))
                bar(246, 59 + i * 24, 22, 4, .4)
            for i, h in enumerate((9, 15, 11, 20, 14, 24, 18)):      # the statistics
                bar(122 + i * 12, 130 - h, 7, h, .4)
            p.setPen(Qt.NoPen)                                      # a recording
            p.setBrush(QColor(c["err"]))
            p.drawEllipse(QRectF(122, 16, 7, 7))
            bar(134, 17.5, 26, 4, .4)
        p.end()


class ChoiceBox(QWidget):
    """The cards, side by side where there is room."""

    def __init__(self):
        super().__init__()
        from .qt_layouts import TileGrid
        self.grid = TileGrid(self, min_width=250, columns=2, spacing=12)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        beside = self.grid.cols_for(self.width()) > 1
        for s in self.findChildren(ChoiceScene):
            s.setVisible(beside)


class ChoiceCard(QPushButton):
    """FSC-0081: one of a few large choices – a picture, a ring, its name (the model's, like a round button) and what it means."""

    def __init__(self, what: str, more: bool = False):
        super().__init__()
        self.setObjectName("choicecard")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleDescription(what)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)      # as tall as its words
        lay = QVBoxLayout(self)
        self.scene, self.words = ChoiceScene(more), QVBoxLayout()
        self.name, self.what = _label(cls="title", wrap=True), _label(what, "dim", wrap=True)
        for w in (self.name, self.what):
            w.setAttribute(Qt.WA_TransparentForMouseEvents)
            self.words.addWidget(w)
        self.words.setSpacing(4)
        lay.setSpacing(0)
        lay.addWidget(self.scene)
        lay.addLayout(self.words)
        lay.addStretch(1)
        on_zoom(self, self._zoomed)

    def _zoomed(self, z):
        m = round(10 * z)
        self.layout().setContentsMargins(m, m, m, m)
        self.words.setContentsMargins(round(34 * z), round(10 * z), round(8 * z), round(6 * z))

    def nextCheckState(self):
        self.setChecked(True)                     # a click on the chosen one does not take it back

    def text(self):
        return self.name.text()

    def setText(self, text):
        self.name.setText(text)
        self.setAccessibleName(text)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self.layout().heightForWidth(w)

    def sizeHint(self):
        return self.layout().sizeHint()

    def minimumSizeHint(self):
        return self.layout().minimumSize()

    def paintEvent(self, e):
        super().paintEvent(e)
        c, z = qt_theme.colours(qt_theme.current_dark()), qt_theme.current_zoom()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        d = 16.0 * z
        ring = QRectF(18 * z, self.name.geometry().y() + (self.name.fontMetrics().height() - d) / 2, d, d)
        p.setPen(QPen(QColor(c["accent"] if self.isChecked() else c["dim"]), 1.6 * z))
        p.drawEllipse(ring.adjusted(1, 1, -1, -1))
        if self.isChecked():
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(c["accent"]))
            p.drawEllipse(ring.adjusted(d * .28, d * .28, -d * .28, -d * .28))
        p.end()


class SetupPage(QWidget):
    """The setup assistant (first start, or "Einrichtung starten" in the settings): SETUP's steps one at a time,
    "Zurück" / "Weiter" / "Fertig" and "Überspringen". Done or skipped: post("setup_done"). 1.57.98 (user chose
    "B"): beside the steps a list of all of them – a click jumps there, a step once seen gets a tick, the optional
    ones stand a little smaller below "Optional", and a bar above shows how many were seen."""

    def __init__(self, post):
        super().__init__()
        self.setObjectName("page")
        self._post = post
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        side = QFrame()
        side.setObjectName("setupside")
        side.setMinimumWidth(SETUP_SIDE_W)
        side.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)      # as wide as the longest line in it
        col = QVBoxLayout(side)
        col.setContentsMargins(0, 18, 0, 12)
        col.setSpacing(2)
        head = _label(_("Einrichtung"), cls="navlab")
        head.setContentsMargins(14, 0, 14, 0)
        col.addWidget(head)
        self.bar = QProgressBar()
        self.bar.setObjectName("setupbar")
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(4)
        self.bar.setRange(0, len(SETUP))
        bar_box = QHBoxLayout()
        bar_box.setContentsMargins(14, 6, 14, 2)
        bar_box.addWidget(self.bar)
        col.addLayout(bar_box)
        self.seen_label = _label(cls="dim")
        self.seen_label.setContentsMargins(14, 0, 14, 8)
        col.addWidget(self.seen_label)
        self.rows, self.optional = [], []
        for i, (title, _items) in enumerate(SETUP):
            optional = title in SETUP_OPTIONAL
            if optional and not self.optional:
                lab = _label(_("Optional"), cls="navlab")
                lab.setContentsMargins(14, 10, 14, 2)
                col.addWidget(lab)
                self.optional.append(lab)
            row = StepRow(_(title), optional)
            row.clicked.connect(lambda _c=False, i=i: self.go(i))
            self.rows.append(row)
            col.addWidget(row)
        col.addStretch(1)
        body.addWidget(side)
        self.steps = QStackedWidget()
        self.pages = [FormPage(post, _(SETUP_TITLES.get(title, title)) if title in SETUP_OPTIONAL or title in SETUP_TITLES
                               else _("Einrichtung: {step}", step=_(title)), items) for title, items in SETUP]
        for page in self.pages:
            page.setMaximumWidth(SETUP_W)               # a wide window: the keys stay next to their names
            self.steps.addWidget(page)
        body.addWidget(self.steps, 1)
        lay.addLayout(body, 1)
        foot = QHBoxLayout()
        foot.setContentsMargins(22, 10, 22, 16)
        self.skip = QPushButton(_("Überspringen"))
        self.skip.clicked.connect(lambda: self._post("setup_done"))
        self.where = _label(cls="dim")
        self.back = QPushButton(_("Zurück"))
        self.back.clicked.connect(lambda: self._step(-1))
        self.next = QPushButton()
        self.next.setObjectName("primary")
        self.next.clicked.connect(self._next)
        foot.addWidget(self.skip)
        foot.addStretch()
        foot.addWidget(self.where)
        foot.addSpacing(12)
        foot.addWidget(self.back)
        foot.addSpacing(8)                                # 1.8.8: the two did touch
        foot.addWidget(self.next)
        lay.addLayout(foot)
        self.seen = set()
        self.scenes = self.findChildren(ChoiceScene)
        self.there = list(range(len(SETUP)))             # the steps the scope in effect has (FSC-0081)
        self.go(0)

    def set_minimal(self, on: bool):
        """FSC-0081: the steps and lines of the scope in effect. The step on display stays – the choice is one of them."""
        self.there = [i for i, (title, _items) in enumerate(SETUP) if not (on and SETUP_MINIMAL.get(title) == "")]
        for i, (title, _items) in enumerate(SETUP):
            name = on and SETUP_MINIMAL.get(title) or title
            self.rows[i].setText(_(name))
            self.rows[i].setVisible(i in self.there)
            self.pages[i].set_minimal(on)
            if name != title or not on and title in SETUP_MINIMAL and title not in SETUP_OPTIONAL:
                self.pages[i].set_title(_("Einrichtung: {step}", step=_(name)))
        for lab in self.optional:
            lab.setVisible(any(i in self.there for i, (title, _items) in enumerate(SETUP) if title in SETUP_OPTIONAL))
        self.seen &= set(self.there)
        self.go(self.steps.currentIndex())

    def restart(self):
        """A new run of the assistant (not a resume): no step seen yet, back at the first."""
        self.seen = set()
        self.go(0)

    def go(self, i: int):
        i = i if i in self.there else self.there[-1]
        at, total = self.there.index(i), len(self.there)
        self.seen.add(i)
        self.steps.setCurrentIndex(i)
        _set(self.where, _("Schritt {n} von {total}", n=at + 1, total=total))
        self.back.setEnabled(at > 0)
        _set(self.next, _("Fertig") if at == total - 1 else _("Weiter"))
        for k, row in enumerate(self.rows):
            row.setChecked(k == i)
            row.set_done(k in self.seen)
        self.bar.setRange(0, total)
        self.bar.setValue(len(self.seen))
        _set(self.seen_label, _("{n} von {total} angesehen", n=len(self.seen), total=total))

    def wants_map(self) -> bool:
        """The choice is on display and has no map picture yet."""
        return any(s.pic is None for s in self.scenes) and self.pages[self.steps.currentIndex()].isAncestorOf(self.scenes[0])

    def show_map(self, pic):
        if pic is not None:
            for s in self.scenes:
                s.pic = pic
                s.update()

    def _step(self, by: int):
        self.go(self.there[max(0, min(len(self.there) - 1, self.there.index(self.steps.currentIndex()) + by))])

    def _next(self):
        if self.steps.currentIndex() == self.there[-1]:
            self._post("setup_done")
        else:
            self._step(1)

    def show_states(self, states):
        for page in self.pages:
            page.show_states(states)
