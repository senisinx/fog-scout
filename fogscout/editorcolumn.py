"""FSC-0080 (owner's pick, KONZEPT-002): the big editor's column on the right – four buttons, below them only what was picked;
„Mehr“ lists all the rest, one click shows its controls in the same column. Mixed into qt_editor.EditorWindow.

* whether a section is seen is decided in one place (``_section_show``): it is on the open page, and it fits just now
  (``_fit`` – a clip is marked, the recording has inputs …); a page without one that fits says why;
* the page changes by a click or by a tool (the rail, a key, a box in the picture), never because an answer came;
* a tool ends with the page of its settings; ``editor_layout`` keeps the page, the project does not know it."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QToolButton, QVBoxLayout

from . import qt_icons
from .i18n import N_, _

BUTTONS = (("censor", N_("Zensieren"), "censor", N_("Namen und anderes im Bild verdecken")),
           ("textzoom", N_("Text & Zoom"), "text", N_("Text, Pfeile und Formen, dazu die Kamerafahrt")),
           ("sound", N_("Ton"), "volume", N_("Tonquellen und Musik")),
           ("more", N_("Mehr"), "more", N_("Alle übrigen Funktionen")))
MORE = ((N_("Clip"), (("speed", N_("Tempo und rückwärts")), ("colour", N_("Helligkeit und Farbe")),
                      ("picture", N_("Ausschnitt und Blenden")), ("hold", N_("Standbild")))),
        (N_("Mehr Material"), (("inputs", N_("Eingaben einblenden")),)),
        (N_("Finden"), (("find", N_("Marken und Momente")), ("ai", N_("KI und Vorlagen")))),
        (N_("Ausgabe"), (("short", N_("Short mit Untertiteln")), ("export", N_("Format und Qualität")))))
SECTIONS = {"censor": ("censor",), "textzoom": ("draw", "zoom"), "sound": ("sound",), "more": (), "speed": ("clip",),
            "colour": ("colour",), "picture": ("picture",), "hold": ("hold",), "inputs": ("inputs",),
            "find": ("marks", "moments"), "ai": ("claude",), "short": ("short",), "export": ("export",)}
TITLES = {key: title for _group, rows in MORE for key, title in rows}
PAGE_OF = {sec: page for page, secs in SECTIONS.items() for sec in secs}
FOLDS = SECTIONS["textzoom"]                        # below „Mehr“ nothing folds: that would be a third click
TOOL_PAGE = {"crop": "picture", "draw": "textzoom", "censor": "censor"}      # a tool → the page of its settings
OF_A_CLIP = ("speed", "colour")                     # picked by hand without a marked clip: the one under the playhead
EMPTY = {"speed": N_("Einen Clip auf der Zeitleiste anklicken."), "colour": N_("Einen Clip auf der Zeitleiste anklicken."),
         "inputs": N_("Zu dieser Aufnahme gibt es keine aufgezeichneten Eingaben."),
         "find": N_("Keine Clips auf der Zeitleiste."),
         "short": N_("Diese Regler gelten für das Format „Short / TikTok (9:16)“.")}


def column_qss(c: dict, px, radius: int) -> str:
    return f"""
QFrame#pages {{ background: {c['panel']}; border: none; border-bottom: 1px solid {c['border']}; }}
QFrame#pagehead {{ background: {c['panel']}; border: none; }}
QToolButton#page {{ background: transparent; border: none; border-bottom: 2px solid transparent; padding: 6px 0 4px 0;
    color: {c['dim']}; font-size: {px}; font-weight: 700; }}
QToolButton#page:hover {{ color: {c['head']}; background: {c['hover']}; }}
QToolButton#page:checked {{ color: {c['head']}; border-bottom-color: {c['accent']}; }}
QFrame#panel QPushButton#entry {{ background: transparent; border: none; border-radius: {radius}px; padding: 7px 8px; text-align: left;
    color: {c['fg']}; }}
QFrame#panel QPushButton#entry:hover {{ background: {c['hover']}; color: {c['head']}; }}
"""


class PageButton(QToolButton):
    """One of the four: sign above word."""

    def __init__(self, word: str, tip: str):
        super().__init__()
        self.word = word
        self.setObjectName("page")
        self.setText(word.replace("&", "&&"))
        self.setAccessibleName(word)
        self.setToolTip(tip)
        self.setCheckable(True)
        self.setFocusPolicy(Qt.NoFocus)                    # the keys stay with the window
        self.setCursor(Qt.PointingHandCursor)
        self.setIconSize(QSize(18, 18))
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)

    def need(self) -> int:
        self.ensurePolished()
        return self.fontMetrics().horizontalAdvance(self.word) + 8


class PageBar(QFrame):
    """The four in one row, each as wide as its word asks."""

    def __init__(self, colours: dict, ratio: float, picked):
        super().__init__()
        self.setObjectName("pages")
        c, self.btns = colours, {}
        lay = self._lay = QHBoxLayout(self)
        lay.setContentsMargins(4, 0, 4, 0)
        lay.setSpacing(0)
        self.group = QButtonGroup(self)
        for key, word, sign, tip in BUTTONS:
            b = PageButton(_(word), _(tip))
            b.setIcon(qt_icons.icon(sign, c["dim"], c["head"], c["fg_dis"], c["head"], size=18, ratio=ratio))
            b.clicked.connect(lambda _c=False, k=key: picked(k))
            self.group.addButton(b)
            self.btns[key] = b
            lay.addWidget(b, 1)

    def showEvent(self, e):                                # the sheet of the window has set the font by now
        super().showEvent(e)
        for b in self.btns.values():
            self._lay.setStretchFactor(b, b.need())


class ColumnMixin:
    def _column_init(self):
        kept = self._layout.get("page")
        self.page = kept if isinstance(kept, str) and kept in SECTIONS else "censor"
        self._back = "more" if self.page in TITLES else None      # where „Zurück“ leads (None: one of the four)
        self._fits = {}                     # section → does it fit just now (without an entry: it always does)

    def _column_head(self, colours):
        """The four buttons, and below them the head of a page of „Mehr“."""
        self.page_bar = PageBar(colours, self.ratio, self.pick_page)
        self.page_head = QFrame()
        self.page_head.setObjectName("pagehead")
        lay = QVBoxLayout(self.page_head)
        lay.setContentsMargins(8, 6, 14, 0)
        lay.setSpacing(2)
        self.back_btn = QPushButton("")
        self.back_btn.setObjectName("entry")
        self.back_btn.setIcon(qt_icons.icon("chevron_left", colours["dim"], colours["head"], size=12, ratio=self.ratio))
        self.back_btn.setFocusPolicy(Qt.NoFocus)
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.clicked.connect(self._page_back)
        self.page_title = QLabel("")
        self.page_title.setTextFormat(Qt.PlainText)
        self.page_title.setProperty("class", "title")
        self.page_title.setContentsMargins(6, 2, 0, 0)
        self.page_title.setWordWrap(True)
        lay.addWidget(self.back_btn)
        lay.addWidget(self.page_title)
        return self.page_bar, self.page_head

    def _column_body(self, lay):
        """The list of „Mehr“, and what a page says that has nothing to show."""
        self.more_list, self.more_btns = QFrame(), {}
        rows = QVBoxLayout(self.more_list)
        rows.setContentsMargins(8, 4, 8, 10)
        rows.setSpacing(0)
        for group, entries in MORE:
            head = QLabel(_(group).upper())
            head.setTextFormat(Qt.PlainText)
            head.setProperty("class", "section")
            head.setContentsMargins(6, 10, 0, 4)
            rows.addWidget(head)
            for key, title in entries:
                b = self.more_btns[key] = self._btn(rows, _(title), lambda _c=False, k=key: self.pick_page(k))
                b.setObjectName("entry")
                b.setCursor(Qt.PointingHandCursor)
        self.page_empty = QLabel("")
        self.page_empty.setTextFormat(Qt.PlainText)
        self.page_empty.setProperty("class", "dim")
        self.page_empty.setWordWrap(True)
        self.page_empty.setContentsMargins(14, 10, 14, 6)
        self.short_mode_btn = QPushButton(_("Format „Short / TikTok (9:16)“ einstellen"))
        self.short_mode_btn.setFocusPolicy(Qt.NoFocus)
        self.short_mode_btn.clicked.connect(self._short_mode)
        line = QHBoxLayout()
        line.setContentsMargins(14, 0, 14, 0)
        line.addWidget(self.short_mode_btn)
        line.addStretch()
        lay.addWidget(self.more_list)
        lay.addWidget(self.page_empty)
        lay.addLayout(line)

    # ---- what is seen
    def _fit(self, key: str, on: bool):
        self._fits[key] = bool(on)
        self._section_show(key)
        self._empty_show()

    def _section_show(self, key: str):
        """The one place that shows or hides a section."""
        sec = getattr(self, "sections", {}).get(key)
        if sec is not None:
            sec.setVisible(self._fits.get(key, True) and PAGE_OF[key] == self.page)

    def _empty_show(self):
        empty = self.page in EMPTY and not any(self._fits.get(s, True) for s in SECTIONS[self.page])
        self.page_empty.setText(_(EMPTY[self.page]) if empty else "")
        self.page_empty.setVisible(empty)
        self.short_mode_btn.setVisible(empty and self.page == "short")

    def _page_show(self):
        for key in self.sections:
            self._section_show(key)
        self.page_bar.btns[self.page if self.page in self.page_bar.btns else "more"].setChecked(True)
        self.more_list.setVisible(self.page == "more")
        self.page_title.setText(_(TITLES.get(self.page, "")) if self.page in TITLES else "")
        self.page_title.setVisible(self.page in TITLES)
        if self._back is not None:
            self.back_btn.setText(_("Zurück zu {page}", page=_(TITLES.get(self._back, "Mehr"))))
        self.back_btn.setVisible(self._back is not None)
        self.page_head.setVisible(self._back is not None)
        self._empty_show()

    # ---- the page changes
    def set_page(self, page: str, back: str | None = None):
        """Opens ``page``; ``back`` = the page it was opened from, where that is not „Mehr“."""
        if page not in SECTIONS:
            return
        self._back = back or ("more" if page in TITLES else None)
        if page != self.page:
            self.page = page
            fw = self.focusWidget()
            if fw is not None and self.insp_area.isAncestorOf(fw):
                self.setFocus()                                    # a field goes away: the keys are the window's again
            if self.mode != "select" and TOOL_PAGE.get(self.mode) != page:
                self.mode_btns["select"].setChecked(True)         # a tool ends where its settings are no longer seen
            if page != "textzoom":
                self._zoom_leave()
            self.insp_area.verticalScrollBar().setValue(0)
            self._layout_changed()
        if page == "censor" and self._short_view:
            self.short_view_box.setChecked(False)                  # the boxes are on the recording's picture
        self._page_show()

    def pick_page(self, page: str):
        """The user's own click. Only then a clip is marked or the format changed for it – not when the editor opens with the
        page of last time: Entf would delete a clip nobody marked."""
        self.set_page(page)
        if page in OF_A_CLIP:
            self._mark_here()
        elif page == "short":
            self._short_mode()

    def _page_back(self):
        """From „Short“ the format stays what it is – and that is said."""
        if self.page == "short" and self.mode_box.currentData() == "shorts":
            self.status.setText(_("Das Format bleibt „Short / TikTok (9:16)“ – ändern unter „Format und Qualität“."))
        self.set_page(self._back or "more")

    def _mark_here(self):
        """Without a marked clip the one under the playhead is marked; (index, clip) of the marked one, else (None, None)."""
        if self._fx_part()[1] is None and self.parts and not self._edit_locked():
            i = self._clip_at_playhead()[0]
            if i is not None:
                self.timeline.select(i)
        return self._fx_part()

    def _short_mode(self):
        i = self.mode_box.findData("shorts")
        if i >= 0 and i != self.mode_box.currentIndex() and not self._edit_locked():
            self.mode_box.setCurrentIndex(i)

    def show_ai(self):
        """The pointer in „Exportieren“: the page with everything of the service, also when the column was folded away."""
        self.insp_btn.setChecked(True)
        self.set_page("ai")
