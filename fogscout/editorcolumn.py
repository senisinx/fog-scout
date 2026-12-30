"""FSC-0080 (owner's pick, KONZEPT-002): the big editor's column on the right – four buttons, below them only what was picked;
„Mehr“ lists all the rest, one click shows its controls in the same column. Mixed into qt_editor.EditorWindow.

* whether a section is seen is decided in one place (``_section_show``): it is on the open page, and it fits just now
  (``_fit`` – a clip is marked, the recording has inputs …); a page without one that fits says why;
* the page changes by a click or by a tool (a key, a box in the picture), never because an answer came;
* a tool ends with the page of its settings; ``editor_layout`` keeps the page, the project does not know it;
* „Mehr“ is searched by what a function is called on the screen, in German or in English, and by the words people use for it
  (``ALSO``); up to ``PINS`` of its pages have a button of their own in a second row."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (QAbstractButton, QButtonGroup, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSizePolicy,
                               QToolButton, QVBoxLayout)

from . import i18n, palette, qt_icons
from .i18n import N_, _
from .qt_layouts import forget_items

BUTTONS = (("censor", N_("Zensieren"), "censor", N_("Namen und anderes im Bild verdecken")),
           ("textzoom", N_("Text & Zoom"), "text", N_("Text, Pfeile und Formen, dazu die Kamerafahrt")),
           ("sound", N_("Ton"), "volume", N_("Tonquellen und Musik")),
           ("more", N_("Mehr"), "more", N_("Alle übrigen Funktionen")))
MORE = ((N_("Clip"), (("speed", N_("Tempo und rückwärts")), ("colour", N_("Helligkeit und Farbe")),
                      ("picture", N_("Ausschnitt und Blenden")), ("hold", N_("Standbild")))),
        (N_("Mehr Material"), (("media", N_("Weitere Aufnahmen (Montage)")), ("inputs", N_("Eingaben einblenden")))),
        (N_("Finden"), (("find", N_("Marken und Momente")), ("ai", N_("KI und Vorlagen")))),
        (N_("Ausgabe"), (("short", N_("Short mit Untertiteln")), ("export", N_("Format und Qualität")))))
SECTIONS = {"censor": ("censor",), "textzoom": ("draw", "zoom"), "sound": ("sound",), "more": (), "speed": ("clip",),
            "colour": ("colour",), "picture": ("picture",), "hold": ("hold",), "media": (), "inputs": ("inputs",),
            "find": ("marks", "moments"), "ai": ("claude",), "short": ("short",), "export": ("export",)}
TITLES = {key: title for _group, rows in MORE for key, title in rows}
PAGE_OF = {sec: page for page, secs in SECTIONS.items() for sec in secs}
FOLDS = SECTIONS["textzoom"]                        # below „Mehr“ nothing folds: that would be a third click
TOOL_PAGE = {"crop": "picture", "draw": "textzoom", "censor": "censor"}      # a tool → the page of its settings
OF_A_CLIP = ("speed", "colour")                     # picked by hand without a marked clip: the one under the playhead
EMPTY = {"speed": N_("Einen Clip auf der Zeitleiste anklicken."), "colour": N_("Einen Clip auf der Zeitleiste anklicken."),
         "media": N_("Eine Aufnahme aus der Bibliothek links auf die Zeitleiste ziehen: Sie wird angehängt."),
         "inputs": N_("Zu dieser Aufnahme gibt es keine aufgezeichneten Eingaben."),
         "find": N_("Keine Clips auf der Zeitleiste."),
         "short": N_("Diese Regler gelten für das Format „Short / TikTok (9:16)“.")}

PINS = 2
SHORT = {"speed": N_("Tempo"), "colour": N_("Farbe"), "picture": N_("Ausschnitt"), "hold": N_("Standbild"), "media": N_("Montage"),
         "inputs": N_("Eingaben"),
         "find": N_("Marken"), "ai": N_("KI"), "short": N_("Short"), "export": N_("Format")}          # on the button of a pinned page
# what people type that stands on no control: per page and language (searched: the language shown, German, English)
ALSO = {
    "censor": {"de": "verpixeln unkenntlich schwärzen abdecken verstecken anonym name chat datenschutz",
               "en": "blur pixelate hide redact cover anonymous name chat privacy",
               "it": "sfocare pixelare nascondere coprire oscurare anonimo nome chat privacy",
               "ru": "размыть пикселизация скрыть закрыть замазать анонимно имя ник чат",
               "zh": "模糊 马赛克 遮挡 隐藏 匿名 名字 聊天 隐私", "ja": "ぼかし モザイク 隠す 匿名 名前 チャット プライバシー",
               "ko": "흐리게 모자이크 숨기기 익명 이름 채팅 개인정보"},
    "textzoom": {"de": "beschriften schreiben pfeil malen einkreisen markieren kreis kamerafahrt vergrössern heranzoomen",
                 "en": "caption write arrow paint circle highlight annotate camera enlarge magnify",
                 "it": "scritta scrivere freccia dipingere cerchio evidenziare annotare camera ingrandire",
                 "ru": "надпись писать стрелка рисунок круг выделить камера увеличить приблизить",
                 "zh": "标注 写字 箭头 画 圆圈 标记 镜头 放大", "ja": "書く 注釈 矢印 描く 丸 強調 カメラ 拡大",
                 "ko": "글자 쓰기 화살표 그리기 원 강조 카메라 확대"},
    "sound": {"de": "audio lautstärke leiser lauter stumm lied song stimme mikro",
              "en": "audio volume quieter louder mute song voice mic",
              "it": "audio volume muto canzone voce micro", "ru": "аудио громкость тише громче песня голос микрофон",
              "zh": "音频 音量 静音 歌曲 语音 麦克风", "ja": "オーディオ 音量 ミュート 曲 声 マイク", "ko": "오디오 음량 볼륨 음소거 노래 목소리 마이크"},
    "speed": {"de": "geschwindigkeit zeitlupe zeitraffer schneller langsamer umkehren rückwärts",
              "en": "slow motion slowmo timelapse faster slower reverse backwards",
              "it": "rallentatore accelerare rallentare veloce lento inverso contrario",
              "ru": "замедление ускорение быстрее медленнее обратно задом наперёд", "zh": "慢动作 快进 加速 减速 倒放 反向",
              "ja": "スローモーション 早送り 速く 遅く 逆再生", "ko": "슬로모션 빨리감기 빠르게 느리게 역재생 거꾸로"},
    "colour": {"de": "heller dunkler licht filter schwarzweiss farbkorrektur", "en": "brighter darker light filter black white grading color",
               "it": "chiaro scuro luce filtro bianco nero", "ru": "светлее темнее свет фильтр чёрно-белый цветокоррекция",
               "zh": "变亮 变暗 光线 滤镜 黑白 调色", "ja": "明るく 暗く 光 フィルター 白黒 色補正", "ko": "밝게 어둡게 빛 필터 흑백 색보정"},
    "picture": {"de": "zuschneiden beschneiden rand übergang fade schwarz", "en": "trim cut edges crop transition fade black",
                "it": "tagliare bordi transizione dissolvenza nero", "ru": "обрезать кадрирование края переход затемнение чёрный",
                "zh": "剪裁 边缘 过渡 淡入淡出 黑场", "ja": "トリミング 切り抜き 端 切り替え フェード 黒", "ko": "잘라내기 자르기 가장자리 전환 페이드 검은색"},
    "hold": {"de": "pause einfrieren anhalten foto", "en": "pause freeze frame stop still photo", "it": "pausa congelare fermare foto",
             "ru": "пауза заморозить остановить фото", "zh": "暂停 定格 冻结 照片", "ja": "一時停止 フリーズ 止める 写真", "ko": "일시정지 멈춤 고정 사진"},
    "media": {"de": "bibliothek aufnahme video datei hinzufügen anhängen einfügen zusammenfügen verbinden mehrere",
              "en": "library recording video file add append insert join combine merge several",
              "it": "libreria registrazione video file aggiungere accodare unire combinare più",
              "ru": "библиотека запись видео файл добавить вставить соединить объединить несколько",
              "zh": "媒体库 素材库 录像 视频 文件 添加 插入 拼接 合并 多个", "ja": "ライブラリ 録画 動画 ファイル 追加 挿入 つなげる 結合 複数",
              "ko": "라이브러리 녹화 동영상 파일 추가 삽입 이어붙이기 합치기 여러"},
    "inputs": {"de": "tastatur maus controller tastendruck wasd", "en": "keyboard mouse controller keys pressed wasd",
               "it": "tastiera mouse controller tasti wasd", "ru": "клавиатура мышь геймпад клавиши кнопки wasd",
               "zh": "键盘 鼠标 手柄 按键", "ja": "キーボード マウス コントローラー キー", "ko": "키보드 마우스 컨트롤러 키"},
    "find": {"de": "f8 haken down jagd ereignis lesezeichen springen langweilig ladezeit", "en": "f8 hook down chase event bookmark jump boring loading",
             "it": "f8 gancio a terra inseguimento evento segnalibro saltare noioso caricamento",
             "ru": "f8 крюк погоня событие закладка перейти скучно загрузка", "zh": "f8 挂钩 倒地 追逐 事件 书签 跳转 加载",
             "ja": "f8 フック ダウン チェイス イベント ブックマーク ジャンプ ロード", "ko": "f8 갈고리 다운 추격 이벤트 북마크 이동 로딩"},
    "ai": {"de": "chatgpt claude gemini automatisch assistent thumbnail überschrift beste", "en": "chatgpt claude gemini automatic assistant thumbnail headline best",
           "it": "chatgpt claude gemini automatico assistente miniatura titolo migliori", "ru": "chatgpt claude gemini нейросеть автоматически помощник превью заголовок лучшее",
           "zh": "chatgpt claude gemini 人工智能 自动 助手 缩略图 标题 精彩", "ja": "chatgpt claude gemini 人工知能 自動 アシスタント サムネイル タイトル 名場面",
           "ko": "chatgpt claude gemini 인공지능 자동 도우미 썸네일 제목 하이라이트"},
    "short": {"de": "tiktok reels youtube instagram hochkant hochformat handy", "en": "tiktok reels youtube instagram vertical portrait phone captions",
              "it": "tiktok reels youtube instagram verticale telefono didascalie", "ru": "tiktok reels youtube instagram вертикальный телефон титры",
              "zh": "抖音 tiktok reels youtube instagram 竖屏 手机", "ja": "tiktok reels youtube instagram 縦 スマホ テロップ",
              "ko": "틱톡 tiktok reels youtube instagram 세로 휴대폰 자막"},
    "export": {"de": "speichern rendern auflösung dateigrösse mb qualität discord ordner", "en": "save render resolution file size mb quality discord folder",
               "it": "salvare renderizzare risoluzione dimensione file mb qualità discord cartella",
               "ru": "сохранить рендер разрешение размер файла мб качество discord папка", "zh": "保存 渲染 分辨率 文件大小 质量 文件夹",
               "ja": "保存 書き出し 解像度 ファイルサイズ 画質 フォルダー", "ko": "저장 렌더링 해상도 파일 크기 화질 폴더"}}


def also(page: str) -> str:
    """The other words for ``page``: the language shown, German and English."""
    return " ".join(ALSO[page][code] for code in dict.fromkeys((i18n.current(), "de", "en")))


def search(query: str, entries) -> list:
    """The pages (palette.Entry) that ``query`` finds, best first: a hit in the title counts twice, and what only looks like a
    typo is left out where something really has the word."""
    memo, found, need = {}, [], (len(query.split()) + 1) // 2
    for least in dict.fromkeys((0, need)):                 # nothing has every word: half of them
        for i, e in enumerate(entries):
            s = palette.score(query, e, memo, least)
            if s:
                title = palette.score(query, palette.Entry(e.kind, e.id, e.title, words=i18n.other(e.title)), memo)
                found.append((s >= 2 or least, s + title, -i, e.id))
        if found:
            break
    sure = [f for f in found if f[0]] or found
    return [key for _sure, _s, _i, key in sorted(sure, key=lambda f: f[1:3], reverse=True)]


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
QToolButton#pin {{ background: transparent; border: none; border-radius: {radius}px; padding: 6px; }}
QToolButton#pin:hover {{ background: {c['hover']}; }}
"""


class PageButton(QToolButton):
    """One of the four: sign above word; or of the pinned ones: the word."""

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


class PinBar(QFrame):
    """The pinned pages in a second row, so the four above never move."""

    def __init__(self, group, picked):
        super().__init__()
        self.setObjectName("pages")
        self.btns = {}
        self._lay = QHBoxLayout(self)
        self._lay.setContentsMargins(4, 0, 4, 0)
        self._lay.setSpacing(0)
        for key, word in SHORT.items():
            b = self.btns[key] = PageButton(_(word), _(TITLES[key]))
            b.setParent(self)
            b.setToolButtonStyle(Qt.ToolButtonTextOnly)
            b.clicked.connect(lambda _c=False, k=key: picked(k))
            b.hide()
            group.addButton(b)

    def show_pins(self, pins):
        for b in self.btns.values():
            self._lay.removeWidget(b)
            b.hide()
        for key in pins:
            self._lay.addWidget(self.btns[key], 1)
            self.btns[key].show()
        self.setVisible(bool(pins))


class ColumnMixin:
    def _column_init(self):
        kept = self._layout.get("pins")
        self.pins = list(dict.fromkeys(k for k in kept if isinstance(k, str) and k in TITLES))[:PINS] if isinstance(kept, list) else []
        self._found = None                  # page → what the search knows of it (built with the first letter)
        kept = self._layout.get("page")
        self.page = kept if isinstance(kept, str) and kept in SECTIONS else "censor"
        if self.page == "media":            # it is about the library, and that opens by a click only
            self.page = "more"
        self._back = "more" if self.page in TITLES else None      # where „Zurück“ leads (None: one of the four)
        self._fits = {}                     # section → does it fit just now (without an entry: it always does)

    def _column_head(self, colours):
        """The four buttons, the pinned ones, and below them the head of a page of „Mehr“."""
        self.page_bar = PageBar(colours, self.ratio, self.pick_page)
        self.pin_bar = PinBar(self.page_bar.group, self.pick_page)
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
        return self.page_bar, self.pin_bar, self.page_head

    def _column_body(self, lay):
        """The list of „Mehr“, and what a page says that has nothing to show."""
        self.more_list, self.more_btns, self.pin_btns, self.found_btns = QFrame(), {}, {}, {}
        self._more_rows, self._more_heads = {}, []
        rows = self._more_lay = QVBoxLayout(self.more_list)
        rows.setContentsMargins(8, 10, 8, 10)
        rows.setSpacing(0)
        self.more_search = QLineEdit()
        self.more_search.setPlaceholderText(_("Funktion suchen …"))
        self.more_search.setToolTip(_("Findet jede Funktion rechts, auch unter anderen Wörtern (Strg+F)."))
        self.more_search.setClearButtonEnabled(True)
        self.more_search.setFocusPolicy(Qt.ClickFocus)
        self.more_search.textChanged.connect(self._more_show)
        self.more_search.returnPressed.connect(self._more_first)
        line = QHBoxLayout()
        line.setContentsMargins(6, 0, 6, 0)
        line.addWidget(self.more_search)
        rows.addLayout(line)
        for group, entries in MORE:
            head = QLabel(_(group).upper())
            head.setTextFormat(Qt.PlainText)
            head.setProperty("class", "section")
            head.setContentsMargins(6, 10, 0, 4)
            rows.addWidget(head)
            self._more_heads.append(head)
            for key, title in entries:
                self._more_row(key, _(title), self.more_btns)
        for key, word, _sign, _tip in BUTTONS[:-1]:                # found by the search, not listed: they have their button
            self._more_row(key, _(word), self.found_btns)
        self._more_order = [rows.itemAt(i).widget() for i in range(1, rows.count())]
        forget_items(rows)
        self.more_none = QLabel(_("Nichts gefunden"))
        self.more_none.setTextFormat(Qt.PlainText)
        self.more_none.setProperty("class", "dim")
        self.more_none.setContentsMargins(6, 12, 6, 0)
        rows.addWidget(self.more_none)
        self._more_show()
        self._pins_show()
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

    def _more_row(self, key, title, btns):
        """One line of the list: the page, and the pin at its end."""
        row = self._more_rows[key] = QFrame()
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        b = btns[key] = self._btn(lay, title.replace("&", "&&"), lambda _c=False, k=key: self.pick_page(k))
        b.setObjectName("entry")
        b.setCursor(Qt.PointingHandCursor)
        b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        if key in TITLES:
            pin = self.pin_btns[key] = QToolButton()
            pin.setObjectName("pin")
            pin.setIconSize(QSize(14, 14))
            pin.setFocusPolicy(Qt.NoFocus)
            pin.setCursor(Qt.PointingHandCursor)
            pin.clicked.connect(lambda _c=False, k=key: self.toggle_pin(k))
            lay.addWidget(pin)
        self._more_lay.addWidget(row)

    # ---- the search
    def _more_entries(self) -> list:
        """What the search knows of each page: its title, the program's own words on its controls (never a text of the user's) and
        the words of ``ALSO`` – so a control is found from the day it is there."""
        if self._found is None:
            self._found = []
            for key in (k for k in SECTIONS if k in self._more_rows):              # the first four win where two are as good
                title = _(TITLES[key]) if key in TITLES else self.page_bar.btns[key].word
                words = {also(key), i18n.other(title)}
                for sec in (self.sections[s] for s in SECTIONS[key]):
                    for w in sec.findChildren(QAbstractButton) + sec.findChildren(QLabel) + sec.findChildren(QComboBox):
                        if isinstance(w, QLabel) and w.wordWrap() and w.property("class") != "group":
                            continue                               # an explanation, not a name
                        for text in ([w.itemText(i) for i in range(w.count())] if isinstance(w, QComboBox) else
                                     [w.text() or w.toolTip().split(" – ")[0], w.accessibleName()]):
                            text = text.replace("&&", "&")
                            if i18n.is_program_text(text):
                                words |= {text, i18n.other(text)}
                self._found.append(palette.Entry("page", key, title, words=" ".join(sorted(words))).prepare())
        return self._found

    def _more_show(self, *_a):
        """The list in its groups – or, while something is typed, what was found, best first."""
        query = self.more_search.text().strip()
        hits = self.more_hits = search(query, self._more_entries()) if query else []
        for w in self._more_order:
            self._more_lay.removeWidget(w)
        order = [self._more_rows[k] for k in hits] if query else self._more_order
        for i, w in enumerate(order + [w for w in self._more_order if w not in order], 1):
            self._more_lay.insertWidget(i, w)
        for head in self._more_heads:
            head.setVisible(not query)
        for key, row in self._more_rows.items():
            row.setVisible(key in hits if query else key in TITLES)
        self.more_none.setVisible(bool(query) and not hits)

    def _more_first(self):
        if self.more_hits:
            self.pick_page(self.more_hits[0])

    def search_functions(self):
        """Strg+F: the search of „Mehr“, wherever the user is."""
        if self._fullscreen is not None:
            self.toggle_fullscreen()
        self.insp_btn.setChecked(True)
        self.set_page("more")
        self.insp_area.verticalScrollBar().setValue(0)
        self.more_search.setFocus()
        self.more_search.selectAll()

    # ---- the pins
    def toggle_pin(self, key: str):
        if key in self.pins:
            self.pins.remove(key)
        elif key in TITLES and len(self.pins) < PINS:
            self.pins.append(key)
        self._pins_show()
        self._layout_changed()

    def _pins_show(self):
        self.pin_bar.show_pins(self.pins)
        full = len(self.pins) >= PINS
        for key, b in self.pin_btns.items():
            on = key in self.pins
            b.setIcon(qt_icons.icon("pinned" if on else "pin", self.colours["head" if on else "dim"], self.colours["head"],
                                    self.colours["fg_dis"], size=14, ratio=self.ratio))
            b.setEnabled(on or not full)
            tip = (_("Oben nicht mehr anheften") if on else _("Höchstens zwei – zuerst eine andere Nadel lösen.") if full
                   else _("Oben anheften: eigener Knopf unter den vier"))
            b.setToolTip(tip)
            b.setAccessibleName(f"{_(TITLES[key])} – {tip}")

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
        own = self.pin_bar.btns if self.page in self.pins else self.page_bar.btns
        own[self.page if self.page in own else "more"].setChecked(True)
        if self.page != "more":
            self.more_search.clear()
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
                self._set_mode("select")         # a tool ends where its settings are no longer seen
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
        elif page == "media":
            self.lib_btn.setChecked(True)

    def show_more(self):
        """The column was folded away: with „Mehr“ in one click."""
        self.insp_btn.setChecked(True)
        self.set_page("more")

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
