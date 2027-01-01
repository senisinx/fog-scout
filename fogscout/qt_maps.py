"""The maps page (1.66.4): realms on the left, the realm's maps as a picture grid or one map big.

1.8.72: the grid is built once for all maps and filtered by showing/hiding tiles (a search or a realm click no
longer throws 56 widgets away and makes them anew); the pictures come from ``thumbs.Loader`` (a thread, cached on
disk) and the tiles can be walked with the keyboard (arrows, Enter = big, Ctrl+Enter = show in the game).
"""
from __future__ import annotations

from PySide6.QtCore import QEvent, QPoint, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QImage, QPalette, QPixmap
from PySide6.QtWidgets import (QApplication, QBoxLayout, QButtonGroup, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QListView, QListWidget, QListWidgetItem,
                               QPlainTextEdit, QPushButton, QStyle, QStyledItemDelegate, QStyleOptionViewItem, QScrollArea,
                               QGridLayout, QSizePolicy, QVBoxLayout, QWidget)

from . import i18n, mapprofile, qt_theme, thumbs
from .qt_layouts import FlowRow, TileGroups, forget_items
from .i18n import N_, _
from .mapnotes import MAX_CHARS as NOTE_CHARS
from .qt_views import ElideButton, ElideLabel, FactBox
from .qt_common import Menu, guard_wheel, on_zoom, pixmap_from_pil, steady_scroll, _label, _tip, _card, _set, _scroll_page, set_glyph, TitleRow


# px (logical) of a map tile on the maps page (1.2.18: + info line). 1.57.103 (user picked draft B "grosse Kacheln"):
# larger, and TILE_W is the least width – the tiles of a row share the whole width (TileGrid)
TILE_W, TILE_H = 180, 214


TILE_PIC = 144                     # the picture in it
TILE_COLS = 16                     # at most this many tiles side by side (FSC-0116: a 3440-px window full of them)
LOW_H = 600                        # px: FSC-0116 in a lower window the rows above and below the tiles scroll with them

PUMP_MS = 20                       # 1.8.72: how often the window thread takes finished thumbnails (≤ 8 each)
PUMP_TAKE = 8


ALL_MAPS, RECENT = "\x00all", "\x00recent"     # the two entries above the realms in the list
FAVS = "\x00favs"                  # 1.57.103: the maps marked with the star


class _SearchField(QLineEdit):
    """The search in the row of chips: takes the room that is left (qt_layouts), wraps below SEARCH_MIN – before, it
    shrank to nothing and the realms' choice then lay on the chips."""
    _grow_to = 16777215

    def natural_width(self) -> int:
        return round(SEARCH_MIN * qt_theme.current_zoom())


class _Picture(QLabel):
    """The chosen map's picture: drawn again for its own size – it changes when only the pane's inside moves (the
    profile beside or below it, the scroll bar), not only with the page."""

    def __init__(self, on_resize):
        super().__init__()
        self.setTextFormat(Qt.PlainText)
        self._on_resize = on_resize

    def resizeEvent(self, e):                   # noqa: N802 – Qt's name
        super().resizeEvent(e)
        self._on_resize()


class _Buttons(QWidget):
    """The picture's buttons side by side – one below the other when they do not fit (a nested flow layout gave its
    second line no room: the buttons lay on the picture)."""

    def __init__(self):
        super().__init__()
        self.lay = QBoxLayout(QBoxLayout.LeftToRight, self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(6)

    def _wanted(self) -> int:
        items = [self.lay.itemAt(i).widget() for i in range(self.lay.count())]
        forget_items(self.lay)
        shown = [w for w in items if w is not None and not w.isHidden()]
        return sum(w.sizeHint().width() for w in shown) + self.lay.spacing() * max(0, len(shown) - 1)

    def resizeEvent(self, e):                   # noqa: N802 – Qt's name
        super().resizeEvent(e)
        want = QBoxLayout.LeftToRight if self.width() >= self._wanted() else QBoxLayout.TopToBottom
        if self.lay.direction() != want:
            self.lay.setDirection(want)


class MapTile(QFrame):
    """One map of the grid: its picture and name; a click shows it big, a double click shows it in the game.
    1.8.72: Enter does what the click does, Ctrl+Enter what the double click does, the arrows walk the grid."""

    def __init__(self, page, key, label):
        super().__init__()
        self.setProperty("class", "tile")
        self.setFixedHeight(TILE_H)                 # 1.57.103: the width comes from the row (TileGrid)
        self.setMinimumWidth(TILE_W)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self._page, self.key = page, key
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)
        self.pic = QLabel()
        self.pic.setObjectName("tilepic")
        self.pic.setAlignment(Qt.AlignCenter)
        self.pic.setFixedHeight(TILE_PIC)
        lay.addWidget(self.pic)
        self.name = _label(label, "tile")
        self.name.setToolTip(label)
        self._label = label
        lay.addWidget(self.name)
        self.info = _label("", "tileinfo")       # 1.2.18: rounds / Ø kills and the map's own settings
        lay.addWidget(self.info)
        self._mark = None
        self._elide()

    def _elide(self):
        room = max(TILE_W, self.width()) - 20               # the margins and the tile's own edge
        self.name.setText(self.name.fontMetrics().elidedText(self._label, Qt.ElideRight, room))
        if self._mark is not None:
            self.info.setText(self.info.fontMetrics().elidedText(self._mark[0], Qt.ElideRight, room))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._elide()

    def set_mark(self, text: str, tip: str = ""):
        if (text, tip) == self._mark:
            return
        self._mark = (text, tip)
        self._elide()
        self.info.setToolTip(tip or text)

    def contextMenuEvent(self, e):
        self._page.open_menu(self.key, e.globalPos())

    def set_current(self, on: bool):
        if bool(self.property("current")) != on:
            self.setProperty("current", on)
            self.style().unpolish(self)
            self.style().polish(self)

    def mouseReleaseEvent(self, e):
        # the big view only after the double-click time: it covers the tiles, the second click would miss
        if e.button() == Qt.LeftButton and self.rect().contains(e.position().toPoint()):
            self._page.clicked(self.key)

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._page.show_in_game(self.key)

    def keyPressEvent(self, e):
        key = e.key()
        if key in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            if e.modifiers() & Qt.ControlModifier:
                self._page.show_in_game(self.key)
            else:
                self._page.open_big(self.key)
        elif key in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
            step = {Qt.Key_Left: (-1, 0), Qt.Key_Right: (1, 0), Qt.Key_Up: (0, -1), Qt.Key_Down: (0, 1)}[key]
            self._page.focus_step(self, *step)
        else:
            super().keyPressEvent(e)

    def focusInEvent(self, e):
        super().focusInEvent(e)
        self._page.grid_scroll.ensureWidgetVisible(self, 0, 24)


# 1.57.207: DETAIL_W and DETAIL_BESIDE are px at 100 % text zoom and grow with it (MapsPage._detail_width, _beside)
DETAIL_W = 340                     # px (logical): the chosen map beside the tiles (1.57.82)
# 1.57.205 (map profile): the own record beside the picture only when the pane is this wide (at the text zoom) –
# when it stands instead of the tiles –, else below it; the picture keeps at least PIC_MIN_W × PIC_MIN_H
PROFILE_BESIDE = 620
PROFILE_W = 300
PIC_MIN_W, PIC_MIN_H = 160, 220
DETAIL_BESIDE = 760                # the page is at least this wide: tiles and the chosen map side by side
SEARCH_MIN = 96                    # px at 100 %: a narrower search field goes to the next line (1.57.207)


class RealmDelegate(QStyledItemDelegate):
    """Realm chips: the name, then the number of maps (dim) – text "name\tcount". 1.57.82 (user picked draft A
    "Raster mit Detail"): a chip as wide as its text in a row that wraps, no list beside the tiles any more."""

    def paint(self, p, opt, index):
        name, _tab, count = str(index.data() or "").partition("\t")
        o = QStyleOptionViewItem(opt)
        self.initStyleOption(o, index)
        o.text = ""
        o.widget.style().drawControl(QStyle.CE_ItemViewItem, o, p, o.widget)
        r = o.rect.adjusted(10, 0, -10, 0)
        p.save()
        font = o.font
        font.setBold(bool(o.state & QStyle.State_Selected))
        p.setFont(font)
        p.setPen(o.palette.color(QPalette.Text))
        room = r.width() - (p.fontMetrics().horizontalAdvance(count) + 10 if count else 0)   # 1.25: only the count's
        p.drawText(r, Qt.AlignVCenter | Qt.AlignLeft, p.fontMetrics().elidedText(name, Qt.ElideRight, room))  # width
        p.setPen(QColor(qt_theme.colours(qt_theme.current_dark())["dim"]))   # 1.25: the theme's dim (≥ 4.5:1), not
        p.drawText(r, Qt.AlignVCenter | Qt.AlignRight, count)                 # the placeholder role (3.3:1)
        p.restore()

    def sizeHint(self, opt, index):                 # as wide as its text: a chip
        name, _tab, count = str(index.data() or "").partition("\t")
        fm = opt.fontMetrics
        bold = QFont(opt.font)
        bold.setBold(True)                          # the chosen chip is bold: room for that, so nothing jumps
        from PySide6.QtGui import QFontMetrics
        w = QFontMetrics(bold).horizontalAdvance(name) + (fm.horizontalAdvance(count) + 10 if count else 0) + 22
        return QSize(w, super().sizeHint(opt, index).height())


STYLE_BUTTONS = (("classic", N_("Original"), N_("Die Karten mit lila Boden, wie sie mitgeliefert werden – gilt auch im Spiel.")),
                 ("hens", N_("Dunkel (Hens)"), N_("Die dunklen Karten von hens333.com (Lethia und diesermerlin), wie sie dort stehen – "
                                                  "gilt auch im Spiel. Eigene Bilder und Maps ohne dunkle Karte nehmen "
                                                  "„Dunkel“.")),
                 ("dark", N_("Dunkel"), N_("Durchsichtiger Boden mit dunklem Rand – gilt auch im Spiel.")),
                 # 1.8.16 (user: "zusätzlich", plain names): the dark conversion with a floor
                 ("grey", N_("Grau"), N_("Dunkelgrauer Boden – die Form der Map bleibt auf dem schwarzen Balken "
                                         "sichtbar. Gilt auch im Spiel.")),
                 ("grey_edge", N_("Grau mit Rand"), N_("Dunkelgrauer Boden mit hellem Rand – gilt auch im Spiel.")),
                 ("lilac", N_("Lila dunkel"), N_("Dunkles Lila mit lila Rand, erinnert an die Originalfarbe – gilt "
                                                 "auch im Spiel.")),
                 ("lilac_glass", N_("Lila transparent"), N_("Lila Boden, halb durchsichtig – gilt auch im Spiel.")))


class MapsPage(QWidget):
    """1.66.4 (user picked variant A): realms on the left (with "Alle Maps" and "Zuletzt gespielt" on top), the
    maps of the chosen one as tiles with their picture; a click shows a map big (with "Anzeigen"), a double click
    shows it in the game. The search filters over all realms. Pictures load bit by bit (``thumbs``: key -> path)."""
    # FSC-0094: what the introduction can point at here (tour.Station, kind "part")
    PARTS = {"find": "top_row", "search": "search", "chips": "realms", "tiles": "grid_scroll", "styles": "style_row", "note": "p_note"}

    def part(self, name: str):
        if name == "tile":                                    # the first one on display
            return next(iter(self.visible_tiles()), None)
        return getattr(self, self.PARTS.get(name, ""), None)

    def __init__(self, post, cache_dir=None):
        super().__init__()
        self._post = post
        self._preview_key = None
        self._preview_src = None
        self._shown_current = None
        self._items = None                 # [(realm, label, map_id, variant)] of all maps (1.8.72: unfiltered)
        self._built = None                 # the items the grid was built from
        self._found = None                 # keys the search found, None = no search (everything)
        self._recent = []
        self._favs = set()                 # 1.57.103: map ids with the star
        self._thumbs = {}                  # (map_id, variant) -> picture path
        self._pix = {}                     # path -> QPixmap (made once)
        self._awaited = set()              # paths the loader still owes (1.8.72)
        self._tiles = {}                   # (map_id, variant) -> MapTile of the realm grid
        self._groups = []                  # [(realm, heading, [tiles])]
        self._recent_tiles = []            # own tiles of "Zuletzt gespielt" (a map can be in both)
        self._recent_head = None
        self._marks = {}                   # (map_id, variant) -> (info text, tooltip) (1.2.18)
        self._menu = None
        self._realm = None                 # chosen entry of the list (None: not yet – the shown map's realm)
        # 1.8.72: the thumbnails in the tile's size in device pixels (sharp on a scaled screen, a pixmap without
        # another resize), made in a thread, kept on disk
        ratio = self.devicePixelRatioF()
        self._loader = thumbs.Loader((round((TILE_W - 24) * ratio), round((TILE_PIC - 8) * ratio)), cache_dir,
                                     workers=thumbs.WORKERS, by_content=True,         # 1.38.45: see thumbs
                                     bare=i18n.current() != "en")      # 1.50: the name below the tile is translated
        page, lay = _scroll_page(_("Maps"), scroll=False, page_key="maps")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(page)
        top_row = self.top_row = QWidget()
        row = FlowRow(top_row, spacing=8)               # 1.57.207: wraps when narrow – at 700 px the choice lay on
        row.fill_lines = True                           # the chips; the search fills its line
        # 1.57.103 (user picked draft B): "Alle · Zuletzt · Favoriten" as chips and the realms in one choice box –
        # before, twenty realm chips took three lines above the tiles
        self.realms = QListWidget()
        self.realms.setObjectName("realms")
        self.realms.setFlow(QListView.LeftToRight)
        self.realms.setWrapping(False)
        self.realms.setMovement(QListView.Static)
        self.realms.setSpacing(2)
        self.realms.setItemDelegate(RealmDelegate(self.realms))
        self.realms.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.realms.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.realms.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.realms.currentItemChanged.connect(self._realm_picked)
        row.addWidget(self.realms)
        self.realm_pick = guard_wheel(QComboBox())
        self.realm_pick.setAccessibleName(_("Realm"))
        self.realm_pick.setToolTip(_("Nur die Maps eines Realms zeigen."))
        self.realm_pick.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        self.realm_pick.activated.connect(self._realm_chosen)
        row.addWidget(self.realm_pick)
        self.search = _SearchField()
        self.search.setPlaceholderText(_("Suchen: Name, Realm, Abkürzung …"))
        self.search.setClearButtonEnabled(True)
        self.search.setAccessibleName(_("Suchen"))           # 1.55.7 (a11y): the placeholder is gone once typed in
        self.search.textChanged.connect(self._searched)
        self.search.returnPressed.connect(self._pick_first)
        row.addWidget(self.search)
        # 1.3.3 (user: "im Maps eine Option, normale Maps anzuzeigen, quasi zu wechseln"): the map style right here –
        # the same setting as Overlay → Karte → Kartenstil, so the tiles and the game switch together
        self._style = None
        self.style_btns = {}
        style_row = self.style_row = QWidget()
        styles = FlowRow(style_row, spacing=6)
        style_label = QLabel(_("Kartenstil"))
        style_label.setProperty("class", "dim")
        styles.addWidget(style_label)
        self._style_group = QButtonGroup(self)          # 1.3.4: exclusive – the click shows at once, not on the
        self._style_group.setExclusive(True)            # next refresh (user: "Farbe wechselt erst nach 1 s")
        for key, label, tip in STYLE_BUTTONS:
            b = QPushButton(_(label))
            b.setCheckable(True)
            b.setProperty("class", "seg")
            b.setFocusPolicy(Qt.TabFocus)
            b.setToolTip(_(tip))
            b.clicked.connect(lambda _c=False, k=key: self._post("map_style", k))
            self._style_group.addButton(b)
            styles.addWidget(b)
            self.style_btns[key] = b
        self._low = self._lowing = False                # the rows are in the scroll area; a move is on its way (_low_due)
        lay.addWidget(top_row)
        lay.addWidget(style_row)                        # 1.8.16: six styles – a row of their own, wraps when narrow
        body = QHBoxLayout()
        body.setSpacing(16)
        # the grid of tiles
        grid_page = QScrollArea()
        grid_page.setWidgetResizable(True)
        grid_page.setFrameShape(QFrame.NoFrame)
        steady_scroll(grid_page)
        inner = QWidget()
        inner.setObjectName("page")
        wrap = QVBoxLayout(inner)
        wrap.setContentsMargins(0, 0, 4, 0)
        wrap.setSpacing(12)
        # 1.24.1 (phase 2): a search without a hit says so and offers the way back – not an empty grid
        self.no_hits = QWidget()
        nh = QVBoxLayout(self.no_hits)
        nh.setContentsMargins(0, 8, 0, 8)
        nh.setSpacing(8)
        self.no_hits_text = _label("", wrap=True)
        nh.addWidget(self.no_hits_text)
        nh_row = QHBoxLayout()
        self.no_hits_clear = QPushButton(_("Suche leeren"))
        set_glyph(self.no_hits_clear, "close")
        self.no_hits_clear.setToolTip(_tip("Suche leeren"))
        self.no_hits_clear.clicked.connect(self.clear_search)
        nh_row.addWidget(self.no_hits_clear)
        nh_row.addStretch()
        nh.addLayout(nh_row)
        self.no_hits.setVisible(False)
        wrap.addWidget(self.no_hits)
        self.tiles_box = QWidget()
        self.grid_lay = TileGroups(self.tiles_box, min_width=TILE_W, columns=TILE_COLS, spacing=12)
        wrap.addWidget(self.tiles_box)
        wrap.addStretch(1)
        grid_page.setWidget(inner)
        # 1.57.207: in a window too low for the page the tiles give way (and the part of the pane that scrolls), not the
        # rows above and below them – those wrap now, so a narrow page is taller; Qt squeezed the tallest rows first
        grid_page.setMinimumHeight(1)
        self.grid_scroll = grid_page
        body.addWidget(grid_page, 1)
        # the chosen map: beside the tiles (a narrow page: instead of them)
        big = _card()
        self.detail = big
        self._detail_open = False
        self._arranged = None              # (beside, width) the pane stands in now
        self._arranging = False            # an arrangement is on its way (_arrange_due)
        cl = QVBoxLayout(big)
        cl.setContentsMargins(*qt_theme.PAD_CARD)
        cl.setSpacing(6)
        self._detail_top = top = QHBoxLayout()
        self.p_back = QPushButton(_("Schliessen"))   # 1.57.82: the map is beside the tiles – nothing to go back to
        set_glyph(self.p_back, "close")
        self.p_back.setToolTip(_("Schliesst die gewählte Map (Esc)."))
        self.p_back.clicked.connect(self.close_big)
        top.addWidget(self.p_back)
        top.addStretch()
        self.p_fav = QPushButton(_("Favorit"))          # 1.57.103: the star – the chip "Favoriten" shows these
        self.p_fav.setCheckable(True)
        set_glyph(self.p_fav, "star")
        self.p_fav.setToolTip(_("Merkt die Map als Favorit – „Favoriten“ oben zeigt nur diese."))
        self.p_fav.clicked.connect(lambda: self._detail_act("fav"))
        top.addWidget(self.p_fav)
        self.p_show = QPushButton(_("Anzeigen"))
        self.p_show.setObjectName("primary")
        self.p_show.setToolTip(_tip("Anzeigen"))
        self.p_show.clicked.connect(self._show_selected)
        top.addWidget(self.p_show)
        cl.addLayout(top)
        # 1.57.205 (map profile): the buttons above stay, everything below scrolls – the own record on the map needs
        # more room than the pane has; nothing is squeezed, there is never a sideways bar
        self.p_scroll = QScrollArea()
        self.p_scroll.setObjectName("maprecord")
        self.p_scroll.setWidgetResizable(True)
        self.p_scroll.setFrameShape(QFrame.NoFrame)
        self.p_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.p_scroll.setMinimumHeight(1)               # a low window: see grid_page – the buttons above stay whole
        steady_scroll(self.p_scroll)
        inner = QWidget()
        il = QVBoxLayout(inner)
        il.setContentsMargins(0, 0, 8, 0)               # off the scroll bar
        il.setSpacing(6)
        self.p_name = _label(cls="map", wrap=True)
        self.p_realm = _label(cls="dim", wrap=True)
        self.p_pic = _Picture(self._scale_preview)
        self.p_pic.setObjectName("thumb")
        self.p_pic.setAlignment(Qt.AlignCenter)
        self.p_pic.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)   # scales with the card, not the image
        on_zoom(self.p_pic, lambda z: self.p_pic.setMinimumSize(round(PIC_MIN_W * z), round(PIC_MIN_H * z)))
        self.p_info = _label(cls="dim", wrap=True)      # 1.57.82: the own values (1.57.205: the rounds are below)
        il.addWidget(self.p_name)
        il.addWidget(self.p_realm)
        il.addWidget(self.p_info)
        # the picture with its buttons and – below it, beside it in a wide pane (_arrange_profile) – the profile
        self.p_media = QBoxLayout(QBoxLayout.TopToBottom)
        self.p_media.setSpacing(12)
        pic_col = QVBoxLayout()
        pic_col.setSpacing(6)
        pic_col.addWidget(self.p_pic, 1)
        # 1.57.96: what was only in the right-click menu – turn the map, put an own picture in its place
        self.p_acts = _Buttons()                        # 1.57.205: one below the other when the pane is narrow
        acts = self.p_acts.lay
        self.p_rotate = QPushButton(_("Drehen"))
        self.p_rotate.setToolTip(_("Dreht diese Karte um 90° im Uhrzeigersinn (für die Map gemerkt)."))
        self.p_rotate.clicked.connect(lambda: self._detail_act("rotate"))
        self.p_picture = ElideButton()                  # 1.57.205: "…" in a narrow pane (Russian at 150 %)
        self.p_picture.set_full_text(_("Kartenbild ersetzen …"))
        self.p_picture.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)   # may shrink to its "…"
        self.p_picture.setToolTip(_("Ein eigenes Bild für diese Map wählen – das mitgelieferte bleibt erhalten."))
        self.p_picture.clicked.connect(lambda: self._detail_act("picture"))
        acts.addWidget(self.p_rotate)
        acts.addWidget(self.p_picture)
        acts.addStretch()
        pic_col.addWidget(self.p_acts)
        self.p_media.addLayout(pic_col, 1)
        self.p_profile = self._profile_panel()
        self.p_media.addWidget(self.p_profile)
        il.addLayout(self.p_media, 1)
        # 1.8.54 (user: "Notizen für die Map"): the own note, saved while typing, shown in the game with the map
        self.p_note_head = _label(_("Eigene Notiz (im Spiel unter dem Timer)"), "dim", wrap=True)
        il.addWidget(self.p_note_head)
        self.p_note = QPlainTextEdit()
        self.p_note.setPlaceholderText(_("z. B. Shack links vom Main, Gen im Keller …"))
        self.p_note.setToolTip(_tip("Eigene Notiz"))
        self.p_note.setTabChangesFocus(True)
        self.p_note.setFixedHeight(84)
        self.p_note.setEnabled(False)
        self.p_note.textChanged.connect(self._note_typed)
        il.addWidget(self.p_note)
        self.p_scroll.setWidget(inner)
        cl.addWidget(self.p_scroll, 1)
        self._note_key = None              # map_id the editor shows the note of
        self._note_saver = QTimer(self)
        self._note_saver.setSingleShot(True)
        self._note_saver.setInterval(600)
        self._note_saver.timeout.connect(self._save_note)
        big.installEventFilter(self)
        body.addWidget(big)
        lay.addLayout(body, 1)
        self._arrange_detail()
        on_zoom(self, lambda _z: self._arrange_due())
        self.hint = _label(_("Klick oder Enter = gross ansehen · Doppelklick oder Strg+Enter = jetzt anzeigen. Die "
                             "Erkennung übernimmt beim nächsten Match wieder."), "dim", wrap=True)
        lay.addWidget(self.hint)
        add_row = QWidget()
        prow = QHBoxLayout(add_row)
        prow.setContentsMargins(0, 0, 0, 0)
        b = QPushButton(_("Kartenbild hinzufügen …"))
        b.setToolTip(_tip("Kartenbild hinzufügen …"))
        b.clicked.connect(lambda: self._post("add_picture"))
        prow.addWidget(b)
        # 1.57.207: the text wraps in the room beside the button – on one line it made the page wider than a narrow
        # window (German at 100 % in the narrowest one): the text was cut, in Russian the button too
        prow.addWidget(_label(_("eigenes Bild für eine Map (Hintergrund wird entfernt)"), "dim", wrap=True), 1)
        lay.addWidget(add_row)
        self._column, self._scrolled, self._rows = lay, wrap, ((top_row, style_row), (self.hint, add_row))
        self._pump = QTimer(self)
        self._pump.setInterval(PUMP_MS)
        self._pump.timeout.connect(self._load_some)
        self._click_key = None
        self._clicker = QTimer(self)
        self._clicker.setSingleShot(True)
        self._clicker.timeout.connect(self._clicked_once)
        self.show_preview(None)

    # ------------------------------------------------------------------ list of realms
    _search_due = _enter_due = False

    def search_known(self, text: str):
        """The app has searched for ``text``: when that is what the field says, the next show_maps() brings its hits."""
        if text == self.search.text():
            self._search_due = False

    def pending_note(self):
        """(map id, text) typed and not handed on yet, else None."""
        return (self._note_key, self.p_note.toPlainText()) if self._note_dirty() else None

    def _searched(self, text):
        self._search_due = True
        self._post("search", text)

    def clear_search(self):
        """1.24.1: "Suche leeren" – the same as the field's own clear button (textChanged posts the search)."""
        self.search.clear()
        self.search.setFocus(Qt.OtherFocusReason)

    def realm_keys(self) -> list:
        """The realms in the choice box, in catalog order."""
        return [self.realm_pick.itemData(i) for i in range(1, self.realm_pick.count())]

    def _fill_realms(self):
        """The chips "Alle Maps", "Zuletzt gespielt" (with rounds), "Favoriten" (with a star) and the realms in the
        choice box – each with its number of maps."""
        counts = {}
        for realm, _label_, _mid, _v in self._items:
            counts[realm] = counts.get(realm, 0) + 1
        want = [(ALL_MAPS, _("Alle Maps"), sum(counts.values()))]
        if self._recent:
            want.append((RECENT, _("Zuletzt gespielt"), len(self._recent)))
        favs = sum(1 for _r, _l, mid, _v in self._items if mid in self._favs)
        want.append((FAVS, _("Favoriten"), favs))
        have = [(self.realms.item(i).data(Qt.UserRole), self.realms.item(i).text())
                for i in range(self.realms.count())]
        texts = [(k, f"{t}\t{n}") for k, t, n in want]
        if have != texts:
            self.realms.blockSignals(True)
            self.realms.clear()
            for k, text in texts:
                it = QListWidgetItem(text)
                it.setData(Qt.UserRole, k)
                self.realms.addItem(it)
            self.realms.blockSignals(False)
            self._fit_realms()
        realms = [(r, f"{r} ({n})") for r, n in counts.items()]
        if [(self.realm_pick.itemData(i), self.realm_pick.itemText(i)) for i in range(1, self.realm_pick.count())] \
                != realms:
            self.realm_pick.blockSignals(True)
            self.realm_pick.clear()
            self.realm_pick.addItem(_("Realm …"), None)
            for r, text in realms:
                self.realm_pick.addItem(text, r)
            self.realm_pick.blockSignals(False)
        self._select_realm(self._realm)

    def _select_realm(self, key):
        """Show ``key`` as chosen: a chip, or a realm in the choice box (the chips then without a choice)."""
        self.realms.blockSignals(True)
        self.realm_pick.blockSignals(True)
        try:
            row = next((i for i in range(self.realms.count()) if self.realms.item(i).data(Qt.UserRole) == key), -1)
            self.realms.setCurrentRow(row)
            if row < 0:
                self.realms.clearSelection()
            i = self.realm_pick.findData(key) if row < 0 and key is not None else -1
            self.realm_pick.setCurrentIndex(max(0, i))
        finally:
            self.realms.blockSignals(False)
            self.realm_pick.blockSignals(False)

    def pick(self, key):
        """Choose a chip (ALL_MAPS, RECENT, FAVS) or a realm by name – what a click there does."""
        self._realm = key
        self._select_realm(key)
        self.close_big()
        self._apply_filter()

    def _realm_picked(self, item, _prev=None):
        if item is None:
            return
        self.pick(item.data(Qt.UserRole))

    def _realm_chosen(self, index):
        key = self.realm_pick.itemData(index)
        self.pick(key if key is not None else ALL_MAPS)

    # ------------------------------------------------------------------ the tiles
    def _clear_grid(self):
        self._awaited.clear()
        self._pump.stop()
        for head in [g[1] for g in self._groups] + [self._recent_head]:
            self._drop_group(head)
        self._tiles, self._groups, self._recent_tiles = {}, [], []
        self._recent_head = None

    def _drop_group(self, head):
        for w in self.grid_lay.take_group(head):
            w.deleteLater()

    def _add_group(self, heading, maps) -> tuple:
        """A heading and the tiles for ``maps`` [(label, key)] at the end of the grid (1.57.103: the tiles of a row
        share the whole width – before, fixed tiles left a third of the row empty; FSC-0116: small groups side by side)."""
        head = TitleRow(heading)
        tiles = []
        for label, key in maps:
            t = MapTile(self, key, label)
            tiles.append(t)
            mark = self._marks.get(key)
            if mark:
                t.set_mark(*mark[:2])
        self.grid_lay.add_group(head, tiles)
        # 1.8.72: shown now, not by Qt's queued show – the first layout pass counted the tiles as hidden (zero
        # height), the scroll area sized the grid to its viewport and the tiles piled up until a resize
        head.show()
        for t in tiles:
            t.show()
        return head, tiles

    def _grid_batch(self, change):
        """Run ``change`` (showing/hiding/adding tiles) with the grid's widget hidden meanwhile: showing a tile
        under a visible parent costs ~1.2 ms each (measured: 56 tiles 68 ms, under a hidden parent 3 ms); nothing
        is painted in between, the scroll position stays. A tile that had the focus keeps it."""
        inner = self.tiles_box
        focus = QApplication.focusWidget()
        inner.setVisible(False)
        try:
            change()
        finally:
            inner.setVisible(True)
        if isinstance(focus, MapTile) and focus._page is self and not focus.isHidden():
            focus.setFocus(Qt.OtherFocusReason)

    def _build_grid(self):
        """All maps as tiles, grouped by realm (once per catalog; the search and the realm list only show and
        hide – 1.8.72), then "Zuletzt gespielt" with tiles of its own."""
        def build():
            self._clear_grid()
            groups = {}
            for realm, label, mid, v in self._items or []:
                groups.setdefault(realm, []).append((label, (mid, v)))
            for realm, maps in groups.items():
                head, tiles = self._add_group(realm, maps)
                self._groups.append((realm, head, tiles))
                for t in tiles:
                    self._tiles[t.key] = t
            self._build_recent()
        self._grid_batch(build)

    def _build_recent(self):
        """The tiles of "Zuletzt gespielt" (newest first, each map once) – made anew when the list changes."""
        self._drop_group(self._recent_head)
        self._recent_head = None
        self._recent_tiles = []
        by_mid = {}
        for _r, label, mid, v in self._items or []:
            by_mid.setdefault(mid, (label, (mid, v)))
        maps = [by_mid[m] for m in self._recent if m in by_mid]
        if maps:
            self._recent_head, self._recent_tiles = self._add_group(_("Zuletzt gespielt"), maps)
        self._apply_filter()

    def _all_tiles(self):
        return list(self._tiles.values()) + self._recent_tiles

    def visible_tiles(self) -> list:
        """The tiles on display, in grid order (the realm chosen, the search's hits or the recent maps)."""
        if self._recent_head is not None and not self._recent_head.isHidden():
            return list(self._recent_tiles)
        return [t for _r, _h, tiles in self._groups for t in tiles if not t.isHidden()]

    def _apply_filter(self):
        """Show the tiles of the chosen realm (or all), with a search those it found in every realm, for
        "Zuletzt gespielt" its own group – nothing is built here."""
        found = self._found
        recent_mode = self._realm == RECENT and found is None and self._recent_head is not None
        favs_mode = self._realm == FAVS and found is None

        def wanted(realm, t):
            if favs_mode:
                return t.key[0] in self._favs
            return (not recent_mode and (found is None or t.key in found)
                    and (found is not None or self._realm in (None, ALL_MAPS, RECENT, FAVS) or realm == self._realm))

        def apply():
            for realm, head, tiles in self._groups:
                any_on = False
                for t in tiles:
                    on = wanted(realm, t)
                    t.setVisible(on)
                    any_on = any_on or on
                head.setVisible(any_on)
            if self._recent_head is not None:
                self._recent_head.setVisible(recent_mode)
                for t in self._recent_tiles:
                    t.setVisible(recent_mode)
        changes = any(t.isHidden() == wanted(realm, t) for realm, _h, tiles in self._groups for t in tiles) \
            or (self._recent_head is not None and self._recent_head.isHidden() == recent_mode)
        if changes:                                   # a refresh that changes nothing costs nothing
            self._grid_batch(apply)
        empty = found is not None and bool(self._tiles) and not (found & self._tiles.keys())
        no_favs = favs_mode and bool(self._tiles) and not any(k[0] in self._favs for k in self._tiles)
        if empty:
            _set(self.no_hits_text, _("Keine Map passt zu „{text}“. Gesucht wird in Map- und Realm-Namen aller "
                                      "Spielsprachen und in Abkürzungen.", text=self.search.text().strip()))
        elif no_favs:
            _set(self.no_hits_text, _("Noch keine Favoriten. Eine Map anklicken und rechts „Favorit“ drücken – oder "
                                      "Rechtsklick auf eine Kachel."))
        self.no_hits_clear.setVisible(empty)
        if self.no_hits.isHidden() == (empty or no_favs):
            self.no_hits.setVisible(empty or no_favs)
        self._mark_current()
        self._request_pictures()

    # ------------------------------------------------------------------ the pictures (1.8.72: thumbs.Loader)
    def _request_pictures(self):
        """Ask the loader for every picture a tile still lacks – the tiles on display first, the hidden ones
        after them (a realm click later finds them ready)."""
        shown = self.visible_tiles()
        order = shown + [t for t in self._all_tiles() if t not in shown]
        wanted = set(self._thumbs.values())                  # 1.16.1: a style change leaves the old pictures behind
        if len(self._pix) > len(wanted):
            self._pix = {k: v for k, v in self._pix.items() if k in wanted}
        paths, seen = [], set()
        for t in order:
            path = self._thumbs.get(t.key)
            if path and path not in seen and path not in self._pix:
                seen.add(path)
                paths.append(path)
        self._awaited = set(paths)
        if paths:
            self._loader.request(paths)
            self._pump.start()
        else:
            self._pump.stop()

    def _pixmap(self, w: int, h: int, data: bytes) -> QPixmap:
        """The thumbnail (already the tile's size in device pixels) as a pixmap – ~0.3 ms, no resize."""
        if not w or not h:
            return QPixmap()
        pm = QPixmap.fromImage(QImage(data, w, h, 4 * w, QImage.Format_RGBA8888).copy())
        pm.setDevicePixelRatio(self.devicePixelRatioF())
        return pm

    def _apply_picture(self, result):
        path, w, h, data = result
        self._awaited.discard(path)
        pm = self._pix.get(path)
        if pm is None:
            pm = self._pix[path] = self._pixmap(w, h, data)
        if not pm.isNull():
            for t in self._all_tiles():
                if self._thumbs.get(t.key) == path:
                    t.pic.setPixmap(pm)

    def _load_some(self):
        """Window thread, every PUMP_MS: the thumbnails the thread finished become pixmaps (≤ PUMP_TAKE a tick,
        ≈ 1 ms each – the page stays smooth while the pictures come in)."""
        for result in self._loader.take(PUMP_TAKE):
            self._apply_picture(result)
        if not self._awaited:
            self._pump.stop()

    def load_all(self):
        """Every awaited picture now, in this thread (tests, no waiting for the loader's thread)."""
        for path in list(self._awaited):
            self._apply_picture(self._loader.make(path))
        self._awaited.clear()
        self._pump.stop()

    def _mark_current(self):
        cur = tuple(self._shown_current) if self._shown_current else None
        for t in self._all_tiles():
            t.set_current(t.key == cur)

    # ------------------------------------------------------------------ keyboard (1.8.72)
    def focus_step(self, tile, dx: int, dy: int):
        """Move the focus from ``tile`` to its neighbour in the grid: dx = previous/next in reading order, dy =
        the nearest tile (by x) in the row above/below."""
        shown = self.visible_tiles()
        if tile not in shown:
            return
        inner = self.grid_scroll.widget()
        pos = {t: t.mapTo(inner, QPoint(0, 0)) for t in shown}
        order = sorted(shown, key=lambda t: (pos[t].y(), pos[t].x()))
        target = None
        if dx:
            i = order.index(tile) + dx
            if 0 <= i < len(order):
                target = order[i]
        else:
            y0, x0 = pos[tile].y(), pos[tile].x()
            rows = [t for t in order if (pos[t].y() > y0 if dy > 0 else pos[t].y() < y0)]
            if rows:
                edge = min(pos[t].y() for t in rows) if dy > 0 else max(pos[t].y() for t in rows)
                row = [t for t in rows if pos[t].y() == edge]
                target = min(row, key=lambda t: abs(pos[t].x() - x0))
        if target is not None:
            target.setFocus(Qt.OtherFocusReason)

    # ------------------------------------------------------------------ right click (1.2.18)
    MENU = (("show", N_("Anzeigen")), ("fav", N_("Favorit an/aus")), ("rotate", N_("Drehen")),
            ("size_reset", N_("Eigene Grösse und Drehung zurücksetzen")), ("picture", N_("Kartenbild ersetzen …")),
            ("styles", N_("Map-Stile")),             # 1.38.10 (user): a submenu, see style_entries
            ("note", N_("Notiz bearbeiten …")))

    def menu_entries(self, key):
        """[(action, label, enabled)] of a tile's context menu – the reset only when the map has own values."""
        mark = self._marks.get(tuple(key))
        own = bool(mark and len(mark) > 2 and mark[2])
        return [(a, _(label), a != "size_reset" or own) for a, label in self.MENU]

    @staticmethod
    def style_entries():
        """1.38.10 (user: „Map Stile → dann die Option zwischen den verschiedenen Mapstilen eine zu erstellen oder
        alle auf einmal, nur die ausgewählte Map“): [(action, label)] of the submenu „Map-Stile“ – each style of the
        style row (not „Original“: nothing to make), then all of them; every one for the map clicked only."""
        return [("style:" + k, _(label)) for k, label, _tip in STYLE_BUTTONS if k not in ("classic", "hens")] + \
            [("style:all", _("Alle auf einmal"))]

    def open_menu(self, key, pos):
        """A popup (no exec: no second event loop); every entry posts ("map_action", (action, key))."""
        menu = Menu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        post = lambda _c=False, a="", k=tuple(key): self._post("map_action", (a, k))    # noqa: E731
        for action, label, enabled in self.menu_entries(key):
            if action == "styles":
                menu.addSeparator()
                sub = menu.addMenu(label)
                for sa, slabel in self.style_entries():
                    if sa == "style:all":
                        sub.addSeparator()
                    sub.addAction(slabel).triggered.connect(lambda _c=False, a=sa: post(a=a))
                menu.addSeparator()
                continue
            act = menu.addAction(label)
            act.setEnabled(enabled)
            if action == "note":                     # 1.8.54: here – the map big, the cursor in its note
                act.triggered.connect(lambda _c=False, k=tuple(key): self.edit_note(k))
            else:
                act.triggered.connect(lambda _c=False, a=action: post(a=a))
        self._menu = menu
        menu.popup(pos)

    # ------------------------------------------------------------------ one map big
    def clicked(self, key):
        self._click_key = tuple(key)
        self._clicker.start(QApplication.doubleClickInterval())

    def _clicked_once(self):
        key, self._click_key = self._click_key, None
        if key:
            self.open_big(key)

    def open_big(self, key):
        self._post("map_preview", tuple(key))
        self._detail_open = True
        self._arrange_detail()

    def close_big(self):
        self._save_note()
        self._detail_open = False
        self._arrange_detail()

    def detail_open(self) -> bool:
        """The chosen map is on display (beside the tiles, or instead of them on a narrow page)."""
        return self._detail_open

    def _detail_width(self) -> int:
        """The pane's width beside the tiles: DETAIL_W at the text zoom, and never less than its row of buttons asks
        for (1.57.207: at 150 % – in Russian already at 100 % – they were cut)."""
        m, edge = self.detail.layout().contentsMargins(), self.detail.contentsMargins()     # edge: the card's frame
        return max(round(DETAIL_W * qt_theme.current_zoom()),
                   self._detail_top.minimumSize().width() + m.left() + m.right() + edge.left() + edge.right())

    def _beside(self) -> bool:
        """Room for the pane beside the tiles: DETAIL_BESIDE at the text zoom, plus what the buttons need on top."""
        zoom = qt_theme.current_zoom()
        return self.width() >= round(DETAIL_BESIDE * zoom) + self._detail_width() - round(DETAIL_W * zoom)

    def _arrange_detail(self):
        """1.57.82: the chosen map beside the tiles when there is room (_beside), else instead of them."""
        beside, width = self._arranged = (self._beside(), self._detail_width())
        self.detail.setVisible(self._detail_open)
        self.grid_scroll.setVisible(beside or not self._detail_open)
        if beside:
            self.detail.setFixedWidth(width)
        else:
            self.detail.setMinimumWidth(0)
            self.detail.setMaximumWidth(16777215)
        if self._detail_open:                           # the pane's new width now: the profile goes to its place in
            self.detail.parentWidget().layout().activate()          # the same step, not one picture later
        self._arrange_profile(beside)
        if self._detail_open:                           # and what scrolls fits the pane before it is drawn again
            self.p_scroll.widget().layout().activate()
            QApplication.sendEvent(self.p_scroll, QEvent(QEvent.LayoutRequest))

    def _arrange_due(self):
        """1.57.207: arrange again when the page's or the pane's width, the zoom or the buttons ask for another
        arrangement – right after this event, never inside a resize (qt_overlay: that crashed Qt)."""
        beside = self._beside()
        if self._arranging or ((beside, self._detail_width()) == self._arranged
                               and self._profile_beside(beside) == (self.p_media.direction() == QBoxLayout.LeftToRight)):
            return
        self._arranging = True
        QTimer.singleShot(0, self, self._arrange_now)

    def _arrange_now(self):
        try:
            self._arrange_detail()
        finally:
            self._arranging = False

    def _low_due(self):
        """FSC-0116: another place for the rows above and below the tiles when the window gets low or high again – right
        after this event (like _arrange_due), by the page's height alone: nothing in the page changes that."""
        if not self._lowing and (self.height() < LOW_H) != self._low:
            self._lowing = True
            QTimer.singleShot(0, self, self._low_now)

    def _low_now(self):
        self._lowing = False
        low = self.height() < LOW_H
        if low == self._low:
            return
        self._low = low
        focus = QApplication.focusWidget()
        above, below = self._rows
        inner, page = self._scrolled, self._column
        head = 1                                              # the page's title stays above
        for i, w in enumerate(above):
            inner.insertWidget(i, w) if low else page.insertWidget(head + i, w)
        for w in below:
            (inner if low else page).addWidget(w)
        for w in (*above, *below):
            w.show()
        if focus is not None and self.isAncestorOf(focus) and focus is not QApplication.focusWidget():
            focus.setFocus(Qt.OtherFocusReason)

    def _fit_realms(self):
        """The chips' row as tall as its lines at this width (it never scrolls)."""
        n = self.realms.count()
        if not n:
            return
        sizes = [self.realms.sizeHintForIndex(self.realms.model().index(i, 0)) for i in range(n)]
        gap = 2 * self.realms.spacing()
        frame = 2 * self.realms.frameWidth()
        w = sum(sz.width() + gap for sz in sizes) + frame + 2
        h = max(sz.height() for sz in sizes) + gap + frame
        if (self.realms.width(), self.realms.height()) != (w, h):
            self.realms.setFixedSize(w, h)

    def edit_note(self, key):
        self.open_big(key)
        self.p_note.setFocus()

    # ------------------------------------------------------------------ the map's profile (1.57.205, mapprofile)
    def _profile_panel(self) -> QWidget:
        """Four tiles (rounds, Ø kills, escaped, Ø length), the killers played there and the last rounds – a fixed
        set of labels that show_profile fills (nothing is built while the page refreshes)."""
        panel = QWidget()
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self.p_empty = _label(_("Noch keine Runde auf dieser Map gespielt."), "dim", wrap=True)
        lay.addWidget(self.p_empty)
        self.p_stats = QWidget()
        sl = QVBoxLayout(self.p_stats)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.setSpacing(6)
        tiles = QGridLayout()
        tiles.setContentsMargins(0, 0, 0, 0)
        tiles.setHorizontalSpacing(12)
        tiles.setVerticalSpacing(10)
        self.p_tiles = []
        for i in range(4):
            box = FactBox(bar=True, post=self._post)
            box.sub.setWordWrap(True)                  # "3 als Killer · 4 als Survivor" in half of a narrow pane
            box.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
            tiles.addWidget(box, i // 2, i % 2)
            tiles.setColumnStretch(i % 2, 1)
            self.p_tiles.append(box)
        sl.addLayout(tiles)

        def rows(title, count, columns, stretch, below=None):
            """``below``: this one stands under the others of its row, with their width (test round 1.65: beside them "probably
            escaped" was cut off)."""
            head = _label(title, "dim")
            sl.addSpacing(6)
            sl.addWidget(head)
            grid = QGridLayout()
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setHorizontalSpacing(10)
            grid.setVerticalSpacing(2)
            out = []
            for r in range(count):
                line = []
                for c in range(columns):
                    w = ElideLabel()
                    if c not in (stretch, below):
                        w.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
                    if c == below:
                        w.setProperty("class", "dim")
                        w.setContentsMargins(0, 0, 0, 4)
                        grid.addWidget(w, 2 * r + 1, stretch, 1, columns - stretch)
                    else:
                        grid.addWidget(w, 2 * r, c)
                    line.append(w)
                out.append(line)
            grid.setColumnStretch(stretch, 1)
            sl.addLayout(grid)
            return head, out

        self.p_killers_head, self.p_killers = rows(_("Killer auf dieser Map"), mapprofile.KILLERS_KEPT, 3, 0)
        self.p_recent_head, self.p_recent = rows(_("Letzte Runden"), mapprofile.RECENT_KEPT, 4, 1, below=2)
        lay.addWidget(self.p_stats)
        lay.addStretch(1)
        self._profile = None
        self.p_empty.hide()
        self.p_stats.hide()
        return panel

    def set_minimal(self, on: bool):
        """FSC-0081: with "Minimal" the note is not shown in the game – its words do not say so then."""
        self.p_note_head.setText(_("Eigene Notiz") if on else _("Eigene Notiz (im Spiel unter dem Timer)"))
        self.p_note.setToolTip(_("Deine Notiz zu dieser Map – wird beim Tippen gespeichert. Leer = keine Notiz.") if on
                               else _tip("Eigene Notiz"))

    def show_profile(self, profile):
        """``profile``: mapprofile.Profile of the chosen map (None: no map, or the app sent none)."""
        if profile == self._profile:
            return
        self._profile = profile
        has = bool(profile and profile.rounds)
        self.p_empty.setVisible(profile is not None and not has)
        self.p_stats.setVisible(has)
        if not has:
            return
        for box, tile in zip(self.p_tiles, profile.tiles):
            box.show_fact(tile)
        for head, labels, data in ((self.p_killers_head, self.p_killers, profile.killers),
                                   (self.p_recent_head, self.p_recent, profile.recent)):
            head.setVisible(bool(data))
            for i, line in enumerate(labels):
                row = data[i] if i < len(data) else None
                for w, text in zip(line, row or [""] * len(line)):
                    w.set_full_text(text)
                    w.setVisible(row is not None)

    def eventFilter(self, obj, e):              # noqa: N802 – Qt's name
        if obj is self.detail and e.type() in (QEvent.Resize, QEvent.LayoutRequest):
            self._arrange_due()                         # the pane's own width counts; its buttons may have grown
        return super().eventFilter(obj, e)

    def _profile_beside(self, beside_tiles: bool) -> bool:
        return not beside_tiles and self.detail.width() >= PROFILE_BESIDE * qt_theme.current_zoom()

    def _arrange_profile(self, beside_tiles: bool):
        """The profile beside the picture when the pane stands instead of the tiles and is PROFILE_BESIDE wide (at
        the text zoom), else below it."""
        zoom = qt_theme.current_zoom()
        beside = self._profile_beside(beside_tiles)
        want = QBoxLayout.LeftToRight if beside else QBoxLayout.TopToBottom
        if self.p_media.direction() != want:
            self.p_media.setDirection(want)
        width = round(PROFILE_W * zoom) if beside else 16777215
        if self.p_profile.maximumWidth() != width:
            self.p_profile.setMinimumWidth(width if beside else 0)
            self.p_profile.setMaximumWidth(width)

    # ------------------------------------------------------------------ own note of the map shown big (1.8.54)
    def _note_typed(self):
        if self._note_key is None:
            return
        text = self.p_note.toPlainText()
        if len(text) > NOTE_CHARS:                     # the game shows four lines – more is cut while typing
            cur = self.p_note.textCursor()
            pos = min(cur.position(), NOTE_CHARS)
            self.p_note.blockSignals(True)
            self.p_note.setPlainText(text[:NOTE_CHARS])
            self.p_note.blockSignals(False)
            cur = self.p_note.textCursor()
            cur.setPosition(pos)
            self.p_note.setTextCursor(cur)
        self._note_saver.start()

    def _save_note(self):
        """The note typed so far to the app (settings, the overlay when that map is on display)."""
        if self._note_saver.isActive() or self._note_dirty():
            self._note_saver.stop()
            self._post("map_note", (self._note_key, self.p_note.toPlainText()))
            self._note_saved = self.p_note.toPlainText()

    def _note_dirty(self) -> bool:
        return self._note_key is not None and self.p_note.toPlainText() != getattr(self, "_note_saved", "")

    def _show_note(self, map_id, text):
        """The editor on another map: what was typed for the last one is saved first."""
        if map_id == self._note_key:
            return
        self._save_note()
        self._note_key = None                          # no save of the text set here
        self.p_note.setPlainText(text or "")
        self._note_saved = text or ""
        self._note_key = map_id
        self.p_note.setEnabled(map_id is not None)

    def show_in_game(self, key):
        self._clicker.stop()
        self._click_key = None
        self._post("show_map", tuple(key))

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape and self._detail_open:
            self.close_big()
            return
        super().keyPressEvent(e)

    def _detail_act(self, action: str):
        """A button of the detail pane: the same as that line of the tile's right-click menu."""
        if self._preview_key:
            self._post("map_action", (action, tuple(self._preview_key)))

    def _show_selected(self):
        if self._preview_key:
            self._post("show_map", tuple(self._preview_key))

    def show_preview(self, p):
        """p = (map_id, variant, name, realm, PIL picture or None, own note, mapprofile.Profile) or None (nothing
        selected); without the last fields no note and no profile."""
        self._show_note(p[0] if p else None, p[5] if p and len(p) > 5 else "")
        self.show_profile(p[6] if p and len(p) > 6 else None)
        key = tuple(p[:2]) if p else None
        if p is not None and key == self._preview_key and p[4] is self._preview_src:
            return
        self._preview_key, self._preview_src = key, (p[4] if p else None)
        _set(self.p_name, p[2] if p else _("Keine Map gewählt"))
        _set(self.p_realm, p[3] if p else "")
        self._show_info()
        self._show_fav()
        self.p_show.setEnabled(p is not None)
        self._scale_preview()

    def _show_fav(self):
        on = bool(self._preview_key) and self._preview_key[0] in self._favs
        self.p_fav.setEnabled(bool(self._preview_key))
        if self.p_fav.isChecked() != on:
            self.p_fav.setChecked(on)

    def _show_info(self):
        mark = self._marks.get(self._preview_key) if self._preview_key else None
        text = (mark[3] if len(mark) > 3 else mark[0]) if mark else ""     # 1.57.205: the own values (profile: rounds)
        _set(self.p_info, text)
        self.p_info.setVisible(bool(text))

    def _scale_preview(self):
        src = self._preview_src
        if src is None:
            self.p_pic.clear()
            return
        w, h = max(1, self.p_pic.width() - 12), max(1, self.p_pic.height() - 12)
        fit_h = max(1, min(h, round(w * src.height / src.width)))
        self.p_pic.setPixmap(pixmap_from_pil(src, fit_h, self.devicePixelRatioF()))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._low_due()
        self._arrange_due()
        self._fit_realms()
        self._scale_preview()

    def showEvent(self, e):                     # noqa: N802 – Qt's name
        super().showEvent(e)
        self._low_due()
        self._arrange_due()                             # a zoom changed while another page was on display

    def _pick_first(self):
        """Enter in the search field: the first map on display goes to the game (1.57.174: of what is shown – the realm
        picked or "Favoriten" did not count, and right after typing it was the search before)."""
        if self._search_due:
            self._enter_due = True                        # the hits of this text are on their way (show_maps)
            return
        tiles = self.visible_tiles()
        if tiles:
            self._post("show_map", tuple(tiles[0].key))

    # ------------------------------------------------------------------ from the app
    def show_maps(self, items, current, thumbs=None, recent=None, marks=None, style=None, found=None, favs=None):
        """items [(realm, label, map_id, variant)] of all maps, the map on display, picture paths, the map ids
        played last (newest first), ``marks`` {key: (info text, tooltip, has own values)} (1.2.18), ``style`` = the
        map style for the buttons (1.3.3), ``found`` = the keys the search matched (1.8.72; None: no search)."""
        if style is not None and style != self._style:
            self._style = style
            for key, b in self.style_btns.items():
                b.setChecked(key == style)
        if marks is not None and marks != self._marks:
            self._marks = dict(marks)
            for t in self._all_tiles():
                mark = self._marks.get(t.key)
                t.set_mark(*mark[:2]) if mark else t.set_mark("")
        recent = list(recent or [])
        items = list(items)
        changed = items != self._items
        recent_changed = recent != self._recent
        favs = set(favs) if favs is not None else self._favs
        favs_changed = favs != self._favs
        self._items, self._recent, self._favs = items, recent, favs
        if changed or recent_changed or favs_changed:
            self._fill_realms()
            self._show_fav()
        if changed:
            if self._realm is None or (self._realm not in (ALL_MAPS, RECENT, FAVS)
                                       and self._realm not in self.realm_keys()):
                realm = next((r for r, _l, m, v in self._items if current and (m, v) == tuple(current)), None)
                self._realm = realm or ALL_MAPS            # first look: the realm of the map on display
            self._select_realm(self._realm)
        if thumbs is not None and dict(thumbs) != self._thumbs:
            self._thumbs = dict(thumbs)                    # e.g. the dark pictures are made now: asked for below
        found = set(found) if found is not None else None
        self._found = found
        self._shown_current = current
        if changed:
            self._build_grid()                             # ends in _apply_filter → pictures requested
        elif recent_changed:
            self._build_recent()
        else:
            self._apply_filter()
        if self._enter_due and not self._search_due:
            self._enter_due = False
            self._pick_first()
