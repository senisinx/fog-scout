"""FSC-0057: a clip or a recording that has a YouTube video goes up once more – from the right-click menu only and after a
question. The menus, the question and the upload thread are the real ones; Google is the fake one of test_ytupload."""
from types import SimpleNamespace as N

import pytest

from fogscout import obsrec
from fogscout.app_lobby import LobbyInfo
from fogscout.app_qt import QtShell
from fogscout.app_recordings import RecordingsTab
from fogscout.app_youtube import YouTubeUpload
from test_ytupload import _Sound, needs_ffmpeg
import test_ytupload

fake, five_tracks = test_ytupload.fake, test_ytupload.five_tracks
CLIP, ROUND = "Clips/a.mkv", "r.mkv"
LINKS = [("yt_link", "YouTube-Link kopieren", True), ("yt_open", "Auf YouTube öffnen", True)]
AGAIN, CANCEL = "Erneut auf YouTube hochladen …", ("yt_cancel", "Aus der YouTube-Warteschlange nehmen", True)
BOTH = pytest.mark.parametrize("kind", ["clip", "round"])


class _Settings(dict):
    set = dict.__setitem__

    def save(self):
        return True


class App(RecordingsTab, YouTubeUpload, LobbyInfo, QtShell):
    """The recordings page and the upload without a window (runs on Windows too). ``up`` = the upload thread."""

    def __init__(self, folder, up, jobs=()):
        self.settings, self.youtube, self.qt = _Settings(), up, None
        self.game, self.simulate, self.marked, self.informed = None, None, None, []
        self.recorder = N(folder=lambda: folder, place="", deleting=lambda _rel: False,
                          set_link=lambda kind, rel, vid, *_a: (obsrec.Recorder._link(kind, rel, vid, folder),
                                                                   up.link_kept(rel, vid)),
                          protect=lambda _names: None)
        self._clip_windows = []
        self.yt_status_var = N(set=lambda _t: None)
        self._joined = lambda: N(rounds=[])
        self._youtube_event("queue", list(jobs))

    def items(self, kind):
        """The right-click menu of the entry as the index has it now, without its other lines."""
        self.marked = self.entry(kind)
        menu = self._clip_menu_items() if kind == "clip" else self._rec_menu_items()
        return [i for i in menu if i and i[0].startswith("y")]

    def click(self, kind, ident):
        assert [i[2] for i in self.items(kind) if i[0] == ident] == [True], ident
        (self._clip_menu_act if kind == "clip" else self._rec_menu_act)(ident)

    def entry(self, kind):
        folder = self.recorder.folder()
        return (obsrec.load_clips(obsrec.clips_dir(folder)) if kind == "clip" else obsrec.load_index(folder))[0]

    def mark(self, kind):
        return self._yt_mark(CLIP if kind == "clip" else ROUND, self.entry(kind).yt)

    def _clip_selected(self):
        return self.marked

    _rec_selected = _clip_selected

    def _clips_selected(self):
        return [self.marked]

    _recs_selected = _clips_selected
    _clip_has_round = lambda self, c: False
    _log = _clip_buttons = _rec_buttons = _note = _qt_refresh = _save_soon = lambda *_a, **_k: None

    def _inform(self, _title, text):
        self.informed.append(text)


def _app(tmp_path, kind, src=None, yt="old", known=True, jobs=(), **kw):
    """An app whose index has one clip or recording with the video ``yt``; ``known``: its sound is certain."""
    if src is None:
        src = str(tmp_path / "one.mkv")
        with open(src, "wb") as fh:
            fh.write(b"\x1a\x45\xdf\xa3" + b"v" * 5000)
    s = _Sound(tmp_path, src, rel=CLIP if kind == "clip" else ROUND, jobs=list(jobs), **kw)
    if kind == "clip":
        obsrec.save_clips(obsrec.clips_dir(s.folder), [obsrec.Clip(file="a.mkv", t=100.0, kind="clip", label="Coal Tower",
                                                                   seconds=3.0, mix=known, yt=yt)])
    else:
        obsrec.save_index(s.folder, [obsrec.Recording(t=100.0, file=ROUND, label="Coal Tower", role="killer", killer="The Nurse",
                                                      end=700.0, yt=yt, extra={"tracks": 0b11111} if known else {})])
    s.app = App(s.folder, s.up, jobs)
    return s


def _run(s, **kw):
    """The thread works, and the app hears of it as in the program."""
    s.tick(**kw)
    while s.events:
        s.app._youtube_event(*s.events.pop(0))


# ------------------------------------------------------------------ the menu and the column
@BOTH
def test_the_menu_offers_a_second_upload_beside_the_links(tmp_path, kind):
    s = _app(tmp_path, kind)
    assert s.app.items(kind) == LINKS + [("yt_again", AGAIN, True)] and s.app.mark(kind) == "✓"
    s.up._refresh = ""                                                       # not connected: there, but grey
    assert s.app.items(kind) == LINKS + [("yt_again", AGAIN, False)]


@BOTH
def test_a_file_without_a_video_has_the_first_upload_only(tmp_path, kind):
    """Control."""
    s = _app(tmp_path, kind, yt="")
    assert s.app.items(kind) == [("youtube", "Auf YouTube hochladen", True)] and s.app.mark(kind) == ""


@BOTH
def test_the_button_stays_grey_and_does_nothing_with_a_video(tmp_path, kind):
    """Control: a second upload never starts with the plain button."""
    s = _app(tmp_path, kind)
    s.app.marked = e = s.app.entry(kind)
    assert not (s.app._clip_uploadable(e) if kind == "clip" else s.app._rec_uploadable(e))
    (s.app._clip_youtube if kind == "clip" else s.app._rec_youtube)()
    assert not s.app._yt_queued and s.up.cmds.empty() and getattr(s.app, "_qt_question", None) is None


@BOTH
def test_a_waiting_one_shows_so_and_can_be_taken_out_beside_the_links(tmp_path, kind):
    s = _app(tmp_path, kind)
    s.app.click(kind, "yt_again")
    s.app._qt_answer(True)
    assert s.app.items(kind) == LINKS + [CANCEL] and s.app.mark(kind) == "…"
    s.app.click(kind, "yt_cancel")
    _run(s)
    assert s.app.items(kind) == LINKS + [("yt_again", AGAIN, True)] and s.app.mark(kind) == "✓"
    assert s.app.entry(kind).yt == "old" and s.up.jobs == []


@BOTH
def test_a_video_that_only_misses_its_playlist_is_not_shown_as_waiting(tmp_path, kind):
    job = {"rel": CLIP if kind == "clip" else ROUND, "kind": kind, "title": "T", "video": "new"}
    s = _app(tmp_path, kind, yt="new", jobs=[job])
    assert s.app.mark(kind) == "✓" and s.app.items(kind) == LINKS + [("yt_again", AGAIN, False)]


# ------------------------------------------------------------------ the question
@BOTH
def test_nothing_is_queued_before_the_answer_and_nothing_after_a_no(tmp_path, kind):
    s = _app(tmp_path, kind)
    s.app.click(kind, "yt_again")
    title, text, _retry, ok, danger = s.app._qt_question
    name = "a.mkv" if kind == "clip" else ROUND
    assert title == "Erneut auf YouTube hochladen" and ok == "Hochladen" and not danger
    assert name in text and "bleibt auf YouTube" in text and "Tageslimit" in text
    assert not s.app._yt_queued and s.up.cmds.empty()
    s.app._qt_answer(False)
    assert not s.app._yt_queued and s.up.cmds.empty() and s.app.mark(kind) == "✓" and s.app.entry(kind).yt == "old"


@BOTH
def test_the_answer_counts_for_the_file_asked_about_and_queues_it_once(tmp_path, kind):
    s = _app(tmp_path, kind)
    s.app.click(kind, "yt_again")
    again = s.app._qt_question[2]
    s.app.marked = obsrec.Clip(file="other.mkv", yt="x") if kind == "clip" else obsrec.Recording(t=1.0, file="other.mkv", yt="x")
    s.app._qt_answer(True)
    s.app._confirmed = True                                                  # a second yes to the same question
    again()
    s.drain()
    [job] = s.up.jobs
    assert (job.rel, job.kind, job.ident != "") == (CLIP if kind == "clip" else ROUND, kind, True)
    assert "Coal Tower" in job.title and (job.mix is True if kind == "clip" else job.tracks == 0b11111)
    assert [r["rel"] for r in s.up.rows()] == [job.rel] and s.app._yt_queued == {job.rel}


# ------------------------------------------------------------------ the old video id
def _again(s, kind):
    s.app.click(kind, "yt_again")
    s.app._qt_answer(True)


@BOTH
def test_the_new_video_takes_the_old_ones_place_only_when_it_is_up(fake, tmp_path, monkeypatch, kind):
    s = _app(tmp_path, kind, one_sound=False)
    seen = []
    real = test_ytupload.yt.send_chunk
    monkeypatch.setattr(test_ytupload.yt, "send_chunk", lambda *a, **kw: (seen.append(s.app.entry(kind).yt), real(*a, **kw))[1])
    _again(s, kind)
    _run(s)
    assert seen and set(seen) == {"old"} and fake.inserts == 1
    assert s.app.entry(kind).yt == "vids1" and s.app.mark(kind) == "✓" and not s.app._yt_queued
    assert s.app.items(kind) == LINKS + [("yt_again", AGAIN, True)]
    _run(s, n=5)
    assert fake.inserts == 1                                                 # and never by itself, box ticked or not


@BOTH
def test_a_failed_second_upload_keeps_the_old_video(fake, tmp_path, kind):
    s = _app(tmp_path, kind, one_sound=False)
    _again(s, kind)
    with open(s.path, "ab") as fh:                                           # not the file that was queued any more
        fh.write(b"x")
    _run(s)
    assert fake.inserts == 0 and len(s.app.informed) == 1 and not s.app._yt_queued
    assert s.app.entry(kind).yt == "old" and s.app.items(kind) == LINKS + [("yt_again", AGAIN, True)]


@needs_ffmpeg
@BOTH
def test_a_sound_that_is_not_certain_is_refused_here_too(fake, tmp_path, five_tracks, kind):
    s = _app(tmp_path, kind, src=five_tracks, known=False)
    _again(s, kind)
    _run(s)
    assert not fake.sessions and s.app.entry(kind).yt == "old"
    assert len(s.app.informed) == 1 and "Nur den hörbaren Ton hochladen" in s.app.informed[0]


@needs_ffmpeg
@BOTH
def test_only_the_one_audible_track_goes_up_the_second_time(fake, tmp_path, five_tracks, kind):
    s = _app(tmp_path, kind, src=five_tracks)
    _again(s, kind)
    _run(s)
    assert test_ytupload.yt.sound_tracks(test_ytupload._sent(fake, tmp_path))[0] == 1 and s.app.entry(kind).yt == "vids1"
