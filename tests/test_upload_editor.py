"""FSC-0021 (TASK-004, points 1/5 and 13): what the clip editor says about the sound of a clip it saved. The App's own way –
``RecordingsTab._clip_window`` with a real index, a real export, ``_clip_saved`` – with files made by ffmpeg; the number in
a test's name is the point's. The cases marked "control" passed before as well."""
import os
import subprocess
import time
import types

import pytest

from fogscout import obsrec
from fogscout import ytupload as yt
from fogscout.app_recordings import RecordingsTab
from fogscout.app_youtube import YouTubeUpload
from test_ytupload import ALL, FF, _heard, needs_ffmpeg
import test_ytupload

five_tracks = test_ytupload.five_tracks
pytestmark = needs_ffmpeg


@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


class _Settings(dict):
    set = dict.__setitem__


class _App(RecordingsTab, YouTubeUpload):
    """As much of the App as opens an editor and takes over what it saved."""

    def __init__(self, tmp_path, **settings):
        self.folder = str(tmp_path / "rec")
        os.makedirs(obsrec.clips_dir(self.folder))
        self.settings = _Settings({"clip_mode": "copy", "rec_clip_sources": list(ALL), **settings})
        self.data_dir, self.root_dir, self.qt = str(tmp_path / "data"), str(tmp_path), None
        self.recs, self.clips, self.saved, self.queued, self.wins = [], [], [], [], []
        self.recorder = types.SimpleNamespace(folder=lambda: self.folder, add_clip=lambda **m: self.saved.append(m),
                                              protect=lambda *_a: None, deleting=lambda _p: False)
        self._clip_windows, self._hist = [], None                   # no round runs (the player asks)

    def _log(self, *_a):
        pass

    _claude_editor_key = _tour_editor = _log

    def _yt_auto_clip(self, *_a, mix=False, **_k):
        self.queued.append(mix)

    def file(self, src, kind, name, first_only=False, tracks=None, mix=False, two=False):
        """A recording ("round", its OBS tracks as the index says them), a clip or a file the index does not know."""
        path = os.path.join(obsrec.clips_dir(self.folder) if kind == "clip" else self.folder, name)
        maps = ["-map", "0:v", "-map", "0:a:0"] + (["-map", "0:a:1"] if two else [])
        subprocess.run([FF, "-loglevel", "error", "-i", src, *(maps if first_only or two else ["-map", "0"]), "-c", "copy", path],
                       check=True)
        if kind == "round":
            extra = {"sources": list(ALL), **({"tracks": tracks} if tracks else {})}
            self.recs.append(obsrec.Recording(t=100.0 + len(self.recs), file=name, label="Coal Tower", extra=extra))
        elif kind == "clip":
            self.clips.append(obsrec.Clip(file=name, t=1.0 + len(self.clips), mix=mix))
        obsrec.save_index(self.folder, self.recs)
        obsrec.save_clips(obsrec.clips_dir(self.folder), self.clips)
        return path

    def round(self):
        return self.recs[0] if self.recs else types.SimpleNamespace(
            t=0.0, marks=[], extra={}, map_id="", label="", role="", killer="", farming=False)

    def open(self, path, **kw):
        win = self._clip_window(self.round(), path, **kw)
        self.wins.append(win)
        return win


def _pump(app, until, seconds=60):
    end = time.time() + seconds
    while time.time() < end and not until():
        app.processEvents()
        time.sleep(0.01)
    return until()


@pytest.fixture
def make(qapp, tmp_path):
    made = []

    def _make(**settings):
        made.append(_App(tmp_path, **settings))
        return made[-1]
    yield _make
    for app in made:
        for win in app.wins:
            win._closing_asked = True
            win.close()
    _pump(qapp, lambda: False, 0.1)


def _save(qapp, app, win, asked=False):
    """Saved; whether the clip counts as certain – in the index and for the queue. ``asked``: first the question about a
    source that is off and may be heard all the same, answered with yes."""
    win.save()
    assert (getattr(getattr(win, "notice", None), "key", None) == "still_heard") is asked       # (a compact window has none)
    if asked:
        win._notice_choice("still_heard", "export_anyway")
    assert _pump(qapp, lambda: app.saved), win.status.text()
    [d] = app.saved
    assert app.queued == [d["mix"]]
    return d["mix"], os.path.join(app.folder, d["key"].rel)


@pytest.mark.parametrize("kind, kw, certain", [
    ("round", {"first_only": True}, False),                      # one track of everything, Discord too
    ("round", {"tracks": 31, "first_only": True}, False),        # … the index names other tracks than it has
    ("round", {}, False),                                        # five tracks, not known which
    ("round", {"tracks": 31, "two": True}, False),               # the layout of before 1.8.6: not what OBS wrote
    ("clip", {"first_only": True}, False),
    ("clip", {}, False),
    ("other", {"first_only": True}, False),                      # a file no index knows
    ("other", {}, False),
    ("round", {"tracks": 31}, True),                             # control: from here on nothing changed
    ("round", {"tracks": 1, "first_only": True}, True),          # one track, and every source is chosen
    ("clip", {"mix": True, "first_only": True}, True),
    ("clip", {"mix": True}, True),
])
def test_1_a_saved_clip_is_as_certain_as_what_it_was_cut_from(qapp, make, five_tracks, kind, kw, certain):
    app = make()
    path = app.file(five_tracks, kind, "a.mkv", **kw)
    assert _save(qapp, app, app.open(path, compact=True))[0] is certain


def test_1_one_track_of_everything_is_not_certain_when_a_source_is_not_chosen(qapp, make, five_tracks):
    app = make(rec_clip_sources=["dbd"])
    path = app.file(five_tracks, "round", "a.mkv", tracks=1, first_only=True)
    assert _save(qapp, app, app.open(path, compact=True))[0] is False


def test_1_a_clip_taken_out_of_the_index_meanwhile_is_not_certain(qapp, make, five_tracks):
    app = make()
    win = app.open(app.file(five_tracks, "clip", "a.mkv", mix=True), compact=True)
    obsrec.save_clips(obsrec.clips_dir(app.folder), [])
    assert _save(qapp, app, win)[0] is False


def _montage(qapp, app, first, second):
    win = app.open(first, montage_new=[(second, [])])
    assert _pump(qapp, lambda: len(win.parts) == 2 and win._pstate != "loading" and win.save_btn.isEnabled())
    return win


ONE_CERTAIN = {"mix": True, "first_only": True}


@pytest.mark.parametrize("first, second, off, certain, heard", [
    # the first file has one track, the second is mixed from its own all the same: never its first one, with everything
    (("clip", ONE_CERTAIN), ("round", {"tracks": 31}), (), True, {"dbd", "discord", "mic", "other"}),
    (("clip", ONE_CERTAIN), ("round", {"tracks": 31}), ("discord",), False, {"dbd", "mic", "other"}),
    # its track cannot be taken apart: Discord, switched off here, may be in it
    (("round", {"tracks": 31}), ("clip", ONE_CERTAIN), ("discord",), False, None),
    (("round", {"tracks": 31}), ("round", {"first_only": True}), (), False, None),
    (("round", {"first_only": True}), ("round", {"tracks": 31}), (), False, None),
    # control
    (("round", {"tracks": 31}), ("clip", {"mix": True}), ("discord",), True, {"dbd", "mic", "other"}),
    (("round", {"tracks": 31}), ("clip", ONE_CERTAIN), (), True, None),
    (("clip", ONE_CERTAIN), ("clip", {"mix": True}), (), True, {"dbd", "discord", "mic", "other"}),
])
def test_5_a_montage_is_certain_only_when_every_part_is(qapp, make, five_tracks, first, second, off, certain, heard, tmp_path):
    app = make(clip_mix_on={k: k not in off for k in ALL})
    paths = [app.file(five_tracks, kind, f"{n}.mkv", **kw) for n, (kind, kw) in enumerate((first, second))]
    asked = bool(off) and any(kw.get("first_only") for _kind, kw in (first, second))
    mix, out = _save(qapp, app, _montage(qapp, app, *paths), asked)
    assert mix is certain
    if heard is not None:                                        # the second part is what ends the clip
        tail = str(tmp_path / "tail.mkv")
        subprocess.run([FF, "-loglevel", "error", "-ss", "3.2", "-i", out, "-vn", "-c:a", "pcm_s16le", tail], check=True)
        assert _heard(tail) == heard


def test_5_a_part_that_is_not_in_the_montage_any_more_does_not_count(qapp, make, five_tracks):
    """Control."""
    app = make()
    paths = [app.file(five_tracks, "round", "a.mkv", tracks=31), app.file(five_tracks, "round", "b.mkv", first_only=True)]
    win = _montage(qapp, app, *paths)
    win.timeline.select(1)
    win.delete_selected()
    assert _save(qapp, app, win)[0] is True


def test_13_a_clip_with_every_source_switched_off_is_certain_and_silent(qapp, make, five_tracks):
    """Control: whatever is on the tracks, none of it is in the clip."""
    app = make(clip_mix_on={k: False for k in ALL})
    mix, out = _save(qapp, app, app.open(app.file(five_tracks, "round", "a.mkv"), compact=True))
    assert mix is True and yt.sound_tracks(out)[0] == 0
