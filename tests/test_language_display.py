"""FSC-0027: what is drawn in every UI language – no character of a card by a font that lacks it (it comes out as a
box, or as nothing with the bundled Inter), and measured with the font it is drawn with."""
import os
import subprocess
import sys
from types import SimpleNamespace

import pytest
from PIL import Image, ImageDraw, ImageFont

from fogscout import app_timers, charts, duel, i18n, overlay_render, shorts, sysinfo, sysview, timers
from fogscout.config import DEFAULTS
from fogscout.i18n import _

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ("de", "en", "it", "ru", "zh", "ja", "ko")
SIGNS = {"zh": "图计时", "ja": "タイマー図", "ko": "타이머"}        # a language's own signs: is there a font for them here?
WORDS = {"de": "Größe Übung", "en": "Chase clip", "it": "Perché così", "ru": "Погоня на поле", "zh": "玉米地里的追逐",
         "ja": "トウモロコシ畑の追跡", "ko": "옥수수밭 추격"}


@pytest.fixture(params=LANGS)
def lang(request):
    code = request.param
    if any(overlay_render._has_glyph(overlay_render.font_for(overlay_render._font(20), ch), ch) is False
           for ch in SIGNS.get(code, "")):
        assert sys.platform != "win32", "Windows has fonts for " + code
        pytest.skip("no font for %s on this PC" % code)
    before = i18n.current()
    i18n.set_language(code)
    shorts.text_picture.cache_clear()
    yield code
    i18n.set_language(before)


@pytest.fixture
def lacking(monkeypatch):
    """{(what, font file, character)} – every character drawn or measured with a font that has no picture for it."""
    seen, probing = set(), []
    real_has = overlay_render._has_glyph

    def has(font, ch):
        probing.append(1)
        try:
            return real_has(font, ch)
        finally:
            probing.pop()
    monkeypatch.setattr(overlay_render, "_has_glyph", has)
    for name in ("getmask2", "getlength", "getbbox"):
        real = getattr(ImageFont.FreeTypeFont, name)

        def spy(self, text, *a, _real=real, _name=name, **kw):
            if not probing:
                seen.update((_name, str(self.path), ch) for ch in str(text) if not has(self, ch))
            return _real(self, text, *a, **kw)
        monkeypatch.setattr(ImageFont.FreeTypeFont, name, spy)
    overlay_render._GLYPHS.clear()                 # what an earlier test drew is asked for again
    overlay_render._CHAR_LEN.clear()
    return seen


def _overlay(code):
    return dict(DEFAULTS["overlay"], timer_own_name=WORDS[code][:8])


def _charts(code, dense=False):
    return charts.draw([charts.sample(c) for c in charts.IDS], 300, charts.Look(dense=dense))


def _timers(code):
    o = _overlay(code)
    return app_timers.picture(o, timers.sample(o) + [timers.hook_sample()], 1440, 400, None, editing=True)


def _duel(code):
    chase, now = duel.sample()
    duel.picture(None, 0, 110, labels=duel.names({"duel_me": WORDS[code], "duel_them": WORDS[code]}))
    return duel.picture(chase, now, 110, labels=duel.names(_overlay(code)), editing=True)


def _system(code):
    snap = sysinfo.Snapshot(fps=141.0, gpu_temp=77.0, gpu_hot=91.0, cpu_temp=63.0, gpu_load=97.0, cpu_load=41.0,
                            vram_used=7.9, vram_total=12.0, ram_used=15.2, ram_total=32.0, throttle="thermal",
                            cpu_throttle="thermal", gpu_power=212.0, cpu_power=88.0, core_max=93.0)
    for view in ("curves", "meters"):
        sysview.draw(view, snap, sysview.sample_history())
    return sysview.draw("compact", snap)


def _infos(code, img=None):
    return overlay_render.add_info(img or Image.new("RGBA", (40, 40)), "04:31", WORDS[code], 518, ping=34,
                                   note=WORDS[code], record=_("Heute"), memo=(WORDS[code],),
                                   last=(WORDS[code], WORDS[code] + " 0"))


def _waiting(code, img=None):
    return overlay_render.add_info(img or Image.new("RGBA", (1, 1)), "", "", 518, status=(
        _("Warte auf Map"), WORDS[code] + " · 00:47"), memo=(WORDS[code],))


def _caption(code):
    return overlay_render.compose(Image.new("RGBA", (300, 300)), 400, WORDS[code], True, False)


CARDS = {"charts": _charts, "charts dense": lambda c: _charts(c, True), "timers": _timers, "1v1": _duel, "system": _system,
         "infos": _infos, "waiting": _waiting, "caption": _caption,
         "shorts": lambda c: shorts.text_picture(WORDS[c] + " GG", 64, 600)}


@pytest.mark.parametrize("card", CARDS)
def test_every_character_of_a_card_comes_from_a_font_that_has_it(lang, card, lacking):
    assert CARDS[card](lang) is not None
    assert not lacking, sorted(lacking)[:12]


def test_the_check_sees_a_missing_character(lacking):
    """The counter-check: Inter (bundled, Latin only) asked for a Russian letter."""
    from fogscout.skin import inter
    ImageDraw.Draw(Image.new("L", (50, 50))).text((0, 0), "aЖ", font=inter("Bold", 20))
    assert {(what, ch) for what, _path, ch in lacking} == {("getmask2", "Ж")}


@pytest.mark.parametrize("card", (_infos, _waiting))
def test_the_lines_of_the_classic_cards_are_not_cut_off(lang, card):
    """Drawn once as it is and once below a map so wide that nothing can be cut: the same width of text."""
    def ink(pic):
        box = pic.getchannel("A").point(lambda a: 255 if a > 200 else 0).getbbox()
        return box[2] - box[0]
    tight, wide = card(lang, Image.new("RGBA", (1, 40))), card(lang, Image.new("RGBA", (3000, 40)))
    assert ink(tight) == ink(wide)
    left, _top, right, _bottom = tight.getchannel("A").point(lambda a: 255 if a > 200 else 0).getbbox()
    assert abs(left - (tight.width - right)) <= 0.05 * tight.width                # and in the middle


def test_a_title_in_any_script_is_visible(lang):
    """Shorts and the picture before a clip: Inter drew nothing at all for these – every word has to leave ink."""
    pic = shorts.text_picture(WORDS[lang], 64, 3000)
    solid = pic.getchannel("A").point(lambda a: 255 if a > 200 else 0)
    n = sum(1 for ch in WORDS[lang] if ch.strip())
    cols = [solid.crop((x, 0, x + 1, pic.height)).getbbox() is not None for x in range(pic.width)]
    assert sum(cols) > 0.6 * pic.width and pic.width > n * 20


def test_a_long_title_stays_within_its_width(lang):
    """Chinese and Japanese are written without spaces: a title ran out of the picture on both sides."""
    pic = shorts.text_picture((WORDS[lang] + " ") * 2 + WORDS[lang] * (3 if lang in ("zh", "ja") else 1), 64, 420)
    assert pic.width <= 420 + 2 * max(2, int(64 * shorts.STROKE)) + 4


def test_a_text_the_font_has_is_drawn_and_measured_by_pillow_as_before():
    """German, English, Italian (and Russian where the font has it): not one pixel different."""
    font = overlay_render._font(23)
    for text in ("", "Größe – „Übung“", "WAVE AV 12.5", "Погоня"):
        for anchor in ("la", "ls", "lm", "rm", "ms", "mm", "md"):
            a, b = Image.new("RGBA", (400, 80)), Image.new("RGBA", (400, 80))
            ImageDraw.Draw(a).text((200, 40.5), text, font=font, fill=(200, 100, 50, 255), anchor=anchor, stroke_width=2,
                                   stroke_fill=(0, 0, 0, 200))
            overlay_render.draw_text(ImageDraw.Draw(b), (200, 40.5), text, font, (200, 100, 50, 255), anchor, 2,
                                     (0, 0, 0, 200))
            assert a.tobytes() == b.tobytes()
        d = ImageDraw.Draw(a)
        assert overlay_render.text_length(d, text, font) == d.textlength(text, font=font)
        assert overlay_render.text_box(d, text, font) == d.textbbox((0, 0), text, font=font)


# ---- the statistics' tables (B5)
class _Table:
    def __init__(self):
        self.rows, self._dbdms_empty = [], ""

    def insert(self, _parent, _where, iid=None, values=()):
        self.rows.append(values)

    def selection(self):
        return ()

    def get_children(self):
        return ()

    def delete(self, *_rows):
        self.rows.clear()


def _some_map():
    """A map's stored (English) name with another one in Japanese."""
    from fogscout import catalog
    return next(m for m in ("Coal Tower", "Coal Tower I", "The Game", "Dead Dawg Saloon") if catalog.shown(m) != m)


def test_the_statistics_show_a_maps_name_in_the_language_everywhere(monkeypatch):
    """The killers' "most frequent map" and the loading times per map showed the stored name."""
    from fogscout import app_stats, catalog, history
    before = i18n.current()
    i18n.set_language("ja")
    try:
        name = _some_map()
        shown = catalog.shown(name)
        monkeypatch.setattr(app_stats.history, "per_killer", lambda _r: [("Nurse", 3, 600.0, name), ("Trapper", 1, 60.0, "")])
        monkeypatch.setattr(app_stats.official, "results", lambda *_a: {})
        monkeypatch.setattr(app_stats.records, "killer_streaks", lambda *_a: {})
        monkeypatch.setattr(history, "est_accuracy", lambda _r: [])
        monkeypatch.setattr(history, "load_by", lambda _r, by: [(name if by == "map" else "eu", 2, 30.0, 30.0)])
        app = SimpleNamespace(stats_kill=_Table(), stats_est=_Table(), stats_load_map=_Table(), stats_load_reg=_Table(),
                              _stats_alias_buttons=lambda: None, _stats_region_name=lambda k: "region " + k)
        mixin = next(c for c in vars(app_stats).values() if isinstance(c, type) and hasattr(c, "_stats_part_killers"))
        app._kill_rows_sorted = lambda rows: mixin._kill_rows_sorted(app, rows)
        mixin._stats_part_killers(app, SimpleNamespace(rounds=[], pairs=[], off={}))
        mixin._stats_wait_more(app, [])
        assert [r[-1] for r in app.stats_kill.rows] == [shown, ""]
        assert app.stats_load_map.rows[0][0] == shown and app.stats_load_reg.rows[0][0] == "region eu"
    finally:
        i18n.set_language(before)


# ---- the program's window (B4)
WINDOW_FONTS = {"zh": "Microsoft YaHei UI", "ja": "Yu Gothic UI", "ko": "Malgun Gothic"}
WINDOW_WORDS = {"zh": "设置 统计 地图 录像 计时器 服务器 悬浮窗 语言", "ja": "設定 統計 マップ 録画 タイマー サーバー 言語",
                "ko": "설정 통계 맵 녹화 타이머 서버 언어"}


FONTS_USED = """
import sys
import fogscout
from PySide6.QtGui import QTextLayout
from PySide6.QtWidgets import QLabel
from fogscout import i18n, qt_app, qt_theme
app = qt_app.application()
i18n.set_language(sys.argv[1])
for kind in ("", "h1", "small", "map"):
    label = QLabel(sys.argv[2])
    label.setProperty("class", kind)
    label.setStyleSheet(qt_theme.stylesheet(True))
    label.ensurePolished()
    for word in sys.argv[2].split():
        layout = QTextLayout(word, label.font())
        layout.beginLayout()
        layout.createLine()
        layout.endLayout()
        for run in layout.glyphRuns():
            print(run.rawFont().familyName() if all(run.glyphIndexes()) else "missing: " + ascii(word))
"""


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("code", WINDOW_WORDS)
def test_the_window_writes_a_language_in_one_font_of_its_own(code):
    """Chinese came out in two fonts within a word (MS UI Gothic and SimSun): Windows' choice, sign by sign. In a
    process of its own, like the program: Qt keeps the fallback fonts of the first language it wrote."""
    pytest.importorskip("PySide6.QtWidgets")
    env = dict(os.environ, QT_QPA_PLATFORM="windows", PYTHONIOENCODING="utf-8", PYTHONPATH=ROOT)
    r = subprocess.run([sys.executable, "-c", FONTS_USED, code, WINDOW_WORDS[code]], capture_output=True, text=True,
                       encoding="utf-8", env=env, cwd=ROOT, timeout=120)
    assert r.returncode == 0, r.stderr
    assert set(r.stdout.splitlines()) == {WINDOW_FONTS[code]}


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
def test_the_timers_choice_may_grow_to_its_longest_name(lang):
    """The timer page: a name was cut without "…" in English, Italian and Russian (B6)."""
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtWidgets import QComboBox
    from fogscout import qt_app, qt_theme
    qt_app.application()
    box = QComboBox()
    box.setStyleSheet(qt_theme.stylesheet(True))
    box.addItems([_(text) for _k, text in timers.choices()])
    box.ensurePolished()
    assert box.sizeHint().width() <= app_timers.CHOICE_PX_MAX, lang


def test_a_bar_charts_names_end_before_their_bars(lang, monkeypatch):
    """The Russian "Жертвоприношение" ran into its bar, on a narrow card the Italian "Sopravvivenza" too (B7)."""
    drawn, real = [], charts.draw_text

    def spy(d, xy, text, font, fill, **kw):
        drawn.append((xy[0], overlay_render.text_length(d, text, font), text))
        return real(d, xy, text, font, fill, **kw)
    monkeypatch.setattr(charts, "draw_text", spy)
    for role in ("killer", "survivor"):
        for width in range(140, 500, 20):
            drawn.clear()
            chart = charts.score_chart({c: 5000 for c in charts.KILLER_CATS + charts.SURVIVOR_CATS}, role)
            charts.draw([chart], width)
            pad = max(3, int(width * charts.PAD))
            bars = pad + int((width - 2 * pad) * 0.34)
            names = drawn[2::2]                              # after the title and its figure: name, figure, name, …
            assert len(names) == len(chart.labels)
            for (x, w, text), label in zip(names, chart.labels):
                assert x == pad and x + w <= bars, (role, width, text)
                assert text == label or text.endswith("…") and label.startswith(text[:-1].rstrip()) and len(text) > 3
