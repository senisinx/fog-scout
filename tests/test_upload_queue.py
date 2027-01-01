"""FSC-0032: the queue of the YouTube upload lies in a file of its own – one list, written before anything is sent that
counts or cannot be taken back. Google is the fake one of test_ytupload; no thread: the steps are driven by hand."""
import copy
import http.client
import inspect
import json
import os
import threading
import time
import types

import pytest

from fogscout import config, diagnose, fsops, obsrec, recindex, spotify, takeover, ytupload as yt
from fogscout.app_qt import QtShell
from fogscout.app_recordings import RecordingsTab
from fogscout.app_settings import SettingsTab
from fogscout.app_youtube import YouTubeUpload
import test_ytupload
from test_ytupload import CID, SECRET, _kept, _video

fake = test_ytupload.fake
REL = "Clips/a.mp4"
SIZE = 600                                                    # three chunks of CHUNK


class Crash(BaseException):
    """The program ends here (no except of the uploader catches it)."""


class Desk:
    """An uploader with its file, the folder of the recordings and the events the app gets."""

    def __init__(self, tmp_path, rows=(), quota=None, playlist=False, start=True, one_sound=False, sources=obsrec.SOURCES):
        self.root, self.store = str(tmp_path), str(tmp_path / yt.QUEUE_FILE)
        self.folder, self.events = str(tmp_path / "rec"), []
        self.up = yt.Uploader(lambda kind, d: self.events.append((kind, d)), opener=lambda url: False, store=self.store,
                              cache=str(tmp_path / "cache" / "youtube"))
        if start:
            self.up.configure(True, CID, SECRET, "private", spotify.protect("ref-ok"), list(rows), quota, manage=playlist,
                              playlists={"clip": "PL1"} if playlist else {}, one_sound=one_sound, sources=sources)
            self.up.set_state(False, sources, self.folder)
            self.drain()

    def job(self, rel=REL, size=SIZE, **kw):
        path = os.path.join(self.folder, rel)
        if not os.path.exists(path):
            _video(self.folder, rel, size)
        kw.setdefault("ident", yt.identity(os.stat(path)))
        return yt.Job(rel=rel, title="T", **kw)

    def index(self, kind, *names, **kw):
        """The entries of the files ``names`` (in Clips/ for a clip), as the recorder writes them."""
        if kind == "clip":
            os.makedirs(obsrec.clips_dir(self.folder), exist_ok=True)
            obsrec.save_clips(obsrec.clips_dir(self.folder), [obsrec.Clip(file=n, t=1.0, **kw) for n in names])
        else:
            os.makedirs(self.folder, exist_ok=True)
            obsrec.save_index(self.folder, [obsrec.Recording(t=1.0, file=n, **kw) for n in names])

    def drain(self):
        while not self.up.cmds.empty():
            self.up._command(*self.up.cmds.get())

    def tick(self, n=1):
        for _i in range(n):
            self.drain()
            self.up._retry_at = self.up._save_at = 0.0
            self.up._waits.clear()
            self.up._tick()

    def run(self, n=60):
        for _i in range(n):
            self.tick()
            if not self.up.jobs and not self.up.unsaved and self.up.cmds.empty():
                break

    def told(self, kind):
        return [d for k, d in self.events if k == kind]

    def stored(self):
        return [r["rel"] for r in _kept(self.store)["jobs"]]


@pytest.fixture
def small(fake, monkeypatch):
    monkeypatch.setattr(yt, "CHUNK", 256)
    return fake


def _videos(fake) -> int:
    return sum(1 for s in fake.sessions.values() if s["done"])


def _hooks(monkeypatch, act):
    """``act(where)`` before and after every write of the queue and every request that goes to Google's API."""
    write, call = fsops.write_atomic, yt._call

    def writing(path, data):
        act("write")
        write(path, data)
        act("written")

    def calling(url, *a, **k):
        if url == yt.ENDPOINTS["token"]:
            return call(url, *a, **k)
        what = "items" if url.startswith(yt.ENDPOINTS["items"]) else "open" if "uploadType=resumable&part" in url else "put"
        act(what)
        out = call(url, *a, **k)
        act(what + "-answered")
        return out
    monkeypatch.setattr(yt.fsops, "write_atomic", writing)
    monkeypatch.setattr(yt, "_call", calling)


STEPS = 40                                                    # more than there are (the last ones do nothing: control below)


def _until_step(monkeypatch, step, do):
    """``do(where)`` at the ``step``-th moment; returns the list of all moments."""
    seen = []

    def act(where):
        seen.append(where)
        if len(seen) == step:
            do(where)
    _hooks(monkeypatch, act)
    return seen


# ------------------------------------------------------------------ 11: the program ends at any moment
def test_the_moments_are_all_of_them(small, tmp_path, monkeypatch):
    """Control for the tests below: what comes in which order, and that STEPS covers it."""
    small.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    seen = _until_step(monkeypatch, 0, None)
    d = Desk(tmp_path, playlist=True)
    d.up.add(d.job())
    d.run()
    w = ["write", "written"]
    put = ["put", "put-answered"]
    assert seen == (w                                         # queued
                    + w                                       # the folder its file was found in
                    + w + ["open", "open-answered"] + w       # counted before the request, the session after it …
                    + put * 2 + w + put                       # … before the first chunk; the end noted before the last one
                    + w                                       # it is up
                    + w + ["items", "items-answered"] + w)    # counted, the playlist, out of the queue
    assert len(seen) < STEPS and _videos(small) == 1 and small.playlist_items == [("PL1", "vids1")] and d.stored() == []


@pytest.mark.parametrize("forgets", [False, True])
@pytest.mark.parametrize("step", range(1, STEPS))
def test_11_12_whenever_the_program_ends_there_is_one_video(small, tmp_path, monkeypatch, step, forgets):
    """``forgets``: Google does not know the session any more at the next start. What may be up is reported then."""
    small.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"

    def crash(_where):
        raise Crash()
    with monkeypatch.context() as m:
        _until_step(m, step, crash)
        d = Desk(tmp_path, playlist=True)
        ended = False
        try:
            d.up.add(d.job())
            d.run()
        except Crash:
            ended = True
    before, counted = dict(small.sessions), small.inserts
    if forgets:
        small.sessions.clear()
    d2 = Desk(tmp_path, playlist=True)
    d2.run()
    total = sum(1 for s in [*before.values(), *(s for k, s in small.sessions.items() if k not in before)] if s["done"])
    maybe = [e for e in d2.told("failed") if e["maybe"]]
    if step == 1:                                             # not even queued yet
        assert ended and total == 0 and not d2.up.jobs
        return
    assert total == 1 or (forgets and maybe and total == 0)   # noted as sent, and it was not
    assert d.told("done") or d2.told("done") or maybe
    assert not d2.up.jobs and d2.stored() == [] and not [e for e in d2.told("failed") if not e["maybe"]]
    assert _kept(d.store)["quota"]["uploads"] >= small.inserts >= counted        # rather one too many than one too few


# ------------------------------------------------------------------ 13, 17 B, 18: taken out at any moment
@pytest.mark.parametrize("step", range(1, STEPS))
def test_13_17_18_whenever_it_is_taken_out_it_stays_out(small, tmp_path, monkeypatch, step):
    small.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    d, others = Desk(tmp_path, playlist=True), []

    def take(where):
        def out():
            assert d.up.remove(REL)
            seen.append("removed")
        t = threading.Thread(target=out)                      # the app's thread
        others.append(t)
        t.start()
        if not where.startswith("writ"):                      # while the file is written it waits for that
            t.join(10)
    with monkeypatch.context() as m:
        seen = _until_step(m, step, take)
        d.up.add(d.job())
        d.tick(8)
        for t in others:
            t.join(10)
        d.tick(3)
    assert REL not in d.stored() and not d.up.jobs
    if "removed" in seen and not seen[step - 1].startswith("writ"):
        later = seen[seen.index("removed"):]
        assert not {"open", "put", "items"} & set(later)      # what was on its way arrives, nothing more is begun
    if seen[:step][-1:] != ["items"] and "items-answered" not in seen[:step] and others:
        assert small.playlist_items == [] or seen[step - 1].startswith("writ")
    assert len(d.told("done")) == _videos(small) <= 1         # one that came up all the same: the index gets its link
    d2 = Desk(tmp_path, playlist=True)
    d2.run()
    assert not d2.up.jobs and _videos(small) == len(d.told("done"))


def test_17_a_video_taken_out_during_its_last_chunk_goes_into_no_playlist(small, tmp_path, monkeypatch):
    small.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    d = Desk(tmp_path, playlist=True)
    d.up.add(d.job(size=100))
    real = yt.send_chunk
    monkeypatch.setattr(yt, "send_chunk", lambda *a, **k: (real(*a, **k), d.up.remove(REL))[0])
    d.run()
    assert [x["id"] for x in d.told("done")] == ["vids1"] and small.playlist_items == [] and d.up.quota.used == 0


@pytest.mark.parametrize("what", ["upload", "playlist"])
def test_13_17_taken_out_while_the_count_is_written_nothing_is_asked(small, tmp_path, monkeypatch, what):
    small.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    d = Desk(tmp_path, playlist=True)
    d.up.add(d.job(video="v" if what == "playlist" else ""))
    real = d.up._count

    def count(*a):
        real(*a)
        d.up.remove(REL)                                      # the app's thread had waited for the file
    monkeypatch.setattr(d.up, "_count", count)
    d.run()
    assert small.inserts == 0 and small.playlist_items == [] and not d.told("failed") and d.stored() == []


def test_18_an_upload_added_while_the_settings_cannot_be_written_is_there_at_the_next_start(tmp_path):
    d = Desk(tmp_path)
    assert d.up.add(d.job())
    assert Desk(tmp_path).up.jobs[0].rel == REL               # nothing had to be done at the end


def test_taken_out_and_queued_again_only_the_new_one_counts(small, tmp_path):
    d = Desk(tmp_path)
    d.up.add(d.job(kind="round"))
    old = d.up.jobs[0]
    d.up.remove(REL)
    d.up.add(d.job())
    d.up._done(old)                                           # what the thread still had in hand
    assert [j.kind for j in d.up.jobs] == ["clip"] and d.stored() == [REL]
    d.run()
    assert _videos(small) == 1


# ------------------------------------------------------------------ the file cannot be written
def _refuse(monkeypatch, when):
    real = fsops.write_atomic

    def write(path, data):
        if when(json.loads(data)):
            raise PermissionError(13, "locked")
        real(path, data)
    monkeypatch.setattr(yt.fsops, "write_atomic", write)


@pytest.mark.parametrize("ends", [False, True])
def test_11_a_session_that_cannot_be_stored_gets_no_chunk(small, tmp_path, monkeypatch, ends):
    d = Desk(tmp_path)
    d.up.add(d.job())
    with monkeypatch.context() as m:
        _refuse(m, lambda q: any(j["session"] for j in q["jobs"]))
        d.tick(5)
        assert small.inserts == 1 and not getattr(small, "puts", 0)
        assert "nicht gespeichert (PermissionError)" in d.up.status and d.up.jobs
    if ends:
        d = Desk(tmp_path)
    d.run()
    assert _videos(small) == 1 and small.inserts == (2 if ends else 1) and d.told("done")
    assert _kept(d.store)["quota"]["uploads"] == small.inserts


def test_the_wait_after_a_failed_write_is_a_minute(tmp_path, monkeypatch):
    monkeypatch.setattr(yt, "RETRY_S", 60.0)
    d = Desk(tmp_path)
    tries = []
    _refuse(monkeypatch, lambda q: tries.append(1) or True)
    d.up.add(d.job())
    for _i in range(5):
        d.up._tick()
    assert len(tries) == 1 and 50 < d.up._save_at - time.time() <= 60


def test_22_nothing_is_asked_that_could_not_be_counted(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.up.add(d.job())
    with monkeypatch.context() as m:
        _refuse(m, lambda q: q["quota"]["uploads"])
        d.tick(5)
        assert small.inserts == 0 and d.up.quota.uploads == 0
    d.run()
    assert _videos(small) == small.inserts == 1 == d.up.quota.uploads


def test_12_the_last_chunk_waits_until_it_is_noted(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.up.add(d.job())
    with monkeypatch.context() as m:
        _refuse(m, lambda q: any(j["ended"] for j in q["jobs"]))
        d.tick(5)
        assert len(small.sessions["s1"]["data"]) == 512 and not _videos(small)
    d.run()
    assert _videos(small) == 1 == small.inserts


def test_13_a_removal_that_is_not_stored_says_so_and_nothing_goes_up(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.up.add(d.job())
    d.up.add(d.job("Clips/b.mp4"))
    with monkeypatch.context() as m:
        _refuse(m, lambda q: True)
        assert d.up.remove(REL) is False
        d.tick(3)
        assert small.inserts == 0 and "nicht gespeichert" in d.up.status and d.stored() == [REL, "Clips/b.mp4"]
        assert "nicht gespeichert" in d.up.diag_line()
    assert d.up.flush() and d.stored() == ["Clips/b.mp4"]     # tried once more when the program ends
    d.run()
    assert [x["rel"] for x in d.told("done")] == ["Clips/b.mp4"]


def test_an_upload_that_is_not_stored_waits_and_says_so(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    with monkeypatch.context() as m:
        _refuse(m, lambda q: True)
        assert d.up.add(d.job()) is False
        d.tick(3)
        assert small.inserts == 0 and d.up.jobs and "nicht gespeichert" in d.up.status
    d.run()
    assert _videos(small) == 1


# ------------------------------------------------------------------ 12: the end is not certain
@pytest.mark.parametrize("answer", ["gone", "no id"])
def test_12_without_an_answer_to_the_last_chunk_it_is_only_reported(small, tmp_path, monkeypatch, answer):
    d = Desk(tmp_path)
    d.up.add(d.job(size=100))
    real, lost = yt._call, []

    def call(url, data=None, headers=None, method=None):
        put = method == "PUT"
        if put and not str(headers.get("Content-Range")).startswith("bytes */"):
            real(url, data, headers, method)                  # it arrives, the answer does not
            lost.append(1)
            raise yt.YouTubeError("timed out", "net")
        if put and answer == "gone":
            raise yt.YouTubeError("Not Found", "gone")
        return (200, {}, b"{}") if put else real(url, data, headers, method)
    monkeypatch.setattr(yt, "_call", call)
    d.run()
    assert lost == [1] and small.inserts == 1 and _videos(small) == 1 and not d.told("done")
    [told] = d.told("failed")
    assert told["maybe"] is True and told["rel"] == REL and d.stored() == []
    assert "vielleicht schon oben" in d.up.status and "a.mp4" not in d.up.status
    assert not any("nicht hochgeladen" in text for text, _ok in d.told("status"))


def test_12_complete_without_a_video_id_is_not_sent_again_though_its_end_was_not_noted(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.up.add(d.job(session=small.base + "/upload/youtube/v3/videos?upload_id=old"))
    d.up.jobs[0].size = SIZE
    real = yt._call
    monkeypatch.setattr(yt, "_call", lambda url, data=None, headers=None, method=None:
                        (200, {}, b"{}") if method == "PUT" else real(url, data, headers, method))
    d.run()
    assert small.inserts == 0 and d.told("failed")[0]["maybe"]


def test_12_a_session_forgotten_half_way_opens_a_new_one(small, tmp_path, monkeypatch):
    """Control: nothing complete was ever sent, so nothing can be up."""
    asked, real = [], yt.resume_point
    monkeypatch.setattr(yt, "resume_point", lambda *a: asked.append(real(*a)) or asked[-1])
    d = Desk(tmp_path)
    d.up.add(d.job(session=small.base + "/upload/youtube/v3/videos?upload_id=old"))
    d.up.jobs[0].size = SIZE
    d.run()
    assert asked == [("gone", 0)] and _videos(small) == 1 and d.told("done") and not d.told("failed")


def test_12_google_says_it_is_not_complete_then_it_goes_on(small, tmp_path):
    """Control: noted as ended, and the program ended before the chunk went out."""
    d = Desk(tmp_path)
    d.up.add(d.job())
    d.up.jobs[0].session = yt.start_upload(d.up._access(), SIZE, {})
    d.up.jobs[0].size, d.up.jobs[0].ended = SIZE, True
    d.run()
    assert _videos(small) == 1 == small.inserts and d.told("done") and not d.told("failed")


def test_12_an_upload_without_its_session_is_not_begun_again_once_its_end_was_sent(small, tmp_path):
    d = Desk(tmp_path)
    d.up.add(d.job(ended=True))
    d.run()
    assert small.inserts == 0 and d.told("failed")[0]["maybe"]


def _app(d, **settings):
    class App(YouTubeUpload, QtShell):
        def __init__(self):
            self.youtube, self.qt, self.game, self.simulate = d.up, None, None, None
            self.settings = _Settings(settings)
            self.logs, self.informed, self.links = [], [], []
            self.recorder = types.SimpleNamespace(folder=lambda: d.folder, place="", where=lambda: (self.recorder.folder(), ""), set_link=lambda *a: self.links.append(a),
                                                  deleting=lambda _rel: False)
            self.yt_status_var = types.SimpleNamespace(set=lambda _t: None)
            self._yt_queued = {j.rel for j in d.up.jobs}
            self._clip_rows, self._rec_rows, self._clip_rel = {}, {}, RecordingsTab._clip_rel
            self._joined = lambda: types.SimpleNamespace(rounds=[])
            self._who_played = lambda r, _rnd: (r.role, r.killer)
            self._role_name = lambda role: ""
            self._note = self._rec_protect = lambda *a: None

        def _log(self, text, _cat):
            self.logs.append(text)

        def _inform(self, _title, text):
            self.informed.append(text)

        def _save_soon(self):
            self.logs.append("later")
    return App()


class _Settings(dict):
    set = dict.__setitem__
    data = property(lambda self: self)
    frozen, saves = False, 0

    def save(self):
        self.saves += 1
        self.disk = json.loads(json.dumps(self))
        return True


def test_12_what_may_be_up_is_told_in_the_window(tmp_path):
    app = _app(Desk(tmp_path))
    app._youtube_event("failed", {"rel": REL, "kind": "clip", "why": "", "maybe": True})     # one that went by itself, too
    [text] = app.informed
    assert "a.mp4" in text and "vielleicht schon oben" in text and "auf YouTube nachsehen" in text and text in app.logs
    app._youtube_event("failed", {"rel": REL, "kind": "clip", "why": "x", "maybe": False})
    assert len(app.informed) == 1 and "nicht hochgeladen" in app.logs[-1]


# ------------------------------------------------------------------ 21: Google confirms nothing new
@pytest.mark.parametrize("answers", [[0], [SIZE + 1], [10 ** 12], [100, 50], [300, 0]],
                         ids=["nothing", "past the end", "far past the end", "back and forth", "back to the start"])
def test_21_no_progress_waits_like_a_network_error_and_is_given_up(small, tmp_path, monkeypatch, answers):
    d, sent = Desk(tmp_path), []

    def chunk(_a, _s, _p, start, size, source=None, stop=None):
        sent.append(start)
        assert 0 <= start < size
        return "more", answers[len(sent) % len(answers)]
    monkeypatch.setattr(yt, "send_chunk", chunk)
    d.up.add(d.job())
    d.tick()
    assert d.up.jobs[0].attempts <= 1
    if len(answers) == 1:
        assert len(sent) == yt.STUCK_MAX and d.up.jobs[0].attempts == 1 and "neuer Versuch" in d.up.status
        assert d.up._retry_at > time.time()
    d.run(200)
    assert not d.up.jobs and len(sent) <= (yt.STUCK_MAX + len(answers)) * yt.MAX_ATTEMPTS and small.inserts == 1
    [told] = d.told("failed")
    assert not told["maybe"] and "nimmt keine Daten mehr an" in told["why"]


def test_21_everything_is_there_and_no_word_about_the_video(small, tmp_path, monkeypatch):
    """Google has all bytes and never names a video: asked again, sent never again, reported in the end."""
    d, sent = Desk(tmp_path), []
    monkeypatch.setattr(yt, "send_chunk", lambda _a, _s, _p, start, size, **_k: sent.append(start) or ("more", size))
    monkeypatch.setattr(yt, "resume_point", lambda _a, _s, size: ("more", size))
    d.up.add(d.job(size=100))
    d.run()
    assert sent == [0] and small.inserts == 1 and d.told("failed")[0]["maybe"]


def test_21_short_steps_are_progress(small, tmp_path, monkeypatch):
    """Control: Google may take less than was sent."""
    d, sent = Desk(tmp_path), []

    def chunk(_a, _s, _p, start, size, source=None, stop=None):
        sent.append(start)
        return ("done", "v") if start + 60 >= size else ("more", start + 60)
    monkeypatch.setattr(yt, "send_chunk", chunk)
    d.up.add(d.job())
    d.run()
    assert [x["id"] for x in d.told("done")] == ["v"] and sent == list(range(0, SIZE, 60)) and small.inserts == 1


# ------------------------------------------------------------------ 22: the day's count
def test_22_an_upload_google_refuses_has_counted(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    small.mode = "minute"
    d.up.add(d.job())
    d.tick(4)
    assert small.inserts == 4 == d.up.quota.uploads == _kept(d.store)["quota"]["uploads"]
    small.mode = "quota"
    d.tick()
    assert d.up.quota.refused == "quota" == _kept(d.store)["quota"]["refused"] and d.up.quota.uploads == 5


def _clock(monkeypatch):
    clock = [time.time()]
    monkeypatch.setattr(yt, "time", types.SimpleNamespace(**{k: getattr(time, k) for k in (
        "perf_counter", "monotonic", "strftime", "localtime", "gmtime", "sleep")}, time=lambda: clock[0]))
    return clock


@pytest.mark.parametrize("refused", [False, True])
def test_22_what_goes_out_before_midnight_counts_for_that_day(small, tmp_path, monkeypatch, refused):
    """The answer comes on the next day: neither the upload nor the refusal is one of that day."""
    clock = _clock(monkeypatch)
    today = yt.quota_day(clock[0])
    d = Desk(tmp_path)
    small.mode = "quota" if refused else "ok"
    d.up.add(d.job())
    counted, real = [], yt.start_upload

    def start(*a):
        counted.append((_kept(d.store)["quota"]["day"], _kept(d.store)["quota"]["uploads"]))
        clock[0] += 86400
        return real(*a)
    monkeypatch.setattr(yt, "start_upload", start)
    d.tick()
    assert counted == [(today, 1)]
    if refused:
        assert d.up.quota.day == today and d.up.quota.refused == "quota" and d.up.quota.allows(clock[0])
        assert d.up.quota.refused == ""


def test_22_every_page_of_the_playlists_counts_and_a_refusal_is_kept(small, tmp_path, monkeypatch):
    small.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    d, pages = Desk(tmp_path, playlist=True), []
    real = yt._call

    def call(url, *a, **k):
        if not url.startswith(yt.ENDPOINTS["playlists"]):
            return real(url, *a, **k)
        pages.append(_kept(d.store)["quota"]["used"])         # counted before it is asked for
        if len(pages) == 3:
            raise yt.YouTubeError("used up", "quota", "quotaExceeded")
        return 200, {}, json.dumps({"items": [{"id": f"P{len(pages)}"}], "nextPageToken": "x"}).encode()
    monkeypatch.setattr(yt, "_call", call)
    d.up.list_playlists()
    d.drain()
    kept = _kept(d.store)["quota"]
    assert pages == [1, 2, 3] and kept["used"] == 3 * yt.LIST_COST and kept["units_refused"] is True and not kept["refused"]
    assert d.told("playlists") == [{"ok": False, "why": "used up", "items": []}]


# ------------------------------------------------------------------ the old values of the settings
def _old_rows(d):
    """Two clips made in the editor, as their index says."""
    j = d.job()
    d.job("Clips/b.mp4")
    obsrec.save_clips(obsrec.clips_dir(d.folder), [obsrec.Clip(file=f, t=1.0) for f in ("a.mp4", "b.mp4")])
    return [{"rel": REL, "kind": "clip", "title": "A", "ident": j.ident},
            {"rel": "Clips/b.mp4", "kind": "clip", "title": "B"}]          # queued when the file could not be looked at


def _taken(tmp_path, quota=None):
    helper = Desk(tmp_path, start=False)
    rows = _old_rows(helper)
    return rows, Desk(tmp_path, rows, quota)


def test_the_old_queue_is_taken_over_once_and_nothing_of_it_goes_up_unasked(small, tmp_path):
    day = yt.quota_day(time.time())
    rows, d = _taken(tmp_path, {"day": day, "used": 7, "uploads": 3})
    assert d.stored() == [REL, "Clips/b.mp4"] and d.told("store") == ["ok"]
    assert (_kept(d.store)["quota"]["uploads"], _kept(d.store)["quota"]["used"]) == (3, 7)
    d.tick(5)
    assert small.inserts == 0 and d.up.held() == [REL, "Clips/b.mp4"] and "wartet auf deine Antwort" in d.up.status
    d.up.add(d.job("Clips/new.mp4"))                          # what is queued now does not wait for the answer
    d.tick(3)
    assert [x["rel"] for x in d.told("done")] == ["Clips/new.mp4"]
    d2 = Desk(tmp_path, rows, {"day": day, "uploads": 1})     # the program ended before the old values were emptied
    d2.tick(5)
    assert d2.stored() == d2.up.held() == [REL, "Clips/b.mp4"] and d2.up.quota.uploads == 4 and d2.told("store") == ["ok"]


def test_a_takeover_that_cannot_be_written_empties_nothing_and_sends_nothing(small, tmp_path, monkeypatch):
    rows = _old_rows(Desk(tmp_path, start=False))
    with monkeypatch.context() as m:
        _refuse(m, lambda q: True)
        d = Desk(tmp_path, rows)
        d.up.release({r["rel"]: "1-1" for r in rows})
        d.tick(3)
        assert not os.path.exists(d.store) and not d.told("store") and small.inserts == 0
    d.tick()
    assert d.told("store") == ["ok"] and os.path.exists(d.store)


def test_without_anything_old_no_file_is_made(tmp_path):
    d = Desk(tmp_path)
    d.tick(2)
    assert not os.path.exists(d.store) and not d.told("store") and d.up.ready


def test_an_old_session_may_be_one_that_was_finished(small, tmp_path):
    helper = Desk(tmp_path, start=False)
    row = dict(_old_rows(helper)[0], session=small.base + "/upload/youtube/v3/videos?upload_id=old", size=SIZE)
    up_already = {"rel": "Clips/c.mp4", "kind": "clip", "video": "vid"}
    d = Desk(tmp_path, [row, up_already])
    assert d.up.held() == [REL]                               # the other one is up: nothing goes up any more
    assert d.up.release({}) == []
    d.run()
    assert small.inserts == 0 and d.told("failed")[0]["maybe"] and [x["id"] for x in d.told("done")] == ["vid"]


@pytest.mark.parametrize("yes", [True, False])
def test_the_question_comes_once_for_all_and_the_answer_is_kept(small, tmp_path, yes):
    rows, d = _taken(tmp_path)
    app = _app(d, youtube_queue=rows, youtube_quota={"day": "x"})
    app._youtube_event("store", "ok")
    assert app.settings.disk["youtube_queue"] == [] and app.settings.disk["youtube_quota"] == {}
    title, text = app._qt_question[:2]
    assert title == "Wartende YouTube-Uploads" and "(2)" in text and "a.mp4\nb.mp4" in text
    assert app._qt_question[3] == "Hochladen" and app._qt_question[5] == "Nicht hochladen"
    d.tick(3)
    assert small.inserts == 0                                 # not before the answer
    app._qt_answer(yes)
    d.run()
    assert _videos(small) == (2 if yes else 0) and d.stored() == [] and os.path.exists(os.path.join(d.folder, REL))
    d2 = Desk(tmp_path)
    app2 = _app(d2)
    for kind, data in d2.events:
        app2._youtube_event(kind, data)
    assert getattr(app2, "_qt_question", None) is None        # never asked again


def test_an_old_one_whose_file_is_not_there_goes_out_and_says_why(small, tmp_path):
    rows, d = _taken(tmp_path)
    os.remove(os.path.join(d.folder, "Clips", "b.mp4"))
    app = _app(d)
    app._yt_ask_held()
    app._qt_answer(True)
    d.run()
    assert [x["rel"] for x in d.told("done")] == [REL]
    assert len(app.informed) == 1 and "b.mp4" in app.informed[0] and "nicht lesbar" in app.informed[0]


def test_the_question_names_a_few_files_and_the_number_of_the_rest(tmp_path):
    d = Desk(tmp_path, [{"rel": f"Clips/{i}.mp4", "ident": "1-1"} for i in range(11)])
    app = _app(d)
    app._yt_ask_held()
    assert "7.mp4" in app._qt_question[1] and "8.mp4" not in app._qt_question[1] and "und 3 weitere" in app._qt_question[1]


def test_what_waits_under_settings_that_are_gone_waits_for_the_answer(small, tmp_path):
    """Started over, or not readable: the sources for the one sound are the defaults then, not the ones chosen."""
    d = Desk(tmp_path)
    d.up.add(d.job())
    d2 = Desk(tmp_path)
    d2.up.hold()
    d2.tick(3)
    assert small.inserts == 0 and d2.up.held() == [REL] and _kept(d.store)["jobs"][0]["held"] is True
    src = inspect.getsource(YouTubeUpload._youtube_init)
    assert src.index("_youtube_setting(") < src.index("youtube_client_id") < src.index("youtube.hold()") < src.index("_youtube_start()")


# ------------------------------------------------------------------ the file is broken or locked
@pytest.mark.parametrize("text", ["{", "[]", '{"jobs": 5}', "\xff", "null", "[" * 100000])
def test_a_broken_file_is_kept_and_the_queue_starts_empty(tmp_path, text):
    (tmp_path / yt.QUEUE_FILE).write_bytes(text.encode("latin-1"))
    d = Desk(tmp_path, [{"rel": "Clips/old.mp4"}])            # the settings' old values do not come back for it
    assert d.up.jobs == [] and d.stored() == [] and d.up.ready
    assert (tmp_path / (yt.QUEUE_FILE + ".broken")).read_bytes() == text.encode("latin-1")
    assert "broken" in d.told("store")
    app = _app(d)
    app._youtube_event("store", "broken")
    assert "youtube_queue.json.broken" in app.informed[0] and app.informed[0] in app.logs


def test_a_broken_file_that_cannot_be_kept_is_not_written_over(tmp_path, monkeypatch):
    (tmp_path / yt.QUEUE_FILE).write_text("{", encoding="utf-8")
    monkeypatch.setattr(yt.fsops, "keep_copy", lambda *_a: (_ for _ in ()).throw(PermissionError(13, "x")))
    d = Desk(tmp_path)
    assert not d.up.ready and not d.up.add(d.job()) and (tmp_path / yt.QUEUE_FILE).read_text(encoding="utf-8") == "{"


@pytest.mark.parametrize("row", [5, None, [], {"rel": 5}, {"rel": "../x.mp4"}, {"rel": "a.exe"}])
def test_single_rows_that_are_no_upload_are_left_out(tmp_path, row):
    (tmp_path / yt.QUEUE_FILE).write_text(json.dumps({"jobs": [row, {"rel": REL}], "quota": 5}), encoding="utf-8")
    assert [j.rel for j in Desk(tmp_path).up.jobs] == [REL]


def test_a_mark_that_is_no_clear_no_counts_as_one():
    row = {"rel": REL, "ended": 0, "held": "x"}
    assert (yt.Job.from_dict(row).ended, yt.Job.from_dict(row).held) == (True, True)
    assert (yt.Job.from_dict({"rel": REL}).ended, yt.Job.from_dict({"rel": REL, "held": False}).held) == (False, False)


def test_a_locked_file_sends_nothing_until_it_can_be_read(small, tmp_path, monkeypatch):
    first = Desk(tmp_path)
    first.up.add(first.job())
    before = open(first.store, "rb").read()

    def locked(path, *a, **k):
        if path == first.store:
            raise PermissionError(13, "locked")
        return open(path, *a, **k)
    with monkeypatch.context() as m:
        m.setattr(yt, "open", locked, raising=False)
        d = Desk(tmp_path, [{"rel": "Clips/old.mp4"}])
        d.tick(3)
        assert not d.up.ready and small.inserts == 0 and "nicht lesbar (PermissionError)" in d.up.status
        app = _app(d)
        assert not app._yt_enqueue("round", REL, "", "", "", 0.0) and "Warteschlange ist gerade nicht lesbar" in app.informed[0]
        assert "unbekannt" in d.up.diag_line() and open(first.store, "rb").read() == before
    d.run()
    assert [x["rel"] for x in d.told("done")] == [REL] and d.told("queue")[0][0]["rel"] == REL and _videos(small) == 1


# ------------------------------------------------------------------ Fund 5: only a file that is known
def test_f5_a_file_that_cannot_be_looked_at_is_not_queued(tmp_path):
    d = Desk(tmp_path)
    app = _app(d)
    assert app._yt_enqueue("clip", "Clips/away.mp4", "", "", "", 0.0) is False
    assert not d.up.jobs and not app._yt_queued and "away.mp4" in app.logs[-1] and "nicht lesbar" in app.logs[-1]
    assert not app.informed                                   # one that went by itself: only the log
    app._yt_asked = {"Clips/away.mp4"}
    app._yt_enqueue("clip", "Clips/away.mp4", "", "", "", 0.0)
    app._yt_enqueue("round", "r.mkv", "", "", "", 0.0)
    assert len(app.informed) == 2
    d.job()
    assert app._yt_enqueue("clip", REL, "", "", "", 0.0) is True
    assert d.up.jobs[0].ident == yt.identity(os.stat(os.path.join(d.folder, REL)))


def test_13_the_app_says_when_a_removal_is_not_stored(tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.up.add(d.job())
    d.up.add(d.job("Clips/b.mp4"))
    app = _app(d)
    app._yt_dequeue(REL)
    assert len(app.logs) == 1 and "aus der Warteschlange genommen" in app.logs[0]
    _refuse(monkeypatch, lambda q: True)
    app._yt_dequeue("Clips/b.mp4")
    assert len(app.logs) == 3 and "noch nicht gespeichert" in app.logs[-1] and "b.mp4" in app.logs[-1]


# ------------------------------------------------------------------ 14: whose voices go up
def test_14_a_source_taken_out_reaches_the_uploader_and_the_disk_before_anything_slow(tmp_path):
    d, order = Desk(tmp_path), []
    app = _app(d, rec_clip_sources=list(obsrec.SOURCES))
    app.recorder.folder = lambda: order.append("folder")
    app.rec_clip_src_vars = {k: types.SimpleNamespace(get=lambda k=k: k == "dbd") for k in obsrec.SOURCES}
    app._rec_setting = lambda: order.append((list(d.up.cmds.queue), app.settings.disk["rec_clip_sources"]))
    SettingsTab._rec_clip_source_changed(app, "discord")
    assert order == [([("sources", ("dbd",))], ["dbd"])]
    d.drain()
    assert d.up.sources == ("dbd",)


def test_14_the_box_for_one_sound_is_stored_at_once(tmp_path):
    d = Desk(tmp_path)
    app = _app(d, youtube_one_sound=True, youtube_client_id=CID)
    var = lambda v: types.SimpleNamespace(get=lambda: v)                  # noqa: E731
    app.yt_on_var, app.yt_id_var, app.yt_secret_var, app.yt_pl_var = var(True), var(CID), var("s"), var(False)
    app.yt_privacy_var, app._yt_privacies, app.yt_pl_vars, app._yt_secret_loaded = var("x"), [], {}, "s"
    app._yt_voices_text = lambda: None
    app.yt_sound_var = var(True)
    app._youtube_setting()
    assert app.settings.saves == 0 and app.logs == ["later"]              # another setting: a moment later, as before
    app.yt_sound_var = var(False)
    app._youtube_setting()
    assert app.settings.disk["youtube_one_sound"] is False
    d.drain()
    assert d.up.one_sound is False


OWN = {"rec_clip_sources": ["dbd"], "youtube_one_sound": True}
FILE = {"rec_clip_sources": ["dbd", "discord", "mic", "other"], "youtube_one_sound": False}


@pytest.mark.parametrize("waits, kept", [("clip", True), ("up", False), ("none", False), ("unknown", True)])
def test_14_an_import_leaves_the_sound_of_waiting_uploads_alone(tmp_path, waits, kept):
    if waits == "unknown":
        (tmp_path / yt.QUEUE_FILE).mkdir()                    # nobody knows what waits
    d = Desk(tmp_path)
    if waits in ("clip", "up"):
        d.up.add(d.job(video="v" if waits == "up" else ""))   # up already: only its playlist is missing
    data = copy.deepcopy(FILE)
    hint = yt.keep_sound(data, OWN, d.up)
    assert data == (OWN if kept else FILE) and bool(hint) is kept
    assert not kept or ("Tonauswahl" in hint and "Nur den hörbaren Ton hochladen" in hint)
    assert yt.keep_sound(dict(OWN), OWN, d.up) == "" and yt.keep_sound(dict(FILE), OWN, None) == ""


def test_14_the_import_asks_with_the_hint_and_keeps_the_sound(tmp_path, monkeypatch):
    from fogscout import restart
    monkeypatch.setattr(restart, "spawn_helper", lambda _root: False)
    d = Desk(tmp_path)
    d.up.add(d.job(kind="round"))
    backup = str(tmp_path / "other.json")
    config.export_settings(dict(copy.deepcopy(config.DEFAULTS), **FILE, languages=["en"]), backup)
    asked = []

    class App(SettingsTab):
        youtube, data_dir, root_dir = d.up, str(tmp_path), str(tmp_path)
        settings = _Settings(copy.deepcopy(config.DEFAULTS), **OWN)

        def _ask(self, _title, text, *_a, **_k):
            asked.append(text)
            return True
        _restart_blocked = lambda self, _t: False             # noqa: E731
        _quit_phase1 = lambda self, _again: True              # noqa: E731
        _log = _inform = lambda self, *_a: None               # noqa: E731

        def _settings_replaced(self, _old, _title):
            return True
    app = App()
    app.settings = types.SimpleNamespace(data=app.settings)
    SettingsTab._import_settings(app, backup)
    assert "bleiben die Tonauswahl" in asked[0]
    assert {k: app.settings.data[k] for k in OWN} == OWN and app.settings.data["languages"] == ["en"]
    assert d.stored() == [REL]                                # the queue is no part of the settings any more


def test_the_reset_empties_the_queue_and_keeps_the_days_count(small, tmp_path):
    d = Desk(tmp_path)
    d.up.add(d.job())
    d.up.quota.spend(time.time(), 2)
    before = tmp_path / (yt.QUEUE_FILE + yt.QUEUE_BEFORE)     # FSC-0087: what an older version had stored
    before.write_text("{}", encoding="utf-8")
    assert d.up.clear() and d.stored() == [] and _kept(d.store)["quota"]["uploads"] == 2 and not before.exists()
    d.tick(3)
    assert small.inserts == 0
    src = inspect.getsource(SettingsTab._reset_all_settings_go)
    assert src.index("_settings_replaced(") < src.index("yt.clear()") < src.index("spawn_helper(")


# ------------------------------------------------------------------ 25 and the rest around it
def test_25_the_level_of_a_log_line_stands_at_its_place(tmp_path):
    (tmp_path / "fogscout.log.1").write_text(
        "2026-12-01 10:00:00,000 INFO [System] YouTube: hochgeladen – My ERROR private.mp4\n"
        "2026-12-01 10:00:01,000 INFO [System] a WARNING b CRITICAL c\n"
        "  File \"x.py\", line 1, in ERROR y\n"
        "2026-12-01 10:00:02,000 WARNING eins\n2026-12-01 10:00:03,000 ERROR zwei\n"
        "2026-12-01 10:00:04,000 CRITICAL drei\n", encoding="utf-8")
    lines = diagnose.previous_log_lines(str(tmp_path))
    assert "letzte 3 von 3" in lines[0] and [ln.split()[-1] for ln in lines[1:]] == ["eins", "zwei", "drei"]


def test_the_waiting_uploads_come_along_into_the_installed_program(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    (old / "fogscout").mkdir(parents=True)
    for name in ("start.bat", "settings.json", takeover.QUEUE):
        (old / name).write_text("{}", encoding="utf-8")
    assert takeover.QUEUE == yt.QUEUE_FILE
    assert takeover.copy(str(old), str(new)) == [takeover.QUEUE, "settings.json"]
    (new / takeover.QUEUE).write_text("mine", encoding="utf-8")
    assert takeover.copy(str(old), str(new)) == [] and (new / takeover.QUEUE).read_text(encoding="utf-8") == "mine"


def test_the_other_button_of_a_question_can_be_heard():
    class Shell(QtShell):
        qt = None
    s, said = Shell(), []
    s._ask("T", "X", lambda: said.append("yes"), no=lambda: said.append("no"))
    s._qt_answer(False)
    s._ask("T", "X", lambda: said.append("yes"), no=lambda: said.append("no"))
    s._qt_answer(True)
    s._ask("T", "X", lambda: said.append("yes"))
    s._qt_answer(False)
    assert said == ["no", "yes"]


# ------------------------------------------------------------------ an answer that breaks off
class _Breaks:
    """Google's answers, the ``at``-th to a PUT broken off while it is read."""

    def __init__(self, at):
        self.at, self.puts, self.real = at, 0, yt.OPENER

    def open(self, req, timeout=None):
        try:
            answer = self.real.open(req, timeout=timeout)
        except Exception as e:                                # 308 comes as one
            answer = e
        if req.get_method() == "PUT":
            self.puts += 1
            if self.puts == self.at:
                raise http.client.IncompleteRead(b"", 5)      # as from read(): inside _call either way
        if isinstance(answer, Exception):
            raise answer
        return answer


def _copies(monkeypatch):
    """No ffmpeg: a round has five tracks, a copy one and as many bytes."""
    monkeypatch.setattr(yt, "sound_tracks", lambda path, *_a: (1 if "cache" in path else 5, 5.0, True))

    def write(_path, copy_path, *_a, **_k):
        with open(copy_path, "r+b") as fh:
            fh.write(b"c" * SIZE)
        return yt.identity(os.stat(copy_path))
    monkeypatch.setattr(yt, "write_copy", write)


@pytest.mark.parametrize("then", ["goes on", "another sound", "restart"])
@pytest.mark.parametrize("at", range(1, 6))
def test_12_an_answer_that_breaks_off_at_any_put_makes_no_second_video(small, tmp_path, monkeypatch, at, then):
    _copies(monkeypatch)
    d = Desk(tmp_path, one_sound=True)
    d.index("round", "r.mkv", extra={"tracks": 0b11111})
    d.up.add(d.job("r.mkv", kind="round", tracks=0b11111))
    line = _Breaks(at)
    monkeypatch.setattr(yt, "OPENER", line)
    for _i in range(20):
        d.tick()
        if line.puts >= at or not d.up.jobs:
            break
    assert line.puts == min(at, 3)                            # three chunks: at 4 and 5 nothing broke, the control
    if at <= 3:
        assert d.up.jobs[0].ended is (at == 3) and "r.mkv" not in d.up._sent
    if then == "another sound":
        d.up.set_sources(("dbd",))
    elif then == "restart":
        d.up.flush()
        first, d = d, Desk(tmp_path, one_sound=True)
        d.events += first.events
    d.run()
    assert _videos(small) == 1 == len({x["id"] for x in d.told("done")}) and not d.told("failed") and d.stored() == []
    assert small.inserts == (2 if then == "another sound" and at < 3 else 1)


@pytest.mark.parametrize("error", [MemoryError, http.client.BadStatusLine, RuntimeError])
def test_12_whatever_ends_the_last_chunk_google_is_asked_first(small, tmp_path, monkeypatch, error):
    d = Desk(tmp_path)
    d.up.add(d.job(size=100))
    real = yt._call

    def call(url, data=None, headers=None, method=None):
        out = real(url, data, headers, method)
        if method == "PUT" and not headers["Content-Range"].startswith("bytes */"):
            raise error("x")
        return out
    monkeypatch.setattr(yt, "_call", call)
    with pytest.raises(error):
        d.tick()
    assert d.up.jobs[0].ended and not d.up._sent
    d.up._drop_session = lambda _job: pytest.fail("the session is all that knows")
    d.run()
    assert _videos(small) == 1 == len(d.told("done"))


def test_12_a_last_chunk_stopped_before_it_went_out_is_not_noted_as_sent(small, tmp_path, monkeypatch):
    """Control: only then is it certain."""
    d = Desk(tmp_path)
    d.up.add(d.job(size=100))
    monkeypatch.setattr(yt, "send_chunk", lambda *_a, **_k: (_ for _ in ()).throw(yt.Interrupted()))
    d.tick()
    assert d.up.jobs[0].ended is False and d.up._sent == {REL: 0}


def test_12_what_is_given_up_is_out_of_the_file_before_its_copy_goes(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.up.add(d.job(session=small.base + "/upload/youtube/v3/videos?upload_id=old", ended=True))
    d.up.jobs[0].size, d.up.jobs[0].copy = SIZE, "0" * 16 + ".mp4"
    d.up._save()
    seen = []

    def delete(_name):
        d.up.add(d.job("Clips/b.mp4"))                        # the app's thread writes the file meanwhile
        seen.append([(r["rel"], r["ended"]) for r in _kept(d.store)["jobs"]])
    monkeypatch.setattr(d.up, "_delete_copy", delete)
    d.up._session_gone(d.up.jobs[0])
    assert seen == [[("Clips/b.mp4", False)]] and d.told("failed")[0]["maybe"]


@pytest.mark.parametrize("copied", [False, True])
def test_11_nothing_is_sent_while_what_goes_up_is_not_stored(small, tmp_path, monkeypatch, copied):
    """The choice between file and copy is part of the queue: once it could not be written, this turn ends."""
    _copies(monkeypatch)
    if not copied:
        monkeypatch.setattr(yt, "sound_tracks", lambda *_a: (1, 5.0, True))
    d = Desk(tmp_path, one_sound=True)
    d.up.add(d.job(mix=True))
    if not copied:                                            # goes on where an earlier start stopped
        d.up.jobs[0].session, d.up.jobs[0].size = yt.start_upload(d.up._access(), SIZE, {}), SIZE
        d.up._save()
    before, failed = small.inserts, []
    with monkeypatch.context() as m:
        _refuse(m, lambda q: not failed and any(j["copy"] for j in q["jobs"]) and not failed.append(1))
        d.tick()
    assert failed and small.inserts == before and not any(s["data"] for s in small.sessions.values()) and d.up.unsaved
    d.run()
    assert _videos(small) == 1 == small.inserts


# ------------------------------------------------------------------ what the file may say
def _write(tmp_path, *rows, **more):
    with open(tmp_path / yt.QUEUE_FILE, "w", encoding="utf-8") as fh:
        json.dump({"jobs": list(rows), "quota": {}, "sound": {"one_sound": False, "sources": list(obsrec.SOURCES)}, **more}, fh)


def test_f5_a_stored_row_that_does_not_say_which_file_waits_for_the_answer(small, tmp_path):
    d = Desk(tmp_path, start=False)
    d.index("clip", "a.mp4", "b.mp4")
    known = d.job()
    d.job("Clips/b.mp4")
    _write(tmp_path, {"rel": REL, "ident": known.ident}, {"rel": "Clips/b.mp4"}, {"rel": "Clips/c.mp4", "video": "v"})
    d = Desk(tmp_path)
    d.tick(5)
    assert d.up.held() == ["Clips/b.mp4"] == d.stored() and _videos(small) == 1 and d.told("store") == ["ok"]
    app = _app(d)
    app._youtube_event("store", "ok")
    assert "b.mp4" in app._qt_question[1]
    app._qt_answer(True)
    d.run()
    assert _videos(small) == 2 and d.stored() == []


@pytest.mark.parametrize("old", [False, True])
@pytest.mark.parametrize("other", ["Clips/a.mp4", "Clips//a.mp4"])
def test_each_file_is_read_once(small, tmp_path, old, other):
    d = Desk(tmp_path, start=False)
    d.index("clip", "a.mp4")
    ident = d.job().ident
    rows = [{"rel": REL, "ident": ident, "title": "first"}, {"rel": other, "ident": ident, "title": "second"}]
    if not old:
        _write(tmp_path, *rows)
    d = Desk(tmp_path, rows if old else ())
    assert [j.title for j in d.up.jobs] == ["first"]
    d.up.release({})
    d.run()
    assert _videos(small) == 1


@pytest.mark.parametrize("more", [{"video": "v"}, {"session": "?"}, {"ended": True}])
def test_of_two_rows_the_one_that_may_be_up_counts(small, tmp_path, more):
    if "session" in more:
        more = {"session": small.base + "/upload/youtube/v3/videos?upload_id=x"}
    plain = {"rel": REL, "ident": "1-1"}
    for rows in ([plain, {**plain, **more}], [{**plain, **more}, plain]):
        _write(tmp_path, *rows)
        [j] = Desk(tmp_path).up.jobs
        assert all(getattr(j, k) == v for k, v in more.items())
    _write(tmp_path, {**plain, **more}, {**plain, "video": "up"})
    assert [j.video for j in Desk(tmp_path).up.jobs] == [more.get("video", "up")]


# ------------------------------------------------------------------ the choice of the sound belongs to the queue
MIC_OFF = ("dbd", "discord", "other")


def _switch(app, what):
    """The user takes the microphone out, or ticks the one sound."""
    var = lambda v: types.SimpleNamespace(get=lambda: v)                  # noqa: E731
    if what == "source":
        app.rec_clip_src_vars = {k: var(k != "mic") for k in obsrec.SOURCES}
        app._yt_sound_now()
        return {"sources": MIC_OFF}
    app.yt_on_var, app.yt_id_var, app.yt_secret_var, app.yt_pl_var = var(True), var(CID), var("s"), var(False)
    app.yt_privacy_var, app._yt_privacies, app.yt_pl_vars, app._yt_secret_loaded = var("x"), [], {}, "s"
    app._yt_voices_text = lambda: None
    app.yt_sound_var = var(True)
    app._youtube_setting()
    return {"one_sound": True}


@pytest.mark.parametrize("lost", ["settings", "queue", "nothing"])
@pytest.mark.parametrize("what", ["source", "box"])
def test_14_a_choice_that_reached_only_one_of_the_files_is_asked_about(small, tmp_path, monkeypatch, what, lost):
    d = Desk(tmp_path)
    d.up.add(d.job())
    app = _app(d, rec_clip_sources=list(obsrec.SOURCES), youtube_one_sound=False, youtube_client_id=CID)
    if lost == "settings":
        app.settings.save = lambda: False
    with monkeypatch.context() as m:
        if lost == "queue":
            _refuse(m, lambda q: True)
        new = _switch(app, what)
        if lost == "queue":
            d.tick(3)
            assert small.inserts == 0 and d.up.unsaved        # not stored: nothing goes up
    d2 = Desk(tmp_path, **({} if lost == "settings" else new))            # the program ended; what the settings hold
    if lost == "nothing":
        assert not d2.up.held()
        return
    d2.tick(5)
    assert small.inserts == 0 and d2.up.held() == [REL] and d2.told("store") == ["ok"]
    app2 = _app(d2)
    app2._youtube_event("store", "ok")
    assert "Für den Ton gilt, was jetzt in den Einstellungen gewählt ist" in app2._qt_question[1]
    app2._qt_answer(True)
    assert not d2.up.held()
    d3 = Desk(tmp_path, **({} if lost == "settings" else new))            # the answer counts for the choice of then
    assert d3.up.jobs and not d3.up.held()


@pytest.mark.parametrize("stored, now, asks", [(None, False, False), (None, True, False), (False, True, True), (True, False, True), (True, True, False), (False, False, False)])
def test_14_the_sound_of_the_pc_belongs_to_the_choice(tmp_path, stored, now, asks):
    """FSC-0099. A file from before there was that choice says nothing of it, and holds nothing recorded that way: no reason to ask."""
    sources = [*obsrec.SOURCES, *([obsrec.PC] if now else [])]
    _write(tmp_path, {"rel": REL, "ident": "1-1"}, sound={"one_sound": False, "sources": list(obsrec.SOURCES), **({} if stored is None else {"pc": stored})})
    d = Desk(tmp_path, sources=sources)
    assert d.up.held() == ([REL] if asks else [])
    d.up.release({})
    d.up.set_sources(sources[:1])                                                 # stored with it, and by its own name
    assert _kept(d.store)["sound"] == {"one_sound": False, "sources": sources[:1], "pc": False}
    d.up.set_sources(sources)
    assert _kept(d.store)["sound"]["pc"] is now and not Desk(tmp_path, sources=sources).up.held()


@pytest.mark.parametrize("sound", [None, 5, {}, {"one_sound": False}, {"one_sound": False, "sources": ["dbd"]}])
def test_14_a_file_that_does_not_name_this_choice(tmp_path, sound):
    row, up = {"rel": REL, "ident": "1-1"}, {"rel": "Clips/b.mp4", "video": "v"}
    _write(tmp_path, row, up, sound=sound)
    assert Desk(tmp_path).up.held() == [REL]                  # not the one that is up
    _write(tmp_path, sound=sound)
    d = Desk(tmp_path)
    app = _app(d)
    app._youtube_event("store", "ok")
    assert not d.up.held() and getattr(app, "_qt_question", None) is None          # nothing waits: nothing to ask
    d.up.add(d.job())
    assert not Desk(tmp_path).up.held()                       # queued under the choice of now


def test_14_a_choice_made_while_the_queue_was_locked_is_no_deviation(tmp_path, monkeypatch):
    first = Desk(tmp_path)
    first.up.add(first.job())
    with monkeypatch.context() as m:
        m.setattr(yt, "open", lambda *a, **k: (_ for _ in ()).throw(PermissionError(13, "x")), raising=False)
        d = Desk(tmp_path)
        d.up.set_sources(MIC_OFF)
    assert not d.up.ready
    d.tick(0)
    d.up._load()
    assert d.up.ready and not d.up.held() and _kept(d.store)["sound"]["sources"] == list(MIC_OFF)


def test_14_a_choice_makes_no_file_for_who_never_uploads(tmp_path):
    d = Desk(tmp_path)
    d.up.set_sources(("dbd",))
    d.up.configure(False, "", "", "private", one_sound=True)
    assert not os.path.exists(d.store)


def test_14_an_import_after_a_removal_that_is_not_stored_keeps_the_sound(tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.up.add(d.job())
    with monkeypatch.context() as m:
        _refuse(m, lambda q: True)
        assert not d.up.remove(REL) and not d.up.jobs and d.stored() == [REL]
        data = copy.deepcopy(FILE)
        assert yt.keep_sound(data, OWN, d.up) and data == OWN
    assert d.up.flush()
    data = copy.deepcopy(FILE)
    assert yt.keep_sound(data, OWN, d.up) == "" and data == FILE


def test_18_the_app_says_when_an_upload_is_not_stored(tmp_path, monkeypatch):
    d = Desk(tmp_path)
    app = _app(d)
    d.job()
    d.job("Clips/b.mp4")
    assert app._yt_enqueue("clip", REL, "", "", "", 0.0) and len(app.logs) == 1
    _refuse(monkeypatch, lambda q: True)
    assert app._yt_enqueue("clip", "Clips/b.mp4", "", "", "", 0.0)
    assert len(app.logs) == 3 and "noch nicht gespeichert" in app.logs[-1] and "b.mp4" in app.logs[-1]


# ------------------------------------------------------------------ while the queue is not known
def _locked(m, lock):
    def look(path, *a, **k):
        if lock[0] and str(path).endswith(yt.QUEUE_FILE):
            raise PermissionError(13, "locked")
        return open(path, *a, **k)
    m.setattr(yt, "open", look, raising=False)


def test_a_reset_that_could_not_empty_the_queue_lets_nothing_go_up_unasked(small, tmp_path, monkeypatch):
    d, lock = Desk(tmp_path), [True]
    d.up.add(d.job())
    _locked(monkeypatch, lock)
    d2, before = Desk(tmp_path), open(d.store, "rb").read()
    assert not d2.up.clear() and open(d.store, "rb").read() == before
    lock[0] = False                                           # the program goes on: the restart did not work
    d2.tick(5)
    assert d2.up.ready and small.inserts == 0 and d2.up.held() == [REL] and d2.told("store") == ["ok"]
    assert _kept(d2.store)["jobs"][0]["held"] is True


def _tidy(d, tmp_path):
    """A recorder on the folder of ``d`` with one old farming recording, and the app's part that tells it what is used."""
    rec = obsrec.Recorder(lambda *_a, **_k: None)
    rec.cfg = obsrec.Config(on=True, folder=d.folder, farming_days=1, limit_gb=0)
    rec.folder = lambda: d.folder
    _video(d.folder, "Farming/x.mkv", 100)
    obsrec.save_index(d.folder, [obsrec.Recording(t=1000.0, end=1700.0, file="Farming/x.mkv", farming=True)])
    app = types.SimpleNamespace(youtube=d.up, _yt_queued=set(), recorder=rec, _clip_windows=[])

    def look():
        """The farming days, then room for a recording just made; is it still there?"""
        RecordingsTab._rec_protect(app)
        while not rec.cmds.empty():
            rec._command(*rec.cmds.get())
        rec._expire_farming(force=True)
        if obsrec.load_index(d.folder):
            rec._prune(d.folder, obsrec.load_index(d.folder), 1, "new.mkv")
        return os.path.exists(os.path.join(d.folder, "Farming", "x.mkv"))
    rec.protect(None)                                         # as App does before it starts it
    return look


def test_nothing_is_cleaned_up_before_the_waiting_uploads_are_known(small, tmp_path, monkeypatch):
    d, lock = Desk(tmp_path), [True]
    d.up.add(d.job("Farming/x.mkv", kind="round"))
    _locked(monkeypatch, lock)
    d2 = Desk(tmp_path)
    look = _tidy(d2, tmp_path)
    assert not d2.up.ready and look()
    lock[0] = False
    d2.up.paused = True
    d2.tick()
    assert d2.up.ready and look()                             # known now, and the app has not looked at its event yet
    d2.up.remove("Farming/x.mkv")
    assert not look()                                         # control: nobody waits for it any more


def test_without_a_queue_the_cleaning_up_is_not_held_back(tmp_path):
    """Who never uploads has no file: known at once."""
    d = Desk(tmp_path)
    assert not os.path.exists(d.store) and not _tidy(d, tmp_path)()


def test_room_is_not_made_either_while_they_are_not_known(tmp_path):
    d = Desk(tmp_path)
    _tidy(d, tmp_path)
    rec = obsrec.Recorder(lambda *_a, **_k: None)
    recs = obsrec.load_index(d.folder)
    rec._protected = None
    assert rec._prune(d.folder, recs, 1, "new.mkv") == (recs, []) and recs[0].size == 100
    rec._protected = frozenset()
    assert rec._prune(d.folder, recs, 1, "new.mkv")[1] == ["Farming/x.mkv"]


class _Filing:
    """A recorder (its thread not started) on a full drive with two old recordings; rounds are filed as after OBS."""

    def __init__(self, tmp_path, monkeypatch):
        self.folder, self.said, self.away = str(tmp_path / "rec"), [], False
        self.rec = obsrec.Recorder(lambda kind, **d: self.said.append((kind, d)))
        self.rec.cfg = obsrec.Config(on=True, folder=self.folder, farming_days=0)
        self.rec.folder = lambda: None if self.away else self.folder
        monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: types.SimpleNamespace(total=9 ** 12, used=9 ** 12, free=1))
        self.index("waits.mkv", "old.mkv")
        self.protect(None)

    def index(self, *names):
        for name in names:
            _video(self.folder, name, 100)
        obsrec.save_index(self.folder, obsrec.load_index(self.folder) + [
            obsrec.Recording(t=1000.0 + i, end=1700.0 + i, file=name) for i, name in enumerate(names)])

    def protect(self, names):
        self.rec.protect(names)

    def round(self, t):
        """Filed as a farming round: of all recordings the first to go, was it not the new one."""
        _video(self.folder, "obs.mkv", 100)
        self.rec._file_away({"t": t, "since": t, "label": f"Map {t:.0f}", "map_id": "x", "farming": True, "marks": []},
                            os.path.join(self.folder, "obs.mkv"))

    def idle(self, n=1):
        for _i in range(n):
            self.rec._idle_work()

    def left(self):
        """The old ones still there, and how many rounds."""
        recs = obsrec.load_index(self.folder)
        assert all(os.path.exists(os.path.join(self.folder, *r.file.split("/"))) for r in recs)
        return [r.file for r in recs if not r.farming], sum(r.farming for r in recs)

    def deleted(self):
        return [f for kind, d in self.said if kind == "deleted" for f in d["files"]]


def test_room_not_made_while_they_were_not_known_is_made_once_they_are(tmp_path, monkeypatch):
    """Without another round: on a full drive none is recorded."""
    f = _Filing(tmp_path, monkeypatch)
    f.round(5000.0)
    f.idle(2)
    assert f.left() == (["waits.mkv", "old.mkv"], 1) and not f.deleted()
    [new] = [r for r in obsrec.load_index(f.folder) if r.farming]
    recs = obsrec.load_index(f.folder)
    os.replace(os.path.join(f.folder, *new.file.split("/")), os.path.join(f.folder, "named.mkv"))
    for r in recs:                                            # it got another name since then
        r.file = "named.mkv" if r.farming else r.file
    obsrec.save_index(f.folder, recs)
    f.protect(["waits.mkv"])
    f.idle()
    assert f.left() == (["waits.mkv"], 1) and f.deleted() == ["old.mkv"]
    f.index("more.mkv")
    f.idle(3)
    assert f.left()[0] == ["waits.mkv", "more.mkv"]           # once, not at every idle look
    f.protect([])
    f.idle(3)
    assert f.left()[0] == ["waits.mkv", "more.mkv"]


def test_room_made_with_every_round_is_not_made_again(tmp_path, monkeypatch):
    f = _Filing(tmp_path, monkeypatch)
    f.protect(["waits.mkv"])
    f.round(5000.0)
    assert f.left() == (["waits.mkv"], 1)
    f.index("more.mkv")
    f.idle(3)
    assert f.left() == (["waits.mkv", "more.mkv"], 1)


def test_a_round_filed_in_between_makes_the_room_itself(tmp_path, monkeypatch):
    f = _Filing(tmp_path, monkeypatch)
    f.round(5000.0)
    f.protect(["waits.mkv"])
    f.round(6000.0)
    assert f.left() == (["waits.mkv"], 1)
    f.index("more.mkv")
    f.idle(3)
    assert f.left() == (["waits.mkv", "more.mkv"], 1)         # neither again nor at the cost of the newer round


@pytest.mark.parametrize("why", ["drive", "index", "write", "off", "folder"])
def test_room_that_cannot_be_made_yet_is_made_later(tmp_path, monkeypatch, why):
    f = _Filing(tmp_path, monkeypatch)
    f.round(5000.0)
    f.protect(["waits.mkv"])
    said = len(f.said)
    with monkeypatch.context() as m:
        if why == "drive":
            f.away = True
        elif why == "index":
            m.setattr(obsrec, "load_index", lambda *_a, **_k: (_ for _ in ()).throw(PermissionError(13, "locked")))
        elif why == "write":
            m.setattr(obsrec, "save_index", lambda *_a: (_ for _ in ()).throw(PermissionError(13, "locked")))
        elif why == "off":
            f.rec.cfg.on = False
        else:
            m.setattr(f.rec, "folder", lambda: str(tmp_path / "other"))
        f.idle(2)
    assert not [d for kind, d in f.said[said:] if kind == "status"]                 # no step failed
    if why != "write":
        assert f.left() == (["waits.mkv", "old.mkv"], 1)
    f.away, f.rec.cfg.on = False, True
    f.idle(2)
    assert f.left() == (["waits.mkv"], 1) and f.deleted() == ["old.mkv"]


@pytest.mark.parametrize("way", ["_stats_toggle_farming", "_stats_farm_pick", "_stats_farm_found"])
def test_the_recorder_knows_the_waiting_files_before_a_round_is_marked(tmp_path, way):
    """Else the recording would keep its place – it is moved only once they are known."""
    from fogscout import history
    from fogscout.app_stats import StatsTab
    said, r = [], history.Round(t=5000.0, seconds=600, map_id="x", map="X")
    path = str(tmp_path / "rounds.jsonl")
    history.append(path, r)
    app = types.SimpleNamespace(
        recorder=types.SimpleNamespace(set_farming=lambda t, on, file="": said.append((t, on))),
        _rec_protect=lambda: said.append("files"), _hist_path=lambda: path, _log=lambda *_a: None, _stats_render=lambda: None,
        _stats_farm_candidates=lambda: [r], _stats_farm_reasons=lambda _f: "", _ask=lambda *_a, **_k: True, _update_record=lambda: None,
        stats_farm_tree=types.SimpleNamespace(selection=lambda: [repr(r.t)]), _stats_farm_found=None, settings={})
    getattr(StatsTab, way)(app, *{"_stats_toggle_farming": ([r.t],), "_stats_farm_pick": (True,)}.get(way, ()))
    assert said == ["files", (r.t, True)]


@pytest.mark.parametrize("known", [False, True])
def test_a_recording_marked_as_farming_keeps_its_name_while_they_are_not_known(tmp_path, known):
    """Moved into the farming folder, the waiting upload would not find it."""
    d = Desk(tmp_path)
    rec = obsrec.Recorder(lambda *_a, **_k: None)
    rec.cfg = obsrec.Config(on=True, folder=d.folder, farming_sub=True)
    rec.folder = lambda: d.folder
    _video(d.folder, "x.mkv", 100)
    obsrec.save_index(d.folder, [obsrec.Recording(t=1000.0, end=1700.0, file="x.mkv")])
    rec._protected = frozenset() if known else None
    rec._set_farming(1000.0, True)
    [r] = obsrec.load_index(d.folder)
    assert r.farming and r.file == ("Farming/x.mkv" if known else "x.mkv")


def test_the_recorder_is_told_to_wait_before_it_starts():
    from fogscout.app import App
    src = inspect.getsource(App.__init__)
    assert src.index("self.recorder.protect(None)") < src.index("self.recorder.start()")


# ------------------------------------------------------------------ the link of a video until the index has it
def _links(d):
    return [(x["rel"], x["kind"], x["id"]) for x in _kept(d.store)["links"]]


def _linking(d):
    """The app with the real recorder (its thread not started) on the folder of ``d``; both are worked by ``pump``."""
    app, said = _app(d), []
    app.recorder = obsrec.Recorder(lambda kind, **data: said.append((kind, data)))
    app.recorder.cfg = obsrec.Config(on=True, folder=d.folder)
    app.recorder.folder = lambda: None if app.away else d.folder
    app.away, app._rec_dirty = False, False

    def pump():
        while d.events:
            app._youtube_event(*d.events.pop(0))
        while not app.recorder.cmds.empty():
            app.recorder._command(*app.recorder.cmds.get())
        app.recorder._late_steps(force=True)
        while said:
            kind, data = said.pop(0)
            if kind == "changed":
                RecordingsTab._rec_changed(app, data)
    app.pump = pump
    return app


def _clip_entry(d, **kw):
    obsrec.save_clips(obsrec.clips_dir(d.folder), [obsrec.Clip(file="a.mp4", t=1.0, **kw)])


def _yt_of(d):
    return obsrec.load_clips(obsrec.clips_dir(d.folder))[0].yt


def test_the_link_stays_in_the_file_until_the_index_has_it(small, tmp_path):
    d = Desk(tmp_path)
    d.up.add(d.job())
    _clip_entry(d)
    app = _linking(d)
    d.run()
    assert d.stored() == [] and _links(d) == [(REL, "clip", "vids1")]
    app.pump()
    assert _yt_of(d) == "vids1" and _links(d) == [] and not d.up.told
    assert Desk(tmp_path).told("done") == []                  # nothing left to tell


@pytest.mark.parametrize("ends", ["event", "drive", "index"])
def test_a_link_the_index_did_not_get_comes_with_the_next_start(small, tmp_path, monkeypatch, ends):
    d = Desk(tmp_path)
    d.up.add(d.job())
    _clip_entry(d)
    app = _linking(d)
    d.run()
    with monkeypatch.context() as m:
        if ends == "drive":
            app.away = True
        elif ends == "index":
            m.setattr(obsrec, "save_clips", lambda *_a: (_ for _ in ()).throw(PermissionError(13, "locked")))
        if ends != "event":                                   # else the program ends before it is looked at
            app.pump()
    assert _yt_of(d) == "" and _links(d) == [(REL, "clip", "vids1")]
    d2 = Desk(tmp_path, start=False)
    d2.up.configure(True, CID, SECRET, "private", spotify.protect("ref-ok"), one_sound=False, sources=obsrec.SOURCES)
    d2.drain()
    assert not d2.told("done") and d2.up.told                 # not before the folder is known, and the app looks for it
    app2 = _linking(d2)
    d2.up.set_state(False, obsrec.SOURCES, d2.folder)
    d2.run()
    assert [x["id"] for x in d2.told("done")] == ["vids1"] and small.inserts == 1
    app2.pump()
    assert _yt_of(d) == "vids1" and _links(d2) == []


def test_the_folder_is_looked_for_while_a_link_waits(tmp_path):
    """With nothing in the queue and the box unticked, too."""
    d = Desk(tmp_path)
    d.up.on, d.up._swept = False, True
    asked = []
    app = _app(d)
    app.recorder.folder = lambda: asked.append(1) or d.folder
    app._yt_folder, app._yt_folder_at, app._yt_sent, app._yt_pause_wanted = (None, ""), 0.0, None, lambda: False
    app._youtube_tick()
    assert not asked
    d.up.told[REL] = {"rel": REL, "kind": "clip", "id": "v", "url": ""}
    app._youtube_tick()
    assert asked


@pytest.mark.parametrize("kind, rel", [("clip", REL), ("round", "r.mkv")])
def test_a_link_without_an_entry_is_not_told_for_ever(small, tmp_path, kind, rel):
    d = Desk(tmp_path)
    d.up.add(d.job(rel, kind=kind))
    app = _linking(d)
    d.run()
    app.pump()
    assert _links(d) == []


def test_the_word_for_an_older_video_leaves_the_newer_link(small, tmp_path):
    d = Desk(tmp_path)
    for _i in range(2):
        d.up.add(d.job())
        d.run()
    assert _links(d) == [(REL, "clip", "vids2")]
    d.up.link_kept(REL, "vids1")
    assert _links(d) == [(REL, "clip", "vids2")]
    d.up.link_kept(REL, "vids2")
    assert _links(d) == []


@pytest.mark.parametrize("links", [None, 5, {}, [5, None, {}, {"rel": 5, "id": "v"}, {"rel": "../x.mp4", "id": "v"}, {"rel": "a.mp4"},
                                               {"rel": "a.mp4", "id": 5}, {"rel": "C:/a.mp4", "id": "v"}]])
def test_links_that_are_none(tmp_path, links):
    _write(tmp_path, links=links)
    d = Desk(tmp_path)
    assert d.up.ready and not d.up.told and not d.told("done")


def test_a_reset_keeps_the_links(tmp_path):
    """The recordings keep their entries, too."""
    _write(tmp_path, {"rel": REL, "ident": "1-1"}, links=[{"rel": "Clips/b.mp4", "kind": "clip", "id": "v"}])
    d = Desk(tmp_path)
    assert d.up.clear() and d.stored() == [] and _links(d) == [("Clips/b.mp4", "clip", "v")]


# ------------------------------------------------------------------ what else belongs to one upload
def _again(d):
    app = _app(d)
    app._clip_uploadable = lambda _c, again=False: True
    queued = []
    app._clip_enqueue = lambda c, ident="": queued.append(c)
    app._clip_rel = lambda c: "Clips/" + c.file
    return app, types.SimpleNamespace(file="a.mp4", yt="old"), queued


@pytest.mark.parametrize("other", [False, True])
def test_another_file_under_the_name_while_the_question_is_open_is_not_queued(tmp_path, other):
    d = Desk(tmp_path)
    d.job()
    app, c, queued = _again(d)
    RecordingsTab._clip_youtube_again(app, c)
    app._clip_youtube_again = types.MethodType(RecordingsTab._clip_youtube_again, app)
    assert not queued and app._qt_question
    if other:
        with open(os.path.join(d.folder, REL), "ab") as fh:
            fh.write(b"other")
    app._qt_answer(True)
    assert queued == ([] if other else [c])
    assert (len(app.informed), "inzwischen eine andere" in "".join(app.informed)) == ((1, True) if other else (0, False))


def test_the_answer_looks_for_the_folder_once(tmp_path):
    ident = Desk(tmp_path, start=False).job().ident
    rows = [{"rel": f"Clips/{i}.mp4"} for i in range(5)] + [{"rel": REL}]
    d = Desk(tmp_path, rows)
    app, asked = _app(d), []
    app.recorder.folder = lambda: asked.append(1)              # the drive is away: each look asks every letter
    app._yt_held_answer(True)
    assert len(asked) == 1 and d.stored() == []
    d = Desk(tmp_path / "2", rows)
    d.job()
    app, asked = _app(d), []
    app.recorder.folder = lambda: asked.append(1) or d.folder
    app._yt_held_answer(True)
    assert len(asked) == 1 and [j.rel for j in d.up.jobs] == [REL] and d.up.jobs[0].ident.split("-")[0] == ident.split("-")[0]


def test_the_recorder_knows_a_file_as_soon_as_it_is_queued(tmp_path):
    d = Desk(tmp_path)
    app, said = _app(d), []
    app._clip_windows, app.recorder.protect = [], lambda names, _shown: said.append(names)
    app._rec_protect = types.MethodType(RecordingsTab._rec_protect, app)
    d.job("r.mkv")
    add, before = d.up.add, []
    d.up.add = lambda job: before.extend(said) or add(job)
    assert app._yt_enqueue("round", "r.mkv", "", "", "", 0.0) and said == before == [frozenset({("", "r.mkv")})]


def test_22_a_day_that_ends_while_the_count_is_written_counts_in_the_new_one(small, tmp_path, monkeypatch):
    noon = 1_800_000_000.0
    clock = [yt.next_reset(noon) - 1.0]
    d = Desk(tmp_path)
    d.up.quota.spend(clock[0], 4)
    monkeypatch.setattr(yt, "time", types.SimpleNamespace(**{k: getattr(time, k) for k in ("strftime", "gmtime", "localtime")},
                                                         time=lambda: clock[0]))
    write, days = fsops.write_atomic, []

    def slow(path, data):
        write(path, data)
        days.append((json.loads(data)["quota"]["day"], json.loads(data)["quota"]["uploads"]))
        clock[0] += 2.0
    monkeypatch.setattr(yt.fsops, "write_atomic", slow)
    d.up._count(1)
    first, second = yt.quota_day(yt.next_reset(noon) - 1.0), yt.quota_day(yt.next_reset(noon) + 1.0)
    assert first != second and days == [(first, 5), (second, 1)]
    assert yt.quota_day(d.up._asked_at) == second and d.up.quota.uploads == 1
    d.up._count(1)                                            # control: within a day once
    assert days[2:] == [(second, 2)]


def test_12_a_file_that_cannot_be_read_was_not_sent(small, tmp_path, monkeypatch):
    """The last chunk: read first, then sent. Google forgets the session, and nothing is up."""
    d = Desk(tmp_path)
    d.up.add(d.job(size=100))
    broken, look = [True], yt.identity

    def ident(st):
        if broken[0] and d.up.jobs[0].session and d.up.jobs[0].ended:
            raise OSError(5, "read error")
        return look(st)
    monkeypatch.setattr(yt, "identity", ident)
    d.tick()
    assert d.up.jobs[0].ended is False and not any(s["data"] for s in small.sessions.values())
    broken[0] = False
    small.sessions.clear()
    d.index("clip", "a.mp4")
    first, d = d, Desk(tmp_path)                              # the next start: asked, and the session is gone
    assert first.up.jobs[0].session == d.up.jobs[0].session and d.up.jobs[0].ended is False
    d.run()
    assert _videos(small) == 1 and d.told("done") and not d.told("failed")


def test_the_end_does_not_wait_for_a_queue_that_is_being_written(tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.up.unsaved = "PermissionError"
    monkeypatch.setattr(yt, "FLUSH_LOCK_S", 0.05)
    held, free = threading.Event(), threading.Event()

    def writing():
        with d.up._lock:
            held.set()
            free.wait(20)
    t = threading.Thread(target=writing, daemon=True)
    t.start()
    held.wait(20)
    done = []
    flush = threading.Thread(target=lambda: done.append(d.up.flush()), daemon=True)
    flush.start()
    flush.join(10)
    assert done == [False]
    free.set()
    t.join(20)
    assert d.up.flush() and not d.up.unsaved                  # control


def test_the_log_names_no_playlist_and_the_diagnosis_no_text_of_an_upload(tmp_path):
    from fogscout.app import _event_name
    app = _app(Desk(tmp_path), youtube_playlist_names={"PL1": "Private title"})
    app._youtube_event("playlist", {"rel": REL, "kind": "clip", "ok": True, "playlist": "PL1", "why": ""})
    assert len(app.logs) == 1 and "a.mp4" in app.logs[0] and "Private" not in app.logs[0] and "PL1" not in app.logs[0]
    for who in ("youtube", "spotify"):
        assert _event_name((who, "token", "dpapi:AQAAANCM")) == who + " token"
        assert _event_name((who, "status", ("name of a file", True))) == who + " status"
    assert _event_name(("ui", "act", ("st.update_check", "x"))) == "ui act st.update_check"           # control


# ------------------------------------------------------------------ instant clips queued by an older version
def _measures(monkeypatch, length):
    """What ffmpeg says of the file: ``length``, None = no word of one."""
    monkeypatch.setattr(yt, "sound_tracks", lambda path, stop=None, *limit: (1, length or 0.0, False))


def _older(tmp_path, monkeypatch, length, kind="instant", store=False, seconds=15.0, entry="a.mp4", **row):
    """An upload of an older version with its clip (15 s by its entry, ``length`` by the file), after the user's yes."""
    _measures(monkeypatch, length)
    first = Desk(tmp_path, start=False)
    row = {"rel": REL, "kind": "clip", "title": "T", "ident": first.job().ident, **row}
    if store:                                                 # its file is there already, written before there was the mark
        _write(tmp_path, row)
    if kind:
        obsrec.save_clips(obsrec.clips_dir(first.folder), [obsrec.Clip(file=entry, t=1.0, kind=kind, seconds=seconds)])
    d = Desk(tmp_path, () if store else [row])
    if d.up.held():
        _app(d)._yt_held_answer(True)
    return d


@pytest.mark.parametrize("store", [False, True])
@pytest.mark.parametrize("ident", [True, False])
@pytest.mark.parametrize("length", [37.5, 120.0, None])
def test_an_old_instant_clip_that_was_perhaps_not_cut_stays(small, tmp_path, monkeypatch, length, ident, store):
    d = _older(tmp_path, monkeypatch, length, store=store, **({} if ident else {"ident": ""}))
    d.run()
    assert small.inserts == 0 and not d.up.jobs and d.stored() == []
    [told] = d.told("failed")
    assert "nicht geschnitten" in told["why"] and "von Hand" in told["why"] and not told["maybe"]
    d.up.add(d.job())                                         # by hand, after a look at it: it goes up
    d.run()
    assert _videos(small) == 1


@pytest.mark.parametrize("length, kind", [(15.0, "instant"), (36.9, "instant"), (120.0, "clip")])
def test_an_old_clip_as_long_as_its_entry_says_goes_up(small, tmp_path, monkeypatch, length, kind):
    """``clip``: made in the editor, its length was chosen there."""
    d = _older(tmp_path, monkeypatch, length, kind)
    d.run()
    assert _videos(small) == 1 and not d.told("failed")


def test_a_length_that_cannot_be_read_now_is_looked_at_again(small, tmp_path, monkeypatch):
    d = _older(tmp_path, monkeypatch, None)
    d.tick(2)
    assert small.inserts == 0 and d.up.jobs and not d.told("failed")
    _measures(monkeypatch, 15.0)
    d.run()
    assert _videos(small) == 1


def test_an_upload_of_now_is_not_measured_and_the_mark_outlives_a_start(small, tmp_path, monkeypatch):
    d = _older(tmp_path, monkeypatch, 120.0)                  # answered, and the program ends before it was its turn
    d2 = Desk(tmp_path)
    d2.run()
    assert small.inserts == 0 and d2.told("failed")
    monkeypatch.setattr(yt, "sound_tracks", lambda *a, **k: pytest.fail("measured"))
    d2.up.add(d2.job())
    d3 = Desk(tmp_path)                                       # queued now, sent after a start
    d3.run()
    assert _videos(small) == 1 and not d.told("failed")


@pytest.mark.parametrize("how", [{"seconds": 0.0}, {"entry": "b.mp4"}, {"entry": "A.mp4"}])
def test_an_old_clip_without_a_length_to_compare_with_stays(small, tmp_path, monkeypatch, how):
    d = _older(tmp_path, monkeypatch, 15.0, **how)
    d.run()
    assert small.inserts == 0 and not d.up.jobs and "von Hand" in d.told("failed")[0]["why"]


def test_only_the_queued_file_is_measured_and_that_can_be_stopped(small, tmp_path, monkeypatch):
    d = _older(tmp_path, monkeypatch, 15.0)
    path, asked = os.path.join(d.folder, REL), []

    def looked(p, stop=None, *limit):
        asked.append((p, stop))
        d.up.set_state(True, obsrec.SOURCES, d.folder)        # a lobby is found meanwhile
        assert stop()
        raise yt.Interrupted()
    monkeypatch.setattr(yt, "sound_tracks", looked)
    held = []
    real = fsops.open_inside
    monkeypatch.setattr(yt.fsops, "open_inside", lambda folder, p, hold=False: held.append((p, hold)) or real(folder, p, hold))
    d.up._tick()
    assert [os.path.normcase(p) for p, _stop in asked] == [os.path.normcase(path)] and held[-1][1] is True
    assert d.up.jobs[0].attempts == 0 and d.up.jobs[0].look and small.inserts == 0
    d.up.set_state(False, obsrec.SOURCES, d.folder)
    with open(path, "ab") as fh:
        fh.write(b"another")
    asked.clear()
    d.run()
    assert not asked and small.inserts == 0 and "nicht mehr die" in d.told("failed")[0]["why"]


# ------------------------------------------------------------------ cleaning up asks who uses a file right before it goes
@pytest.mark.parametrize("farming", [True, False])
@pytest.mark.parametrize("path", [True, False, None])
def test_a_recording_queued_while_cleaning_up_stays(tmp_path, monkeypatch, farming, path):
    """``path``: told as one, as the index names it, None = not known any more: no other goes."""
    folder = str(tmp_path / "rec")
    rec = obsrec.Recorder(lambda *_a, **_k: None)
    rec.cfg = obsrec.Config(on=True, folder=folder, farming_days=1 if farming else 0)
    rec.folder = lambda: folder
    for name in ("a.mkv", "b.mkv", "c.mkv"):
        _video(folder, name, 100)
    recs = [obsrec.Recording(t=1000.0 + i, end=1700.0 + i, file=f, farming=farming) for i, f in enumerate(("a.mkv", "b.mkv", "c.mkv"))]
    obsrec.save_index(folder, recs)
    rec.protect([])
    delete = fsops.delete_inside

    def slow(root, p, *a, **k):
        rec.protect(None if path is None else [os.path.join(folder, "b.mkv") if path else "b.mkv"])      # the window's thread
        return delete(root, p, *a, **k)
    monkeypatch.setattr(fsops, "delete_inside", slow)
    stays = ["b.mkv", "c.mkv"] if path is None else ["b.mkv"]
    if farming:
        rec._expire_farming(force=True)
        assert [r.file for r in obsrec.load_index(folder)] == stays
    else:
        left, deleted = rec._prune(folder, recs, 1, "new.mkv")
        assert [r.file for r in left] == stays and deleted == [n for n in ("a.mkv", "c.mkv") if n not in stays]
    assert [n for n in ("a.mkv", "b.mkv", "c.mkv") if os.path.exists(os.path.join(folder, n))] == stays


# ------------------------------------------------------------------ one more upload: the file that was asked about, no other
def _entry_again(d, kind):
    """The app and its right-click "again" for a clip or a recording that has a video."""
    app = _app(d)
    app._yt_ready, app._clip_buttons, app._rec_buttons = (lambda: True), (lambda: None), (lambda: None)
    for name in ("_clip_uploadable", "_rec_uploadable", "_clip_youtube_again", "_rec_youtube_again", "_clip_enqueue", "_rec_enqueue"):
        setattr(app, name, types.MethodType(getattr(RecordingsTab, name), app))
    app._clip_rel = RecordingsTab._clip_rel
    app._yt_queued = set()
    if kind == "clip":
        rel, item = REL, obsrec.Clip(file="a.mp4", t=1.0, yt="old")
        return app, rel, lambda: app._clip_youtube_again(item)
    rel, item = "r.mkv", obsrec.Recording(t=1.0, end=700.0, file="r.mkv", yt="old")
    return app, rel, lambda: app._rec_youtube_again(item)


BOTH = pytest.mark.parametrize("kind", ["clip", "round"])


@BOTH
@pytest.mark.parametrize("when", ["asking", "answering"])
def test_a_file_that_cannot_be_looked_at_is_not_queued_again(tmp_path, kind, when):
    d = Desk(tmp_path)
    app, rel, click = _entry_again(d, kind)
    path = os.path.join(d.folder, rel)
    if when == "answering":
        d.job(rel)
    click()
    if when == "answering":
        os.replace(path, path + ".away")
    else:
        d.job(rel)
    if getattr(app, "_qt_question", None):
        app._qt_answer(True)
    assert not d.up.jobs and len(app.informed) == 1 and "nicht lesbar" in app.informed[0]


@BOTH
def test_what_is_queued_again_is_the_file_that_was_asked_about(tmp_path, kind):
    """Another one comes under the name after the yes was checked: it is never taken for the one meant."""
    d = Desk(tmp_path)
    app, rel, click = _entry_again(d, kind)
    asked = d.job(rel).ident
    click()
    look, path = app._yt_ident, os.path.join(d.folder, rel)

    def looks(rel, folder=None):
        out = look(rel, folder)
        with open(path, "ab") as fh:
            fh.write(b"other")
        return out
    app._yt_ident = looks
    app._qt_answer(True)
    assert [j.ident for j in d.up.jobs] == [asked] != [yt.identity(os.stat(path))]


# ------------------------------------------------------------------ a link on its way
@pytest.mark.parametrize("known", [True, False])
def test_a_drive_that_is_away_is_not_an_index_without_the_entry(small, tmp_path, known):
    """``known``: the recorder had the folder when the index was locked, or did not find it to begin with."""
    d = Desk(tmp_path)
    d.up.add(d.job())
    _clip_entry(d)
    app = _linking(d)
    d.run()
    os.replace(d.folder, d.folder + ".away")
    app.away = not known
    app.pump()
    app.pump()
    assert _links(d) == [(REL, "clip", "vids1")]
    os.replace(d.folder + ".away", d.folder)
    app.away = False
    app.pump()
    assert _yt_of(d) == "vids1" and _links(d) == []


@pytest.mark.parametrize("when", ["comes back", "goes away"])
def test_what_an_index_says_counts_only_when_its_drive_was_there_for_it(small, tmp_path, monkeypatch, when):
    """``goes away``: control – after the drive was looked for, before the index was read."""
    d = Desk(tmp_path)
    d.up.add(d.job())
    _clip_entry(d)
    app, away, real, reads = _linking(d), d.folder + ".away", obsrec.Recorder._link, []
    d.run()
    if when == "comes back":
        os.replace(d.folder, away)

    def link(*a):
        reads.append(1)
        if when == "goes away" and len(reads) == 1:
            os.replace(d.folder, away)
        out = real(*a)
        if when == "comes back" and len(reads) == 1:
            os.replace(away, d.folder)
        return out
    monkeypatch.setattr(app.recorder, "_link", link)
    app.recorder.set_link("clip", REL, "vids1")
    app.recorder._command(*app.recorder.cmds.get())
    assert reads == [1] and len(app.recorder._late) == 1      # not done with it
    if when == "goes away":
        os.replace(away, d.folder)
    app.pump()
    assert _yt_of(d) == "vids1" and _links(d) == []


@BOTH
@pytest.mark.parametrize("old", ["", "old"])
def test_the_entry_on_display_has_the_video_before_its_link_is_done_with(tmp_path, kind, old):
    """Until the page is drawn again: one more upload, and only after the question."""
    d = Desk(tmp_path)
    app, rel, _click = _entry_again(d, kind)
    if kind == "clip":
        item, other = (obsrec.Clip(file=f, yt=old) for f in ("a.mp4", "b.mp4"))
        app._clip_rows, can = {c.file: c for c in (item, other)}, app._clip_uploadable
    else:
        item, other = (obsrec.Recording(t=1.0, file=f, yt=old) for f in ("r.mkv", "s.mkv"))
        app._rec_rows, can = {r.file: r for r in (item, other)}, app._rec_uploadable
    d.up.told[rel] = {"rel": rel, "kind": kind, "id": "v", "url": ""}
    kept, seen = d.up.link_kept, []
    d.up.link_kept = lambda *a: (seen.append(item.yt), kept(*a))
    RecordingsTab._rec_changed(app, {"what": "link", "file": rel, "item": kind, "id": "v"})
    assert seen == ["v"] and not d.up.told
    assert not can(item) and can(item, again=True) and other.yt == old


@BOTH
@pytest.mark.parametrize("again", [False, True])
def test_no_upload_of_a_file_whose_link_is_on_its_way(tmp_path, kind, again):
    d = Desk(tmp_path)
    app, rel, _click = _entry_again(d, kind)
    item = (obsrec.Clip(file="a.mp4", yt="old" if again else "") if kind == "clip"
            else obsrec.Recording(t=1.0, file="r.mkv", yt="old" if again else ""))
    can = app._clip_uploadable if kind == "clip" else app._rec_uploadable
    assert can(item, again=again)
    d.up.told[rel] = {"rel": rel, "kind": kind, "id": "v", "url": ""}
    assert not can(item, again=again)
    d.up.link_kept(rel, "v")
    assert can(item, again=again)


@pytest.mark.parametrize("how", ["hangs", "missing"])
def test_a_length_that_nobody_can_measure_holds_the_queue_up_for_seconds_and_not_for_good(small, tmp_path, monkeypatch, how):
    """``missing``: ffmpeg is not there – a copy with one track waits for it, a look at the length does not."""
    look = yt.sound_tracks
    d, now, ended = _older(tmp_path, monkeypatch, 15.0), [1000.0], []
    monkeypatch.setattr(yt, "sound_tracks", look)

    class Hangs:
        returncode = None

        def poll(self):
            return self.returncode

        def kill(self):
            self.returncode = -9
            ended.append(now[0])

        def communicate(self, timeout=None):
            if self.returncode is None:
                now[0] += timeout                             # no real wait
                raise yt.subprocess.TimeoutExpired("ffmpeg", timeout)
            return None, b""
    monkeypatch.setattr(yt, "time", types.SimpleNamespace(**{k: getattr(time, k) for k in ("time", "strftime", "gmtime", "localtime",
                                                                                         "sleep")}, monotonic=lambda: now[0]))
    monkeypatch.setattr(yt.subprocess, "Popen", lambda *a, **k: Hangs())
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg" if how == "hangs" else None)
    d.tick()
    assert now[0] - 1000.0 <= obsrec.CLIP_LOOK_S + 1 and len(ended) == (how == "hangs")
    assert d.up.jobs[0].attempts == 1 and d.up.jobs[0].look       # looked at again, a few times
    d.run()
    assert not d.up.jobs and len(d.told("failed")) == 1 and small.inserts == 0


@pytest.mark.parametrize("farming", [True, False])
def test_cleaning_up_works_out_only_what_it_needs_for_files_in_use(tmp_path, monkeypatch, farming):
    folder, used = str(tmp_path / "rec"), [f"{i}.mkv" for i in range(20)]
    for name in used + ["x.mkv", "y.mkv"]:
        _video(folder, name, 100)
    recs = [obsrec.Recording(t=1000.0 + i, end=1700.0 + i, file=f, farming=farming) for i, f in enumerate(used + ["x.mkv", "y.mkv"])]
    obsrec.save_index(folder, recs)
    rec = obsrec.Recorder(lambda *_a, **_k: None)
    rec.cfg = obsrec.Config(on=True, folder=folder, farming_days=1 if farming else 0)
    rec.folder = lambda: folder
    rec.protect(used)
    counted = {"shared_files": 0, "protected_paths": 0}

    def count(name):
        real = getattr(recindex, name)

        def counting(*a):
            counted[name] += 1
            return real(*a)
        monkeypatch.setattr(recindex, name, counting)
    count("shared_files")
    count("protected_paths")
    if farming:
        rec._expire_farming(force=True)
        left = obsrec.load_index(folder)
    else:
        left, _deleted = rec._prune(folder, recs, 1, "new.mkv")
    assert [r.file for r in left] == used
    assert counted == {"shared_files": 1 if farming else 2, "protected_paths": 1}


def test_a_recording_queued_right_before_it_would_go_stays(tmp_path, monkeypatch):
    folder = str(tmp_path / "rec")
    rec, real = obsrec.Recorder(lambda *_a, **_k: None), recindex.shared_files
    for name in ("a.mkv", "b.mkv"):
        _video(folder, name, 100)
    rec.protect([])

    def meanwhile(root, recs, gone):
        if gone[0].file == "b.mkv":                           # asked for already, and not deleted yet
            rec.protect(["b.mkv"])
        return real(root, recs, gone)
    monkeypatch.setattr(recindex, "shared_files", meanwhile)
    recs = [obsrec.Recording(t=1000.0 + i, end=1700.0 + i, file=f) for i, f in enumerate(("a.mkv", "b.mkv"))]
    assert rec._prune(folder, recs, 1, "new.mkv")[1] == ["a.mkv"] and os.path.exists(os.path.join(folder, "b.mkv"))
