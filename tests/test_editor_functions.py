"""FSC-0080: every function the big editor's column on the right had before it was rebuilt, listed from that version in all its
states. Whatever the column looks like: each one is still there, and a hand gets to it with at most two clicks."""
import os
import shutil

import pytest
import test_editor
from test_editor import FF, _window
from test_editor_claude import KEY

from fogscout import annotate, obsrec

clip = test_editor.clip
qapp = test_editor.qapp

pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")

BEFORE = {
    "claude": "cl_field cl_ask_btn cl_frame_box cl_hl_btn cl_short_btn cl_check_btn cl_thumb_btn tpl_name tpl_save_btn tpl_box "
              "tpl_apply_btn tpl_del_btn cl_take_btn cl_drop_btn",
    "clip": "speed_box split_btn delete_btn",
    "fx": "fx_sliders:brightness fx_sliders:contrast fx_sliders:saturation fx_reset_btn fx_all_btn zoom_btns:0 zoom_btns:1 "
          "zoom_clear_btn zoom_still reverse_box hold_box hold_btn still_btn b_back1 b_fwd1",
    "marks": "mark_list around_btn mark_btn",
    "moments": "moment_list moment_clip_btn idle_btn dark_btn game_filter_box game_list",
    "picture": "crop_box crop_btn fade_in_box fade_out_box",
    "inputs": "input_on_box input_layout_box input_corner_box input_size_slider input_backdrop_box",
    "sound": "clip_sound music_add_btn music_lib_btn game_vol music_vol duck_box music_in_box music_out_box music_clip_vol "
             "music_here_btn music_del_btn music_recent_btns:0 "
             + " ".join(f"mix_boxes:{s} mix_sliders:{s}" for s in obsrec.SOURCES),
    "export": "mode_box codec_box hw_box quality_box height_box target_box gif_box export_btn show_btn open_btn",
    "short": "short_layout short_view_box short_title short_size sub_text sub_add_btn sub_list sub_start_btn sub_end_btn "
             "sub_del_btn",
    "draw": "draw_btns:arrow draw_btns:line draw_btns:rect draw_btns:ellipse draw_btns:free draw_btns:text "
            + " ".join(f"colour_btns:{c}" for c in annotate.COLOURS)
            + " draw_size_box draw_when_box draw_text draw_del_btn draw_clear_btn",
    "censor": "censor_box style_box tool_btn names_btn spectate_btn remove_btn clear_btn box_from_btn box_until_btn "
              "box_always_btn text_find_btn text_take_btn text_drop_btn cl_names_btn"}
CONTROLS = [name for names in BEFORE.values() for name in names.split()]
AT_THE_BOX = ("box_from_btn", "box_until_btn", "box_always_btn", "remove_btn")
KEYS = ("Leertaste|← / →|Shift+← / →|Strg+← / →  ·  , / .|Pos1 / Ende|J / K / L|↑ / ↓|M|N / Shift+N|F|I / O|S oder Strg+B|Entf|P|"
        "+ / −|Strg+0|V|C|D|X|Strg+F|Esc|Strg+Z / Strg+Y|Strg+S|Strg+E|Strg+W|?").split("|")


@pytest.fixture
def win(qapp, clip, tmp_path):
    """A recording with marks, inputs and events of the game; the service allowed, stills too."""
    from fogscout import inputs, moments
    video = str(tmp_path / os.path.basename(clip))
    shutil.copy(clip, video)
    with open(video + moments.EVENTS_SUFFIX, "wb") as fh:
        fh.write(moments.dump_game([(2.0, "hook", 2), (5.0, "down", 3)]))
    with open(video + inputs.INPUTS_SUFFIX, "wb") as fh:
        fh.write(inputs.dump([(2.0, 87), (4.0, 0)]))
    w = _window(qapp, video, tmp_path, marks=[3.0])
    w.app, w.video = qapp, video
    w.claude_key, w.claude_frame = (lambda: KEY), (lambda: True)
    w._claude_refresh()
    yield w
    w._closing_asked = True
    w.close()


def control(w, name):
    attr, _sep, key = name.partition(":")
    held = getattr(w, attr)
    return held if not key else held[int(key) if key.isdigit() else key]


def ways(w):
    """(place of the column, clicks it took): the four buttons, and what „Mehr“ lists."""
    for b in w.page_bar.btns.values():
        b.click()
        yield b, 1
    for b in w.more_btns.values():
        w.page_bar.btns["more"].click()
        assert b.isVisibleTo(w)
        mode = w.mode_box.currentIndex()
        b.click()
        yield b, 2
        w.mode_box.setCurrentIndex(mode)                  # „Short“ sets its format


def every_state(w, look, monkeypatch):
    """The states in which the controls are there, one after the other: a marked clip, music, boxes, a proposal, each format."""
    from fogscout import musictrack
    monkeypatch.setattr(musictrack, "recent_files", lambda *_a, **_k: [w.video])
    w._music_recent_fill()
    w.templates_from = lambda: [{"name": "T", "ops": [{"op": "fade", "in": 1.0}]}]
    w._tpl_source = (w._state(), [], "copy")
    w._templates_refresh()
    w._music_set(musictrack.MusicSpec(clips=[musictrack.AudioClip(w.video, 0.0, 0.0, 2.0)]))
    w.preview.add_box([0.1, 0.1, 0.2, 0.2])
    w.preview.set_suggest([[0.3, 0.3, 0.1, 0.1]])
    w._censor_hint()
    w.timeline.select(0)
    w.mode_box.setCurrentIndex(w.mode_box.findData("shorts"))
    look()
    w.timeline.select(None)
    w.timeline.select_music(0)
    w._music_show()
    w._tracks_now = lambda: ({s: i for i, s in enumerate(obsrec.SOURCES)}, True, True)
    w._tracks_follow()
    w.mode_box.setCurrentIndex(w.mode_box.findData("exact"))
    look()
    for mode in ("discord", "gif"):
        w.mode_box.setCurrentIndex(w.mode_box.findData(mode))
        look()
    w.template_apply()
    look()


def test_every_function_the_column_had_is_reached_with_two_clicks(win, monkeypatch):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    missing = set(CONTROLS)

    def look():
        for sec in win.sections.values():                                # the worst case: all folded
            sec.set_folded(True)
        for _place, clicks in ways(win):
            card = win.box_cards.rows[0] if win.box_cards.rows else None
            if card is not None and card.isVisibleTo(win) and clicks == 1:                        # FSC-0110: its buttons are at the
                QTest.mouseClick(card, Qt.LeftButton, pos=QPoint(40, 10))                         # marked box – the second click
                missing.difference_update(n for n in AT_THE_BOX if control(win, n).isVisibleTo(win) and control(win, n).isEnabled())
            for name in sorted(missing):
                try:
                    w = control(win, name)
                except (KeyError, IndexError):
                    continue
                home = next((s for s in win.sections.values() if s.isAncestorOf(w)), None)
                if home is None or not home.isVisibleTo(win):
                    continue
                folded = home.is_folded()
                if folded:
                    home.head.click()
                if w.isVisibleTo(win) and clicks + folded <= 2:
                    missing.discard(name)
                if folded:
                    home.set_folded(True)
    every_state(win, look, monkeypatch)
    assert not missing and len(CONTROLS) == len(set(CONTROLS)) == 130


def test_the_list_names_every_control_of_the_column(win, monkeypatch):
    """Nobody has forgotten one: what can be used in the column is in the list (or is a heading, or made for one answer)."""
    from PySide6.QtWidgets import QAbstractButton, QAbstractSlider, QComboBox, QLineEdit, QListWidget
    seen = []

    def look():
        known = set()
        for name in CONTROLS:
            try:
                known.add(control(win, name))
            except (KeyError, IndexError):
                pass
        for sec in win.sections.values():
            known.add(sec.head)
        known |= {*win.page_bar.btns.values(), *win.more_btns.values(), win.back_btn, win.short_mode_btn}      # the ways there
        known |= {win.more_search, *win.found_btns.values(), *win.pin_btns.values(), *win.pin_bar.btns.values()}
        known |= {*win.style_box.btns, *win.draw_size_box.btns, *win.box_cards.findChildren(QAbstractButton)}        # FSC-0110
        known |= {win.colour_row.free_btn, win.colour_row.pick.number}
        known |= {w for w in win.more_search.children() if isinstance(w, QAbstractButton)}                # its ×
        for kind in (QAbstractButton, QAbstractSlider, QComboBox, QLineEdit, QListWidget):
            for w in win.inspector.findChildren(kind):
                inner = any(isinstance(p, (QComboBox, QListWidget)) for p in _parents(w)) or w.metaObject().className() == "QScrollBar"
                if w not in known and not inner:
                    seen.append((type(w).__name__, getattr(w, "text", str)(), w.toolTip()[:60]))
    every_state(win, look, monkeypatch)
    assert sorted(set(seen)) == []


def _parents(w):
    while (w := w.parentWidget()) is not None:
        yield w


def test_the_keys_are_the_ones_there_were():
    from fogscout.qt_editor import SHORTCUTS
    assert [key for _group, rows in SHORTCUTS for key, _what, _run in rows] == KEYS
