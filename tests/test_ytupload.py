"""1.10 (user: "ich zahle für YouTube … Clips immer hochladen, bestimmte Videos per Rechtsklick"): the YouTube upload –
OAuth with PKCE and client secret, the quota day, the queue, the resumable protocol and the thread, all against a
fake Google on 127.0.0.1 (the real one needs the user's own client)."""
import json
import os
import queue
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataclasses import asdict

from fogscout import spotify, ytupload as yt  # noqa: E402

CID = "123456789012-abcdefghijklmnop.apps.googleusercontent.com"
SECRET = "GOCSPX-secret"


class FakeGoogle(threading.Thread):
    """oauth2.googleapis.com + www.googleapis.com on one local port: /token (code / refresh grants with PKCE and the
    client secret), the resumable videos.insert and its session PUTs. ``mode``: ok | quota | 401-once | 401-always | gone."""

    def __init__(self):
        super().__init__(daemon=True)
        outer = self
        self.tokens, self.grants, self.sessions = [], [], {}
        self.inserts = 0
        self.mode = "ok"
        self.scope = yt.SCOPE             # what the token answers say the login grants (1.11)
        self.playlists = [("PL1", "Clips"), ("PL2", "Runden")]
        self.playlist_items = []          # (playlist id, video id) added
        self.pl_fail_once = False         # the next playlistItems.insert answers 500
        self.verifier_for = {}            # code -> expected code_verifier
        self.dead_refresh = set()

        class H(BaseHTTPRequestHandler):
            def log_message(self, *_a):
                pass

            def _json(self, status, d, headers=()):
                body = json.dumps(d).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                for k, v in headers:
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)

            def _api_error(self, status, reason, message="nope"):
                return self._json(status, {"error": {"code": status, "message": message,
                                                     "errors": [{"reason": reason, "message": message}]}})

            def _authed(self):
                return self.headers.get("Authorization", "") == "Bearer " + (outer.tokens[-1] if outer.tokens else "?")

            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(n)
                if self.path == "/token":
                    form = {k: v[0] for k, v in urllib.parse.parse_qs(raw.decode()).items()}
                    outer.grants.append((form.get("grant_type"), form))
                    if form.get("client_id") != CID or form.get("client_secret") != SECRET:
                        return self._json(401, {"error": "invalid_client", "error_description": "Unauthorized"})
                    if form.get("grant_type") == "authorization_code":
                        want = outer.verifier_for.get(form.get("code"))
                        if want is None or want != form.get("code_verifier") or not str(form.get("redirect_uri", "")).startswith("http://127.0.0.1:"):
                            return self._json(400, {"error": "invalid_grant", "error_description": "Bad Request"})
                        refresh = f"ref{len(outer.grants)}"
                    elif form.get("grant_type") == "refresh_token":
                        if form.get("refresh_token") in outer.dead_refresh or not form.get("refresh_token"):
                            return self._json(400, {"error": "invalid_grant", "error_description": "Token has been expired or revoked."})
                        refresh = None                           # Google hands out none here
                    else:
                        return self._json(400, {"error": "unsupported_grant_type"})
                    access = f"acc{len(outer.tokens) + 1}"
                    outer.tokens.append(access)
                    d = {"access_token": access, "token_type": "Bearer", "expires_in": 3599, "scope": outer.scope}
                    if refresh:
                        d["refresh_token"] = refresh
                    return self._json(200, d)
                if self.path.startswith("/upload/youtube/v3/videos"):
                    if not self._authed():
                        return self._api_error(401, "authError", "Invalid Credentials")
                    outer.inserts += 1
                    if outer.mode == "channel":              # as Google documents it: 400, the channel's own daily limit
                        return self._api_error(400, "uploadLimitExceeded", "The user has exceeded the number of videos they may upload.")
                    if outer.mode == "minute":
                        return self._api_error(403, "rateLimitExceeded", "The request rate limit has been exceeded.")
                    if outer.mode == "quota":
                        return self._api_error(403, "quotaExceeded", "The request cannot be completed because you have exceeded your quota.")
                    sid = f"s{outer.inserts}"
                    outer.sessions[sid] = {"meta": json.loads(raw.decode()), "size": int(self.headers.get("X-Upload-Content-Length", 0)),
                                           "data": bytearray(), "done": ""}
                    self.send_response(200)
                    self.send_header("Location", f"{outer.base}/upload/session/{sid}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return None
                if self.path.startswith("/youtube/v3/playlistItems"):
                    if not self._authed():
                        return self._api_error(401, "authError", "Invalid Credentials")
                    if yt.SCOPE_MANAGE not in outer.scope:
                        return self._api_error(403, "insufficientPermissions", "Insufficient Permission")
                    if outer.mode == "pl-quota":
                        return self._api_error(403, "quotaExceeded", "The request cannot be completed because you have exceeded your quota.")
                    if outer.pl_fail_once:
                        outer.pl_fail_once = False
                        return self._api_error(500, "backendError", "Backend Error")
                    snippet = json.loads(raw.decode())["snippet"]
                    if snippet["playlistId"] not in {pid for pid, _t in outer.playlists}:
                        return self._api_error(404, "playlistNotFound", "Playlist not found.")
                    outer.playlist_items.append((snippet["playlistId"], snippet["resourceId"]["videoId"]))
                    return self._json(200, {"id": f"pli{len(outer.playlist_items)}", "kind": "youtube#playlistItem"})
                return self._api_error(404, "notFound")

            def do_GET(self):
                if self.path.startswith("/youtube/v3/playlists"):
                    if not self._authed():
                        return self._api_error(401, "authError", "Invalid Credentials")
                    if yt.SCOPE_MANAGE not in outer.scope:
                        return self._api_error(403, "insufficientPermissions", "Insufficient Permission")
                    q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(self.path).query))
                    assert q.get("mine") == "true" and q.get("part") == "snippet"
                    return self._json(200, {"items": [{"id": pid, "snippet": {"title": t}} for pid, t in outer.playlists]})
                return self._api_error(404, "notFound")

            def do_PUT(self):
                n = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(n)
                m = re.match(r"^/upload/session/(\w+)$", self.path)
                sess = outer.sessions.get(m.group(1)) if m else None
                outer.puts = getattr(outer, "puts", 0) + 1
                if outer.mode in ("401-once", "401-always"):
                    outer.mode = "ok" if outer.mode == "401-once" else outer.mode
                    return self._api_error(401, "authError", "Invalid Credentials")
                if sess is None or outer.mode == "gone":
                    return self._api_error(404, "notFound", "Not Found")
                rng = self.headers.get("Content-Range", "")
                total = sess["size"]
                if rng.startswith("bytes */"):
                    pass                                         # a query: answer the state below
                else:
                    a, b = re.match(r"^bytes (\d+)-(\d+)/\d+$", rng).groups()
                    time.sleep(getattr(outer, "chunk_delay", 0.0))   # 1.11.2: a slow line, when a test needs one
                    if int(a) == len(sess["data"]):
                        sess["data"] += raw
                if len(sess["data"]) >= total and total:
                    sess["done"] = sess["done"] or f"vid{m.group(1)}"
                    return self._json(200, {"id": sess["done"], "kind": "youtube#video"})
                headers = [("Range", f"bytes=0-{len(sess['data']) - 1}")] if sess["data"] else []
                self.send_response(308)
                for k, v in headers:
                    self.send_header(k, v)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return None

        self.srv = HTTPServer(("127.0.0.1", 0), H)
        self.srv.timeout = 0.2
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"
        self.stop_flag = False

    def run(self):
        while not self.stop_flag:
            self.srv.handle_request()

    def stop(self):
        self.stop_flag = True
        self.srv.server_close()


@pytest.fixture
def fake(monkeypatch):
    f = FakeGoogle()
    f.start()
    monkeypatch.setitem(yt.ENDPOINTS, "auth", f.base + "/auth")
    monkeypatch.setitem(yt.ENDPOINTS, "token", f.base + "/token")
    monkeypatch.setitem(yt.ENDPOINTS, "upload", f.base + "/upload/youtube/v3/videos")
    monkeypatch.setitem(yt.ENDPOINTS, "playlists", f.base + "/youtube/v3/playlists")
    monkeypatch.setitem(yt.ENDPOINTS, "items", f.base + "/youtube/v3/playlistItems")
    monkeypatch.setattr(yt, "OPENER", urllib.request.build_opener(urllib.request.ProxyHandler({})))
    monkeypatch.setattr(yt, "CHUNK", 256 * 1024)
    monkeypatch.setattr(yt, "RETRY_S", 0.3)
    yield f
    f.stop()


def _wait(cond, timeout=6.0):
    end = time.time() + timeout
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.02)
    return cond()


def _video(folder, rel, size):
    path = os.path.join(folder, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = bytes(range(256)) * (size // 256) + b"x" * (size % 256)
    with open(path, "wb") as fh:
        fh.write(data)
    return path, data


# ------------------------------------------------------------------ pure parts
def test_the_client_file_google_offers_is_read(tmp_path):
    """1.10.1: client_secret_….json from the Cloud console – id and secret out of "installed"; a web client, junk and
    missing fields are refused with a reason; the file is left in place."""
    good = tmp_path / "client_secret_1234567890-abc.apps.googleusercontent.com.json"
    good.write_text(json.dumps({"installed": {"client_id": "1234567890-abc.apps.googleusercontent.com",
                                              "project_id": "x", "client_secret": "GOCSPX-s3cret",
                                              "redirect_uris": ["http://localhost"]}}), encoding="utf-8")
    assert yt.read_client_file(str(good)) == ("1234567890-abc.apps.googleusercontent.com", "GOCSPX-s3cret")
    assert good.exists()
    bom = tmp_path / "bom.json"                                     # Notepad saves JSON with a BOM
    bom.write_bytes(b"\xef\xbb\xbf" + good.read_bytes())
    assert yt.read_client_file(str(bom))[1] == "GOCSPX-s3cret"
    bad = {"web.json": json.dumps({"web": {"client_id": "1234567890-abc.apps.googleusercontent.com", "client_secret": "s"}}),
           "junk.json": "{not json", "list.json": "[1, 2]", "other.json": json.dumps({"foo": 1}),
           "noid.json": json.dumps({"installed": {"client_id": "abc", "client_secret": "s"}}),
           "nosecret.json": json.dumps({"installed": {"client_id": "1234567890-abc.apps.googleusercontent.com"}})}
    reasons = {}
    for name, text in bad.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
        with pytest.raises(ValueError) as err:
            yt.read_client_file(str(tmp_path / name))
        reasons[name] = str(err.value)
    assert "Desktop-App" in reasons["web.json"] and "JSON" in reasons["junk.json"] and "installed" in reasons["other.json"]
    assert "Client-ID" in reasons["noid.json"] and "Client-Secret" in reasons["nosecret.json"]
    assert "JSON-Objekt" in reasons["list.json"]
    big = tmp_path / "big.json"
    big.write_bytes(b" " * (yt.CLIENT_FILE_MAX + 1))
    with pytest.raises(ValueError, match="gross"):
        yt.read_client_file(str(big))
    with pytest.raises(ValueError, match="nicht lesbar"):
        yt.read_client_file(str(tmp_path / "missing.json"))


def test_auth_url_tokens_and_the_secret(fake):
    url = yt.auth_url(CID, "st", "chal", "http://127.0.0.1:5/callback")
    q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
    assert q["response_type"] == "code" and q["code_challenge_method"] == "S256" and q["scope"] == yt.SCOPE
    assert q["access_type"] == "offline" and q["prompt"] == "consent" and q["redirect_uri"] == "http://127.0.0.1:5/callback"
    wide = yt.auth_url(CID, "st", "chal", "http://127.0.0.1:5/callback", manage=True)          # 1.11: playlists
    assert dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(wide).query))["scope"] == f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    assert yt.valid_client_id(CID) and not yt.valid_client_id("abc") and not yt.valid_client_id("")
    fake.verifier_for["code-1"] = "verifier-1"
    tok = yt.exchange_code(CID, SECRET, "code-1", "verifier-1", "http://127.0.0.1:5/callback")
    assert tok.access == "acc1" and tok.refresh == "ref1" and tok.expires_at > time.time() + 3000
    assert tok.scopes == (yt.SCOPE,)                                            # what Google granted
    tok2 = yt.refresh(CID, SECRET, "ref1")
    assert tok2.access == "acc2" and tok2.refresh == "ref1"                     # Google gives no new refresh token
    with pytest.raises(yt.YouTubeError) as e:
        yt.refresh(CID, "wrong", "ref1")
    assert e.value.kind == "auth"                                              # a wrong secret: no "expired"
    fake.dead_refresh.add("ref-dead")
    with pytest.raises(yt.YouTubeError) as e:
        yt.refresh(CID, SECRET, "ref-dead")
    assert e.value.kind == "auth" and "revoked" in str(e.value)


def test_the_quota_day_turns_at_pacific_midnight_and_counts_uploads():
    t = time.mktime(time.strptime("2026-10-23 07:59:00 UTC", "%Y-%m-%d %H:%M:%S %Z")) if False else None
    base = 1792000800.0                                                        # 2026-10-23 ~ 08:00 UTC? computed below
    import calendar
    # 1.11.2: 23 October is US daylight time – Pacific midnight is 07:00 UTC there, 08:00 UTC in standard time
    before = calendar.timegm((2026, 10, 23, 6, 59, 0, 0, 0, 0))
    after = calendar.timegm((2026, 10, 23, 7, 1, 0, 0, 0, 0))
    assert yt.quota_day(before) == "2026-10-22" and yt.quota_day(after) == "2026-10-23"
    assert yt.next_reset(before) == calendar.timegm((2026, 10, 23, 7, 0, 0, 0, 0, 0))
    assert yt.next_reset(after) == calendar.timegm((2026, 10, 24, 7, 0, 0, 0, 0, 0))
    winter = calendar.timegm((2026, 12, 1, 7, 30, 0, 0, 0, 0))
    assert yt.quota_day(winter) == "2026-11-30" and yt.next_reset(winter) == calendar.timegm((2026, 12, 1, 8, 0, 0, 0, 0, 0))
    g = calendar.timegm
    assert yt.reset_hour_utc(g((2026, 3, 8, 9, 59, 0, 0, 0, 0))) == 8 and yt.reset_hour_utc(g((2026, 3, 8, 10, 0, 0, 0, 0, 0))) == 7
    assert yt.reset_hour_utc(g((2026, 11, 1, 8, 59, 0, 0, 0, 0))) == 7 and yt.reset_hour_utc(g((2026, 11, 1, 9, 0, 0, 0, 0, 0))) == 8
    assert yt.next_reset(g((2026, 10, 31, 12, 0, 0, 0, 0, 0))) == g((2026, 11, 1, 7, 0, 0, 0, 0, 0))    # last PDT midnight
    assert yt.next_reset(g((2026, 11, 1, 12, 0, 0, 0, 0, 0))) == g((2026, 11, 2, 8, 0, 0, 0, 0, 0))     # first PST midnight
    assert yt.next_reset(g((2026, 3, 7, 12, 0, 0, 0, 0, 0))) == g((2026, 3, 8, 8, 0, 0, 0, 0, 0))
    q = yt.Quota()
    assert (yt.UPLOADS_DAY, yt.QUOTA_DAY, yt.PLAYLIST_COST) == (100, 10000, 50)     # Google's numbers, read 26.12.2026
    for _i in range(100):                                                        # all with a playlist: units are left
        assert q.allows(after, 1, yt.PLAYLIST_COST)
        q.spend(after)
        q.spend(after, 0, yt.PLAYLIST_COST)
    assert not q.allows(after) and (q.uploads, q.used) == (100, 5000)
    assert q.allows(after, 0, yt.PLAYLIST_COST, sending=False) and q.allows(after, 0)      # an open session goes on
    assert q.allows(after + 86400) and (q.day, q.uploads, q.used) == ("2026-10-24", 0, 0)   # the next day: fresh
    q.used = yt.QUOTA_DAY - 49
    assert q.allows(after + 86400) and not q.allows(after + 86400, 1, yt.PLAYLIST_COST)
    assert base and t is None


def test_googles_refusals_end_the_day_for_what_was_asked():
    now = 1.8e9
    for what in ("quota", "channel"):
        q = yt.Quota()
        q.refuse(now, what)
        for kept in (q, yt.Quota.from_dict(json.loads(json.dumps(asdict(q))))):
            assert not kept.allows(now) and not kept.allows(now, 0)                 # not even the chunks
            assert kept.allows(now, 0, yt.PLAYLIST_COST, sending=False)             # the video that is up: its playlist
            assert kept.allows(now + 86400) and kept.refused == ""
    q = yt.Quota()
    q.refuse(now, "units")
    q = yt.Quota.from_dict(asdict(q))
    assert q.allows(now) and not q.allows(now, 0, yt.PLAYLIST_COST, sending=False) and q.allows(now + 86400, 1, 50)


@pytest.mark.parametrize("old,uploads,units,refused", [
    ({"day": "D", "used": 0}, 0, 0, ""),
    ({"day": "D", "used": "3200", "refused": False}, 2, 0, ""),
    ({"day": "D", "used": 9900, "refused": False}, 6, 300, ""),                      # six with their playlist step
    ({"day": "D", "used": 1651, "refused": False}, 1, 51, ""),
    ({"day": "D", "used": 10000, "refused": True}, 0, 0, "quota"),                   # Google's own no still holds today
    ({"used": -5}, 0, 0, ""),
    ("junk", 0, 0, ""), ({"used": float("inf")}, 0, 0, ""), ({"used": 1, "uploads": []}, 0, 1, ""),
    ({"used": 1, "uploads": 3, "refused": ["x"]}, 3, 1, ""),
])
def test_the_count_stored_by_older_versions_is_taken_over(old, uploads, units, refused):
    """FSC-0020: until then an upload counted 1 600 units in the one pool."""
    day = yt.quota_day(1.8e9)
    if isinstance(old, dict) and old.get("day"):
        old = {**old, "day": day}
    q = yt.Quota.from_dict(old)
    assert (q.uploads, q.used, q.refused) == (uploads, units, refused)
    if q.day:
        assert q.allows(1.8e9) is (not refused) and q.allows(1.8e9 + 86400)
        assert yt.Quota.from_dict(asdict(q)) == yt.Quota.from_dict(asdict(yt.Quota.from_dict(asdict(q))))


def test_jobs_titles_and_metadata():
    j = yt.Job.from_dict({"rel": "Clips/a.mp4", "kind": "clip", "title": "T", "unknown": 1})
    assert j.rel == "Clips/a.mp4" and j.kind == "clip" and j.title == "T" and j.session == ""
    assert yt.Job.from_dict({"kind": "clip"}) is None and yt.Job.from_dict("x") is None
    t = time.mktime((2026, 10, 17, 21, 40, 0, 0, 0, -1))
    title, text = yt.describe("clip", "Coal Tower", "Nurse", t, 30)
    assert title == "Clip: Coal Tower – Nurse · 17.10.2026 21:40"
    assert "Dead by Daylight – Coal Tower" in text and "Nurse" in text and "00:30" in text and "Fog Scout" in text
    title, _text = yt.describe("round", "", "", t)
    assert title == "Dead by Daylight · 17.10.2026 21:40"
    assert len(yt.describe("round", "x" * 200, "", t)[0]) <= 100
    meta = yt.metadata(yt.Job(rel="Clips/a.mp4", title="T", description="D"), "unlisted")
    assert meta["snippet"]["title"] == "T" and meta["snippet"]["categoryId"] == "20"
    assert meta["status"] == {"privacyStatus": "unlisted", "selfDeclaredMadeForKids": False}
    assert yt.metadata(yt.Job(rel="x.mkv"), "nonsense")["status"]["privacyStatus"] == "private"
    assert yt.metadata(yt.Job(rel="x.mkv"), "private")["snippet"]["title"] == "x.mkv"
    assert yt.video_url("abc") == "https://youtu.be/abc"


def test_a_queued_name_never_reaches_outside_the_recordings_folder(fake, tmp_path):
    """1.38.20 (audit SEC-6): ``rel`` comes from settings.json (youtube_queue), which the user – or anything running
    as the user – can edit; "../x" or an absolute path was joined as it was and would have read and uploaded any file.
    Loading drops such a job, and the tick itself resolves the name only inside the folder."""
    for bad in ("../a.mp4", "/etc/passwd", "C:/Users/x/a.mp4", "a/b/c.mp4", "Clips/../a.mp4", "a\x00.mp4"):
        assert yt.Job.from_dict({"rel": bad, "kind": "clip"}) is None, bad
    assert yt.Job.from_dict({"rel": "Clips/a.mp4"}).rel == "Clips/a.mp4"
    folder = os.path.join(str(tmp_path), "rec")
    os.makedirs(folder)
    _video(str(tmp_path), "outside.mp4", 1024)              # exists – one level above the recordings folder
    events = []
    up = _uploader(events)
    try:
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-ok"), [], {})
        up.set_folder(folder)
        up.add(yt.Job(rel="../outside.mp4", kind="clip", title="T"))      # straight into the queue, past from_dict
        assert _wait(lambda: any(k == "failed" for k, _d in events))
        failed = next(d for k, d in events if k == "failed")
        assert failed["rel"] == "../outside.mp4" and "nicht gefunden" in failed["why"] and not up.jobs
        assert not fake.sessions                             # no upload was ever opened
    finally:
        up.quit()
        up.join(timeout=3)


def test_the_resumable_protocol_in_chunks_and_the_resume_point(fake, tmp_path):
    path, data = _video(str(tmp_path), "Clips/a.mp4", 600 * 1024)
    tok = yt.refresh(CID, SECRET, "ref-x")
    session = yt.start_upload(tok.access, len(data), yt.metadata(yt.Job(rel="Clips/a.mp4", title="T"), "private"))
    assert session.startswith(fake.base + "/upload/session/") and fake.inserts == 1
    how, at = yt.send_chunk(tok.access, session, path, 0, len(data))
    assert (how, at) == ("more", 256 * 1024)
    assert yt.resume_point(tok.access, session, len(data)) == ("more", 256 * 1024)
    how, at = yt.send_chunk(tok.access, session, path, at, len(data))
    assert (how, at) == ("more", 512 * 1024)
    how, vid = yt.send_chunk(tok.access, session, path, at, len(data))
    assert how == "done" and vid == "vids1"
    assert bytes(fake.sessions["s1"]["data"]) == data
    assert yt.resume_point(tok.access, session, len(data)) == ("done", "vids1")
    assert yt.resume_point(tok.access, fake.base + "/upload/session/nope", 10) == ("gone", 0)
    fake.mode = "quota"
    with pytest.raises(yt.YouTubeError) as e:
        yt.start_upload(tok.access, 10, {})
    assert e.value.kind == "quota" and e.value.reason == "quotaExceeded"


# ------------------------------------------------------------------ the thread
def _uploader(events, opener=None):
    up = yt.Uploader(lambda kind, data: events.append((kind, data)), opener=opener or (lambda url: False))
    up.start()
    return up


def test_the_thread_uploads_a_queued_clip_and_tells_the_app(fake, tmp_path):
    folder = str(tmp_path)
    path, data = _video(folder, "Clips/a.mp4", 300 * 1024)
    events = []
    up = _uploader(events)
    try:
        up.configure(True, CID, SECRET, "unlisted", spotify.protect("ref-stored"), [], {})
        up.set_folder(folder)
        assert _wait(lambda: up.state == "linked")
        up.add(yt.Job(rel="Clips/a.mp4", kind="clip", title="Clip: Coal Tower", description="D"))
        assert _wait(lambda: any(k == "done" for k, _d in events))
        done = next(d for k, d in events if k == "done")
        assert done == {"rel": "Clips/a.mp4", "kind": "clip", "id": "vids1", "url": "https://youtu.be/vids1"}
        meta = fake.sessions["s1"]["meta"]
        assert meta["snippet"]["title"] == "Clip: Coal Tower" and meta["status"]["privacyStatus"] == "unlisted"
        assert bytes(fake.sessions["s1"]["data"]) == data and os.path.exists(path)      # the local file stays
        quotas = [d for k, d in events if k == "quota"]
        assert quotas and (quotas[-1]["uploads"], quotas[-1]["used"]) == (1, 0)
        queues = [d for k, d in events if k == "queue"]
        assert queues[0][0]["rel"] == "Clips/a.mp4" and queues[-1] == []                 # kept while pending, then gone
        assert any(k == "progress" for k, _d in events) and up.uploaded == 1
        assert fake.grants[0][0] == "refresh_token" and fake.grants[0][1]["refresh_token"] == "ref-stored"
        assert "hochgeladen" in up.status and "Warteschlange=0" in up.diag_line()
    finally:
        up.quit()
        up.join(timeout=3)


def test_a_401_that_stays_after_a_fresh_token_waits_like_a_network_error(fake, tmp_path):
    """1.46.4: a session the new token is not allowed to use (another account's, from the queue) answered 401 on
    every PUT – refreshed and asked again twice a second, without end. Now one refresh, then the RETRY_S pause of a
    network error, and after MAX_ATTEMPTS the job is given up – without a new session (each costs quota)."""
    folder = str(tmp_path)
    _video(folder, "Clips/a.mp4", 300 * 1024)
    events = []
    up = _uploader(events)
    try:
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {})
        up.set_folder(folder)
        assert _wait(lambda: up.state == "linked")
        fake.mode = "401-always"
        up.add(yt.Job(rel="Clips/a.mp4", kind="clip", title="T"))
        assert _wait(lambda: up.jobs and up.jobs[0].attempts == 1)
        assert "neuer Versuch" in up.status
        assert _wait(lambda: any(k == "failed" for k, _d in events), timeout=12)      # given up, not looped
        assert not up.jobs and fake.puts <= 2 * yt.MAX_ATTEMPTS and fake.inserts == 1
        puts = fake.puts
        time.sleep(0.8)
        assert fake.puts == puts
    finally:
        up.quit()
        up.join(timeout=3)


def test_an_upload_in_progress_does_not_wait_between_ticks(fake, tmp_path, monkeypatch):
    """1.11.2 (user: "Optimierungen für die YT-Funktion?"): after every TICK_BUDGET_S of sending, run() waited in
    cmds.get(timeout=0.5) although no command was due – a fifth of the upload time idle. Mid-upload the wait is 0
    now; once the queue is empty the thread sleeps 0.5 s again. Driven in this thread with a queue that records
    the waits and ends the loop when the upload is through."""
    monkeypatch.setattr(yt, "CHUNK", 64 * 1024)
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)                 # one chunk per tick
    folder = str(tmp_path)
    _path, data = _video(folder, "Clips/b.mp4", 8 * 64 * 1024)    # eight chunks
    events, waits = [], []
    up = yt.Uploader(lambda kind, d: events.append((kind, d)), opener=lambda url: False)    # not started

    class Recording(queue.Queue):
        def get(self, block=True, timeout=None):
            waits.append(timeout)
            if not self.empty():
                return super().get(block=False)
            if not up.jobs and up.uploaded:
                return ("quit", None)
            raise queue.Empty
    up.cmds = Recording()
    up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {})
    up.set_folder(folder)
    up.add(yt.Job(rel="Clips/b.mp4", kind="clip", title="B"))
    up.run()
    assert bytes(fake.sessions["s1"]["data"]) == data and up.uploaded == 1
    assert waits[:3] == [0.5, 0.5, 0.5]                           # the three commands
    assert waits.count(0.0) == 7                                  # between the eight chunks: no waiting
    assert waits[-1] == 0.5                                       # queue empty: back to sleeping


def test_a_round_pauses_the_upload_and_a_restart_resumes_the_session(fake, tmp_path, monkeypatch):
    monkeypatch.setattr(yt, "CHUNK", 64 * 1024)
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)                 # one chunk per tick: the pause lands between chunks
    fake.chunk_delay = 0.1          # 1.11.2: the ticks no longer wait between chunks – a slow fake keeps the pause mid-upload
    folder = str(tmp_path)
    _path, data = _video(folder, "r.mkv", 640 * 1024)
    events = []
    up = _uploader(events)
    try:
        up.set_paused(True)
        up.configure(False, CID, SECRET, "private", spotify.protect("ref-stored"), [], {})
        up.set_folder(folder)
        up.add(yt.Job(rel="r.mkv", kind="round", title="R"))
        assert _wait(lambda: "Runde" in up.status)                 # queued, but a round runs: nothing is sent
        time.sleep(0.6)
        assert fake.inserts == 0
        up.set_paused(False)
        assert _wait(lambda: any(k == "progress" for k, _d in events))
        up.set_paused(True)
        time.sleep(0.8)
        sent = len(fake.sessions["s1"]["data"])
        assert 0 < sent < len(data)
        time.sleep(0.8)
        assert len(fake.sessions["s1"]["data"]) == sent             # paused: no more bytes
        queued = [d for k, d in events if k == "queue"][-1]
        assert queued[0]["session"].startswith(fake.base) and queued[0]["size"] == len(data)
    finally:
        up.quit()
        up.join(timeout=3)
    # the program is restarted with the queue from the settings: the session is asked where it got, not opened anew
    events2 = []
    up2 = _uploader(events2)
    try:
        up2.configure(False, CID, SECRET, "private", spotify.protect("ref-stored"), queued, {"day": "x", "used": 1600})
        up2.set_folder(folder)
        assert _wait(lambda: any(k == "done" for k, _d in events2))
        assert fake.inserts == 1 and bytes(fake.sessions["s1"]["data"]) == data
        assert not any(k == "quota" for k, _d in events2)           # nothing counted twice
    finally:
        up2.quit()
        up2.join(timeout=3)


def test_an_exhausted_quota_waits_for_the_next_day_and_a_dead_session_starts_over(fake, tmp_path):
    folder = str(tmp_path)
    _video(folder, "Clips/a.mp4", 100 * 1024)
    events = []
    up = _uploader(events)
    try:
        fake.mode = "quota"
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {})
        up.set_folder(folder)
        up.add(yt.Job(rel="Clips/a.mp4", title="T"))
        assert _wait(lambda: "Tageskontingent" in up.status)
        assert up.quota.refused == "quota" and up.jobs and fake.inserts == 1
        assert [d for k, d in events if k == "quota"][-1]["refused"] == "quota"
        fake.mode = "ok"
        time.sleep(0.5)
        assert fake.inserts == 1                                    # still waiting for the day to turn
        up.quota = yt.Quota()                                       # the day turned
        assert _wait(lambda: any(k == "done" for k, _d in events))
        # a session Google forgot: a new one is opened
        _video(folder, "Clips/b.mp4", 100 * 1024)
        up.add(yt.Job(rel="Clips/b.mp4", title="B", session=fake.base + "/upload/session/old", size=100 * 1024))
        assert _wait(lambda: sum(1 for k, d in events if k == "done") == 2)
        assert fake.inserts == 3
    finally:
        up.quit()
        up.join(timeout=3)


def test_the_channels_own_limit_waits_for_the_next_day_and_drops_no_video(fake, tmp_path):
    """FSC-0020: uploadLimitExceeded took one video after the other out of the queue."""
    folder = str(tmp_path)
    for name in ("a", "b"):
        _video(folder, f"Clips/{name}.mp4", 100 * 1024)
    events = []
    up = _uploader(events)
    try:
        fake.mode = "channel"
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {})
        up.set_folder(folder)
        up.add(yt.Job(rel="Clips/a.mp4", title="A"))
        up.add(yt.Job(rel="Clips/b.mp4", title="B"))
        assert _wait(lambda: "dein Kanal hat sein Tageslimit" in up.status and len(up.jobs) == 2)
        time.sleep(0.7)
        assert fake.inserts == 1 and [j.rel for j in up.jobs] == ["Clips/a.mp4", "Clips/b.mp4"]
        assert not any(k == "failed" for k, _d in events)
        kept = [d for k, d in events if k == "quota"][-1]
        assert kept["refused"] == "channel" and not yt.Quota.from_dict(kept).allows(time.time())       # after a restart too
        fake.mode = "ok"
        up.quota.day = "2026-01-01"                                 # the day turned
        assert _wait(lambda: sum(1 for k, _d in events if k == "done") == 2)
        assert fake.inserts == 3 and up.jobs == []
    finally:
        up.quit()
        up.join(timeout=3)


def test_too_many_requests_a_minute_drop_no_video(fake, tmp_path):
    folder = str(tmp_path)
    _video(folder, "Clips/a.mp4", 1024)
    events = []
    up = _uploader(events)
    try:
        fake.mode = "minute"
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {})
        up.set_folder(folder)
        up.add(yt.Job(rel="Clips/a.mp4", title="A"))
        assert _wait(lambda: "neuer Versuch in" in up.status)
        assert len(up.jobs) == 1 and up.quota.refused == "" and not any(k == "failed" for k, _d in events)
    finally:
        up.quit()
        up.join(timeout=3)


def test_units_used_up_hold_only_the_playlist_step(fake, tmp_path):
    """The video is up: only its playlist waits, it is never sent twice, and uploads are not marked as used up."""
    folder = str(tmp_path)
    _video(folder, "Clips/a.mp4", 1024)
    fake.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    events = []
    up = _uploader(events)
    try:
        fake.mode = "pl-quota"
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {}, manage=True,
                     playlists={"clip": "PL1"})
        up.set_folder(folder)
        up.add(yt.Job(rel="Clips/a.mp4", kind="clip", title="A"))
        assert _wait(lambda: "Tageskontingent" in up.status)
        assert up.quota.units_refused and up.quota.refused == "" and up.jobs[0].video == "vids1"
        fake.mode = "ok"
        up.quota.day = "2026-01-01"
        assert _wait(lambda: up.jobs == [])
        assert fake.playlist_items == [("PL1", "vids1")] and fake.inserts == 1
    finally:
        up.quit()
        up.join(timeout=3)


def test_a_dead_refresh_token_and_a_missing_file_are_reported(fake, tmp_path):
    folder = str(tmp_path)
    path, _data = _video(folder, "Clips/a.mp4", 1024)
    events = []
    up = _uploader(events)
    try:
        fake.dead_refresh.add("ref-dead")
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-dead"), [], {})
        up.set_folder(folder)
        up.add(yt.Job(rel="Clips/a.mp4", title="T"))
        assert _wait(lambda: up.state == "login_needed" and ("token", "") in events)
        assert "abgelaufen" in up.status and not up.linked and up.jobs      # the job waits for the new login
        # the login is back; the file is gone meanwhile: given up for good
        os.remove(path)
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-ok"), [], {})
        assert _wait(lambda: any(k == "failed" for k, _d in events))
        failed = next(d for k, d in events if k == "failed")
        assert failed["rel"] == "Clips/a.mp4" and "nicht gefunden" in failed["why"] and not up.jobs
        # without a client id nothing runs
        up.configure(True, "", "", "private", "", [], {})
        assert _wait(lambda: up.state == "no_id")
    finally:
        up.quit()
        up.join(timeout=3)


def test_playlists_take_the_uploaded_videos_only_with_the_wider_scope(fake, tmp_path):
    """1.11: with the box, the login grants SCOPE_MANAGE: the channel's playlists are listed, each upload lands in the
    playlist of its kind (a failed insert is tried again without a second upload), the quota counts both. An old
    login without the scope still uploads, says what is missing and asks to reconnect."""
    folder = str(tmp_path)
    _video(folder, "Clips/a.mp4", 300 * 1024)
    _video(folder, "r.mkv", 300 * 1024)
    fake.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    events = []
    up = _uploader(events)
    try:
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {}, manage=True,
                     playlists={"clip": "PL1", "round": "PL2"})
        up.set_folder(folder)
        up.list_playlists()
        assert _wait(lambda: any(k == "playlists" for k, _d in events))
        listed = next(d for k, d in events if k == "playlists")
        assert listed["ok"] and listed["items"] == [["PL1", "Clips"], ["PL2", "Runden"]]
        fake.pl_fail_once = True                                   # the first insert fails: no second upload
        up.add(yt.Job(rel="Clips/a.mp4", kind="clip", title="C", description="D"))
        up.add(yt.Job(rel="r.mkv", kind="round", title="R", description="D"))
        assert _wait(lambda: sum(1 for k, d in events if k == "playlist" and d["ok"]) == 2, 12)
        assert fake.playlist_items == [("PL1", "vids1"), ("PL2", "vids2")] and fake.inserts == 2
        assert [d["rel"] for k, d in events if k == "done"] == ["Clips/a.mp4", "r.mkv"]
        assert _wait(lambda: up.jobs == [])
        quotas = [d for k, d in events if k == "quota"]
        assert (quotas[-1]["uploads"], quotas[-1]["used"]) == (2, yt.LIST_COST + 2 * yt.PLAYLIST_COST)
        assert "Playlists=True" in up.diag_line()
        assert _wait(lambda: up.status == "YouTube: verbunden")                    # no reconnect hint
    finally:
        up.quit()
        up.join(timeout=3)
    # the old login (upload only): the status asks to reconnect, uploads go on, the playlist step says why not
    fake.scope = yt.SCOPE
    _video(folder, "Clips/b.mp4", 100 * 1024)
    events, urls = [], []
    up = _uploader(events, opener=urls.append)
    try:
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {}, manage=True,
                     playlists={"clip": "PL1"})
        up.set_folder(folder)
        assert _wait(lambda: up.state == "linked" and "neu" in up.status)
        up.add(yt.Job(rel="Clips/b.mp4", kind="clip", title="C", description="D"))
        assert _wait(lambda: any(k == "playlist" for k, _d in events))
        note = next(d for k, d in events if k == "playlist")
        assert not note["ok"] and "verbinden" in note["why"] and any(k == "done" for k, _d in events)
        assert len(fake.playlist_items) == 2 and _wait(lambda: up.jobs == [])
        up.list_playlists()
        assert _wait(lambda: any(k == "playlists" for k, _d in events))
        assert not next(d for k, d in events if k == "playlists")["ok"]
        up.login()                                                 # the new login asks for both scopes
        assert _wait(lambda: bool(urls))
        assert yt.SCOPE_MANAGE in dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(urls[0]).query))["scope"]
    finally:
        up.quit()
        up.join(timeout=3)


def test_the_browser_login_hands_a_refresh_token_to_the_app(fake):
    seen = {}

    def browser(url):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        seen.update(q)
        return True
    events = []
    up = _uploader(events, opener=browser)
    try:
        up.configure(True, CID, SECRET, "private", "", [], {})
        assert _wait(lambda: up.state == "login_needed")
        up.login()
        assert _wait(lambda: "state" in seen and up.state == "linking")
        redirect = seen["redirect_uri"]
        assert redirect.startswith("http://127.0.0.1:") and redirect.endswith("/callback")
        import base64, hashlib
        assert base64.urlsafe_b64encode(hashlib.sha256(up._verifier.encode()).digest()).rstrip(b"=").decode() \
            == seen["code_challenge"]
        fake.verifier_for["code-7"] = up._verifier
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"{redirect}?code=code-7&state={seen['state']}", timeout=3) as r:
            assert r.status == 200 and "YouTube" in r.read().decode()
        assert _wait(lambda: up.state == "linked" and up.linked)
        saved = [spotify.unprotect(d) for k, d in events if k == "token" and d]
        assert saved == ["ref1"]
        assert fake.grants[0][1]["client_secret"] == SECRET and fake.grants[0][1]["redirect_uri"] == redirect
        up.logout()
        assert _wait(lambda: not up.linked and ("token", "") in events)
    finally:
        up.quit()
        up.join(timeout=3)


def test_a_refused_code_exchange_asks_for_a_new_login_with_a_hint(fake):
    """1.55.4 (audit SEC-7): the browser came back, but Google refused the code exchange (wrong secret, stale code) –
    the YouTubeError ended in the generic error state. Now, as with Spotify: login needed, and what to check."""
    seen = {}

    def browser(url):
        seen.update(dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query)))
        return True
    events = []
    up = _uploader(events, opener=browser)
    try:
        up.configure(True, CID, SECRET, "private", "", [], {})
        assert _wait(lambda: up.state == "login_needed")
        up.login()
        assert _wait(lambda: "state" in seen and up.state == "linking")
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # no verifier known: invalid_grant
        with opener.open(f"{seen['redirect_uri']}?code=unknown&state={seen['state']}", timeout=3) as r:
            assert r.status == 200
        assert _wait(lambda: any(k == "status" and "Anmeldung fehlgeschlagen" in d[0] for k, d in events))
        assert up.state == "login_needed" and not up.linked
        text = next(d[0] for k, d in events if k == "status" and "Anmeldung fehlgeschlagen" in d[0])
        assert "Client-Secret" in text and "Fehler –" not in text and SECRET not in text
        assert not [d for k, d in events if k == "token" and d]                    # nothing stored
    finally:
        up.quit()
        up.join(timeout=3)


def test_a_new_login_without_the_windows_encryption_is_kept_in_memory_only(monkeypatch):
    """1.28 (audit F2): no DPAPI → no "token" event, the status says the connection lasts until quitting."""
    events = []
    up = yt.Uploader(lambda kind, d: events.append((kind, d)), opener=lambda url: False)    # not started
    monkeypatch.setattr(spotify, "CIPHER", None)
    up._keep_refresh("ref-new")
    assert not [e for e in events if e[0] == "token"]
    said = " ".join(str(d) for k, d in events if k == "status")
    assert "nur bis zum Beenden" in said and "ref-new" not in said
    monkeypatch.setattr(spotify, "CIPHER", __import__("conftest").fake_cipher)
    up._keep_refresh("ref-new")
    (_k, stored), = [e for e in events if e[0] == "token"]
    assert spotify.is_encrypted(stored) and spotify.unprotect(stored) == "ref-new"


def test_a_stored_session_is_used_only_on_googles_upload_host(fake, tmp_path):
    """1.38.57 (security review): the session URI from settings.json gets the Bearer token – only one on the host of
    ENDPOINTS["upload"] (in the program: https://www.googleapis.com) is kept; any other is dropped, never called."""
    good = fake.base + "/upload/session/s9"
    assert yt.valid_session(good)
    for bad in ("", None, 5, "https://evil.example/upload", fake.base.replace("127.0.0.1", "localhost") + "/x",
                fake.base.replace("http://", "http://user@") + "/x", fake.base.replace("http:", "ftp:") + "/x"):
        assert not yt.valid_session(bad), bad
        j = yt.Job.from_dict({"rel": "Clips/a.mp4", "session": bad, "size": 10})
        assert j is not None and j.session == ""
    assert yt.Job.from_dict({"rel": "Clips/a.mp4", "session": good}).session == good
    monkey = yt.ENDPOINTS.copy()
    try:                                               # the real endpoint: https://www.googleapis.com only
        yt.ENDPOINTS["upload"] = "https://www.googleapis.com/upload/youtube/v3/videos"
        assert yt.valid_session("https://www.googleapis.com/upload/youtube/v3/videos?upload_id=x")
        assert not yt.valid_session("http://www.googleapis.com/upload/youtube/v3/videos?upload_id=x")
        assert not yt.valid_session("https://www.googleapis.com.evil.example/upload")
        assert not yt.valid_session("https://www.googleapis.com:8443/upload")
    finally:
        yt.ENDPOINTS.update(monkey)
    # a job that reached the thread with a foreign session opens a new one on Google instead
    folder = str(tmp_path)
    path, data = _video(folder, "Clips/a.mp4", 100 * 1024)
    up = yt.Uploader(lambda *a: None)
    up.folder = folder                                 # 1.57.174: read only inside the recordings folder
    fake.tokens.append("access-ok")
    up._token = spotify.Token("access-ok", "", time.time() + 3600)
    up._work(yt.Job(rel="Clips/a.mp4", session="https://evil.example/s", size=len(data)), path, time.time())
    assert fake.inserts == 1


class _Body:
    def __init__(self, data, status=200):
        self.data, self.status, self.headers = data, status, {}

    def read(self, n=-1):
        return self.data if n < 0 else self.data[:n]

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_answers_are_read_only_up_to_a_limit_and_error_texts_are_clipped(monkeypatch):
    """1.38.57 (security review): an answer larger than MAX_BODY is a network error (never read whole into memory);
    a server's error text reaches log and status clipped and on one line."""
    class Opener:
        def __init__(self, body):
            self.body = body

        def open(self, req, timeout=None):
            return self.body
    monkeypatch.setattr(yt, "OPENER", Opener(_Body(b"x" * (yt.MAX_BODY + 1))))
    with pytest.raises(yt.YouTubeError) as e:
        yt._call("https://www.googleapis.com/x")
    assert e.value.kind == "net"
    monkeypatch.setattr(yt, "OPENER", Opener(_Body(b"{}")))
    assert yt._call("https://www.googleapis.com/x")[2] == b"{}"
    body = json.dumps({"error": {"message": "bad\n2026-01-01 ERROR forged line " + "y" * 500,
                                 "errors": [{"reason": "x\r\ny"}]}}).encode()
    err = yt._error(400, body)
    assert "\n" not in str(err) and len(str(err)) <= spotify.MAX_TEXT and err.reason == "x  y"
    err = yt._error(400, json.dumps({"error": "invalid_grant", "error_description": "a‮b\nc"}).encode())
    assert str(err) == "a b c" and err.kind == "auth"


def test_a_waiting_upload_is_taken_out_and_stays_out(tmp_path):
    """1.57.190 (review E-N2): a removed job is gone, also when a setting changes before the app stored the new queue."""
    up = yt.Uploader(lambda *a: None)
    job = {"rel": "Clips/a.mp4", "kind": "clip", "title": "t"}
    up.configure(True, CID, SECRET, "private", "", [job], {})
    up._command(*up.cmds.get_nowait())
    assert [j.rel for j in up.jobs] == ["Clips/a.mp4"]
    up.remove("Clips/a.mp4")
    up._command(*up.cmds.get_nowait())
    up.configure(True, CID, SECRET, "unlisted", "", [job], {})       # the settings still name it
    up._command(*up.cmds.get_nowait())
    assert up.jobs == [] and up.privacy == "unlisted"


def test_another_client_never_takes_the_old_clients_stored_token(fake, tmp_path):
    """CR-016 (code review): after a new client id/secret the old client's stored refresh token was loaded again at
    once (and the setting kept it) – the change of client was undone."""
    events = []
    up = _uploader(events)
    try:
        up.configure(True, CID, SECRET, "private", spotify.protect("ref-stored"), [], {})
        up.set_folder(str(tmp_path))
        assert _wait(lambda: up.state == "linked")
        grants = len(fake.grants)
        events.clear()
        up.configure(True, "other-" + CID, SECRET, "private", spotify.protect("ref-stored"), [], {})
        assert _wait(lambda: ("token", "") in events)
        assert _wait(lambda: up.state != "linked") and len(fake.grants) == grants
    finally:
        up.quit()
        up.join(timeout=3)
