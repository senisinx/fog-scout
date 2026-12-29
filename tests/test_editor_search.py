"""FSC-0080: „Mehr“ in the big editor is searched, and up to two of its pages have a button of their own."""
import sys

import pytest
import test_editor
import test_editor_functions
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication
from test_editor import FF, _pump, _window
from test_editor_functions import CONTROLS, control, every_state

from fogscout import i18n, qt_theme
from fogscout.editorcolumn import ALSO, BUTTONS, PINS, SECTIONS, SHORT, TITLES

clip = test_editor.clip
qapp = test_editor.qapp
win = test_editor_functions.win

pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
PAGES = [p for p in SECTIONS if p != "more"]
# what a control without a word of its own is looked for by (the word of its row, or what it does)
WORDS = {"speed_box": "Tempo", "fx_sliders:brightness": "Helligkeit", "fx_sliders:contrast": "Kontrast", "fx_sliders:saturation": "Sättigung",
         "hold_box": "Standbild", "mark_list": "Marken", "moment_list": "Momente", "game_filter_box": "Alle Spielereignisse",
         "game_list": "Ereignis", "crop_box": "Ausschnitt", "fade_in_box": "einblenden", "fade_out_box": "ausblenden",
         "input_layout_box": "Gerät", "input_corner_box": "Ecke", "input_size_slider": "Eingaben Grösse", "game_vol": "Spielton", "music_vol": "Musik",
         "duck_box": "Spielton unter Musik", "music_in_box": "Musik ein", "music_out_box": "Musik aus", "music_clip_vol": "Lautstärke",
         "music_recent_btns:0": "Musik", "mode_box": "Format", "codec_box": "Kodierung", "hw_box": "Kodierung", "quality_box": "Qualität",
         "height_box": "Auflösung", "target_box": "Dateigrösse", "gif_box": "GIF", "short_layout": "Vorlage", "short_title": "Titel",
         "short_size": "Untertitel Grösse", "sub_text": "Untertitel", "sub_list": "Untertitel", "draw_size_box": "Stärke", "draw_when_box": "Sichtbar",
         "draw_text": "Text", "style_box": "Verpixelt", "cl_field": "Claude", "tpl_name": "Vorlage", "tpl_box": "Vorlage",
         **{f"mix_sliders:{s}": w for s, w in (("dbd", "Spiel"), ("discord", "Discord"), ("mic", "Mikrofon"), ("other", "Hintergrund"))}}


def _type(w, text):
    w.more_search.setText(text)
    return list(w.more_hits)


def _key(w, key, mods=Qt.NoModifier):
    w.keyPressEvent(QKeyEvent(QKeyEvent.KeyPress, key, mods, ""))


# ------------------------------------------------------------------ the search
def test_every_function_of_the_column_is_found(win, monkeypatch):
    """By the word on the control or of its row – a function that comes later and is on a page is found by itself."""
    home = {sec: page for page, secs in SECTIONS.items() for sec in secs}
    words, missing = {}, []

    def look():
        for name in CONTROLS:
            try:
                w = control(win, name)
            except (KeyError, IndexError):
                continue
            page = next(home[k] for k, s in win.sections.items() if s.isAncestorOf(w))
            text = WORDS.get(name) or getattr(w, "text", str)() or w.toolTip().split(" – ")[0]
            words[name] = (text.replace("&&", "&"), page)
    every_state(win, look, monkeypatch)
    assert set(words) == set(CONTROLS)
    win.set_page("more")
    for name, (text, page) in words.items():
        if page not in _type(win, text):
            missing.append((name, text, page, list(win.more_hits)))
    assert not missing


def test_every_page_has_its_words_in_every_language():
    assert sorted(ALSO) == sorted(PAGES)
    assert all(sorted(words) == sorted(i18n.CODES) and all(words.values()) for words in ALSO.values())
    assert sorted(SHORT) == sorted(TITLES)


@pytest.mark.parametrize("code, asked", [
    ("de", {"Zeitlupe": "speed", "slow motion": "speed", "rückw": "speed", "verpixeln": "censor", "blur": "censor", "Musik": "sound",
            "TikTok": "short", "ausblenden": "picture", "fade out": "picture", "Tastatur": "inputs", "Zoom": "textzoom", "heller": "colour",
            "Standbild": "hold", "Haken": "find", "Highlights": "ai", "Auflösung": "export", "Zeitlupr": "speed"}),
    ("en", {"slow motion": "speed", "Zeitlupe": "speed", "music": "sound", "Musik": "sound", "pixelate": "censor", "subtitle": "short"}),
    ("it", {"rallentatore": "speed", "slow motion": "speed", "Zeitlupe": "speed", "musica": "sound", "sottotitoli": "short"}),
    ("ru", {"замедление": "speed", "музыка": "sound", "субтитры": "short"}), ("zh", {"慢动作": "speed", "音乐": "sound", "马赛克": "censor"}),
    ("ja", {"スローモーション": "speed", "音楽": "sound", "モザイク": "censor"}), ("ko", {"슬로모션": "speed", "음악": "sound", "모자이크": "censor"})])
def test_a_word_people_use_finds_its_page_first(qapp, clip, tmp_path, code, asked):
    i18n.set_language(code)
    w = None
    try:
        w = _window(qapp, clip, tmp_path)
        w.set_page("more")
        assert {word: (_type(w, word) or [None])[0] for word in asked} == asked
    finally:
        i18n.set_language("de")
        if w is not None:
            w._closing_asked = True
            w.close()


def test_what_was_found_opens_and_the_list_is_whole_again(win):
    win.set_page("more")
    whole = [b.isVisibleTo(win) for b in win.more_btns.values()]
    assert all(whole) and not any(b.isVisibleTo(win) for b in win.found_btns.values()) and not win.more_none.isVisibleTo(win)
    _type(win, "Musik")
    assert win.found_btns["sound"].isVisibleTo(win) and not any(h.isVisibleTo(win) for h in win._more_heads)
    assert not win.more_btns["hold"].isVisibleTo(win)
    win.found_btns["sound"].click()
    assert win.page == "sound" and win.more_search.text() == ""
    win.set_page("more")
    assert all(b.isVisibleTo(win) for b in win.more_btns.values()) and not any(b.isVisibleTo(win) for b in win.found_btns.values())
    places = [win._more_lay.indexOf(w) for w in win._more_order]
    assert places == sorted(places)                                       # the groups stand as they stood
    assert _type(win, "qqqqqq") == [] and win.more_none.isVisibleTo(win)
    win.more_search.returnPressed.emit()
    assert win.page == "more"
    _type(win, "Zeitlupe")
    win.timeline.select(None)
    win.more_search.returnPressed.emit()                                  # Enter: the first one, like a click
    assert win.page == "speed" and win.timeline.selection is not None


def test_a_text_of_the_user_is_not_a_word_of_the_search(win):
    win.templates_from = lambda: [{"name": "Zwiebelkuchen", "ops": [{"op": "fade", "in": 1.0}]}]
    win._templates_refresh()
    win.set_page("more")
    assert win.tpl_box.findText("Zwiebelkuchen") >= 0 and _type(win, "Zwiebelkuchen") == []


# ------------------------------------------------------------------ Strg+F
def test_ctrl_f_searches_and_f_is_still_the_full_screen(win):
    win.insp_btn.setChecked(False)
    _key(win, Qt.Key_F, Qt.ControlModifier)
    assert win._fullscreen is None and win.page == "more" and win.insp_btn.isChecked()
    assert _pump(win.app, lambda: QApplication.focusWidget() is win.more_search)
    _type(win, "Musik")
    win._escape()
    assert win.more_search.text() == "" and QApplication.focusWidget() is not win.more_search and win.page == "more"
    _key(win, Qt.Key_F)
    assert win._fullscreen is not None
    _key(win, Qt.Key_F, Qt.ControlModifier)                               # from the full screen: the column is seen again
    assert win._fullscreen is None and win.more_search.isVisible()


# ------------------------------------------------------------------ the pins
def _pinned(w):
    return [k for k, b in w.pin_bar.btns.items() if b.isVisibleTo(w)]


def test_two_pages_at_most_have_a_button_of_their_own(win):
    win.set_page("more")
    assert not win.pin_bar.isVisibleTo(win) and list(win.pin_btns) == list(win.more_btns)
    four = [(b.x(), b.y(), b.width()) for b in win.page_bar.btns.values()]
    win.pin_btns["speed"].click()
    win.pin_btns["ai"].click()
    assert win.pins == ["speed", "ai"] and sorted(_pinned(win)) == ["ai", "speed"] and len(win.pins) == PINS
    _pump(win.app, lambda: False, 0.05)
    assert win.pin_bar.btns["speed"].x() < win.pin_bar.btns["ai"].x()     # in the order they were pinned
    assert four == [(b.x(), b.y(), b.width()) for b in win.page_bar.btns.values()]
    assert not win.pin_btns["hold"].isEnabled() and "zwei" in win.pin_btns["hold"].toolTip()
    win.toggle_pin("hold")
    assert win.pins == ["speed", "ai"]
    win.timeline.select(None)
    win.pin_bar.btns["speed"].click()                                     # one click, and the same as from the list
    assert win.page == "speed" and win.pin_bar.btns["speed"].isChecked() and not win.page_bar.btns["more"].isChecked()
    assert win.timeline.selection is not None
    win.page_bar.btns["more"].click()
    assert win.page_bar.btns["more"].isChecked() and win.more_btns["speed"].isVisibleTo(win)       # the list names it still
    win.pin_btns["speed"].click()
    assert _pinned(win) == ["ai"] and win.pin_btns["hold"].isEnabled()


@pytest.mark.parametrize("kept, pins", [(["hold", "ai"], ["hold", "ai"]), (["hold", "hold", "weg", 3, "ai", "find"], ["hold", "ai"]),
                                        ("hold", []), (None, []), (["censor", ["ai"]], [])])
def test_the_pins_are_remembered_and_strange_ones_are_not_taken(qapp, clip, tmp_path, kept, pins):
    saved = {}
    w = _window(qapp, clip, tmp_path, layout={"pins": kept})
    try:
        w.on_setting = saved.__setitem__
        before, undo = w._state(), w.undo_btn.isEnabled()
        assert w.pins == pins and sorted(_pinned(w)) == sorted(pins) and w.pin_bar.isVisibleTo(w) == bool(pins)
        w.set_page("more")
        w.toggle_pin(pins[0] if pins else "find")
        w._layout_save()
        assert saved["editor_layout"]["pins"] == (pins[1:] if pins else ["find"])
        assert w._state() == before and w.undo_btn.isEnabled() == undo    # nothing of the project
    finally:
        w._closing_asked = True
        w.close()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("code", i18n.CODES)
def test_the_second_row_and_the_list_are_read_whole_in_the_narrowest_column(qapp, clip, tmp_path, code, zoom):
    dark, was, w = qt_theme.current_dark(), qt_theme.current_zoom(), None
    try:
        i18n.set_language(code)
        qt_theme.set_dark(True, zoom)
        w = _window(qapp, clip, tmp_path, qss=qt_theme.stylesheet(True, zoom), layout={"page": "more"})
        w.hsplit.setSizes([300, 1400, 10])
        widest = sorted(SHORT, key=lambda k: -w.pin_bar.btns[k].need())[:PINS]
        for key in widest:
            w.toggle_pin(key)
        _pump(qapp, lambda: False, 0.05)
        assert all(w.pin_bar.btns[k].need() <= w.pin_bar.btns[k].width() for k in widest)
        room = w.insp_area.viewport().width()
        assert w.insp_area.widget().width() <= room
        for b in w.more_btns.values():
            assert b.width() >= b.minimumSizeHint().width(), b.text()
        field = w.more_search
        assert field.fontMetrics().horizontalAdvance(field.placeholderText()) < field.width() - 16
        assert len(BUTTONS) == 4
    finally:
        i18n.set_language("de")
        qt_theme.set_dark(dark, was)
        if w is not None:
            w._closing_asked = True
            w.close()
