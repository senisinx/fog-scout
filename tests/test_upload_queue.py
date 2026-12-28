"""FSC-0032: the queue of the YouTube upload lies in a file of its own – one list, written before anything is sent that
counts or cannot be taken back. Google is the fake one of test_ytupload; no thread: the steps are driven by hand."""
import copy
import inspect
import json
import os
import threading
import time
import types

import pytest

from fogscout import config, diagnose, fsops, obsrec, spotify, takeover, ytupload as yt
from fogscout.app_qt import QtShell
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

    def __init__(self, tmp_path, rows=(), quota=None, playlist=False, start=True):
        self.root, self.store = str(tmp_path), str(tmp_path / yt.QUEUE_FILE)
        self.folder, self.events = str(tmp_path / "rec"), []
        self.up = yt.Uploader(lambda kind, d: self.events.append((kind, d)), opener=lambda url: False, store=self.store)
        if start:
            self.up.configure(True, CID, SECRET, "private", spotify.protect("ref-ok"), list(rows), quota, manage=playlist,
                              playlists={"clip": "PL1"} if playlist else {})
            self.up.set_state(False, obsrec.SOURCES, self.folder)
            self.drain()

    def job(self, rel=REL, size=SIZE, **kw):
        path = os.path.join(self.folder, rel)
        if not os.path.exists(path):
            _video(self.folder, rel, size)
        kw.setdefault("ident", yt.identity(os.stat(path)))
        return yt.Job(rel=rel, title="T", **kw)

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
            self.recorder = types.SimpleNamespace(folder=lambda: d.folder, set_link=lambda *a: self.links.append(a))
            self.yt_status_var = types.SimpleNamespace(set=lambda _t: None)
            self._yt_queued = {j.rel for j in d.up.jobs}
            self._joined = lambda: types.SimpleNamespace(rounds=[])
            self._who_played = lambda r, _rnd: (r.role, r.killer)
            self._role_name = lambda role: ""
            self._note = lambda *a: None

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
    j = d.job()
    d.job("Clips/b.mp4")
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
    with monkeypatch.context() as m:
        _refuse(m, lambda q: True)
        rows, d = _taken(tmp_path)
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
    assert src.index("_youtube_setting(") < src.index("youtube_client_id") < src.index("youtube.hold()") < src.index("youtube.start()")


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
        assert not d.up.clear() and "unbekannt" in d.up.diag_line() and open(first.store, "rb").read() == before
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
    assert d.up.clear() and d.stored() == [] and _kept(d.store)["quota"]["uploads"] == 2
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
