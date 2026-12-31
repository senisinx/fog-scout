"""FSC-0092: the editor says when a source's volume changes nothing, and when the preview plays without its sound."""
import itertools
import os
import sys
import tempfile
from types import SimpleNamespace

import pytest

from fogscout import clipedit, obsrec
from fogscout.clipedit import Part

FF = clipedit.ffmpeg_exe()
WITHOUT_THE_GAME = 0b1101                                   # OBS wrote track 1 (everything), 3 (Discord) and 4 (microphone)


# ---- when a volume counts
@pytest.mark.parametrize("n, mask", [(5, 31), (5, 0), (4, 0), (4, 15), (3, 0), (3, WITHOUT_THE_GAME), (2, 0), (2, 3), (2, 5), (2, 6), (1, 0),
                                     (1, 1), (1, 2), (0, 0), (4, obsrec.Behind(WITHOUT_THE_GAME)), (3, obsrec.Behind(3)), (6, obsrec.Behind(31))])
def test_a_volume_counts_when_it_changes_what_is_taken_of_the_file(n, mask):
    srcs = obsrec.track_sources(n, mask)
    for on in itertools.product((0.0, 1.0), repeat=len(srcs)):
        mix = dict(zip(srcs, on))
        for source in (s for s in srcs if mix[s]):
            if srcs[source] == obsrec.LEGACY:                                   # only on or off, whatever is remembered for it
                assert not obsrec.level_counts(n, source, mix, mask)
                continue
            taken = {obsrec.audio_graph(n, {**mix, source: v}, mask=mask) for v in (0.5, 1.0, 1.5)}
            assert obsrec.level_counts(n, source, mix, mask) == (len(taken) > 1), (mix, source)


@pytest.mark.parametrize("n, mask", [(5, 31), (4, 15), (3, WITHOUT_THE_GAME), (2, 0), (2, 5), (1, 1), (3, obsrec.Named(("pc", "discord", "mic"))),
                                     (2, obsrec.Named(("discord", "mic"))), (2, obsrec.Named())])
def test_the_volume_of_the_pc_counts_when_it_changes_what_is_taken_of_the_file(n, mask):
    for discord, mic in itertools.product((0.0, 1.0), repeat=2):
        mix = {"pc": 1.0, "discord": discord, "mic": mic}
        taken = {obsrec.audio_graph(n, {**mix, "pc": v}, mask=mask) for v in (0.5, 1.0, 1.5)}
        assert obsrec.level_counts(n, "pc", mix, mask) == (len(taken) > 1), mix


# ---- the sliders
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import qt_clip  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402
import test_montage as montage  # noqa: E402

qapp, reg, editor = zoom.qapp, zoom.reg, zoom.editor                                        # the fixtures
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
LEVEL = "Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen)."


def _free(win):
    return {k for k, s in win.mix_sliders.items() if s.isEnabled()}


@needs_ffmpeg
def test_discord_without_a_track_of_its_own_has_no_volume_and_the_editor_says_why(editor, tmp_path):
    kept = []
    win = editor(montage._with_tracks(tmp_path / "two.mkv", 2), mix_vol={"dbd": 80, "discord": 60}, on_setting=lambda *a: kept.append(a))
    assert _free(win) == {"dbd"} and win.mix_boxes["discord"].isEnabled()
    assert win.mix_sliders["discord"].toolTip() == qt_clip.LEVEL_LEGACY and win.mix_sliders["dbd"].toolTip() == LEVEL
    assert win.mix_hint.text() == qt_clip.LEVEL_LEGACY and not win.mix_hint.isHidden()
    assert win.mix() == {"dbd": 0.8, "discord": 0.6} and not [k for k, _v in kept if "mix" in k]     # as before, nothing written


@needs_ffmpeg
def test_beside_a_game_that_is_only_in_the_whole_sound_no_other_volume_counts(editor, tmp_path):
    kept = {}
    win = editor(montage._with_tracks(tmp_path / "three.mkv", 3), mix_vol={"dbd": 100, "discord": 60, "mic": 70},
                 sound_known=lambda p: ("round", WITHOUT_THE_GAME), on_setting=kept.__setitem__)
    before = win.mix()
    assert _free(win) == {"dbd"} and win.mix_hint.text() == qt_clip.LEVEL_WHOLE
    assert {win.mix_sliders[k].toolTip() for k in ("discord", "mic")} == {qt_clip.LEVEL_WHOLE}
    win.mix_boxes["dbd"].setChecked(False)
    assert _free(win) == {"dbd", "discord", "mic"} and win.mix_hint.isHidden() and win.mix_sliders["mic"].toolTip() == LEVEL
    win.mix_boxes["dbd"].setChecked(True)
    assert _free(win) == {"dbd"}
    win.mix_sliders["dbd"].setValue(0)                                          # that is off, too
    assert _free(win) == {"dbd", "discord", "mic"}
    win.mix_sliders["dbd"].setValue(100)
    assert _free(win) == {"dbd"} and win.mix() == before == {"dbd": 1.0, "discord": 0.6, "mic": 0.7}
    assert {**kept["clip_mix_vol"]}["discord"] == 60


@needs_ffmpeg
def test_every_volume_counts_where_each_source_has_its_track(editor, tmp_path):
    win = editor(montage._with_tracks(tmp_path / "five.mkv", 5), sound_known=lambda p: ("round", 31))
    assert _free(win) == set(obsrec.SOURCES) and win.mix_hint.isHidden()
    assert {s.toolTip() for s in win.mix_sliders.values()} == {LEVEL}
    win._clip_sound_set(False)
    assert _free(win) == set() and win.mix_hint.isHidden()                       # no sound at all: no word about volumes


@needs_ffmpeg
@pytest.mark.parametrize("n, mask, why", [(2, 3, "LEVEL_LEGACY"), (3, WITHOUT_THE_GAME, "LEVEL_WHOLE")])
def test_in_a_montage_a_volume_counts_as_soon_as_it_does_in_one_of_the_recordings(editor, qapp, tmp_path, n, mask, why):
    first, other = montage._with_tracks(tmp_path / "a.mkv", n), montage._with_tracks(tmp_path / "b.mkv", 5)
    win = editor(first, sound_known=lambda p: ("round", mask if p == first else 31))
    why = getattr(qt_clip, why)
    assert not win.mix_sliders["discord"].isEnabled() and why in win.mix_hint.text()
    win.timeline.dropped.emit(other)
    assert zoom._pump(qapp, lambda: len(win.parts) == 2, 20)
    assert win.mix_sliders["discord"].isEnabled() and why not in win.mix_hint.text() and win.mix_sliders["discord"].toolTip() == LEVEL
    win.timeline.select(1)
    win.delete_selected()
    assert not win.mix_sliders["discord"].isEnabled() and why in win.mix_hint.text()


# ---- the preview without its sound
SILENT, SLOW = qt_clip.SILENT_PREVIEW, getattr(qt_clip, "SLOW_PREVIEW", None)
on_windows = pytest.mark.skipif(sys.platform != "win32", reason="the preview has sound on Windows only")


@pytest.fixture
def speaker(monkeypatch):
    """Windows' sound, not heard: ``played`` = the files; ``there``: is there something to play it on."""
    state = SimpleNamespace(played=[], there=True, fails=False, ended=0)

    def play(wav, _flags):
        if wav is None:
            state.ended += 1
        else:
            state.played.append(wav)
            if state.fails:
                raise RuntimeError("Failed to play sound")
    monkeypatch.setitem(sys.modules, "winsound", SimpleNamespace(PlaySound=play, SND_FILENAME=1, SND_ASYNC=2, SND_NODEFAULT=4, SND_PURGE=8))
    monkeypatch.setattr(qt_clip, "has_output", lambda: state.there, raising=False)
    monkeypatch.setattr(clipedit.FramePlayer, "PATIENCE_S", 1e9)              # FSC-0130: a busy computer does not end the sound
    return state


@pytest.fixture
def heard(editor, tmp_path, speaker):
    """``heard(tracks)``: the editor with its sound on, one second of a recording; ``told`` = what its status said."""
    def make(tracks=1, seconds=1.0, **kw):
        win = editor(montage._with_tracks(tmp_path / f"{tracks}.mkv", tracks) if tracks else zoom._video(str(tmp_path / "0.mkv")), **kw)
        win.sound_box.setChecked(True)
        win._volume = 0.5
        win.parts = [Part(0.0, seconds)]
        win.timeline.set_parts(win.parts)
        win.told, real = [], win.status.setText
        win.status.setText = lambda text, *a: (win.told.append(text), real(text, *a))
        return win
    return make


def _play(qapp, win):
    """Plays to the end → how many pictures came."""
    seen, real = [], win._show_played
    win._show_played = lambda t, *a: (seen.append(t), real(t, *a))
    win.goto(0.0)
    win.toggle_play()
    assert win.playing and zoom._pump(qapp, lambda: not win.playing, 30)
    win._show_played = real
    return len(seen)


def _removed(path):
    """Windows removes no file that is open somewhere."""
    try:
        if os.path.exists(path):
            os.remove(path)
    except PermissionError:
        return False
    return True


def _no_sound_made(monkeypatch):
    """ffmpeg makes none: as when the temporary folder is full."""
    real = clipedit.subprocess.run

    def run(args, **kw):
        if "pcm_s16le" in args:
            return SimpleNamespace(returncode=1, stdout=b"", stderr=b"")
        return real(args, **kw)
    monkeypatch.setattr(clipedit.subprocess, "run", run)


def _no_temp_file(monkeypatch):
    def none(*a, **k):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(tempfile, "mkstemp", none)


@needs_ffmpeg
@on_windows
@pytest.mark.parametrize("how", ["not made", "no temporary file", "no output", "refused"])
def test_a_preview_that_cannot_be_heard_plays_on_and_says_it_once(heard, speaker, qapp, monkeypatch, how):
    win = heard()
    if how == "not made":
        _no_sound_made(monkeypatch)
    elif how == "no temporary file":
        _no_temp_file(monkeypatch)
    speaker.there, speaker.fails = how != "no output", how == "refused"
    assert _play(qapp, win) > 5 and win.told.count(SILENT) == 1
    assert _play(qapp, win) > 5 and win.told.count(SILENT) == 1                  # not with every playback


@needs_ffmpeg
@on_windows
def test_a_later_piece_of_the_sound_that_is_missing_is_said_too(heard, speaker, qapp, monkeypatch):
    for name, seconds in (("SOUND_FIRST_S", 0.6), ("SOUND_CHUNK_S", 0.6), ("SOUND_TAIL_S", 0.1)):
        monkeypatch.setattr(clipedit, name, seconds)
    win, real = heard(seconds=1.8), clipedit.sound_wav

    def wav(path, start, end, *a, **kw):
        if start > 0.1:
            _no_sound_made(monkeypatch)
        return real(path, start, end, *a, **kw)
    monkeypatch.setattr(clipedit, "sound_wav", wav)
    assert _play(qapp, win) > 5 and len(speaker.played) == 1 and win.told.count(SILENT) == 1


@needs_ffmpeg
@on_windows
@pytest.mark.parametrize("why", ["heard", "no sound in the recording", "every source off", "switched off", "nothing plays at all"])
def test_nothing_is_said_where_no_sound_is_missing(heard, speaker, qapp, monkeypatch, why):
    speaker.there = why == "heard"
    win = heard({"no sound in the recording": 0, "every source off": 5}.get(why, 1))
    if why == "every source off":
        for box in win.mix_boxes.values():
            box.setChecked(False)
    elif why == "switched off":
        win.sound_box.setChecked(False)
    elif why == "nothing plays at all":                                                   # the recording is gone: no picture either
        assert zoom._pump(qapp, lambda: _removed(win.path), 30)                        # the editor's strip, levels and keys still read it
    pictures = _play(qapp, win)
    assert SILENT not in win.told and (pictures > 5) == (why != "nothing plays at all")
    assert bool(speaker.played) == (why == "heard")


@needs_ffmpeg
@on_windows
@pytest.mark.parametrize("tracks, on, there, said", [(1, True, False, 1), (1, True, True, 0), (1, False, False, 0), (0, True, False, 0)])
def test_the_player_above_the_tiles_says_it_too(qapp, tmp_path, speaker, tracks, on, there, said):
    """QtMultimedia plays the file there and says nothing without an output."""
    path = montage._with_tracks(tmp_path / "a.mkv", 1) if tracks else zoom._video(str(tmp_path / "a.mkv"))
    win = qt_clip.ClipWindow(path, [], str(tmp_path / "Clips"), sound=on, player_only=True)
    try:
        assert zoom._pump(qapp, lambda: win.preview._img is not None, 30)
        nothing = {name: lambda *a: None for name in ("set_sound", "hide", "show", "play", "pause", "release", "dispose")}
        win.media, win._volume, speaker.there = SimpleNamespace(open=lambda p: True, isVisible=lambda: True, **nothing), 0.5, there
        told, real = [], win.status.setText
        win.status.setText = lambda text, *a: (told.append(text), real(text, *a))
        for _again in range(2):
            win.toggle_play()
            assert not told.count(SILENT) > said                                           # not before there is a picture
            win._media_at(0.5)
            win._media_at(0.6)
            win.toggle_play()
        assert told.count(SILENT) == said
    finally:
        win.close()
        zoom._pump(qapp, lambda: False, 0.2)


# ---- FSC-0130: the picture is slower than real time
@needs_ffmpeg
@on_windows
def test_the_sound_ends_when_the_picture_cannot_keep_up_and_comes_back_with_the_next_stretch(heard, qapp, speaker, monkeypatch):
    """It would run ahead of the picture: only what is in time with it is heard, and the window says why, once."""
    win, shown = heard(seconds=1.0), []

    class Slow(clipedit.FramePlayer):
        def __init__(self, path, start, info, on_frame, on_end, **kw):
            def picture(t, img):
                shown.append(self)
                self.slow = shown.count(self) > 3
                on_frame(t, img)
            super().__init__(path, start, info, picture, on_end, **kw)
    monkeypatch.setattr(clipedit, "FramePlayer", Slow)
    win._media_off = True
    win.parts = [Part(0.0, 0.6), Part(1.0, 1.6)]
    win.timeline.set_parts(win.parts)
    late, real = [], win._sound_late
    win._sound_late = lambda: (real(), late.append((len(speaker.played), speaker.ended, win._chunks, win._wav)))
    assert _play(qapp, win) >= 8                                              # the picture goes on to the end
    assert late == [(1, 1, [], None), (2, 2, [], None)]                       # each stretch begins with its sound
    assert win.told.count(SLOW) == 1 and SILENT not in win.told
    assert zoom._pump(qapp, lambda: all(_removed(p) for p in speaker.played), 10)
