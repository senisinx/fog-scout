"""FSC-0076: the sound switches of a montage are those of all its recordings, and which track is whose the index says – where
nothing says it, the export asks. The App's own way: RecordingsTab._clip_window with a real index, files made by ffmpeg with
one tone per OBS track, a real export listened to."""
import dataclasses
import itertools
import os
import re
import shutil
from types import SimpleNamespace

import pytest

from fogscout import clipedit, obsrec
from test_clip_export import TONES, _recording
from test_export_for import _heard
from test_obsrec import _drain
from test_upload_editor import _App, _pump
from test_upload_review import _clip, _set_up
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
    assert obsrec.heard_anyway(n, ON, mask) == [] and obsrec.heard_anyway(5, {**ON, "discord": 0.0}, mask) == ([] if mask == 31 else ["discord"])


@pytest.mark.parametrize("mask, wanted, first", [
    (0b101, ("dbd", "mic", "other"), None), (0b101, ("discord",), "0:a:1"), (0b101, obsrec.SOURCES, "0:a:0"),
    (0b1101, ("dbd", "mic"), None), (0b1011, ("dbd",), "0:a:1"), (0b1011, ("mic",), "0:a:2"), (0b11, ("dbd", "mic"), "0:a:1"),
    (0b11, ("dbd", "discord"), None), (0b11, ("mic",), None), (0b1, ("dbd",), None), (0b100001, ("dbd",), None), (0b10, ("dbd",), "all"),
    (0b11110, ("dbd",), "0:a:0")])
def test_an_instant_clip_takes_no_track_with_a_voice_that_is_off(mask, wanted, first):
    """None: that takes a track with others in it, so the clip plays silent."""
    maps, _codec = obsrec.clip_sound_args(bin(mask).count("1"), wanted, mask)
    assert maps == ["-map", "0"] if first == "all" else (maps[1] == "[0:a:0]volume=0[aout]" and maps[-1] == "0:a") if first is None \
        else maps[:4] == ["-map", "0:v", "-map", first]


def test_two_known_tracks_are_everything_and_the_game():
    assert obsrec.track_sources(2, 0b11) == {"dbd": 1, "discord": obsrec.LEGACY}
    assert obsrec.audio_graph(2, ON, mask=0b11) == ("", "0:a:0") and obsrec.heard_anyway(2, {**ON, "mic": 0.0}, 0b11) == ["mic"]
    assert obsrec.audio_graph(2, {**ON, "discord": 0.0}, mask=0b11) == ("", "0:a:1")


def test_a_sound_taken_by_other_tracks_is_not_certain():
    assert not obsrec.edited_sound(2, {"dbd": 0.0, "discord": 0.0, "mic": 1.0}, ("round", 0b1001), 0b1001)
    assert obsrec.edited_sound(5, {**ON, "discord": 0.0}, ("round", 31), 31)
    assert not obsrec.edited_sound(5, {**ON, "discord": 0.0}, ("round", 31), 62)            # taken by other tracks than the index says
    assert not obsrec.edited_sound(6, {**ON, "discord": 0.0}, ("round", 31), 63)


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
    if not compact:
        win.set_page("sound")                                         # FSC-0080: the column shows one page at a time
    return win


def _add(qapp, win, path):
    n = len(win.parts)
    win.timeline.dropped.emit(path)
    assert _pump(qapp, lambda: len(win.parts) == n + 1)


def _switches(win):
    boxes = win.strip.sources if getattr(win, "sharing", False) else win.mix_boxes
    return [k for k in obsrec.SOURCES if boxes[k].isVisibleTo(win) and boxes[k].isEnabled()]


def _asked(win):
    """The text of the question about the sound, or None."""
    if hasattr(win, "strip"):
        return win.strip.still_text.text() if win.strip.still.isVisibleTo(win) else None
    return win.notice.text.text() if win.notice.key == "still_heard" else None


def _yes(win):
    win.strip._heard_yes() if hasattr(win, "strip") else win.notice.choose("export_anyway")


def _export(qapp, app, win, asked=None, about="Discord"):
    """Exported – after the question about the recordings ``asked`` –: {tone's name: how loud}."""
    n = len(app.saved)
    win.save()
    text = _asked(win)
    assert bool(text) is bool(asked), text
    if asked:
        assert all(name in text for name in asked) and about in text and not app.saved[n:] and not win.saved_mix
        _yes(win)
    assert _pump(qapp, lambda: len(app.saved) > n), win.status.text()
    out = os.path.join(app.folder, app.saved[-1]["key"].rel)
    assert clipedit.probe(out, FF).audio_tracks == 1
    return {**{s: _heard(out, tone) for s, tone in TONES.items()}, "all": _heard(out, ALL_TRACKS)}


@needs_ffmpeg
@pytest.mark.parametrize("first, second, asked", [(1, 31, "a.mkv"), (31, 1, "b.mkv"), (3, 31, None), (31, 3, None), (5, 31, "a.mkv"), (31, 5, "b.mkv")])
def test_a_montage_has_the_switches_of_all_its_recordings(qapp, app, tmp_path, first, second, asked):
    """Discord is off: it is in the clip only from a recording that has it nowhere else than with the game – after a yes. With
    tracks 1 and 2 it is not, and what that recording lacks then is said."""
    a, b = _rec(app, tmp_path, "a.mkv", first), _rec(app, tmp_path, "b.mkv", second)
    win = _open(qapp, app, a)
    _add(qapp, win, b)
    assert _switches(win) == list(obsrec.SOURCES)
    assert [k for k in obsrec.SOURCES if win.mix_boxes[k].isChecked()] == ["dbd", "mic", "other"]
    assert win.mix() == {**ON, "discord": 0.0}
    loud = _export(qapp, app, win, [asked or ("a.mkv" if first == 3 else "b.mkv")], "Discord" if asked else "darum nicht im Clip: Mikrofon, Hintergrund")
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
def test_what_is_silent_in_one_recording_is_not_called_silent_beside_another(qapp, app, tmp_path, monkeypatch):
    levels = {**dict.fromkeys(range(5), -20.0), 3: -91.0}              # what the window's own measurement finds
    monkeypatch.setattr(clipedit, "track_levels", lambda *a, **k: levels)
    a, b = _rec(app, tmp_path, "a.mkv", 31), _rec(app, tmp_path, "b.mkv", 31)
    win = _open(qapp, app, a)
    assert _pump(qapp, lambda: "still" in win.mix_boxes["mic"].text())
    assert not win.mix_hint.isVisibleTo(win) and "Auf Spur 4 " in win.mix_boxes["mic"].toolTip()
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
    assert seen == [(streams, wanted, mask if bin(mask).count("1") == streams else 0)]


# ---- what is known of the tracks
@pytest.mark.parametrize("n, mask", [(5, -481), (6, 95), (1, True), (5, 31.0), (5, "31"), (5, None), (4, 31), (6, 31)])
def test_only_a_real_mask_proves_the_tracks(n, mask):
    assert not obsrec.tracks_fit(n, obsrec.SOURCES, mask) and not obsrec.edited_sound(n, ON, ("round", mask), mask)
    with pytest.raises(obsrec.SoundUnknown):
        obsrec.one_sound("round", n, obsrec.SOURCES, mask)


def test_the_real_ones_do():
    assert obsrec.tracks_fit(5, obsrec.SOURCES, 31) and obsrec.tracks_fit(6, ("dbd",), 63) and obsrec.tracks_fit(1, obsrec.SOURCES, 1)


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_a_number_that_is_no_mask_is_asked_about_like_none(qapp, app, tmp_path, compact):
    path = _rec(app, tmp_path, "a.mkv", 0b111011)
    app.recs[0].extra["tracks"] = -481
    obsrec.save_index(app.folder, app.recs)
    app.settings["clip_mix_on"] = {**dict.fromkeys(obsrec.SOURCES, True), "mic": False}
    win = _open(qapp, app, path, compact)
    _export(qapp, app, win, ["a.mkv"], "Mikrofon")
    assert app.saved[-1]["mix"] is False


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_the_mix_follows_the_index_and_is_not_certain_then(qapp, app, tmp_path, compact):
    path = _rec(app, tmp_path, "a.mkv", 31)
    app.recs[0].extra["tracks"] = 62
    obsrec.save_index(app.folder, app.recs)
    win = _open(qapp, app, path, compact)
    app.recs[0].extra["tracks"] = 31
    obsrec.save_index(app.folder, app.recs)
    loud = _export(qapp, app, win)
    assert loud["dbd"] > max(loud["discord"], loud["all"]) + 15 and app.saved[-1]["mix"] is False
    again = _open(qapp, app, path, compact)
    _export(qapp, app, again)
    assert app.saved[-1]["mix"] is True                               # opened since: control


@needs_ffmpeg
@pytest.mark.parametrize("gone", [False, True], ids=["other tracks", "not in the index"])
def test_a_choice_heard_by_other_tracks_is_not_certain(qapp, app, tmp_path, gone):
    path = _rec(app, tmp_path, "a.mkv", 31)
    win = _open(qapp, app, path, True)
    app.recs[0].extra["tracks"] = 0 if gone else 47
    obsrec.save_index(app.folder, app.recs)
    loud = _export(qapp, app, win)                                    # what was known when it was opened still counts for the mix
    assert loud["dbd"] > max(loud["discord"], loud["all"]) + 15 and app.saved[-1]["mix"] is False


# ---- what is off, and what is on, without a switch
@needs_ffmpeg
def test_what_is_off_counts_when_its_switch_is_gone(qapp, app, tmp_path):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 0b1001))
    _add(qapp, win, _rec(app, tmp_path, "b.mkv", 31))
    win.timeline.select(1)
    win.delete_selected()
    assert _switches(win) == ["dbd", "mic"]
    loud = _export(qapp, app, win, ["a.mkv"])
    assert loud["all"] > loud["discord"] + 20 and app.saved[-1]["mix"] is False


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_what_was_switched_off_before_counts_too(qapp, app, tmp_path, compact):
    app.settings["clip_mix_on"] = {**dict.fromkeys(obsrec.SOURCES, True), "other": False}
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 7, known=False), compact)
    assert _switches(win) == ["dbd", "discord"]
    _export(qapp, app, win, ["a.mkv"], "Hintergrund")


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
@pytest.mark.parametrize("known", [True, False], ids=["tracks 1 and 2", "two tracks"])
def test_a_wanted_source_without_a_track_is_said_and_asked_about(qapp, app, tmp_path, compact, known):
    app.settings["clip_mix_on"] = {**dict.fromkeys(obsrec.SOURCES, False), "mic": True}
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 3, known), compact)
    win.save()
    assert _asked(win) == "Keine eigene Spur in a.mkv, von dort darum nicht im Clip: Mikrofon." and not win.saved_mix
    yes = win.strip.still_btn if compact else win.notice.buttons["export_anyway"]
    assert yes.text() == "Ohne diesen Ton exportieren" and yes.toolTip()
    if compact:
        win.strip.answered()
    else:
        win.notice.choose("ignore")
    assert _asked(win) is None and not win.saved_mix
    win.save()
    _yes(win)
    assert _pump(qapp, lambda: app.saved), win.status.text()
    assert clipedit.probe(os.path.join(app.folder, app.saved[-1]["key"].rel), FF).audio_tracks == 0


@needs_ffmpeg
def test_a_source_that_is_off_and_one_that_is_missing_are_one_question(qapp, app, tmp_path):
    app.settings["clip_mix_on"] = {**dict.fromkeys(obsrec.SOURCES, False), "mic": True, "dbd": True}
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 0b101))
    _add(qapp, win, _rec(app, tmp_path, "b.mkv", 3))
    _add(qapp, win, _rec(app, tmp_path, "c.mkv", 31))
    win.save()
    first, second = _asked(win).split("\n")
    assert "a.mkv" in first and "Discord" in first and second == "Keine eigene Spur in b.mkv, von dort darum nicht im Clip: Mikrofon."
    assert win.notice.buttons["export_anyway"].text() == "Trotzdem exportieren"


NOTE = "Eine Tonspur: {} ist hier mit drin, obwohl du es sonst ausschaltest."


def _notes(win):
    """What stands beside the switches, in the card and in the strip."""
    said = "" if win.mix_hint.isHidden() else win.mix_hint.text()
    if hasattr(win, "strip"):
        assert (win.strip.hint.text() if not win.strip.hint.isHidden() else "") == (said if win._has_sound else "")
    return said


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_a_source_that_is_off_and_in_the_one_track_is_named(qapp, app, tmp_path, compact):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 1), compact)
    assert _notes(win) == NOTE.format("Discord") and not win.clip_sound.isHidden()
    win.clip_sound.click()
    assert "Discord" not in _notes(win)                               # nothing of it is in the clip now
    win.clip_sound.click()
    assert _notes(win) == NOTE.format("Discord")
    assert _export(qapp, app, win)["all"] > -40 and app.saved[-1]["mix"] is False        # a note, no question


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_a_microphone_mixed_into_the_game_is_named_as_well(qapp, app, tmp_path, compact):
    from fogscout import qt_clip
    app.settings["clip_mix_on"] = {**dict.fromkeys(obsrec.SOURCES, True), "mic": False}
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 0b101), compact)
    locked = [] if compact else [qt_clip.LEVEL_WHOLE]                 # FSC-0092: Discord's slider, the game being on
    assert _notes(win).split("\n") == [NOTE.format("Mikrofon"), *locked]
    win.mix_boxes["dbd"].setChecked(False)
    assert _notes(win) == ""
    win.mix_boxes["dbd"].setChecked(True)
    _export(qapp, app, win, ["a.mkv"], "Mikrofon")


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_no_note_where_nothing_is_off_or_the_clip_was_made_of_the_choice(qapp, app, tmp_path, compact):
    clip = app.file(_recording(tmp_path / "c.mp4", tones=[TONES["dbd"]], seconds=3), "clip", "c.mp4", mix=True)
    assert "sonst" not in _notes(_open(qapp, app, clip, compact))
    quiet = app.file(_recording(tmp_path / "q.mkv", tones=[], seconds=3), "round", "q.mkv")
    assert "sonst" not in _notes(_open(qapp, app, quiet, compact))    # no sound at all
    app.settings["clip_mix_on"] = {}
    assert "sonst" not in _notes(_open(qapp, app, _rec(app, tmp_path, "a.mkv", 1), compact))


# ---- the export's own line, the settings, the queue
@needs_ffmpeg
def test_the_line_about_the_export_is_about_every_recording(qapp, app, tmp_path):
    app.settings["clip_mix_on"] = {**dict.fromkeys(obsrec.SOURCES, True), "dbd": False, "other": False}
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 0b10011))
    win.mode_box.setCurrentIndex(win.mode_box.findData("copy"))
    win._show_size()
    assert "ohne Ton" in win.size_label.text()                        # control
    _add(qapp, win, _rec(app, tmp_path, "b.mkv", 31))
    win._show_size()
    assert "ohne Ton" not in win.size_label.text() and "Ton neu gemischt" in win.size_label.text()
    win.timeline.select(0)
    win.delete_selected()
    assert "ohne Ton" not in win.size_label.text()


@needs_ffmpeg
def test_a_window_writes_only_the_switches_changed_in_it(qapp, app, tmp_path):
    app.settings.update(clip_mix_on={}, clip_mix_vol={})
    a, b = _rec(app, tmp_path, "a.mkv", 31), _rec(app, tmp_path, "b.mkv", 7)
    one, two = _open(qapp, app, a), _open(qapp, app, b, True)
    one.mix_boxes["mic"].setChecked(False)
    one.mix_sliders["discord"].setValue(30)
    two.mix_sliders["dbd"].setValue(50)
    two.mix_boxes["discord"].setChecked(False)
    assert app.settings["clip_mix_on"] == {"mic": False, "discord": False} and app.settings["clip_mix_vol"] == {"discord": 30, "dbd": 50}
    assert not _open(qapp, app, a).mix_boxes["mic"].isChecked()


@needs_ffmpeg
@pytest.mark.parametrize("way", ["montage", "alone", "compact"])
def test_a_recording_replaced_while_the_export_waits_is_not_exported(qapp, app, tmp_path, monkeypatch, way):
    from fogscout import qt_clip
    a, b = _rec(app, tmp_path, "a.mkv", 31), _rec(app, tmp_path, "b.mkv", 31)
    new = _recording(tmp_path / "new.mkv", tones=[OF_TRACK[t] for t in (1, 3, 4)], seconds=3)
    win, enter = _open(qapp, app, a, way == "compact"), qt_clip.EXPORTS.enter
    if way == "montage":
        _add(qapp, win, b)

    def swap(job):
        with open(new, "rb") as src, open(b if way == "montage" else a, "wb") as dst:
            shutil.copyfileobj(src, dst)
        enter(job)
    monkeypatch.setattr(qt_clip.EXPORTS, "enter", swap)
    win.save()
    assert _asked(win) is None and _pump(qapp, lambda: not qt_clip._SAVES, 20)
    assert not app.saved and "eine Aufnahme wurde inzwischen ersetzt" in win.status.text()
    assert not [f for f in os.listdir(obsrec.clips_dir(app.folder)) if f.endswith(".mp4")]


# ---- the instant clip
def _f8(obs, app, tmp_path, monkeypatch, mask, wanted, says=None, sure=900.0, n=None):
    """An instant clip cut by the real ffmpeg from a buffer with the OBS tracks ``mask``: (event, Clip, file). ``says``: the mask OBS
    names, ``n``: the number of tracks read."""
    obs.record_dir = app.folder
    r, posted = _set_up(obs, app.folder, clip_sources=wanted)
    monkeypatch.setattr(r, "_written_tracks", lambda c: mask if says is None else says)
    monkeypatch.setattr(r, "_sure_for", lambda t: sure)
    real, made = r._save_replay, _recording(tmp_path / f"buffer {mask}.mkv", tones=[OF_TRACK[t] for t in _tracks(mask)], seconds=3)

    def save(c):
        path = real(c)
        shutil.copyfile(made, path)
        return path
    monkeypatch.setattr(r, "_save_replay", save)
    if n is not None:
        monkeypatch.setattr(obsrec, "audio_tracks", lambda *a, unread=0, **k: unread)
    _drain(posted)
    r._instant_clip({"label": "Coal Tower"})
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    [c] = app.clips = obsrec.load_clips(obsrec.clips_dir(app.folder))
    assert d["ok"] and not d["whole"], d
    return d, c, d["path"]


def _of_track(path, k):
    """Which tones are in audio track ``k``."""
    one = f"{path}.{k}.wav"
    rc, err = obsrec._run([FF, "-v", "error", "-y", "-i", path, "-map", f"0:a:{k}", one], timeout=60)
    assert rc == 0, err
    return {t for t, tone in OF_TRACK.items() if _heard(one, tone) > -30}


@needs_ffmpeg
@pytest.mark.parametrize("mask, wanted, kw", [
    (3, ("dbd", "discord"), {}), (1, ("dbd",), {}), (1, ("mic",), {"says": 0}), (5, ("dbd", "mic", "other"), {}), (33, ("dbd",), {}),
    (31, ("dbd",), {"says": 0}), (13, ("dbd",), {"says": 31}), (31, ("dbd",), {"sure": 0.0}), (31, ("dbd",), {"n": -1}), (7, ("mic",), {})],
    ids=["1+2 no mic", "one track", "one unknown", "1+3", "1+6", "unknown", "another number", "since when", "not read", "no own track"])
def test_an_instant_clip_that_cannot_leave_a_voice_out_plays_silent_and_keeps_it(obs, app, tmp_path, monkeypatch, mask, wanted, kw):
    d, c, path = _f8(obs, app, tmp_path, monkeypatch, mask, wanted, **kw)
    proved = mask if not kw else 0
    assert (d["quiet"], d["mix"], c.quiet, c.mix, c.tracks) == (True, False, True, False, proved)
    assert clipedit.probe(path, FF).audio_tracks == len(_tracks(mask)) + 1
    assert [_of_track(path, k) for k in range(len(_tracks(mask)) + 1)] == [set(), *({t} for t in _tracks(mask))]
    info = obsrec._run([FF, "-hide_banner", "-i", path], timeout=30)[1]
    assert [b"(default)" in line for line in info.splitlines() if b": Audio:" in line] == [True] + [False] * len(_tracks(mask))
    with pytest.raises(obsrec.SoundUnknown):                          # what YouTube would take
        obsrec.one_sound("clip", len(_tracks(mask)) + 1, wanted, 0, c.mix)


@needs_ffmpeg
@pytest.mark.parametrize("mask, wanted, tracks, order", [
    (31, obsrec.SOURCES, 31, [{2, 3, 4, 5}, {2}, {3}, {4}, {5}]), (31, ("dbd", "mic"), 31, [{2, 4}, {2}, {3}, {4}, {5}]),
    (62, ("dbd",), 63, [{2}, {2}, {3}, {4}, {5}, {6}]), (62, obsrec.SOURCES, 61, [{2, 3, 4, 5}, {3}, {4}, {5}, {6}]),
    (3, ("dbd",), 3, [{2}, {2}]), (5, obsrec.SOURCES, 5, [{1}, {3}]), (1, obsrec.SOURCES, 1, [{1}]), (2, ("dbd",), 2, [{2}])])
def test_an_instant_clip_knows_its_own_tracks(obs, app, tmp_path, monkeypatch, mask, wanted, tracks, order):
    d, c, path = _f8(obs, app, tmp_path, monkeypatch, mask, wanted)
    assert "quiet" not in d and not c.quiet and c.tracks == tracks and c.mix is (mask == 31 or mask == 1)
    assert [_of_track(path, k) for k in range(clipedit.probe(path, FF).audio_tracks)] == order


@needs_ffmpeg
@pytest.mark.parametrize("noted", [True, False], ids=["noted", "an older one"])
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_an_instant_clip_is_edited_by_its_own_tracks(qapp, obs, app, tmp_path, monkeypatch, compact, noted):
    _d, c, path = _f8(obs, app, tmp_path, monkeypatch, 62, ("dbd",) if noted else obsrec.SOURCES)
    if not noted:
        c.tracks = 0
        obsrec.save_clips(obsrec.clips_dir(app.folder), [c])
    app.settings["clip_mix_on"] = {**dict.fromkeys(obsrec.SOURCES, False), "dbd": True}
    win = _open(qapp, app, path, compact)
    loud = _export(qapp, app, win, None if noted else [os.path.basename(path)])
    assert loud["dbd"] > loud["discord"] + 20 or not noted


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
@pytest.mark.parametrize("mask, says", [(31, 0), (3, 3), (1, 1)], ids=["unknown", "1+2", "one track"])
def test_the_sound_of_a_silent_instant_clip_comes_back_in_the_editor(qapp, obs, app, tmp_path, monkeypatch, compact, mask, says):
    _d, _c, path = _f8(obs, app, tmp_path, monkeypatch, mask, ("dbd", "discord"), says=says)
    name = os.path.basename(path)
    win = _open(qapp, app, path, compact)
    if compact:
        win.share_btn.click()
    back = win.strip.sound if compact else win.clip_sound
    assert back.isVisibleTo(win) and not back.isChecked() and _switches(win) == [] and "ohne Ton" in win.size_label.text() \
        and win._sound_job((0.0, 2.0, 1.0, 0.0), 0.0, 2.0, 0.0)() is None
    back.click()
    if mask == 1:
        assert win.mix() is None and "Discord" in _notes(win)
        assert _export(qapp, app, win)["all"] > -40
        return
    assert _switches(win) == (list(obsrec.SOURCES) if mask == 31 else ["dbd", "discord"])
    loud = _export(qapp, app, win, [name] if mask == 31 else None)    # Discord is off here
    assert loud["dbd"] > max(loud["discord"], loud["all"]) + 15 and app.saved[-1]["mix"] is False
    win.mix_boxes["discord"].setChecked(True)
    loud = _export(qapp, app, win)
    assert (loud["all"] > -30, loud["discord"] > -30) == (mask == 3, mask == 31)


@needs_ffmpeg
def test_the_big_editor_goes_on_with_the_sound_brought_back_in_the_preview(qapp, obs, app, tmp_path, monkeypatch):
    _d, _c, path = _f8(obs, app, tmp_path, monkeypatch, 31, ("dbd",), says=0)
    small = _open(qapp, app, path, True)
    small.clip_sound.click()
    big = _open(qapp, app, path)
    assert not any(big.mix().values())
    big.take_over(0.0, 2.0, 0.0, sound=small.sound_over())
    assert big.clip_sound.isChecked() and big.mix() == {**ON, "discord": 0.0}


@needs_ffmpeg
@pytest.mark.parametrize("first", [False, True], ids=["added", "first of a new one"])
def test_a_silent_instant_clip_does_not_silence_a_montage(qapp, obs, app, tmp_path, monkeypatch, first):
    _d, _c, path = _f8(obs, app, tmp_path, monkeypatch, 31, ("dbd",), says=0)
    rec = _rec(app, tmp_path, "a.mkv", 31)
    if first:
        win = app.open(path, montage_new=[(rec, [])])
        win._volume = 0.0
        win.show()
        assert _pump(qapp, lambda: win.preview._img is not None and len(win.parts) == 2 and win.sources == [path, rec])
    else:
        win = _open(qapp, app, rec)
        _add(qapp, win, path)
    assert win.mix() == {**ON, "discord": 0.0}
    loud = _export(qapp, app, win, [os.path.basename(path)])
    assert loud["dbd"] > max(loud["discord"], loud["all"]) + 15


@pytest.mark.parametrize("auto", [True, False])
@pytest.mark.parametrize("whole", [True, False])
def test_a_silent_instant_clip_is_told_and_never_uploaded_by_itself(auto, whole):
    from fogscout.app_settings import CLIP_QUIET, SettingsTab
    logs, shown, sent = [], [], []
    app = SimpleNamespace(settings={"youtube_on": auto}, _yt_ready=lambda: True, _yt_takes_clips=lambda: auto, _clip_toast=lambda *a: shown.append(a),
                          _log=lambda text, *a: logs.append(text), _rec_card_clip_saved=lambda f: None, _rec_dirty=False,
                          _yt_auto_clip=lambda name, *a, **k: sent.append(name))
    SettingsTab._rec_event(app, "clip", {"ok": True, "whole": whole, "quiet": True, "file": "a.mp4", "path": "a.mp4", "seconds": 30})
    assert not sent and logs.count(CLIP_QUIET) == 1 and any("nur von Hand" in t for t in logs) is auto
    assert whole or shown[0][1] == CLIP_QUIET


@pytest.mark.parametrize("line, mask", [
    ('{"file": "a.mp4", "tracks": 31}', 31), ('{"file": "a.mp4", "mix": true}', 31), ('{"file": "a.mp4"}', 0), ('{"file": "a.mp4", "tracks": -481}', 0),
    ('{"file": "a.mp4", "tracks": 95}', 0), ('{"file": "a.mp4", "tracks": 3.8}', 0), ('{"file": "a.mp4", "tracks": "31"}', 0), ('{"file": "a.mp4", "tracks": 3, "quiet": true}', "3 behind"),
    ('{"file": "a.mp4", "tracks": 95, "quiet": true}', "0 behind"), ('{"file": "a.mp4", "tracks": 31, "quiet": 1}', 31)])
def test_what_the_clip_index_says_of_the_tracks(tmp_path, line, mask):
    (tmp_path / obsrec.CLIPS_INDEX).write_text(line + "\n", encoding="utf-8")
    [c] = obsrec.load_clips(str(tmp_path))
    got = obsrec.clip_mask(c)
    assert (f"{int(got)} behind" if isinstance(got, obsrec.Behind) else got) == mask


# ---- the second look at it
def _instead(path, new):
    with open(new, "rb") as src, open(path, "wb") as dst:
        shutil.copyfileobj(src, dst)


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_a_recording_replaced_since_it_was_opened_is_not_exported(qapp, app, tmp_path, compact):
    from fogscout import qt_clip
    path = _rec(app, tmp_path, "a.mkv", 31)
    win = _open(qapp, app, path, compact)
    _instead(path, _recording(tmp_path / "new.mkv", tones=[OF_TRACK[t] for t in (1, 3, 4)], seconds=3))
    win.save()
    assert _pump(qapp, lambda: not qt_clip._SAVES, 20)
    assert not app.saved and "eine Aufnahme wurde inzwischen ersetzt" in win.status.text()


@needs_ffmpeg
@pytest.mark.parametrize("now", [62, 0], ids=["other tracks", "says nothing"])
def test_an_index_put_right_while_the_export_waits_stops_it(qapp, app, tmp_path, monkeypatch, now):
    from fogscout import qt_clip
    path = _rec(app, tmp_path, "a.mkv", 62)
    app.recs[0].extra["tracks"] = 31
    obsrec.save_index(app.folder, app.recs)
    win, enter = _open(qapp, app, path), qt_clip.EXPORTS.enter

    def right(job):
        app.recs[0].extra["tracks"] = now
        obsrec.save_index(app.folder, app.recs)
        enter(job)
    monkeypatch.setattr(qt_clip.EXPORTS, "enter", right)
    win.save()
    assert _pump(qapp, lambda: not qt_clip._SAVES and (app.saved or "ersetzt" in win.status.text()), 20)
    assert bool(app.saved) is (now == 0)


@needs_ffmpeg
@pytest.mark.parametrize("off", [True, False], ids=["switched off here", "as it was"])
def test_a_clip_made_with_a_voice_is_not_certain_once_that_is_switched_off(qapp, app, tmp_path, off):
    app.settings["clip_mix_on"] = {}
    clip = app.file(_recording(tmp_path / "c.mp4", tones=[ALL_TRACKS], seconds=3), "clip", "c.mp4", mix=True)
    win = _open(qapp, app, clip)
    _add(qapp, win, _rec(app, tmp_path, "b.mkv", 31))
    win.mix_boxes["discord"].setChecked(not off)
    win.timeline.select(1)
    win.delete_selected()
    assert _switches(win) == [] and (_notes(win) == NOTE.format("Discord")) is off
    _export(qapp, app, win)
    assert app.saved[-1]["mix"] is not off


@needs_ffmpeg
@pytest.mark.parametrize("mask, says", [(1, 1), (31, 0)], ids=["one track", "unknown"])
def test_the_player_plays_a_silent_instant_clip_silent(qapp, obs, app, tmp_path, monkeypatch, mask, says):
    """… as every other player does, and Discord: it is not taken for a clip with sound."""
    _d, _c, path = _f8(obs, app, tmp_path, monkeypatch, mask, ("dbd",), says=says)
    win = _open(qapp, app, path, True)
    win.player_only, win._volume = True, 1.0                          # only made here, not played
    wav = win._sound_job((0.0, 2.0, 1.0, 0.0), 0.0, 2.0, 0.0)()
    assert wav and max(_heard(wav, tone) for tone in (*TONES.values(), ALL_TRACKS)) < -60


@needs_ffmpeg
@pytest.mark.parametrize("every", [True, False], ids=["all on", "discord off"])
def test_a_montage_asks_before_a_silent_instant_clip_is_heard_again(qapp, obs, app, tmp_path, monkeypatch, every):
    """Whatever is on in the editor: for the clip something was off."""
    app.settings["clip_mix_on"] = {} if every else dict(NO_DISCORD)
    _d, c, path = _f8(obs, app, tmp_path, monkeypatch, 1, ("dbd",))
    other = os.path.join(os.path.dirname(path), "other.mp4")
    shutil.copyfile(path, other)
    app.clips = [c, dataclasses.replace(c, file="other.mp4")]
    obsrec.save_clips(os.path.dirname(path), app.clips)
    win = app.open(path, montage_new=[(other, [])])
    win._volume = 0.0
    win.show()
    assert _pump(qapp, lambda: win.preview._img is not None and len(win.parts) == 2)
    win.save()
    assert os.path.basename(path) in (_asked(win) or "") and "stumm" in _asked(win) and not app.saved
    assert "Trotzdem exportieren" in [b.text() for b in win.notice.buttons.values()]
    win.notice.choose("ignore")
    win.clip_sound.click()                                            # without sound nothing is asked
    win.save()
    assert _asked(win) is None and _pump(qapp, lambda: app.saved)


@needs_ffmpeg
def test_the_yes_to_a_missing_source_does_not_say_it_is_nowhere(qapp, app, tmp_path):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 19))
    _add(qapp, win, _rec(app, tmp_path, "b.mkv", 31))
    for key in obsrec.SOURCES:
        win.mix_boxes[key].setChecked(key in ("discord", "mic"))
    win.save()
    assert "a.mkv, von dort darum nicht" in _asked(win) and "b.mkv" not in _asked(win)
    assert "Trotzdem exportieren" in [b.text() for b in win.notice.buttons.values()]
    _yes(win)
    assert _pump(qapp, lambda: app.saved)
    out = os.path.join(app.folder, app.saved[-1]["key"].rel)
    assert _heard(out, TONES["discord"]) > -40


@pytest.mark.parametrize("mask", [0, 1, 0b11])
def test_a_file_with_two_tracks_is_asked_without_a_mix(mask):
    """FSC-0139: a player without volumes of its own (mix None) raised here for a recording with two audio tracks."""
    assert obsrec.audio_graph(2, None, mask=mask) == ("", "0:a?")            # the first track: everything
    assert obsrec.mixed_in(2, None, mask) == ["mic", "other"]
