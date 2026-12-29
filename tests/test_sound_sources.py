"""FSC-0076: the sound switches of a montage are those of all its recordings, and which track is whose the index says – where
nothing says it, the export asks. The App's own way: RecordingsTab._clip_window with a real index, files made by ffmpeg with
one tone per OBS track, a real export listened to."""
import itertools
import os
import re

import pytest

from fogscout import clipedit, obsrec
from test_clip_export import TONES, _recording
from test_export_for import _heard
from test_upload_editor import _App, _pump
from test_upload_review import _clip
from test_ytupload import FF, needs_ffmpeg
import test_upload_review

obs = test_upload_review.obs
ALL_TRACKS = 300                                                      # the tone of track 1
OF_TRACK = {1: ALL_TRACKS, **{obsrec.SOURCE_TRACKS[s][1]: tone for s, tone in TONES.items()}, 6: 5200}
ON = dict.fromkeys(obsrec.SOURCES, 1.0)
NO_DISCORD = {**dict.fromkeys(obsrec.SOURCES, True), "discord": False}


def _tracks(mask):
    return [t for t in range(1, 7) if mask >> (t - 1) & 1]


# ---- which track is whose
def _taken(n, mix, mask=0):
    """The 0-based audio tracks of a file that are heard with ``mix``."""
    flt, amap = obsrec.audio_graph(n, mix, mask=mask)
    return {int(i) for i in re.findall(r"0:a:(\d)", flt or amap or "")} | ({0} if amap == "0:a?" else set())


@pytest.mark.parametrize("mask", range(1, 64))
def test_every_choice_is_kept_on_all_tracks_obs_can_write_or_said_to_be_impossible(mask):
    tracks = _tracks(mask)
    n, of = len(tracks), {obsrec.SOURCE_TRACKS[s][1]: s for s in obsrec.SOURCES}
    switches = [s for s in obsrec.SOURCES if s in obsrec.track_sources(n, mask)]
    for keys in (switches, list(obsrec.SOURCES)):                     # the recording alone, and in a montage
        for on in itertools.product((0.0, 1.0), repeat=len(keys)):
            mix = dict(zip(keys, on))
            wanted = {s for s, v in mix.items() if v}
            got = [tracks[i] for i in _taken(n, mix, mask)]
            assert 6 not in got or mask in (32, 33)                    # nobody knows what the sixth is
            assert 1 not in got or len(got) == 1                       # everything and one of it again: too loud
            heard = set(obsrec.SOURCES) if 1 in got else {of[t] for t in got if t in of}
            assert {s for s in heard - wanted if s in mix} == set(obsrec.heard_anyway(n, mix, mask)) - ({*mix} if 6 in got else set())
            if not wanted:
                assert not got
            assert not {s for s in wanted if obsrec.SOURCE_TRACKS[s][1] in tracks} - heard
            if "dbd" in wanted and mask & 1:
                assert "dbd" in heard                                  # the game is never lost while it is there


@pytest.mark.parametrize("n", [2, 3, 4])
@pytest.mark.parametrize("mask", [0, 31, 63, 1, None, True, "7"])
def test_where_nothing_says_which_tracks_they_are_all_that_is_off_is_asked_about(n, mask):
    assert obsrec.track_sources(n, mask) == obsrec.track_sources(n)
    assert obsrec.heard_anyway(n, {**ON, "discord": 0.0}, mask) == ["discord"]
    assert obsrec.heard_anyway(n, {"dbd": 1.0, "discord": 0.0, "mic": 0.0}, mask) == ["discord", "mic"]
    assert obsrec.heard_anyway(n, ON, mask) == [] and obsrec.heard_anyway(5, {**ON, "discord": 0.0}, mask) == []


@pytest.mark.parametrize("mask, wanted, first", [
    (0b101, ("dbd", "mic", "other"), None), (0b101, ("discord",), "0:a:1"), (0b101, obsrec.SOURCES, "0:a:0"),
    (0b1101, ("dbd", "mic"), "0:a:2"), (0b1011, ("dbd",), "0:a:1"), (0b1011, ("mic",), "0:a:2"), (0b11, ("dbd", "mic"), "0:a:1")])
def test_an_instant_clip_takes_no_track_with_a_voice_that_is_off(mask, wanted, first):
    maps, _codec = obsrec.clip_sound_args(bin(mask).count("1"), wanted, mask)
    assert maps[:3] == ["-map", "0:v", "-an"] if first is None else maps[:4] == ["-map", "0:v", "-map", first]


def test_two_known_tracks_are_everything_and_the_game():
    assert obsrec.track_sources(2, 0b11) == {"dbd": 1, "discord": obsrec.LEGACY}
    assert obsrec.audio_graph(2, ON, mask=0b11) == ("", "0:a:0") and obsrec.heard_anyway(2, {**ON, "mic": 0.0}, 0b11) == ["mic"]
    assert obsrec.audio_graph(2, {**ON, "discord": 0.0}, mask=0b11) == ("", "0:a:1")


def test_a_sound_taken_by_other_tracks_is_not_certain():
    assert not obsrec.edited_sound(2, {"dbd": 0.0, "discord": 0.0, "mic": 1.0}, ("round", 0b1001), 0b1001)
    assert obsrec.edited_sound(5, {**ON, "discord": 0.0}, ("round", 31), 31)


# ---- the windows
@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def app(qapp, tmp_path):
    a = _App(tmp_path, clip_mix_on=dict(NO_DISCORD))
    yield a
    for win in a.wins:
        win._closing_asked = True
        win.close()
    _pump(qapp, lambda: False, 0.1)


def _rec(app, tmp_path, name, mask, known=True):
    """A recording of the index with the OBS tracks ``mask``."""
    src = _recording(tmp_path / f"src {name}", tones=[OF_TRACK[t] for t in _tracks(mask)], seconds=3)
    return app.file(src, "round", name, tracks=mask if known else None)


def _open(qapp, app, path, compact=False):
    win = app.open(path, compact=compact)
    win._volume = 0.0                                                 # the tests are not heard
    win.resize(1400, 860)
    win.show()
    assert _pump(qapp, lambda: win.preview._img is not None and getattr(win, "_pstate", "") != "loading")
    return win


def _add(qapp, win, path):
    n = len(win.parts)
    win.timeline.dropped.emit(path)
    assert _pump(qapp, lambda: len(win.parts) == n + 1)


def _switches(win):
    return [k for k in obsrec.SOURCES if win.mix_boxes[k].isVisibleTo(win) and win.mix_boxes[k].isEnabled()]


def _asked(win):
    """The text of the question about the sound, or None."""
    if hasattr(win, "strip"):
        return win.strip.still_text.text() if win.strip.still.isVisibleTo(win) else None
    return win.notice.text.text() if win.notice.key == "still_heard" else None


def _yes(win):
    win.strip._heard_yes() if hasattr(win, "strip") else win.notice.choose("export_anyway")


def _export(qapp, app, win, asked=None):
    """Exported – after the question about the recordings ``asked`` –: {tone's name: how loud}."""
    n = len(app.saved)
    win.save()
    text = _asked(win)
    assert bool(text) is bool(asked), text
    if asked:
        assert all(name in text for name in asked) and "Discord" in text and not app.saved[n:] and not win.saved_mix
        _yes(win)
    assert _pump(qapp, lambda: len(app.saved) > n), win.status.text()
    out = os.path.join(obsrec.clips_dir(app.folder), app.saved[-1]["file"])
    assert clipedit.probe(out, FF).audio_tracks == 1
    return {**{s: _heard(out, tone) for s, tone in TONES.items()}, "all": _heard(out, ALL_TRACKS)}


@needs_ffmpeg
@pytest.mark.parametrize("first, second, asked", [(1, 31, "a.mkv"), (31, 1, "b.mkv"), (3, 31, None), (31, 3, None), (5, 31, "a.mkv"), (31, 5, "b.mkv")])
def test_a_montage_has_the_switches_of_all_its_recordings(qapp, app, tmp_path, first, second, asked):
    """Discord is off: it is in the clip only from a recording that has it nowhere else than with the game – after a yes."""
    a, b = _rec(app, tmp_path, "a.mkv", first), _rec(app, tmp_path, "b.mkv", second)
    win = _open(qapp, app, a)
    _add(qapp, win, b)
    assert _switches(win) == list(obsrec.SOURCES)
    assert [k for k in obsrec.SOURCES if win.mix_boxes[k].isChecked()] == ["dbd", "mic", "other"]
    assert win.mix() == {**ON, "discord": 0.0}
    loud = _export(qapp, app, win, asked and [asked])
    assert min(loud[s] for s in ("dbd", "mic", "other")) > loud["discord"] + 20
    assert (loud["all"] > loud["discord"] + 20) is bool(asked)


@needs_ffmpeg
def test_the_switches_come_and_go_with_the_recordings(qapp, app, tmp_path):
    a, b = _rec(app, tmp_path, "a.mkv", 1), _rec(app, tmp_path, "b.mkv", 31)
    win = _open(qapp, app, a)
    assert _switches(win) == [] and win.clip_sound.isVisibleTo(win) and win.mix() is None
    _add(qapp, win, b)
    assert _switches(win) == list(obsrec.SOURCES) and not win.clip_sound.isVisibleTo(win) and not win.mix_hint.isVisibleTo(win)
    win.undo()
    assert _switches(win) == [] and win.clip_sound.isVisibleTo(win) and win.mix() is None and win.mix_hint.isVisibleTo(win)
    win.redo()
    win.mix_boxes["mic"].setChecked(False)
    assert win.mix() == {**ON, "discord": 0.0, "mic": 0.0}
    win.undo()
    win.redo()
    assert win.mix() == {**ON, "discord": 0.0, "mic": 0.0} and app.settings["clip_mix_on"] == {**NO_DISCORD, "mic": False}


@needs_ffmpeg
def test_a_clip_without_sound_stays_one_when_a_recording_joins(qapp, app, tmp_path):
    a, b = _rec(app, tmp_path, "a.mkv", 1), _rec(app, tmp_path, "b.mkv", 31)
    win = _open(qapp, app, a)
    win.clip_sound.click()
    _add(qapp, win, b)
    assert not any(win.mix().values()) and win.clip_sound.isVisibleTo(win) and _switches(win) == []
    win.clip_sound.click()
    assert _switches(win) == list(obsrec.SOURCES) and win.mix() == {**ON, "discord": 0.0}


@needs_ffmpeg
def test_what_is_silent_in_one_recording_is_not_called_silent_beside_another(qapp, app, tmp_path):
    a, b = _rec(app, tmp_path, "a.mkv", 31), _rec(app, tmp_path, "b.mkv", 31)
    win = _open(qapp, app, a)
    win._show_levels({**dict.fromkeys(range(5), -20.0), 3: -91.0})
    assert "still" in win.mix_boxes["mic"].text() and win.mix_hint.isVisibleTo(win) and "(Spur 4)" in win.mix_hint.text()
    _add(qapp, win, b)
    assert "still" not in win.mix_boxes["mic"].text() and not win.mix_hint.isVisibleTo(win)
    win.undo()
    assert "still" in win.mix_boxes["mic"].text()
    _add(qapp, win, _rec(app, tmp_path, "c.mkv", 1))
    win.timeline.select(0)
    win.delete_selected()
    assert _switches(win) == [] and win.mix_hint.isVisibleTo(win) and "Eine Tonspur" in win.mix_hint.text()


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_tracks_one_and_three_are_not_taken_for_one_and_two(qapp, app, tmp_path, compact):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 0b101), compact)
    assert _switches(win) == ["dbd", "discord"]
    loud = _export(qapp, app, win, ["a.mkv"])                         # not Discord alone, as before
    assert loud["all"] > loud["discord"] + 20
    win.mix_boxes["discord"].setChecked(True)
    assert _export(qapp, app, win)["all"] > loud["discord"] + 20
    win.mix_boxes["dbd"].setChecked(False)
    loud = _export(qapp, app, win)
    assert loud["discord"] > loud["all"] + 20


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_the_preview_and_the_export_take_the_track_that_is_the_microphone(qapp, app, tmp_path, compact):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 0b1011), compact)
    assert _switches(win) == ["dbd", "mic"]
    win.mix_boxes["dbd"].setChecked(False)
    loud = _export(qapp, app, win)
    assert loud["mic"] > max(loud[s] for s in loud if s != "mic") + 20
    win._volume = 1.0
    wav = win._sound_job((0.0, 2.0, 1.0, 0.0), 0.0, 2.0, 0.0)()
    try:
        assert _heard(wav, TONES["mic"]) > _heard(wav, ALL_TRACKS) + 20
    finally:
        os.remove(wav)


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_unknown_tracks_are_asked_about_once(qapp, app, tmp_path, compact):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 15, known=False), compact)
    win.save()
    assert "Discord" in _asked(win) and not win.saved_mix
    if compact:
        win.strip.answered()                                          # „Abbrechen“
    else:
        win.notice.choose("ignore")
    assert _asked(win) is None and not win.saved_mix
    loud = _export(qapp, app, win, ["a.mkv"])
    assert loud["discord"] < loud["dbd"] - 20
    _export(qapp, app, win)                                           # the same again: they said yes
    win.mix_boxes["mic"].setChecked(False)
    win.save()
    assert "Mikrofon" in _asked(win)
    win.mix_boxes["mic"].setChecked(True)
    win.mix_boxes["discord"].setChecked(True)
    if compact:
        assert _asked(win) is None                                    # it was about another sound
    else:
        win.notice.choose("ignore")
    _export(qapp, app, win)


@needs_ffmpeg
def test_both_questions_come_one_after_the_other_in_the_strip(qapp, app, tmp_path):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 15, known=False), True)
    win.share_btn.click()
    win.strip.censor.setChecked(True)
    win.preview.set_boxes([])
    win.save()
    assert _asked(win) and not win.strip.question.isVisibleTo(win)
    _yes(win)
    assert _asked(win) is None and win.strip.question.isVisibleTo(win) and not win.saved_mix
    win.strip._uncensored()
    assert _pump(qapp, lambda: app.saved) and _asked(win) is None and not win.strip.question.isVisibleTo(win)


@pytest.mark.parametrize("tracks, streams, wanted, mask", [("5", 2, ("dbd", "mic", "other"), 5), ("11", 3, ("dbd",), 11), ("31", 2, ("dbd",), 31)])
def test_an_instant_clip_is_cut_by_the_tracks_obs_says_it_writes(obs, tmp_path, monkeypatch, tracks, streams, wanted, mask):
    seen, args = [], obsrec.clip_sound_args
    monkeypatch.setattr(obsrec, "clip_sound_args", lambda *a: seen.append(a) or args(*a))
    assert _clip(obs, tmp_path, monkeypatch, streams, profile={("AdvOut", "RecTracks"): tracks}, clip_sources=wanted) is False
    assert seen == [(streams, wanted, mask)]
