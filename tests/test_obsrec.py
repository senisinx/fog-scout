"""Round recordings with OBS (1.4): the obs-websocket client against a fake server on 127.0.0.1, the recorder's
start/stop, file naming, the index and the room limit. No real OBS, nothing leaves the PC."""
import base64
import hashlib
import json
import os
import re
import shutil
import queue
import socket
import struct
import sys
import threading
import time
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import filekey, obsrec, recquality  # noqa: E402

ROOMY = SimpleNamespace(total=4 * 2 ** 40, used=2 ** 40, free=3 * 2 ** 40)


@pytest.fixture(autouse=True)
def _roomy_drive(monkeypatch):
    """1.12.7: the recorder measures the real drive (prune keeps RESERVE free, no round below MIN_FREE) – on a
    machine with less than 10 GiB free 15 tests failed although the code was right (measured with 9 GiB faked).
    The tests get a drive with room; the ones about space pass ``free=`` themselves."""
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: ROOMY)


# ------------------------------------------------------------------ a fake obs-websocket 5 server
ALL_TRACKS = {str(n): True for n in range(1, 7)}


class FakeObs(threading.Thread):
    """Enough of obs-websocket 5 for the client: handshake, Hello/Identify (with or without a password),
    requests GetVersion / GetRecordStatus / StartRecord / StopRecord / replay buffer. Records what it was asked."""

    def __init__(self, password="", record_dir=None, replay=False, replay_delay=0):
        super().__init__(daemon=True)
        self.password, self.record_dir, self.replay = password, record_dir, replay
        self.replay_delay = replay_delay            # 1.5.4: GetLastReplayBufferReplay answers the old path this often
        self.last_replay = os.path.join(record_dir or ".", "Replay_old.mkv") if record_dir else ""
        self._pending = None
        self.saves = 0
        self.srv = socket.socket()
        self.srv.bind(("127.0.0.1", 0))
        self.srv.listen(3)
        self.port = self.srv.getsockname()[1]
        self.requests = []
        self.recording = None
        self.files = 0
        self.stop_flag = False
        self.inputs = {"Desktop-Audio": {"muted": False}, "Mic/Aux": {"muted": False}}
        self.profile = {("Output", "Mode"): "Advanced", ("AdvOut", "RecTracks"): "31",  # 1.8.19: tracks 1–5 ticked
                        ("AdvOut", "RecEncoder"): "jim_nvenc", ("AdvOut", "RecRBTime"): "20"}   # 1.15: the card
        self.scenes = {}                            # 1.8.18: {scene: [scene items]}
        self.scene = "Szene"                        # 1.57.119: the program scene on air …
        self.scene_names = ["Szene", "Lobby", "Match", "Pause"]   # … and the scenes OBS has
        self.windows = []                           # 1.8.20: what OBS lists for an application audio capture
        self.replay_fails = False                   # 1.8.42: the encoder cannot start the replay buffer
        self.source_size = (3440, 1440)             # 1.8.89: what every source reports as its picture size
        self.paused = False                         # 1.15: PauseRecord / ResumeRecord
        self.stop_fails = 0                         # 1.55.1: refuse this many StopRecord (OBS busy), recording on
        self.video = {"baseWidth": 2560, "baseHeight": 1440, "outputWidth": 2560, "outputHeight": 1440,
                      "fpsNumerator": 60, "fpsDenominator": 1}                    # 1.29: SetVideoSettings
        self.stats = {"activeFps": 60.0, "cpuUsage": 3.5, "availableDiskSpace": 2048.0,     # 1.15: GetStats
                      "renderSkippedFrames": 2, "renderTotalFrames": 1000, "outputSkippedFrames": 0,
                      "outputTotalFrames": 900}

    def run(self):
        self.srv.settimeout(0.2)
        while not self.stop_flag:
            try:
                conn, _a = self.srv.accept()
            except socket.timeout:
                continue
            except OSError:                       # stop() closed the listening socket (Windows: WinError 10038)
                break
            try:
                self.serve(conn)
            except (OSError, ValueError):
                pass
            finally:
                conn.close()

    # ---- framing (server frames are unmasked, client frames masked)
    @staticmethod
    def _recv(conn, n):
        buf = b""
        while len(buf) < n:
            c = conn.recv(n - len(buf))
            if not c:
                raise OSError("closed")
            buf += c
        return buf

    def _read(self, conn):
        b0, b1 = self._recv(conn, 2)
        n = b1 & 0x7F
        if n == 126:
            n = struct.unpack("!H", self._recv(conn, 2))[0]
        elif n == 127:
            n = struct.unpack("!Q", self._recv(conn, 8))[0]
        assert b1 & 0x80, "client frames must be masked"
        mask = self._recv(conn, 4)
        data = bytes(b ^ mask[i % 4] for i, b in enumerate(self._recv(conn, n)))
        if b0 & 0x0F == 8:
            raise OSError("closed")
        return json.loads(data.decode())

    @staticmethod
    def _send(conn, obj):
        payload = json.dumps(obj).encode()
        head = b"\x81" + (bytes([len(payload)]) if len(payload) < 126 else b"\x7e" + struct.pack("!H", len(payload)))
        conn.sendall(head + payload)

    def serve(self, conn):
        head = b""
        while b"\r\n\r\n" not in head:
            head += conn.recv(4096)
        key = next(ln.split(":", 1)[1].strip() for ln in head.decode().split("\r\n")
                   if ln.lower().startswith("sec-websocket-key"))
        accept = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest())
        conn.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                     b"Sec-WebSocket-Accept: " + accept + b"\r\nSec-WebSocket-Protocol: obswebsocket.json\r\n\r\n")
        hello = {"obsWebSocketVersion": "5.5.0", "rpcVersion": 1}
        if self.password:
            hello["authentication"] = {"challenge": "c" * 44, "salt": "s" * 44}
        self._send(conn, {"op": 0, "d": hello})
        ident = self._read(conn)
        assert ident["op"] == 1
        if self.password:
            if ident["d"].get("authentication") != obsrec.auth_string(self.password, "s" * 44, "c" * 44):
                conn.close()                        # OBS closes the socket on a wrong password
                return
        self._send(conn, {"op": 2, "d": {"negotiatedRpcVersion": 1}})
        while True:
            msg = self._read(conn)
            d = msg["d"]
            kind, rid, data = d["requestType"], d["requestId"], d.get("requestData") or {}
            self.requests.append((kind, data))
            more = self.more(kind, data)              # FSC-0100: (code, answer) of what only some of these OBS know
            if more is not None:
                self._send(conn, {"op": 7, "d": {"requestType": kind, "requestId": rid, "responseData": more[1],
                                                 "requestStatus": {"result": more[0] == 100, "code": more[0], "comment": ""}}})
                continue
            ok, out, comment = True, {}, ""
            if kind in ("GetReplayBufferStatus", "StartReplayBuffer", "StopReplayBuffer", "SaveReplayBuffer") \
                    and self.replay is None:          # 1.8.32: the replay buffer is not enabled in OBS's settings
                self._send(conn, {"op": 7, "d": {"requestType": kind, "requestId": rid,
                                                 "requestStatus": {"result": False, "code": 604,
                                                                   "comment": "Replay buffer is not available."}}})
                continue
            if kind == "GetVersion":
                out = {"obsVersion": "31.0.0"}
            elif kind == "GetRecordStatus":
                out = {"outputActive": self.recording is not None, "outputPaused": self.paused,
                       "outputDuration": 12500 if self.recording else 0, "outputBytes": 4 * 1024 ** 2,
                       "outputTimecode": "00:00:12.500"}
            elif kind in ("PauseRecord", "ResumeRecord"):          # 1.15: OBS refuses the state it is in
                want = kind == "PauseRecord"
                ok = self.recording is not None and self.paused != want
                if ok:
                    self.paused = want
            elif kind == "GetStats":                               # 1.15: the recording card
                out = dict(self.stats)
            elif kind == "SetRecordDirectory":
                self.record_dir = data["recordDirectory"]
            elif kind == "StartRecord":
                self.files += 1
                self.recording = os.path.join(self.record_dir, f"obs {self.files}.mkv")
                with open(self.recording, "wb") as f:
                    f.write(ROUND_BYTES)
            elif kind == "StopRecord" and (self.stop_fails or self.recording is None):
                ok, comment = False, "Output is busy." if self.stop_fails else "Output not running."
                self.stop_fails = max(0, self.stop_fails - 1)
            elif kind == "StopRecord":
                out, self.recording, self.paused = {"outputPath": self.recording}, None, False
            elif kind == "GetReplayBufferStatus":
                out = {"outputActive": self.replay}
            elif kind == "StartReplayBuffer":
                self.replay = not self.replay_fails      # 1.8.42: OBS takes the request, the output fails
            elif kind == "StopReplayBuffer":
                self.replay = False
            elif kind == "SaveReplayBuffer":
                self.saves += 1
                new = os.path.join(self.record_dir, f"Replay_{self.saves}.mkv")
                self._pending = [new, self.replay_delay]      # written (and reported) only after the delay
                if not self.replay_delay:
                    self._write_replay()
            elif kind == "GetInputList":              # 1.6: audio sources
                out = {"inputs": [{"inputName": n, "inputKind": i.get("inputKind")} for n, i in self.inputs.items()]}
            elif kind == "GetCurrentProgramScene":
                out = {"currentProgramSceneName": self.scene, "sceneName": self.scene}
            elif kind == "SetCurrentProgramScene":        # 1.57.119: only a scene OBS has
                ok = data.get("sceneName") in self.scene_names
                if ok:
                    self.scene = data["sceneName"]
                else:
                    comment = "No source was found by the name."
            elif kind == "CreateInput":
                self.inputs[data["inputName"]] = dict(data, muted=False)
                out = {"sceneItemId": self._item(data["sceneName"], data["inputName"],
                                                 data.get("sceneItemEnabled", True))}
            elif kind == "SetInputName":               # 1.9: only our own sources are renamed
                ok = data["inputName"] in self.inputs and data["newInputName"] not in self.inputs
                if ok:
                    self.inputs[data["newInputName"]] = self.inputs.pop(data["inputName"])
                    for items in self.scenes.values():
                        for i in items:
                            if i["sourceName"] == data["inputName"]:
                                i["sourceName"] = data["newInputName"]
            elif kind == "GetInputPropertiesListPropertyItems":     # 1.8.20: the windows OBS offers
                ok = data["inputName"] in self.inputs and data["propertyName"] == "window"
                if ok:
                    out = {"propertyItems": [{"itemName": v, "itemValue": v, "itemEnabled": True}
                                             for v in self.windows]}
            elif kind == "GetInputSettings":
                ok = data["inputName"] in self.inputs
                if ok:
                    out = {"inputSettings": dict(self.inputs[data["inputName"]].get("inputSettings") or {}),
                           "inputKind": self.inputs[data["inputName"]].get("inputKind")}
            elif kind == "SetInputSettings":
                ok = data["inputName"] in self.inputs
                if ok:
                    inp = self.inputs[data["inputName"]]
                    inp["inputSettings"] = dict(inp.get("inputSettings") or {}, **data["inputSettings"])
            elif kind == "GetSceneItemList":           # 1.8.18 (1.8.89: with the transform OBS reports)
                out = {"sceneItems": [dict(i, sceneItemIndex=n,                 # 1.11.7: 0 = bottom, as OBS
                                           sceneItemTransform=dict(i.get("transform") or {},
                                                                   sourceWidth=self.source_size[0],
                                                                   sourceHeight=self.source_size[1]))
                                      for n, i in enumerate(self.scenes.get(data["sceneName"], []))]}
            elif kind == "SetSceneItemIndex":          # 1.11.7: only our overlay item is ever moved
                items = self.scenes.get(data["sceneName"], [])
                hits = [i for i in items if i["sceneItemId"] == data["sceneItemId"]]
                ok = bool(hits)
                if ok:
                    items.remove(hits[0])
                    items.insert(data["sceneItemIndex"], hits[0])
            elif kind == "CreateSceneItem":
                ok = data["sourceName"] in self.inputs
                if ok:
                    out = {"sceneItemId": self._item(data["sceneName"], data["sourceName"],
                                                     data.get("sceneItemEnabled", True))}
            elif kind == "GetVideoSettings":           # 1.8.41
                out = dict(self.video)
            elif kind == "SetVideoSettings":           # 1.29: OBS refuses while an output runs
                ok = self.recording is None and not self.replay
                if ok:
                    self.video.update(data)
            elif kind == "SetProfileParameter":        # 1.29: null removes the value (OBS's default again)
                key = (data["parameterCategory"], data["parameterName"])
                if data.get("parameterValue") is None:
                    self.profile.pop(key, None)
                else:
                    self.profile[key] = data["parameterValue"]
            elif kind == "SetSceneItemTransform":
                hits = [i for i in self.scenes.get(data["sceneName"], []) if i["sceneItemId"] == data["sceneItemId"]]
                ok = bool(hits)
                for i in hits:
                    i["transform"] = dict(data["sceneItemTransform"])
            elif kind == "SetSceneItemEnabled":
                hits = [i for i in self.scenes.get(data["sceneName"], []) if i["sceneItemId"] == data["sceneItemId"]]
                ok = bool(hits)
                for i in hits:
                    i["sceneItemEnabled"] = data["sceneItemEnabled"]
            elif kind == "SetInputMute":
                ok = data["inputName"] in self.inputs
                if ok:
                    self.inputs[data["inputName"]]["muted"] = data["inputMuted"]
            elif kind == "GetSpecialInputs":
                out = {"desktop1": "Desktop-Audio", "desktop2": None, "mic1": "Mic/Aux"}
            elif kind == "SetInputAudioTracks":        # 1.8.5; 1.8.19: only the tracks named change
                inp = self.inputs.get(data["inputName"])
                ok = inp is not None and not inp.get("video")
                if ok:
                    inp["tracks"] = dict(inp.get("tracks") or ALL_TRACKS, **data["inputAudioTracks"])
            elif kind == "GetInputAudioTracks":        # 1.8.19: a new OBS source sits on all six tracks
                inp = self.inputs.get(data["inputName"])
                ok = inp is not None and not inp.get("video")
                if ok:
                    out = {"inputAudioTracks": dict(inp.get("tracks") or ALL_TRACKS)}
            elif kind == "GetProfileParameter":
                value = self.profile.get((data["parameterCategory"], data["parameterName"]))
                out = {"parameterValue": value, "defaultParameterValue": None}
            elif kind == "GetLastReplayBufferReplay":
                if self._pending and self._pending[1] > 0:
                    self._pending[1] -= 1
                    if self._pending[1] == 0:
                        self._write_replay()
                out = {"savedReplayPath": self.last_replay}
            else:
                ok = False
            self._send(conn, {"op": 7, "d": {"requestType": kind, "requestId": rid,
                                             "requestStatus": {"result": ok, "code": 100 if ok else self._why(kind, data),
                                                               "comment": comment},
                                             "responseData": out}})

    def _why(self, kind, data) -> int:
        """OBS's code for a refusal: an input without sound is asked about its sound = InvalidResourceState."""
        silent = (self.inputs.get(data.get("inputName")) or {}).get("video")
        return 604 if silent and kind.endswith("InputAudioTracks") else self.refusal

    refusal = 204

    def more(self, kind, data):
        return None

    def _item(self, scene, source, enabled=True):
        items = self.scenes.setdefault(scene, [])
        items.append({"sourceName": source, "sceneItemId": len(items) + 1, "sceneItemEnabled": enabled})
        return len(items)

    def _write_replay(self):
        path, self._pending = self._pending[0], None
        with open(path, "wb") as f:
            f.write(PRE_BYTES)
        self.last_replay = path

    def stop(self):
        self.stop_flag = True
        self.srv.close()


ROUND_BYTES = b"\x1a\x45\xdf\xa3" + b"\0" * obsrec.MIN_FILE_BYTES      # an MKV header, big enough
PRE_BYTES = b"\x1a\x45\xdf\xa3" + b"\0" * 300


@pytest.fixture
def obs(tmp_path):
    srv = FakeObs(record_dir=str(tmp_path))
    srv.start()
    yield srv
    srv.stop()


def test_the_auth_string_is_sha256_twice_base64():
    secret = base64.b64encode(hashlib.sha256(b"pwsalt").digest()).decode()
    want = base64.b64encode(hashlib.sha256((secret + "chal").encode()).digest()).decode()
    assert obsrec.auth_string("pw", "salt", "chal") == want


def test_the_client_talks_to_obs_only_on_this_pc(obs):
    assert obsrec.HOST == "127.0.0.1"
    c = obsrec.ObsClient(obs.port).connect()
    assert c.request("GetVersion")["obsVersion"] == "31.0.0"
    c.close()
    with pytest.raises(obsrec.ObsError):
        obsrec.ObsClient(1).connect()                       # nothing listening


def test_a_wrong_or_missing_password_is_a_clear_error(tmp_path):
    srv = FakeObs(password="geheim", record_dir=str(tmp_path))
    srv.start()
    try:
        with pytest.raises(obsrec.ObsError, match="Passwort"):
            obsrec.ObsClient(srv.port, "").connect()
        with pytest.raises(obsrec.ObsError, match="Passwort"):
            obsrec.ObsClient(srv.port, "falsch").connect()
        c = obsrec.ObsClient(srv.port, "geheim").connect()
        assert c.request("GetRecordStatus")["outputActive"] is False
        c.close()
    finally:
        srv.stop()


def _recorder(obs, folder, **kw):
    posted = queue.Queue()
    r = obsrec.Recorder(lambda kind, **d: posted.put((kind, d)))
    kw.setdefault("audio_discord", True)                     # 1.57.216: off by default – these tests want both sources
    r.cfg = obsrec.Config(on=True, port=obs.port, folder=folder, **kw)
    return r, posted


def test_the_recorder_says_whether_obs_is_ready_for_the_running_game(obs, tmp_path):
    """1.24.5 (review: the overview said "bereit" without knowing): obs_ready = None while DBD does not run (the
    recorder talks to OBS only then). 1.24.6 (second review): from the last connection, not from "set up" – a
    settings change (``_ready`` reset) is no "not connected", and OBS closed is noticed by the next connection."""
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    assert r.obs_ready is None
    r._game = True
    assert r.obs_ready is None                                 # no connection tried yet
    r._client().close()
    assert r.obs_ready is True
    r._ready = False                                           # a settings change while DBD runs: still connected
    assert r.obs_ready is True
    r.cfg.port = 1                                             # OBS closed: the next connection fails
    with pytest.raises(obsrec.ObsError):
        r._client()
    assert r.obs_ready is False
    r._game = False
    assert r.obs_ready is None


def test_obs_away_at_dbd_start_is_marked_as_a_failure(obs, tmp_path):
    """1.24.6 (second review): the err flag only came from failed commands – OBS away when DBD starts (a _warn) and
    failures of the idle steps (StopRecord after the tail) were amber in the settings, a failed test red."""
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    r.cfg.port = 1
    r._game = True
    r._setup(quiet=False)
    status = [d for k, d in _drain(posted) if k == "status"]
    assert status and status[-1].get("err") is True and "OBS läuft nicht" in status[-1]["text"]


def test_a_round_is_recorded_named_and_indexed(obs, tmp_path):
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=False)
    t = time.mktime((2026, 10, 17, 21, 40, 0, 0, 0, -1))
    r._begin({"t": t, "map_id": "coal", "label": "Coal Tower", "role": "killer", "killer": "Nurse"})
    assert obs.recording and ("SetRecordDirectory", {"recordDirectory": folder}) in obs.requests
    assert posted.get(timeout=1)[0] == "status" and posted.get(timeout=1)[0] == "started"
    r._finish({})
    names = sorted(os.listdir(folder))
    assert names == ["2026-10-17 21-40 Coal Tower – Nurse.mkv", obsrec.INDEX]
    recs = obsrec.load_index(folder)
    assert len(recs) == 1 and recs[0].t == t and recs[0].killer == "Nurse" and recs[0].size == len(ROUND_BYTES)
    assert not recs[0].extra
    kinds = [posted.get(timeout=1)[0] for _i in range(2)]
    assert kinds == ["status", "saved"]
    # survivor round, no killer: the role names the file; a second file of the same minute gets "(2)"
    r._begin({"t": t, "map_id": "coal", "label": "Coal Tower", "role": "survivor"})
    r._finish({})
    assert "2026-10-17 21-40 Coal Tower – Survivor.mkv" in os.listdir(folder)


def test_the_replay_buffer_becomes_the_pre_roll(tmp_path):
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=True, merge=False)
        r._begin({"t": 1.0, "label": "Gas Heaven", "role": "killer", "killer": "Hag"})
        assert ("SaveReplayBuffer", {}) in obs.requests
        r._finish({})
        filed = obsrec.load_index(str(tmp_path))
        assert filed, (r.active, list(posted.queue), os.listdir(tmp_path), obs.requests)      # empty once on GitHub, 31.12.2026
        rec = filed[0]
        assert rec.pre.endswith("(Vorlauf).mkv") and os.path.exists(os.path.join(str(tmp_path), rec.pre))
        assert rec.size == len(ROUND_BYTES) + len(PRE_BYTES)      # round + pre-roll
    finally:
        obs.stop()


def test_a_new_banner_while_recording_closes_the_old_round_first(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    r._begin({"t": 1.0, "label": "A"})
    r._begin({"t": 2.0, "label": "B"})
    assert [k for k, _d in obs.requests].count("StopRecord") == 1
    r._finish({})
    assert len(obsrec.load_index(str(tmp_path))) == 2


def test_nothing_is_recorded_without_the_drive_or_when_obs_records_by_hand(obs, tmp_path):
    r, posted = _recorder(obs, os.path.join(str(tmp_path), "missing"), pre=False)
    r._begin({"t": 1.0, "label": "A"})
    assert r.active is None and "nicht angeschlossen" in posted.get(timeout=1)[1]["text"]
    assert not obs.requests                                  # OBS was not even asked
    r.cfg.folder = str(tmp_path)
    obs.recording = "/somewhere/manual.mkv"
    r._begin({"t": 1.0, "label": "A"})
    assert r.active is None and "schon auf" in posted.get(timeout=1)[1]["text"]
    r.cfg.on = False
    obs.recording = None
    r._begin({"t": 1.0, "label": "A"})
    assert r.active is None


def test_quitting_mid_round_stops_obs_and_files_the_recording(obs, tmp_path):
    """1.8.38 (QA audit): quitting (or "Aktualisieren und neu starten") mid-round or in the tail returned at once –
    OBS recorded on, the file was never filed, and every later start found "OBS nimmt schon auf"."""
    r, posted = _recorder(obs, str(tmp_path), pre=False, tail_s=30)
    r.start()
    r.cmds.put(("start", {"t": time.time(), "label": "Coal Tower", "role": "killer", "killer": "Nurse"}))
    end = time.time() + 5
    while not obs.recording and time.time() < end:
        time.sleep(0.02)
    assert obs.recording
    r.stop_round()                                            # the round ended: 30 s of tail …
    r.quit()                                                  # … but the program quits now
    r.join(timeout=5)
    assert not r.is_alive() and not obs.recording
    assert [k for k, _d in obs.requests].count("StopRecord") == 1
    assert len(obsrec.load_index(str(tmp_path))) == 1         # filed under its own name, deletable later


def test_a_renamed_round_files_its_recording_under_the_new_name(obs, tmp_path):
    """1.8.39: the round turned out to be another layout – the running recording takes its name, nothing restarts."""
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=False)
    t = time.mktime((2026, 10, 19, 9, 5, 0, 0, 0, -1))
    r._begin({"t": t, "map_id": "coal-tower", "label": "Coal Tower I", "role": "killer", "killer": "Nurse"})
    r.cmds.put(("relabel", {"map_id": "coal-tower", "label": "Coal Tower II"}))
    r.cmds.put(("quit", None))
    r.run()                                                   # handles relabel, then quit finishes the round
    assert [k for k, _d in obs.requests].count("StartRecord") == 1
    assert [k for k, _d in obs.requests].count("StopRecord") == 1
    assert "2026-10-19 09-05 Coal Tower II – Nurse.mkv" in os.listdir(folder)


def test_quitting_without_a_round_does_not_call_obs(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    r.start()
    r.quit()
    r.join(timeout=3)
    assert not r.is_alive() and not obs.requests


def test_prune_deletes_the_oldest_unkept_recordings_only_from_the_index(tmp_path):
    folder = str(tmp_path)
    recs = []
    for i in range(5):
        name = f"r{i}.mkv"
        with open(os.path.join(folder, name), "wb") as f:
            f.write(b"\0" * 100)
        recs.append(obsrec.Recording(t=float(i), file=name, keep=(i == 1)))
    with open(os.path.join(folder, "someone-elses.mkv"), "wb") as f:
        f.write(b"\0" * 100)
    recs.append(obsrec.Recording(t=9.0, file="gone.mkv"))          # file missing: drops out silently
    left, deleted = obsrec.prune(folder, recs, limit=350, reserve=0, free=10 ** 9)
    assert deleted == ["r0.mkv", "r2.mkv"] and [r.file for r in left] == ["r1.mkv", "r3.mkv", "r4.mkv"]
    assert os.path.exists(os.path.join(folder, "someone-elses.mkv"))
    # whole drive (limit 0): only the free-space reserve counts (r1 is kept: never deleted)
    left, deleted = obsrec.prune(folder, left, limit=0, reserve=1000, free=920)
    assert deleted == ["r3.mkv"] and [r.file for r in left] == ["r1.mkv", "r4.mkv"]
    left, deleted = obsrec.prune(folder, left, limit=0, reserve=1000, free=5000)
    assert deleted == []


def test_prune_keeps_the_entry_of_a_file_it_could_not_delete(tmp_path, monkeypatch):
    """1.8.38 (QA audit): a file open in a player could not be deleted, but its entry was dropped – an orphan no
    later pass removed, and its size missing from the count."""
    folder = str(tmp_path)
    recs = []
    for i in range(3):
        with open(os.path.join(folder, f"r{i}.mkv"), "wb") as f:
            f.write(b"\0" * 100)
        recs.append(obsrec.Recording(t=float(i), file=f"r{i}.mkv"))
    real = obsrec.fsops.delete_inside                 # 1.33.5: prune deletes through fsops.delete_inside

    def busy(folder, p):
        if p.endswith("r0.mkv"):
            raise PermissionError("in use")
        real(folder, p)

    monkeypatch.setattr(obsrec.fsops, "delete_inside", busy)
    left, deleted = obsrec.prune(folder, recs, limit=150, reserve=0, free=10 ** 9)
    assert deleted == ["r1.mkv", "r2.mkv"] and [r.file for r in left] == ["r0.mkv"]     # the next one went instead


def test_only_a_video_file_named_by_obs_is_moved_or_deleted(tmp_path):
    """1.8.38: the program runs as admin; anything listening on OBS's port could name any file."""
    video = tmp_path / "Replay 2026.mkv"
    video.write_bytes(b"x")
    doc = tmp_path / "taxes.pdf"
    doc.write_bytes(b"x")
    assert obsrec.obs_file(str(video)) == str(video)
    assert obsrec.obs_file(str(doc)) == "" and obsrec.obs_file("") == "" and obsrec.obs_file(None) == ""
    assert obsrec.obs_file(str(tmp_path / "not yet written.mp4")).endswith(".mp4")   # checked again at the move
    if sys.platform != "win32":
        link = tmp_path / "link.mkv"
        link.symlink_to(doc)
        assert obsrec.obs_file(str(link)) == ""                                  # a link is never followed


def test_an_old_video_elsewhere_is_never_taken_on_the_word_of_the_port(tmp_path):
    """1.38.57 (security review): whatever answers on OBS's port could name another user's old video (same drive)
    – it would be moved into our folder or deleted with administrator rights. Taken is only a file in our folder
    or one written since the request."""
    folder = tmp_path / "Aufnahmen"
    folder.mkdir()
    ours = folder / "Replay 1.mkv"
    ours.write_bytes(b"x")
    elsewhere = tmp_path / "Videos" / "private.mkv"
    elsewhere.parent.mkdir()
    elsewhere.write_bytes(b"x")
    long_ago = time.time() - 30 * 86400
    os.utime(elsewhere, (long_ago, long_ago))
    os.utime(ours, (long_ago, long_ago))
    now = time.time()
    assert obsrec.obs_file(str(elsewhere), inside=str(folder), since=now) == ""
    assert obsrec.obs_file(str(elsewhere), since=now) == ""
    assert obsrec.obs_file(str(ours), inside=str(folder), since=now) == str(ours)        # in our folder: fine
    os.utime(elsewhere, (now, now))
    assert obsrec.obs_file(str(elsewhere), inside=str(folder), since=now) == str(elsewhere)   # just recorded


def test_ffmpeg_is_only_the_bundled_one(monkeypatch):
    """1.8.38: imageio-ffmpeg's get_ffmpeg_exe() takes IMAGEIO_FFMPEG_EXE unchecked and falls back to PATH."""
    monkeypatch.setenv("IMAGEIO_FFMPEG_EXE", "/somewhere/evil-ffmpeg")
    exe = obsrec.ffmpeg_exe()
    if exe is not None:                                       # imageio-ffmpeg installed
        assert "evil" not in exe and os.path.isfile(exe) and "imageio_ffmpeg" in exe


def test_a_huge_websocket_frame_ends_the_connection_instead_of_filling_memory():
    c = obsrec.ObsClient(1, "")
    header = bytes([0x81, 127]) + struct.pack("!Q", 1 << 40)
    c._buf = header
    reads = []

    def recv(n):                                              # an endless stream: the old code read it all
        reads.append(n)
        if len(reads) > 50:
            raise AssertionError("kept reading a frame of 1 TB")
        return b"\0" * 65536

    c._sock = SimpleNamespace(recv=recv, sendall=lambda b: None)
    with pytest.raises(obsrec.ObsError):
        c._recv_message()
    assert not reads                                          # refused from the header alone


def test_the_index_round_trips_and_skips_bad_lines(tmp_path):
    folder = str(tmp_path)
    recs = [obsrec.Recording(t=1.0, file="a.mkv", label="Coal Tower", killer="Nurse", keep=True),
            obsrec.Recording(t=0.5, file="b.mkv")]
    obsrec.save_index(folder, recs)
    with open(os.path.join(folder, obsrec.INDEX), "a", encoding="utf-8") as f:
        f.write("not json\n")
    back = obsrec.load_index(folder)
    assert [r.file for r in back] == ["b.mkv", "a.mkv"] and back[1].keep and back[1].killer == "Nurse"


def test_file_names_carry_no_forbidden_characters():
    name = obsrec.file_name(0.0, 'The "Game" <II>', "Oni: Bear", ".mkv")
    assert not any(ch in name for ch in '<>:"/\\|?*') and name.endswith(".mkv") and "Oni Bear" in name
    assert obsrec.file_name(0.0, "", "", ".mkv").endswith(" Map.mkv")


def test_the_folder_is_found_by_its_volume_or_the_last_path(tmp_path):
    assert obsrec.find_folder("", "", str(tmp_path)) == str(tmp_path)
    assert obsrec.find_folder("", "", str(tmp_path / "nope")) is None
    if sys.platform != "win32":
        assert filekey.volume_of(str(tmp_path)) == ("", str(tmp_path))


def test_the_recorder_asks_the_drive_letters_once_in_a_while_not_on_every_call(tmp_path, monkeypatch):
    """1.22.4 (audit, prompt.md): find_folder asks all 26 drive letters on Windows – the recordings page called it
    twice per render, the recorder thread on each step. Kept FOLDER_TTL_S for the same settings; a kept folder
    that is gone is looked up again at once, other settings are looked up at once; a missing drive is not kept
    (1.23.1: a round right after plugging it in records)."""
    calls = []
    real = obsrec.find_folder
    monkeypatch.setattr(obsrec, "find_folder", lambda *a: calls.append(a) or real(*a))
    clock = [1000.0]
    monkeypatch.setattr(obsrec.time, "monotonic", lambda: clock[0])
    r = obsrec.Recorder(lambda kind, **d: None)
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir()
    b.mkdir()
    r.cfg = obsrec.Config(folder=str(a))
    assert [r.folder() for _ in range(5)] == [str(a)] * 5 and len(calls) == 1
    clock[0] += obsrec.FOLDER_TTL_S
    assert r.folder() == str(a) and len(calls) == 2                       # asked again after the time
    r.cfg = obsrec.Config(folder=str(b))
    assert r.folder() == str(b) and len(calls) == 3                       # other settings: at once
    b.rmdir()
    assert r.folder() is None and len(calls) == 4                         # gone: looked up again at once
    assert r.folder() is None and len(calls) == 5                         # 1.23.1: a missing drive is not kept …
    b.mkdir()
    assert r.folder() == str(b) and len(calls) == 6                       # … plugged in: found on the next look


def test_the_recorder_thread_survives_errors(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    r.start()
    r.cfg.port = 1                                            # nothing listening: an ObsError per command
    r.test()
    kind, d = posted.get(timeout=3)
    assert kind == "status" and not d["ok"] and "nicht erreichbar" in d["text"]
    assert d.get("err") is True                               # 1.24.5: a failure, marked (red in the settings)
    r.cfg.port = obs.port
    r.test()
    kind, d = posted.get(timeout=3)
    assert kind == "status" and d["ok"] and "OBS 31.0.0" in d["text"] and "bereit" in d["text"]
    assert "err" not in d
    r.quit()
    r.join(timeout=3)
    assert not r.is_alive()


def test_the_replay_buffer_follows_the_game_and_obs_is_checked_once(tmp_path):
    """1.4.1: DBD starts -> OBS checked, replay buffer started; DBD closes -> a running round ends, the buffer we
    started stops. OBS not running -> one warning for the user."""
    obs = FakeObs(record_dir=str(tmp_path))
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=True, buffer_auto=True)
        r._game_changed(True)
        assert obs.replay and r._buffer_ours
        assert posted.get(timeout=1)[1]["ok"]
        r._begin({"t": 1.0, "label": "A"})
        r._game_changed(False)                               # DBD closed mid-round
        assert r.active is None and not obs.replay and not r._buffer_ours
        assert len(obsrec.load_index(str(tmp_path))) == 1
        while not posted.empty():                            # the round's own messages
            posted.get_nowait()
        r.cfg.port = 1
        r._game = None
        r._game_changed(True)
        kinds = [posted.get(timeout=1) for _i in range(2)]
        warn = next(d for k, d in kinds if k == "warn")
        assert "OBS läuft nicht" in warn["text"]
    finally:
        obs.stop()


def test_the_tail_keeps_recording_after_the_end(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False, tail_s=0.3)
    r._begin({"t": 1.0, "label": "A"})
    r._stop_later({"role": "killer"})
    assert r.active is not None and r._pending is not None and obs.recording      # still recording
    r._due()
    assert obs.recording                                       # not yet due
    time.sleep(0.35)
    r._due()
    assert r.active is None and r._pending is None and not obs.recording
    # the next banner during a tail ends the old round at once
    r._begin({"t": 2.0, "label": "B"})
    r._stop_later({})
    r._begin({"t": 3.0, "label": "C"})
    assert r._pending is None and len(obsrec.load_index(str(tmp_path))) == 2
    r._finish({})
    assert r.recording is False


def test_a_survivor_round_never_carries_the_killer_of_another_lobby(obs, tmp_path):
    """1.57.39 (user: "Ich queue nebenbei für Killer und habe eine Survivor runde gespielt in der zwischenzeit"):
    the round began with the killer lobby's role and killer, the result screen said survivor – the recording was
    filed as "… – The Hillbilly" and listed as a killer round. Now it is the survivor's, a killer round keeps its
    killer."""
    r, _posted = _recorder(obs, str(tmp_path), pre=False)
    r._begin({"t": 1.0, "map_id": "torment-creek", "label": "Torment Creek", "role": "killer",
              "killer": "The Hillbilly"})
    r._finish({"role": "survivor", "killer": "The Hillbilly"})
    r._begin({"t": 2.0, "map_id": "torment-creek", "label": "Torment Creek", "role": "killer",
              "killer": "The Hillbilly"})
    r._finish({"role": "killer", "killer": "The Hillbilly"})
    recs = sorted(obsrec.load_index(str(tmp_path)), key=lambda x: x.t)
    assert [(x.role, x.killer) for x in recs] == [("survivor", ""), ("killer", "The Hillbilly")]
    assert "Torment Creek – Survivor" in recs[0].file
    assert "The Hillbilly" in recs[1].file


def test_broken_recordings_are_reported(tmp_path):
    f = tmp_path / "a.mkv"
    f.write_bytes(b"")
    assert obsrec.check_file(str(f)) == "leer"
    f.write_bytes(b"\x1a\x45\xdf\xa3" + b"\0" * 10)
    assert obsrec.check_file(str(f)) == "zu klein"
    f.write_bytes(b"\0" * (obsrec.MIN_FILE_BYTES + 8))
    assert obsrec.check_file(str(f)) == "kein Video"
    f.write_bytes(b"\0\0\0\x1cftypisom" + b"\0" * obsrec.MIN_FILE_BYTES)
    assert obsrec.check_file(str(f)) is None
    assert obsrec.check_file(str(tmp_path / "missing.mkv")) == "fehlt"


def test_a_broken_file_from_obs_gives_a_warning(tmp_path):
    obs = FakeObs(record_dir=str(tmp_path))
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=False)
        r._begin({"t": 1.0, "label": "A"})
        with open(obs.recording, "wb") as f:                  # OBS wrote nothing usable
            f.write(b"\0" * 10)
        r._finish({})
        kinds = [posted.get(timeout=1) for _i in range(4)]
        assert any(k == "warn" and "beschädigt" in d["text"] for k, d in kinds)
        assert obsrec.load_index(str(tmp_path))[0].extra == {"bad": "zu klein"}
    finally:
        obs.stop()


def test_a_black_or_frozen_recording_is_told_and_noted(tmp_path, monkeypatch):
    """1.57.59 (user's recordings: 31 rounds with only the overlay on black, 17 of them in a row; one showed the
    Epic launcher the whole round): the finished recording is looked at three times – black or always the same
    picture gives a warning with the count of rounds in a row, and the index notes it."""
    obs = FakeObs(record_dir=str(tmp_path))
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=False)
        verdicts = iter(["schwarz", "schwarz", None, "eingefroren"])
        monkeypatch.setattr(obsrec, "picture_check", lambda path: next(verdicts))
        texts = []
        for i in range(4):
            r._begin({"t": 10.0 + i, "label": f"R{i}"})
            with open(obs.recording, "wb") as f:
                f.write(b"\x1a\x45\xdf\xa3" + b"\0" * (obsrec.MIN_FILE_BYTES + 10))
            r._finish({})
            while True:
                try:
                    k, d = posted.get(timeout=1)
                except Exception:
                    break
                if k == "warn":
                    texts.append(d["text"])
        assert len(texts) == 3
        assert "schwarz" in texts[0] and "1. Runde in Folge" in texts[0] and "2. Runde in Folge" in texts[1]
        assert "stehendes Bild" in texts[2] and "1. Runde in Folge" in texts[2]
        pictures = [e.extra.get("picture") for e in obsrec.load_index(str(tmp_path))]
        assert pictures == ["schwarz", "schwarz", None, "eingefroren"]
    finally:
        obs.stop()


def test_picture_check_tells_black_from_a_dark_round_and_a_standing_picture():
    """The thresholds measured on the user's recordings (64×32 grey of the middle): black max ≤ 16 / spread ≤ 1.7,
    the darkest real rounds max ≥ 34 / spread ≥ 4.5."""
    import random
    rnd = random.Random(7)
    black = bytes([16] * 2048)
    dark = [bytes(rnd.randint(0, 60) for _ in range(2048)) for _i in range(3)]       # a dark map: texture
    seq = iter([black, black, black])
    assert obsrec.picture_check("x", look=lambda ff, p, t: next(seq), duration=300) == "schwarz"
    seq = iter(dark)
    assert obsrec.picture_check("x", look=lambda ff, p, t: next(seq), duration=300) is None
    seq = iter([dark[0]] * 3)
    assert obsrec.picture_check("x", look=lambda ff, p, t: next(seq), duration=300) == "eingefroren"
    assert obsrec.picture_check("x", look=lambda ff, p, t: black, duration=10) is None          # too short
    assert obsrec.picture_check("x", look=lambda ff, p, t: b"", duration=300) is None           # no picture: unknown


def _reds(img, x0=0):
    px = img.convert("RGBA").load()
    return [(x, y) for x in range(x0, img.width) for y in range(img.height)
            if px[x, y][3] > 200 and px[x, y][0] > 200 and px[x, y][1] < 120 and px[x, y][2] < 120]


def test_the_rec_dot_blinks_right_of_the_timer_in_every_style_and_on_the_tray_icon():
    """1.5.2 (user: "rechts von der Rundenzeit blinkend"): the red dot sits right of the round timer in the
    classic info block; since 1.8.33 the three modern cards show a "● REC" chip beside the server instead – on
    during even seconds, off during odd ones, never while not recording; the card keeps its size between the
    phases (nothing jumps)."""
    from PIL import Image
    from fogscout import icon, overlay_win32, skin
    assert overlay_win32.rec_phase(10.2) and not overlay_win32.rec_phase(11.7)
    pic = Image.new("RGBA", (400, 300), (0, 0, 0, 0))
    on = overlay_win32.add_info(pic.copy(), "03:12", "", 480, rec=True)
    off = overlay_win32.add_info(pic.copy(), "03:12", "", 480, rec=False)
    none = overlay_win32.add_info(pic.copy(), "03:12", "", 480)
    assert on.size == off.size == none.size
    reds = _reds(on)
    assert reds and min(x for x, _y in reds) > on.width // 2 + 40      # right of the centred digits
    assert min(y for _x, y in reds) > 300 and not _reds(off) and not _reds(none)   # below the map, on only
    body = Image.new("RGBA", (300, 200), (40, 40, 60, 255))
    for style in ("glass", "chips", "line"):
        cards = {rec: skin.map_card(body, "Coal Tower", "MacMillan", "03:12", "", "", "", None, (), 480, style,
                                    "#c9a227", rec=rec) for rec in (True, False, None)}
        assert cards[True].size == cards[False].size, style
        reds = _reds(cards[True])
        # 1.8.33 (user: "neben Global als REC blinkend"): a "● REC" chip in the chip row below the timer
        assert reds and min(y for _x, y in reds) > cards[True].height - 70, style
        assert not _reds(cards[False]) and not _reds(cards[None]), style
        chips = skin.map_card(None, "", "", "03:12", "", "", "Global", None, (), 480, style, None, rec=True)
        plain = skin.map_card(None, "", "", "03:12", "", "", "Global", None, (), 480, style, None)
        assert chips.width > plain.width and chips.height == plain.height, style   # beside "Global", same row
    plain, rec = icon.draw_status(64, None), icon.draw_status(64, None, rec=True)
    assert plain.tobytes() != rec.tobytes()
    r, g, b, a = rec.getpixel((52, 12))
    assert r > 180 and g < 120 and plain.getpixel((10, 50)) == rec.getpixel((10, 50))


# ------------------------------------------------------------------ 1.4.2: one file, marks, room, prune order
def _fake_ffmpeg(ok=True, duration=b"00:00:20.50"):
    """Stands in for the ffmpeg binary: ``-i file`` answers with a duration, the concat call glues the files."""
    calls, joined = [], {}

    def run(args, timeout=None):
        calls.append(args)
        if "concat" not in args:
            return 0, (b"Input #0, matroska\n  Duration: " + joined.get(args[-1], duration)
                       + b", start: 0.000000, bitrate: 1 kb/s\n")
        if not ok:
            return 1, b"Invalid data found when processing input"
        lst, out = args[args.index("-i") + 1], args[-1]
        with open(out, "wb") as o:
            with open(lst, encoding="utf-8") as fh:
                lines = fh.read().splitlines()
            files, kinds = lines[::2], lines[1::2]        # FSC-0049: behind each file the kinds it may be read as –
            assert len(files) == len(kinds) >= 2, lines   # that and nothing else
            assert set(kinds) == {"option format_whitelist " + obsrec.MEDIA_FORMATS}, lines
            for line in files:
                assert line.startswith("file '") and line.endswith("'"), lines
                with open(line[6:-1].replace("'\\''", "'"), "rb") as part:
                    o.write(part.read())
        joined[out] = b"00:00:41.00"                      # 1.57.190: as long as both parts
        return 0, b""
    return run, calls


@pytest.mark.parametrize("err, whole, ok", [(b"", True, True), (b"[concat] Impossible to open 'b.mkv'\n", True, False),
                                            (b"", False, False)], ids=["good", "a word of ffmpeg", "too short"])
def test_each_reason_to_refuse_a_join_holds_alone(tmp_path, monkeypatch, err, whole, ok):
    parts, out = [str(tmp_path / n) for n in ("a.mkv", "b.mkv")], str(tmp_path / "out.mkv")
    for p in parts:
        with open(p, "wb") as f:
            f.write(bytes(1000))

    def run(args, timeout=0):
        with open(args[-1], "wb") as f:
            f.write(bytes(2000))
        return 0, err
    monkeypatch.setattr(obsrec, "_joined_whole", lambda *a: whole)
    assert obsrec.merge_files(parts, out, "ffmpeg", run=run) is ok and os.path.exists(out) is ok
    assert all(os.path.getsize(p) == 1000 for p in parts)


@pytest.mark.parametrize("seconds, size, whole", [((10, 5, 15), 2000, True), ((10, 5, 10), 2000, False),
                                                  ((10, 5, None), 2000, False), ((None, 5, 15), 2000, True),
                                                  ((None, 5, 15), 1000, False)])
def test_the_length_and_the_size_refuse_a_join_each_alone(tmp_path, monkeypatch, seconds, size, whole):
    names = [str(tmp_path / n) for n in ("a.mkv", "b.mkv", "out.mkv")]
    for p, n in zip(names, (1000, 1000, size)):
        with open(p, "wb") as f:
            f.write(bytes(n))
    monkeypatch.setattr(obsrec, "media_duration", lambda p, *a, **k: dict(zip(names, seconds))[p])
    assert obsrec._joined_whole(names[:2], names[2], "ffmpeg") is whole


def test_the_pre_roll_is_joined_into_the_round_file_and_marks_move_with_it(tmp_path, monkeypatch):
    run, calls = _fake_ffmpeg()
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=True, merge=True)
        r._begin({"t": 1.0, "label": "Gas Heaven", "role": "killer", "killer": "Hag", "farming": True})
        r.active["since"] -= 100                              # 100 s into the round …
        r._mark()                                             # … F8
        assert posted.get(timeout=1)[0] == "status" and posted.get(timeout=1)[0] == "started"
        kind, d = posted.get(timeout=1)
        assert kind == "marked" and d["n"] == 1 and 99 <= d["pos"] <= 101
        r._finish({})
        assert sorted(os.listdir(str(tmp_path))) == ["Farming", obsrec.INDEX]       # 1.5.3: a farming round
        names = os.listdir(os.path.join(str(tmp_path), "Farming"))
        assert len(names) == 1 and "Gas Heaven – Hag" in names[0] and "Vorlauf" not in names[0]   # one file
        rec = obsrec.load_index(str(tmp_path))[0]
        assert rec.file == "Farming/" + names[0] and rec.pre == "" and rec.pre_s == 20.5 and rec.farming
        assert not rec.extra and rec.size == len(ROUND_BYTES) + len(PRE_BYTES)
        assert len(rec.marks) == 1 and 119 <= rec.marks[0] <= 121      # shifted by the pre-roll
        with open(obsrec.rel_path(str(tmp_path), rec.file), "rb") as f:
            assert f.read(len(PRE_BYTES)) == PRE_BYTES              # the pre-roll comes first
        concat = next(a for a in calls if "concat" in a)
        assert concat[-3:-1] == ["-c", "copy"]
        joined = os.path.relpath(concat[-1], os.path.join(str(tmp_path), "Farming"))       # 1.57.69: a random name
        assert re.fullmatch(re.escape(names[0][:-4]) + r" \(zusammen [0-9a-f]{8}\)\.mkv", joined), joined
        lst = concat[concat.index("-i") + 1]
        assert "-n" in concat and "-y" not in concat and not os.path.exists(lst)          # never over a file; list gone
        assert os.path.basename(lst).startswith(".") and lst.endswith(obsrec.fsops.TMP_SUFFIX)   # exclusive (write_tmp)
        saved = next(d for k, d in _drain(posted) if k == "saved")
        assert saved["marks"] == 1
    finally:
        obs.stop()


def _drain(q):
    out = []
    while not q.empty():
        out.append(q.get_nowait())
    return out


def test_a_failed_join_keeps_both_files(tmp_path, monkeypatch):
    run, _calls = _fake_ffmpeg(ok=False)
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=True, merge=True)
        r._begin({"t": 1.0, "label": "A"})
        r._finish({})
        rec = obsrec.load_index(str(tmp_path))[0]
        assert rec.pre.endswith("(Vorlauf).mkv") and rec.extra == {"merge_failed": True} and rec.pre_s == 0
        assert os.path.exists(os.path.join(str(tmp_path), rec.pre)) and os.path.exists(os.path.join(str(tmp_path), rec.file))
        assert not [n for n in os.listdir(str(tmp_path)) if "zusammen" in n]
        texts = [d.get("text", "") for k, d in _drain(posted) if k == "status"]
        assert any("nicht angefügt" in t for t in texts)
    finally:
        obs.stop()


def test_without_ffmpeg_or_a_recording_nothing_is_joined_or_marked(tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: None)
    assert obsrec.merge_files(["a", "b"], str(tmp_path / "x.mkv")) is False
    assert obsrec.media_duration("a") is None
    r = obsrec.Recorder(lambda kind, **d: None)
    posted = []
    r._post = lambda kind, **d: posted.append((kind, d))
    r._mark()
    assert posted == [("marked", {"pos": None})]


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
def test_merge_files_joins_real_videos_without_re_encoding(tmp_path):
    """The real ffmpeg from imageio-ffmpeg on two tiny generated clips: one file, twice as long."""
    ff = obsrec.ffmpeg_exe()
    parts = []
    for i in range(2):
        p = str(tmp_path / f"part {i}'s.mkv")                        # an apostrophe: the concat list must escape it
        rc, err = obsrec._run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                               "-i", "testsrc=duration=1:size=64x64:rate=10", "-c:v", "mpeg4", p], timeout=60)
        assert rc == 0, err
        parts.append(p)
    d1 = obsrec.media_duration(parts[0], ff)
    assert d1 is not None and 0.8 <= d1 <= 1.3
    out = str(tmp_path / "both.mkv")
    assert obsrec.merge_files(parts, out, ff)
    d = obsrec.media_duration(out, ff)
    assert d is not None and 1.8 <= d <= 2.3 and not os.path.exists(out + ".txt")


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
@pytest.mark.parametrize("sound", [1.0085, 1.025])
def test_after_a_join_the_pictures_keep_their_beat(tmp_path, sound):
    """The second file began where the sound of the first ended: half a picture beside the beat every third picture of an export was
    dropped and another one shown twice."""
    ff, parts = obsrec.ffmpeg_exe(), [str(tmp_path / n) for n in ("a.mkv", "b.mkv")]
    for p in parts:
        rc, err = obsrec._run([ff, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=1:size=64x64:rate=60",
                               "-f", "lavfi", "-i", f"sine=duration={sound}:sample_rate=48000", "-c:v", "mpeg4", "-c:a", "pcm_s16le", p],
                              timeout=60)
        assert rc == 0, err
    out = str(tmp_path / "both.mkv")
    assert obsrec.merge_files(parts, out, ff)
    said = obsrec._run([ff, "-hide_banner", "-v", "verbose", "-i", out, "-an", "-vf", "fps=60", "-f", "null", "-"])[1]
    counts = [tuple(map(int, m)) for m in re.findall(rb"(\d+) frames in, \d+ frames out; (\d+) frames dropped, (\d+) frames dup", said)]
    [(seen, dropped, doubled)] = [c for c in counts if c[0]]
    assert seen == 120 and dropped == 0 and doubled <= 3                    # those of the gap: the sound is longer than the picture


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
def test_a_join_that_lost_a_part_is_no_join(tmp_path, monkeypatch):
    """1.57.190 (review E-F1, reproduced): the concat demuxer ends with 0 although the second part cannot be read – the
    round was replaced by its pre-roll. Both files stay, no half-joined one is left."""
    ff = obsrec.ffmpeg_exe()
    pre, rnd = tmp_path / "a (Vorlauf).mkv", tmp_path / "a.mkv"
    for p, s in ((pre, 3), (rnd, 8)):
        rc, err = obsrec._run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                               f"testsrc=duration={s}:size=64x64:rate=10", "-c:v", "mpeg4", str(p)], timeout=60)
        assert rc == 0, err
    real = obsrec._run

    def held(args, timeout=None):                       # the round cannot be opened while ffmpeg joins
        if "concat" not in args:
            return real(args, timeout=timeout)
        os.rename(rnd, tmp_path / "away")
        try:
            return real(args, timeout=timeout)
        finally:
            os.rename(tmp_path / "away", rnd)
    monkeypatch.setattr(obsrec, "_run", held)
    before = rnd.read_bytes()
    assert obsrec.Recorder._join(str(tmp_path), str(pre), str(rnd)) == (str(rnd), pre.name, 0.0, False)
    assert rnd.read_bytes() == before and sorted(os.listdir(tmp_path)) == [pre.name, rnd.name]


def _joining(tmp_path, name="out.mkv"):
    """Two parts, an output's name and an ffmpeg that writes ``wrote`` under it, says ``said`` and ends with ``rc``;
    asked for a length it answers 20 s for a part and 40 s for the output."""
    parts, out = [str(tmp_path / n) for n in ("a.mkv", "b.mkv")], tmp_path / name
    for p in parts:
        with open(p, "wb") as f:
            f.write(b"abc")

    def ffmpeg(said, rc=0, wrote=b"abcabc"):
        def run(args, timeout=None):
            if "concat" not in args:
                return 1, b"  Duration: 00:00:%d.00, start: 0.0\n" % (40 if args[-1] == str(out) else 20)
            out.write_bytes(wrote)
            return rc, said
        return run
    return parts, out, ffmpeg


def test_a_join_ffmpeg_had_a_word_about_is_no_join(tmp_path):
    """FSC-0049: exit code 0 and an output as long as both parts – with a line of ffmpeg about a part it could not
    read it is no join: the output goes, the parts stay."""
    parts, out, ffmpeg = _joining(tmp_path)
    assert obsrec.merge_files(parts, str(out), "ffmpeg", run=ffmpeg(b"")) is True and out.read_bytes() == b"abcabc"
    out.unlink()
    assert obsrec.merge_files(parts, str(out), "ffmpeg", run=ffmpeg(b" \r\n")) is True      # nothing said
    out.unlink()
    for said in (b"[concat @ 0x1] Impossible to open 'b.mkv'\n", b"x",
                 b"Error during demuxing: Invalid data found when processing input\r\n"):
        assert obsrec.merge_files(parts, str(out), "ffmpeg", run=ffmpeg(said)) is False
        assert sorted(os.listdir(tmp_path)) == ["a.mkv", "b.mkv"]


def test_a_file_ffmpeg_left_alone_stays_and_one_it_began_goes(tmp_path):
    """FSC-0049: a file took the output's name after the look for it – ffmpeg (-n) leaves it and says so in a line
    of its own; then the program leaves it too. The words in a name are no such line: the folder, the output and
    the parts may be named like it, and what ffmpeg began is removed after any other failure."""
    parts, out, ffmpeg = _joining(tmp_path, "File 'x' already exists. Exiting")
    name, sentence = str(out).encode("utf-8"), b"File '%s' already exists. Exiting."
    left = [(0, sentence % name + b"\r\nError opening output file " + name + b".\r\n"),     # ffmpeg 7.1, Windows
            (0, sentence % name + b"\nError opening output file " + name + b".\n"),
            (1, sentence % name + b"\n"),                                                   # whatever the exit code
            (0, b"[matroska @ 0x1] a line before it\n" + sentence % name)]
    for rc, said in left:
        assert obsrec.merge_files(parts, str(out), "ffmpeg", run=ffmpeg(said, rc, b"theirs")) is False
        assert out.read_bytes() == b"theirs" and sorted(os.listdir(tmp_path)) == [out.name, "a.mkv", "b.mkv"]
        out.unlink()
    began = [b"Error opening output file " + name + b".\r\n",                    # the name and ffmpeg's full stop
             b"Error opening output file File 'x' already exists. Exiting.\n",
             b"[out#0/matroska @ 0x1] Error opening output " + name + b".: No such file or directory\r\n",
             b"[concat @ 0x1] Impossible to open '" + name + b".'\n" + b"Error during demuxing: Invalid data\n",
             b"Error opening input file " + sentence % name + b"\n",               # the sentence, not from the start
             sentence % name + b" Overwrite? [y/N]\n",                             # … and not to the end
             b"already exists. Exiting.\n", b"File '\n' already exists. Exiting.\n"]
    for said in began:
        for rc in (0, 1):
            assert obsrec.merge_files(parts, str(out), "ffmpeg", run=ffmpeg(said, rc)) is False
            assert sorted(os.listdir(tmp_path)) == ["a.mkv", "b.mkv"], said


def test_merge_files_never_writes_through_a_name_known_in_advance(tmp_path):
    """1.57.69 (deep review SEC-03, reproduced on Windows with a junction): the list was "<out>.txt" (open "w") and
    ffmpeg ran with -y – whatever sat at those names was overwritten by the elevated program, then deleted. Now an
    existing output stops the join before ffmpeg runs, and the old list name is never touched."""
    calls = []

    def run(cmd, timeout=None):
        calls.append(cmd)
        return 0, b""
    out = tmp_path / "Runde (zusammen 1234abcd).mkv"
    out.write_bytes(b"not ours")
    assert obsrec.merge_files(["a.mkv", "b.mkv"], str(out), "ffmpeg", run=run) is False
    assert calls == [] and out.read_bytes() == b"not ours"
    out.unlink()
    planted = tmp_path / (out.name + ".txt")
    planted.write_bytes(b"keep me")

    def run_made(cmd, timeout=None):
        calls.append(cmd)
        out.write_bytes(b"joined")
        return 0, b""
    parts = [tmp_path / "parts" / n for n in ("a.mkv", "b.mkv")]
    parts[0].parent.mkdir()
    for p in parts:
        p.write_bytes(b"abc")
    assert obsrec.merge_files([str(p) for p in parts], str(out), "ffmpeg", run=run_made) is True
    assert planted.read_bytes() == b"keep me" and calls[0][calls[0].index("-i") + 1] != str(planted)
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted([out.name, planted.name, "parts"])   # the list is gone


def test_prune_goes_for_farming_and_short_rounds_first_and_marked_last(tmp_path):
    folder = str(tmp_path)
    recs = []
    spec = [("old.mkv", 0.0, {}), ("farm.mkv", 100.0, {"farming": True}),
            ("short.mkv", 200.0, {"end": 200.0 + 120}), ("marked.mkv", 50.0, {"marks": [12.5]}),
            ("long.mkv", 300.0, {"end": 300.0 + 900})]
    for name, t, kw in spec:
        with open(os.path.join(folder, name), "wb") as f:
            f.write(b"\0" * 100)
        recs.append(obsrec.Recording(t=t, file=name, **kw))
    assert [obsrec.prune_rank(r) for r in recs] == [1, 0, 0, 2, 1]
    left, deleted = obsrec.prune(folder, recs, limit=150, reserve=0, free=10 ** 9)
    assert deleted == ["farm.mkv", "short.mkv", "old.mkv", "long.mkv"] and [r.file for r in left] == ["marked.mkv"]


def test_space_counts_the_index_and_the_drive(tmp_path):
    folder = str(tmp_path)
    for name in ("a.mkv", "b.mkv"):
        with open(os.path.join(folder, name), "wb") as f:
            f.write(b"\0" * 100)
    recs = [obsrec.Recording(t=5.0, file="a.mkv", size=100), obsrec.Recording(t=3.0, file="b.mkv", size=100, marks=[1.0])]
    obsrec.save_index(folder, recs)
    sp = obsrec.space(folder)
    assert sp.count == 2 and sp.used == 200 and sp.oldest == 3.0 and sp.marked == 1 and sp.folder == folder
    assert sp.free > 0 and sp.total >= sp.free and sp.t > 0
    assert obsrec.space(None).folder == "" and obsrec.space(None).count == 0


def test_space_reads_the_index_only_when_it_changed(tmp_path, monkeypatch):
    """1.34.1 (review P6): the recorder asks every 10 s – an unchanged index is not parsed again; a rewrite (even of
    the same size: save_index replaces the file) is; the drive is asked each time."""
    folder = str(tmp_path)
    obsrec.save_index(folder, [obsrec.Recording(t=5.0, file="a.mkv", size=100)])
    reads = []
    from fogscout import recindex                  # 1.38.35: space() and load_index live in recindex
    real = recindex.load_index
    monkeypatch.setattr(recindex, "load_index", lambda f: reads.append(f) or real(f))
    first = obsrec.space(folder)
    again = obsrec.space(folder)
    assert len(reads) == 1 and (again.count, again.used, again.oldest) == (first.count, first.used, first.oldest)
    assert again.t >= first.t
    obsrec.save_index(folder, [obsrec.Recording(t=6.0, file="b.mkv", size=100, marks=[2.0])])   # same size
    changed = obsrec.space(folder)
    assert len(reads) == 2 and changed.oldest == 6.0 and changed.marked == 1
    handed = obsrec.space(folder, [obsrec.Recording(t=1.0, file="c.mkv", size=7)])
    assert handed.used == 7 and len(reads) == 2                  # recs handed in: counted, never kept
    assert obsrec.space(folder).used == 100 and len(reads) == 2
    os.remove(os.path.join(folder, obsrec.INDEX))
    assert obsrec.space(folder).count == 0 and len(reads) == 3


def test_the_f8_hotkey_and_the_overview_tile_exist():
    from types import SimpleNamespace
    from fogscout import config, hotkeys, overview, qt_window
    from fogscout.app_hotkeys import HOTKEY_LABELS
    assert config.DEFAULTS["hotkeys"]["mark_clip"] == "f8" and hotkeys.game_only("f8")
    assert "mark_clip" in dict(HOTKEY_LABELS) and "st.hk.mark_clip" in qt_window.page_keys("settings")
    app = SimpleNamespace(settings={"rec_on": False}, recorder=SimpleNamespace(space=obsrec.Space()))
    assert overview.recordings(app) is None
    app.settings = {"rec_on": True, "rec_folder": "D:\\DBD"}
    assert "gemessen" in overview.recordings(app).sub           # not measured yet
    app.recorder.space = obsrec.Space(t=1.0)
    f = overview.recordings(app)
    assert f.action == "rec_setup" and "nicht angeschlossen" in f.sub
    gb = 1024 ** 3
    app.recorder.space = obsrec.Space(free=900 * gb, total=1000 * gb, used=60 * gb, count=2, oldest=1.0,
                                      marked=1, folder="D:\\DBD", t=1.0)
    f = overview.recordings(app)
    assert f.value == "900 GB frei" and "2 Runden" in f.sub and "60 GB" in f.sub and "1 mit Marke" in f.sub
    assert f.action == "" and abs(f.frac - 0.1) < 1e-9 and f.colour is None
    app.recorder.space.free = 6 * gb
    assert overview.recordings(app).colour is not None


# ------------------------------------------------------------------ 1.5: tab "Aufnahmen"
def test_select_recordings_filters_the_index():
    R = obsrec.Recording
    recs = [R(t=10.0, file="a.mkv", label="Coal Tower", role="killer"),
            R(t=20.0, file="b.mkv", label="Gas Heaven", role="survivor", marks=[3.0]),
            R(t=30.0, file="c.mkv", label="Coal Tower", role="killer", farming=True, keep=True),
            R(t=40.0, file="d.mkv", label="Coal Tower", role="killer", extra={"bad": "leer"})]
    files = lambda out: [r.file for r in out]  # noqa: E731
    assert files(obsrec.select_recordings(recs)) == ["d.mkv", "c.mkv", "b.mkv", "a.mkv"]       # newest first
    assert files(obsrec.select_recordings(recs, since=25.0)) == ["d.mkv", "c.mkv"]
    assert files(obsrec.select_recordings(recs, map_label="Gas Heaven")) == ["b.mkv"]
    assert files(obsrec.select_recordings(recs, role="killer")) == ["d.mkv", "c.mkv", "a.mkv"]   # 1.11.5: farming counts
    assert files(obsrec.select_recordings(recs, role="killer", hide_farming=True)) == ["d.mkv", "a.mkv"]
    assert files(obsrec.select_recordings(recs, role="farming")) == ["c.mkv"]
    assert files(obsrec.select_recordings(recs, hide_farming=True)) == ["d.mkv", "b.mkv", "a.mkv"]
    assert files(obsrec.select_recordings(recs, only="marked")) == ["b.mkv"]
    assert files(obsrec.select_recordings(recs, only="kept")) == ["c.mkv"]
    assert files(obsrec.select_recordings(recs, only="bad")) == ["d.mkv"]


def test_keep_and_delete_from_the_tab_go_through_the_recorder(tmp_path):
    """1.5: the tab never writes the index itself – the recorder thread does (one writer); deleting removes only
    the files the entry names."""
    folder = str(tmp_path)
    for name in ("a.mkv", "a (Vorlauf).mkv", "b.mkv", "someone-elses.mkv"):
        with open(os.path.join(folder, name), "wb") as f:
            f.write(b"\0" * 10)
    obsrec.save_index(folder, [obsrec.Recording(t=1.0, file="a.mkv", pre="a (Vorlauf).mkv"),
                               obsrec.Recording(t=2.0, file="b.mkv")])
    posted = []
    r = obsrec.Recorder(lambda kind, **d: posted.append((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=folder)
    r._set_keep(2.0, True)
    assert [x.keep for x in obsrec.load_index(folder)] == [False, True]
    assert posted[-1] == ("changed", {"what": "keep", "t": 2.0, "on": True, "file": "b.mkv"})
    r._set_keep(99.0, True)                                   # unknown: nothing happens
    r._delete_one(1.0)
    assert sorted(os.listdir(folder)) == ["b.mkv", obsrec.INDEX, "someone-elses.mkv"]
    assert [x.file for x in obsrec.load_index(folder)] == ["b.mkv"]
    kinds = [k for k, _d in posted]
    assert kinds[-2:] == ["changed", "deleted"] and posted[-1][1] == {"files": ["a.mkv", "a (Vorlauf).mkv"], "manual": True}
    r.cfg.folder = os.path.join(folder, "gone")                # drive missing: a warning, nothing written
    r._delete_one(2.0)
    assert posted[-1][0] == "warn" and os.path.exists(os.path.join(folder, "b.mkv"))
    # the thread takes the same commands
    r.cfg.folder = folder
    r.start()
    r.set_keep(2.0, False)
    r.delete(2.0)
    r.quit()
    r.join(timeout=5)
    assert not os.path.exists(os.path.join(folder, "b.mkv")) and obsrec.load_index(folder) == []


# ------------------------------------------------------------------ 1.5.3: farming subfolder, paths stay inside
def test_index_paths_stay_inside_the_folder():
    f = os.path.join("D", "DBD") if os.name == "nt" else "/d/DBD"
    assert obsrec.rel_path(f, "a.mkv") == os.path.join(f, "a.mkv")
    assert obsrec.rel_path(f, "Farming/a.mkv") == os.path.join(f, "Farming", "a.mkv")
    assert obsrec.rel_path(f, "Farming\\a.mkv") == os.path.join(f, "Farming", "a.mkv")
    for bad in ("", "../a.mkv", "Farming/../a.mkv", "/etc/passwd", "C:\\x.mkv", "a/b/c.mkv", "./a.mkv"):
        assert obsrec.rel_path(f, bad) is None, bad


def test_farming_rounds_go_into_their_own_subfolder_and_are_pruned_and_deleted_there(obs, tmp_path):
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=False, farming_days=0)   # rounds of 1970: not expired here
    r._begin({"t": 1.0, "label": "Coal Tower", "role": "killer", "killer": "Nurse"})
    r._finish({"farming": True})                                     # known at the end (region) counts too
    r._begin({"t": 2.0, "label": "Gas Heaven", "role": "survivor"})
    r._finish({})
    recs = obsrec.load_index(folder)
    assert [x.file.split("/")[0] for x in recs] == ["Farming", "1970-01-01 01-00 Gas Heaven – Survivor.mkv"] \
        or [x.file.startswith("Farming/") for x in recs] == [True, False]
    farm = next(x for x in recs if x.farming)
    assert os.path.exists(os.path.join(folder, "Farming", farm.file.split("/", 1)[1]))
    # room needed: the farming round goes first – from inside the subfolder
    left, deleted = obsrec.prune(folder, recs, limit=len(ROUND_BYTES) + 10, reserve=0, free=10 ** 12)
    assert deleted == [farm.file] and not os.path.exists(obsrec.rel_path(folder, farm.file)) and len(left) == 1
    # the switch off: farming rounds stay among the others
    r.cfg.farming_sub = False
    r._begin({"t": 3.0, "label": "The Game", "role": "killer", "farming": True})
    r._finish({})
    assert all("/" not in x.file for x in obsrec.load_index(folder) if x.t == 3.0)
    # delete from the tab reaches into the subfolder
    r.cfg.farming_sub = True
    r._begin({"t": 4.0, "label": "Ormond", "role": "killer", "farming": True})
    r._finish({})
    hit = next(x for x in obsrec.load_index(folder) if x.t == 4.0)
    assert hit.file.startswith("Farming/")
    r._delete_one(4.0)
    assert not os.path.exists(obsrec.rel_path(folder, hit.file)) and all(x.t != 4.0 for x in obsrec.load_index(folder))


# ------------------------------------------------------------------ 1.5.4: the replay is picked up when OBS is done
def test_the_pre_roll_is_waited_for_when_obs_saves_it_slowly(tmp_path):
    """1.5.4 (user: files named "Replay_…" stayed behind): OBS writes the replay buffer asynchronously – the
    recorder polls until the path changes and the file exists instead of taking whatever OBS names 0.3 s later."""
    obs = FakeObs(record_dir=str(tmp_path), replay=True, replay_delay=3)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=True, merge=False)
        r._begin({"t": 1.0, "label": "A", "role": "killer", "killer": "Hag"})
        assert r.active["pre"].endswith("Replay_1.mkv")              # this save's file, not the old one
        assert [k for k, _d in obs.requests].count("GetLastReplayBufferReplay") >= 4
        r._finish({})
        rec = obsrec.load_index(str(tmp_path))[0]
        assert rec.pre.endswith("(Vorlauf).mkv") and not os.path.exists(os.path.join(str(tmp_path), "Replay_1.mkv"))
    finally:
        obs.stop()


def test_the_timer_field_and_the_dot_keep_their_place_while_the_seconds_run():
    """1.5.4 (user: "die Zeit und der Punkt werden immer grösser und kleiner"): digits are proportional – the
    field is measured with the widest ("0"), so the block and the dot never move between 11:11 and 00:00."""
    from PIL import Image
    from fogscout import overlay_win32, skin
    pic = Image.new("RGBA", (400, 300), (0, 0, 0, 0))
    a = overlay_win32.add_info(pic.copy(), "11:11", "", 480, rec=True)
    b = overlay_win32.add_info(pic.copy(), "00:00", "", 480, rec=True)
    assert a.size == b.size and _reds(a) == _reds(b)                       # same dot pixels
    body = Image.new("RGBA", (300, 200), (40, 40, 60, 255))
    for style in ("glass", "chips", "line"):
        ca = skin.map_card(body, "Coal Tower", "MacMillan", "11:11", "", "", "", None, (), 480, style, "#c9a227", rec=True)
        cb = skin.map_card(body, "Coal Tower", "MacMillan", "00:00", "", "", "", None, (), 480, style, "#c9a227", rec=True)
        assert ca.size == cb.size and _reds(ca) == _reds(cb), style
    # the chip of the timer alone has one width for every time of the same length
    assert skin.chip("11:11", 1.0, width_text="00:00").width == skin.chip("00:00", 1.0, width_text="00:00").width


def test_an_unreadable_globe_crop_is_kept_for_a_look(tmp_path):
    import numpy as np
    from types import SimpleNamespace
    from fogscout import worker
    fake = SimpleNamespace(root_dir=str(tmp_path), data_dir=str(tmp_path))      # 1.30.1: debug/ in the data folder
    img = np.zeros((20, 40, 3), dtype=np.uint8)
    for i in range(worker.GLOBE_KEPT + 3):
        worker.DetectionWorker._save_globe(fake, img, "cancel")
        time.sleep(0.001)
    files = os.listdir(os.path.join(str(tmp_path), "debug", "lobby"))
    assert files and len(files) <= worker.GLOBE_KEPT and all("-crossplay-cancel.webp" in f for f in files)


def test_a_farming_mark_from_the_statistics_moves_the_recording(tmp_path):
    folder = str(tmp_path)
    for name in ("a.mkv", "a (Vorlauf).mkv"):
        with open(os.path.join(folder, name), "wb") as f:
            f.write(b"\0" * 10)
    obsrec.save_index(folder, [obsrec.Recording(t=1.0, file="a.mkv", pre="a (Vorlauf).mkv")])
    posted = []
    r = obsrec.Recorder(lambda kind, **d: posted.append((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=folder, farming_sub=True)
    r._set_farming(1.0, True)
    rec = obsrec.load_index(folder)[0]
    assert rec.farming and rec.file == "Farming/a.mkv" and rec.pre == "Farming/a (Vorlauf).mkv"
    assert os.path.exists(os.path.join(folder, "Farming", "a.mkv")) and not os.path.exists(os.path.join(folder, "a.mkv"))
    assert posted[-1][0] == "changed" and posted[-1][1]["what"] == "farming"
    r._set_farming(1.0, False)                                  # back to the main folder
    rec = obsrec.load_index(folder)[0]
    assert not rec.farming and rec.file == "a.mkv" and os.path.exists(os.path.join(folder, "a (Vorlauf).mkv"))
    r.cfg.farming_sub = False                                   # switch off: only the flag changes
    r._set_farming(1.0, True)
    rec = obsrec.load_index(folder)[0]
    assert rec.farming and rec.file == "a.mkv"
    r._set_farming(99.0, True)                                  # unknown round: nothing happens
    assert len(obsrec.load_index(folder)) == 1


# ------------------------------------------------------------------ 1.6
def test_the_match_start_comes_after_the_loading_screen_of_a_found_lobby_only():
    from fogscout.matchstart import MatchStart
    m = MatchStart()
    assert not m.update(0, True, True, False)                       # not armed: a loading screen does nothing
    m.arm(10)
    seq = [(11, False, False, True),    # lobby, READY pressed
           (12, True, True, False), (13, True, True, False),        # loading screen
           (14, False, True, False),                                 # black in between
           (15, False, False, False), (16, False, False, False)]     # the match
    fired = [t for t, bar, dark, btn in seq if m.update(t, bar, dark, btn)]
    assert fired == [16] and not m.armed and m.started_t == 16
    assert not m.update(30, True, True, False) and not m.update(31, False, False, False)   # back to the menus
    m.arm(40)                                                        # bright lobby looks without a loading screen
    assert not any(m.update(t, False, False, False) for t in range(41, 50))
    m.arm(60)                                                        # loading screen, then a lobby again (dodge)
    for t in (61, 62):
        m.update(t, True, True, False)
    m.update(63, False, False, True)
    assert not m.update(64, False, False, False) and not m.update(65, False, False, False)
    m.arm(0)
    assert not m.update(16 * 60, True, True, False) and not m.armed  # an old lobby arms nothing any more


def test_the_banner_names_the_recording_started_at_the_loading_screen(obs, tmp_path):
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=True, early=True)
    r._begin_early({"t": 100.0, "role": "survivor", "farming": True})
    assert r.active["early"] and ("SaveReplayBuffer", {}) not in obs.requests     # no pre-roll, no lobby
    r._mark()
    r._begin({"t": 130.0, "map_id": "coal", "label": "Coal Tower", "role": "survivor", "killer": "",
              "farming": False})
    starts = [k for k, _d in obs.requests].count("StartRecord")
    assert starts == 1 and not r.active["early"] and r.active["t"] == 130.0 and r.active["farming"]
    assert len(r.active["marks"]) == 1
    r._finish({})
    rec = obsrec.load_index(folder)[0]
    assert rec.t == 130.0 and rec.label == "Coal Tower" and rec.farming and rec.file.startswith("Farming/")
    # off: the loading screen starts nothing
    r.cfg.early = False
    r._begin_early({"t": 200.0})
    assert r.active is None


def test_the_recording_starts_with_the_loading_screen_and_waits_for_the_banner_from_the_spawn_on(obs, tmp_path):
    """FSC-0102: with the replay buffer running OBS begins the file seconds after the start – they are in the loading screen."""
    r, _posted = _recorder(obs, str(tmp_path), pre=False)
    starts = lambda: [k for k, _d in obs.requests].count("StartRecord")      # noqa: E731
    r._command("early", {"t": 100.0})
    assert starts() == 1 and r.active["early"]
    r.active["since"] -= obsrec.EARLY_WAIT_S - 5                              # a long loading screen
    r._command("early", {"t": 130.0, "spawn": True})
    r.active["since"] -= 60
    r._watchdog()
    r._command("early_off", None)                                             # the match has begun: a lobby look means nothing
    r._command("start", {"t": 160.0, "label": "Coal Tower"})
    assert starts() == 1 and not r.active["early"] and r.active["t"] == 160.0
    r._finish({})
    assert [x.label for x in obsrec.load_index(str(tmp_path))] == ["Coal Tower"]
    r._command("early", {"t": 300.0, "spawn": True})                          # OBS was not there at the loading screen
    assert starts() == 2 and r.active["spawn"]


def test_a_loading_screen_that_leads_back_to_the_lobby_ends_its_recording(obs, tmp_path):
    r, _posted = _recorder(obs, str(tmp_path), pre=False)
    r._command("early_off", None)                                             # nothing on air
    r._command("early", {"t": 100.0, "role": "killer"})
    r._command("early_off", None)
    [rec] = obsrec.load_index(str(tmp_path))
    assert r.active is None and rec.label == "Match nicht gestartet" and os.path.exists(os.path.join(str(tmp_path), rec.file))
    r._command("start", {"t": 200.0, "label": "A"})                           # a round on air is not touched
    r._command("early_off", None)
    assert r.active["label"] == "A"


def test_a_recording_from_the_loading_screen_without_a_banner_is_filed_as_it_is(obs, tmp_path, monkeypatch):
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=False)
    r._begin_early({"t": 100.0, "role": "killer", "killer": "Nurse"})
    monkeypatch.setattr(obsrec, "EARLY_WAIT_S", -1)
    r._watchdog()
    assert r.active is None
    rec = obsrec.load_index(folder)[0]
    assert rec.label == "Unbekannte Map" and os.path.exists(os.path.join(folder, rec.file))
    # a banner long after the start is a new round: the old one is closed first
    r._begin_early({"t": 300.0})
    r.active["since"] -= 10 ** 4
    monkeypatch.setattr(obsrec, "EARLY_WAIT_S", 180)
    r._begin({"t": 400.0, "label": "B"})
    assert [k for k, _d in obs.requests].count("StopRecord") == 2 and r.active["t"] == 400.0


def test_the_sound_sources_are_created_once_and_switched(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    c = r._client()
    try:
        r._audio(c)
        dbd, disc = obsrec.AUDIO_APPS["dbd"][0], obsrec.AUDIO_APPS["discord"][0]
        assert obs.inputs[dbd]["inputKind"] == obsrec.AUDIO_KIND and obs.inputs[dbd]["sceneName"] == "Szene"
        assert obs.inputs[dbd]["inputSettings"]["window"].endswith(":DeadByDaylight-Win64-Shipping.exe")
        assert obs.inputs[dbd]["inputSettings"]["priority"] == obsrec.AUDIO_PRIORITY_EXE
        assert not obs.inputs[dbd]["muted"] and not obs.inputs[disc]["muted"]
        assert obs.inputs["Desktop-Audio"]["muted"] and obs.inputs["Mic/Aux"]["muted"]
        r.cfg.audio_discord, r.cfg.audio_mic = False, True
        r._audio(c)
    finally:
        c.close()
    assert [k for k, _d in obs.requests].count("CreateInput") == 2           # not created again
    assert obs.inputs[disc]["muted"] and not obs.inputs["Mic/Aux"]["muted"]
    assert "CreateSceneItem" not in [k for k, _d in obs.requests]           # in the scene already: left alone
    obs.requests.clear()
    r._game = True
    r.cfg.audio = False
    r._audio_now()                                                           # switched off: OBS is left alone
    assert not obs.requests


def test_only_dbd_is_on_the_game_track_and_the_other_sources_on_the_background_track(obs, tmp_path):
    """1.8.19 (user: "es soll wirklich nur DBD aufnehmen und Hintergrundprogramme separat"): OBS puts a new source
    on all six tracks – Spotify, the browser or a source of the user's own landed on game, Discord and microphone.
    They go to track 5 (background; tracks 1 and 6 stay), the desktop sound (it holds DBD and Discord too) to track
    1 only; a source without sound is left alone; set once; switched off, nothing is touched."""
    obs.inputs.update({"Spotify": {"muted": False},
                       "Browser": {"muted": False, "tracks": dict(ALL_TRACKS, **{"1": False})},
                       "Spielaufnahme": {"muted": False, "video": True}})
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    c = r._client()
    try:
        r._audio(c)
        bg = {"2": False, "3": False, "4": False, "5": True}
        assert obs.inputs["Spotify"]["tracks"] == dict(ALL_TRACKS, **bg)
        assert obs.inputs["Browser"]["tracks"] == dict(ALL_TRACKS, **bg, **{"1": False})        # its own 1 stays
        assert "tracks" not in obs.inputs["Spielaufnahme"]
        dbd = obs.inputs[obsrec.AUDIO_APPS["dbd"][0]]["tracks"]
        assert [n for n in "12345" if dbd[n]] == ["1", "2"]                                      # the game: only DBD
        assert [n for n in "12345" if obs.inputs["Desktop-Audio"]["tracks"][n]] == ["1"]
        obs.requests.clear()
        r._audio(c)
        assert not [d for k, d in obs.requests if k == "SetInputAudioTracks"
                    and d["inputName"] in ("Spotify", "Browser")]                                # set once
        obs.inputs["Spotify"]["tracks"] = dict(ALL_TRACKS)
        r.cfg.tracks = False
        r._audio(c)
        assert obs.inputs["Spotify"]["tracks"] == ALL_TRACKS                                     # off: left alone
    finally:
        c.close()


def test_the_game_source_follows_the_epic_or_steam_window_obs_offers(obs, tmp_path):
    """1.8.20 (user plays on Epic: "Spiel – still"): the source was made for the Steam executable; OBS's own window
    list says which one runs – the source follows it (once), Discord PTB too; nothing listed = left alone."""
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    dbd, disc = obsrec.AUDIO_APPS["dbd"][0], obsrec.AUDIO_APPS["discord"][0]
    c = r._client()
    try:
        r._audio(c)                                         # nothing running: the Steam default stays
        assert obs.inputs[dbd]["inputSettings"]["window"].endswith(":DeadByDaylight-Win64-Shipping.exe")
        obs.windows = ["Explorer:CabinetWClass:explorer.exe", "DeadByDaylight  :UnrealWindow:DeadByDaylight-EGS-Shipping.exe",
                       "Discord:Chrome_WidgetWin_1:DiscordPTB.exe"]
        r._audio(c)
        assert obs.inputs[dbd]["inputSettings"]["window"] == obs.windows[1]
        assert obs.inputs[disc]["inputSettings"]["window"] == obs.windows[2]
        assert obs.inputs[dbd]["inputSettings"]["priority"] == obsrec.AUDIO_PRIORITY_EXE
        obs.requests.clear()
        r._audio(c)
        assert "SetInputSettings" not in [k for k, _d in obs.requests]                   # already right: once
        obs.windows = ["Launcher:Chrome_WidgetWin_1:DeadByDaylight.exe",
                       "DeadByDaylight  :UnrealWindow:DeadByDaylight-WinGDK-Shipping.exe"]      # Microsoft Store
        r._audio(c)
        assert obs.inputs[dbd]["inputSettings"]["window"] == obs.windows[1]              # the game, not a launcher
    finally:
        c.close()


def test_a_sound_source_missing_from_the_scene_on_air_is_put_back_into_it(obs, tmp_path):
    """1.8.18 (user: "Discord hört man gar nicht"): an application audio source is recorded only while it is in
    the scene on air – created once in another scene, its track stayed silent. A wanted one is added to the
    program scene, a hidden one shown again; an unwanted one is left where it is."""
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    dbd, disc = obsrec.AUDIO_APPS["dbd"][0], obsrec.AUDIO_APPS["discord"][0]
    c = r._client()
    try:
        r._audio(c)
        obs.scenes = {"Szene": [{"sourceName": dbd, "sceneItemId": 7, "sceneItemEnabled": False}]}
        r._audio(c)                                         # Discord gone from the scene, DBD hidden
        names = [(i["sourceName"], i["sceneItemEnabled"]) for i in obs.scenes["Szene"]]
        assert (dbd, True) in names and (disc, True) in names and len(names) == 2
        obs.requests.clear()
        r._audio(c)
        assert not {"CreateSceneItem", "SetSceneItemEnabled"} & {k for k, _d in obs.requests}   # in place now
        obs.scenes = {"Szene": []}
        r.cfg.audio_discord = False
        r._audio(c)
        assert [i["sourceName"] for i in obs.scenes["Szene"]] == [dbd]                   # Discord not wanted
    finally:
        c.close()


def test_every_source_gets_its_own_track_and_the_profile_is_only_read(obs, tmp_path):
    """1.8.6: every source on track 1 (everything) and its own track – game + desktop 2, Discord 3, microphone 4;
    the profile is read, never written – a hint names what to tick when OBS is not in the advanced mode with
    tracks 1 to 5 (1.8.19: the desktop sound on track 1 only)."""
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    dbd, disc = obsrec.AUDIO_APPS["dbd"][0], obsrec.AUDIO_APPS["discord"][0]
    c = r._client()
    try:
        r._audio(c)
        on = lambda *ns: dict(ALL_TRACKS, **{str(n): n in ns for n in range(1, 6)})    # noqa: E731
        assert obs.inputs[dbd]["tracks"] == on(1, 2) and obs.inputs["Desktop-Audio"]["tracks"] == on(1)
        assert obs.inputs[disc]["tracks"] == on(1, 3) and obs.inputs["Mic/Aux"]["tracks"] == on(1, 4)
        kinds = [k for k, _d in obs.requests]
        assert "GetProfileParameter" in kinds and not [k for k in kinds if "Profile" in k and k.startswith("Set")]
        assert "Erweitert" not in r.status                                       # profile fine: no hint
        obs.profile[("Output", "Mode")] = "Simple"
        r._audio(c)
        assert "Ausgabemodus „Erweitert“" in r.status and "Audiospur 1 bis 5" in r.status
        assert _drain(posted)[-1] == ("status", {"text": r.status, "ok": False})
        obs.profile[("Output", "Mode")], obs.profile[("AdvOut", "RecTracks")] = "Advanced", "3"
        r.status = ""
        r._audio(c)
        assert "Audiospur 1 bis 5" in r.status                                   # advanced, but only tracks 1 + 2
        obs.requests.clear()
        r.cfg.tracks = False
        r._audio(c)
        kinds = [k for k, _d in obs.requests]
        assert "SetInputAudioTracks" not in kinds and "GetProfileParameter" not in kinds   # off: OBS left alone
    finally:
        c.close()
    assert obsrec.profile_hint("Advanced", "31") == "" == obsrec.profile_hint("advanced", "63")
    assert obsrec.profile_hint("Simple", "1") and obsrec.profile_hint("Advanced", "15") and obsrec.profile_hint("Advanced", "")
    assert obsrec.profile_hint("Advanced", "x") and obsrec.profile_hint("", "")


def test_the_audio_graph_mixes_the_wanted_sources_from_the_tracks():
    """1.8.6 (pure): one track as it is = plain map (stream copy stays possible), levels or several sources =
    volume/amix graph, nothing = no sound, a 1.8.5 two-track file = all or all-but-Discord."""
    g = obsrec.audio_graph
    assert g(4, None) == ("", "0:a?") and g(1, {"dbd": 1.0}) == ("", "0:a?")
    assert g(4, {"dbd": 1.0, "discord": 0, "mic": 0}) == ("", "0:a:1")
    assert g(4, {"dbd": 0, "discord": 0, "mic": 1.0}) == ("", "0:a:3")
    assert g(3, {"dbd": 0, "discord": 0, "mic": 1.0}) == ("", None)            # no microphone track in the file
    assert g(4, {"dbd": 0, "discord": 0, "mic": 0}) == ("", None)
    assert g(4, {"dbd": 0.5}) == ("[0:a:1]volume=0.500[aout]", "[aout]")
    flt, amap = g(4, {"dbd": 1.0, "discord": 0.8, "mic": 1.5})
    assert amap == "[aout]" and flt == ("[0:a:1]volume=1.000[a0];[0:a:2]volume=0.800[a1];[0:a:3]volume=1.500[a2];"
                                        "[a0][a1][a2]amix=inputs=3:normalize=0[aout]")
    assert obsrec.track_sources(4) == {"dbd": 1, "discord": 2, "mic": 3} and obsrec.track_sources(3) == {"dbd": 1, "discord": 2}
    assert obsrec.track_sources(5) == {"dbd": 1, "discord": 2, "mic": 3, "other": 4}             # 1.8.19: background
    assert obsrec.audio_graph(5, {"dbd": 1.0, "discord": 0, "mic": 0, "other": 0}) == ("", "0:a:1")   # only DBD
    assert obsrec.audio_graph(5, {"dbd": 0, "discord": 0, "mic": 0, "other": 1.0}) == ("", "0:a:4")
    assert obsrec.track_sources(2) == {"dbd": 1, "discord": obsrec.LEGACY} and obsrec.track_sources(1) == {}
    assert g(2, {"dbd": 1.0, "discord": 1.0}) == ("", "0:a:0") and g(2, {"dbd": 1.0, "discord": 0}) == ("", "0:a:1")
    assert g(2, {"dbd": 0, "discord": 0}) == ("", None) and g(2, {"dbd": 0.5, "discord": 0}) == ("[0:a:1]volume=0.500[aout]", "[aout]")


def test_the_track_hint_stays_in_the_status_when_dbd_starts(obs, tmp_path):
    """1.8.7: "OBS bereit" used to overwrite the hint about the missing audio tracks right away – now it keeps it."""
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    obs.profile[("Output", "Mode")] = "Simple"
    r._game_changed(True)
    assert r.status.startswith("OBS bereit") and "Audiospur 1 bis 5" in r.status
    assert _drain(posted)[-1] == ("status", {"text": r.status, "ok": False})
    obs.profile[("Output", "Mode")] = "Advanced"
    r._game_changed(True)
    assert r.status == "OBS bereit – Runden werden aufgenommen"


def test_the_buffer_runs_for_instant_clips_without_a_pre_roll(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, buffer_auto=True)
    r._game_changed(True)
    assert obs.replay and r._buffer_ours


def _instant(tmp_path, monkeypatch, ffmpeg, streams=1, cut=None, length=b"  Duration: 00:00:45.00, start: 0.0\n", mask=0, **kw):
    """``mask``: the tracks OBS is known to write, for long enough."""
    if mask:
        monkeypatch.setattr(obsrec.Recorder, "_written_tracks", lambda self, c: mask)
        monkeypatch.setattr(obsrec.Recorder, "_sure_for", lambda self, t: 900.0)
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, clip_s=45, **kw)
        monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: ffmpeg)
        calls = []

        def run(args, timeout=0, stop=None):
            if args[-2] == "-i":                      # 1.8.5: the look at the file – this many audio tracks
                if obsrec.CLIPS_DIR not in args[-1]:  # (the look at the finished cut: not among the calls)
                    calls.append(args)
                return 1, length + b"".join(b"  Stream #0:%d: Audio: aac, 48000 Hz, stereo\n" % (n + 1) for n in range(streams))
            calls.append(args)
            if cut is not None:                       # FSC-0049: what ffmpeg does with the cut
                return cut(args)
            with open(args[-1], "wb") as f:
                f.write(b"clip")
            return 0, b""
        monkeypatch.setattr(obsrec, "_run", run)
        r._instant_clip({"label": "Coal Tower", "role": "killer", "killer": "Nurse"})
        return posted, calls
    finally:
        obs.stop()


def _clip_of(folder, args) -> str:
    """The clip a cut is for: the file ffmpeg writes, or the clip's name within that file's name."""
    name = re.search(r"\d{4}-\d\d-\d\d \d\d-\d\d .*\(Sofort-Clip\)\.mp4", os.path.basename(args[-1])).group(0)
    return os.path.join(folder, obsrec.CLIPS_DIR, name)


def test_f8_never_writes_over_a_file_that_took_the_clips_name(tmp_path, monkeypatch):
    """FSC-0049 (docs/regeln/obs.md: clips with -n): the clip's name was free when it was chosen and is taken when
    ffmpeg writes – that file stays as it is and is not the clip; the cut gets the next free name."""
    taken = []

    def cut(args):
        taken.append(_clip_of(str(tmp_path), args))
        with open(taken[0], "wb") as f:                # someone else's file, a moment before ffmpeg writes
            f.write(b"someone else's")
        if "-n" in args and os.path.exists(args[-1]):
            return 0, b"File '%s' already exists. Exiting.\n" % args[-1].encode("utf-8")   # so ffmpeg 7.1 ends: 0
        with open(args[-1], "wb") as f:
            f.write(b"clip")
        return 0, b""
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    kind, d = _drain(posted)[-1]
    with open(taken[0], "rb") as f:
        assert f.read() == b"someone else's"
    assert "-n" in calls[-1] and "-y" not in calls[-1]
    assert kind == "clip" and d["ok"] and d["file"].endswith("(Sofort-Clip) (2).mp4") and not d["whole"]
    with open(d["path"], "rb") as f:
        assert f.read() == b"clip"
    cdir = os.path.join(str(tmp_path), obsrec.CLIPS_DIR)
    assert sorted(os.listdir(cdir)) == sorted([os.path.basename(taken[0]), d["file"], obsrec.CLIPS_INDEX])
    assert [c.file for c in obsrec.load_clips(cdir)] == [d["file"]]
    shown = {c.file: c.adopted for c in obsrec.list_clips(cdir, [])}      # the page: the other one only by its name
    assert shown == {d["file"]: False, os.path.basename(taken[0]): True}
    assert not [f for f in os.listdir(str(tmp_path)) if f.startswith("Replay_")]   # cut: the buffer goes


def test_a_cut_that_fails_leaves_nothing_of_itself_and_takes_no_other_file_away(tmp_path, monkeypatch):
    """FSC-0049: only what this cut wrote is removed – an older clip and any other file in the folder stay."""
    cdir = tmp_path / obsrec.CLIPS_DIR
    cdir.mkdir()
    older = "2026-10-18 20-05 Gas Heaven – Survivor (Sofort-Clip).mp4"
    (cdir / older).write_bytes(b"an older clip")
    (cdir / "notes.txt").write_bytes(b"mine")

    def cut(args):
        with open(args[-1], "wb") as f:
            f.write(b"half a clip")
        return 1, b"Conversion failed!"
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    kind, d = _drain(posted)[-1]
    assert kind == "clip" and d["ok"] and d["file"].endswith("(Sofort-Clip).mkv")     # the whole buffer instead
    assert sorted(os.listdir(cdir)) == sorted([older, "notes.txt", d["file"], obsrec.CLIPS_INDEX])
    assert (cdir / older).read_bytes() == b"an older clip" and (cdir / "notes.txt").read_bytes() == b"mine"


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
def test_f8_with_real_ffmpeg_makes_the_clip_and_never_writes_over_a_file(tmp_path, monkeypatch):
    """FSC-0049: the real ffmpeg on a generated buffer file – the clip is a video of the last seconds; with the
    clip's name taken while ffmpeg runs, that file stays and the clip gets the next free name."""
    ff = obsrec.ffmpeg_exe()
    real, planted = obsrec._run, []

    def buffer_file(name):
        src = str(tmp_path / name)
        rc, err = real([ff, "-hide_banner", "-loglevel", "error", "-n", "-f", "lavfi", "-i",
                        "testsrc=duration=4:size=64x64:rate=10", "-f", "lavfi", "-i", "sine=frequency=300:duration=4",
                        "-c:v", "mpeg4", "-c:a", "aac", src], timeout=120)
        assert rc == 0, err
        return src

    def run(args, timeout=obsrec.FFMPEG_TIMEOUT, stop=None):
        if planted is not None and "-sseof" in args:
            planted.append(_clip_of(str(tmp_path), args))
            with open(planted[0], "wb") as f:
                f.write(b"someone else's")
        return real(args, timeout, stop)
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, clip_s=2)
        cdir = os.path.join(str(tmp_path), obsrec.CLIPS_DIR)
        monkeypatch.setattr(obsrec, "_run", run)
        monkeypatch.setattr(r, "_save_replay", lambda c: buffer_file("Replay_real_1.mkv"))
        r._instant_clip({"label": "Coal Tower", "role": "killer", "killer": "Nurse"})
        kind, d = _drain(posted)[-1]
        with open(planted[0], "rb") as f:
            assert f.read() == b"someone else's"
        assert kind == "clip" and d["ok"] and d["file"].endswith("(Sofort-Clip) (2).mp4") and not d["whole"]
        assert sorted(os.listdir(cdir)) == sorted([os.path.basename(planted[0]), d["file"], obsrec.CLIPS_INDEX])
        assert 1.5 <= obsrec.media_duration(d["path"], ff) <= 3.0                    # the last two seconds
        os.remove(planted[0])
        planted = None                                                               # and with the name free
        monkeypatch.setattr(r, "_save_replay", lambda c: buffer_file("Replay_real_2.mkv"))
        r._instant_clip({"label": "Coal Tower", "role": "killer", "killer": "Nurse"})
        kind, d2 = _drain(posted)[-1]
        assert kind == "clip" and d2["ok"] and d2["file"].endswith("(Sofort-Clip).mp4")
        assert sorted(os.listdir(cdir)) == sorted([d["file"], d2["file"], obsrec.CLIPS_INDEX])
        assert 1.0 <= obsrec.media_duration(d2["path"], ff) <= 3.5 and obsrec.audio_tracks(d2["path"], ff) == 1
        assert not [f for f in os.listdir(str(tmp_path)) if f.startswith("Replay_")]
    finally:
        obs.stop()


def test_f8_cuts_the_last_seconds_of_the_buffer_into_the_clips_folder(tmp_path, monkeypatch):
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg")
    kind, d = _drain(posted)[-1]
    cdir = os.path.join(str(tmp_path), obsrec.CLIPS_DIR)
    clips = sorted(os.listdir(cdir))
    assert kind == "clip" and d["ok"] and d["seconds"] == 45 and clips == [d["file"], obsrec.CLIPS_INDEX]
    assert d["file"].endswith("Coal Tower – Nurse (Sofort-Clip).mp4")
    [c] = obsrec.load_clips(cdir)                                    # 1.8.13: in the clips list with its round
    assert (c.file, c.kind, c.role, c.killer, c.label, c.seconds) == (d["file"], "instant", "killer", "Nurse",
                                                                       "Coal Tower", 45.0)
    cut = calls[-1]
    assert cut[cut.index("-sseof") + 1] == "-45" and "copy" in cut
    assert cut[cut.index("-map"):][:2] == ["-map", "0"]                            # one track: as it is
    assert not [f for f in os.listdir(str(tmp_path)) if f.startswith("Replay_")]   # our replay is gone


def test_the_f8_clip_mixes_its_sources_from_the_buffer_files_tracks(tmp_path, monkeypatch):
    """1.8.6: with the four tracks in the buffer file the instant clip keeps the chosen sources – game + microphone
    mixed (sound re-encoded, picture copied), one source as a plain stream copy, none = no sound. 1.11.4 (user:
    "es soll auch Discord-Sound etc. beinhalten in Clips"): by default every source the file carries. 1.14.4
    (user: "die normalen Videos haben mehrere Tonspuren, nur die Clips nicht"): behind the mix – the clip's first
    and only default track – the buffer's own tracks 2… follow as stream copies (the layout of a round's
    recording), so the clip editor mixes a clip like a round; the copies are never re-encoded."""
    def rest(cut):
        return cut[cut.index("-map"):cut.index("-avoid_negative_ts")]
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=5)
    cut = calls[-1]
    i = cut.index("-filter_complex")
    assert obsrec.DEFAULT_CLIP_SOURCES == obsrec.SOURCES
    assert cut[i + 1] == ("[0:a:1]volume=1.000[a0];[0:a:2]volume=1.000[a1];[0:a:3]volume=1.000[a2];"
                          "[0:a:4]volume=1.000[a3];[a0][a1][a2][a3]amix=inputs=4:normalize=0[aout]")
    assert rest(cut) == ["-map", "0:v", "-map", "[aout]", "-map", "0:a:1", "-map", "0:a:2", "-map", "0:a:3",
                         "-map", "0:a:4", "-c", "copy", "-c:a:0", "aac", "-b:a:0", "160k",
                         "-disposition:a:1", "0", "-disposition:a:2", "0", "-disposition:a:3", "0",
                         "-disposition:a:4", "0", "-disposition:a:0", "default"]
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=4, mask=15, clip_sources=("dbd", "mic"))
    cut = calls[-1]
    assert _drain(posted)[-1][1]["ok"] and calls[0][-2:] == ["-i", cut[cut.index("-i") + 1]]   # looked at the file
    i = cut.index("-filter_complex")
    assert cut[i + 1] == "[0:a:1]volume=1.000[a0];[0:a:3]volume=1.000[a1];[a0][a1]amix=inputs=2:normalize=0[aout]"
    assert rest(cut) == ["-map", "0:v", "-map", "[aout]", "-map", "0:a:1", "-map", "0:a:2", "-map", "0:a:3",
                         "-c", "copy", "-c:a:0", "aac", "-b:a:0", "160k", "-disposition:a:1", "0",
                         "-disposition:a:2", "0", "-disposition:a:3", "0", "-disposition:a:0", "default"]
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=4, mask=15, clip_sources=("dbd",))
    cut = calls[-1]                                              # one source: a plain copy, then the tracks
    assert "-filter_complex" not in cut
    assert rest(cut) == ["-map", "0:v", "-map", "0:a:1", "-map", "0:a:1", "-map", "0:a:2", "-map", "0:a:3",
                         "-c", "copy", "-disposition:a:1", "0", "-disposition:a:2", "0", "-disposition:a:3", "0",
                         "-disposition:a:0", "default"]
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=4, clip_sources=())
    cut = calls[-1]
    assert rest(cut) == ["-map", "0:v", "-an", "-c", "copy"]           # no source wanted: no sound at all
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=2)         # 1.8.5 file: track 1 = everything
    cut = calls[-1]                                                                 # (Discord wanted since 1.11.4)
    assert rest(cut) == ["-map", "0:v", "-map", "0:a:0", "-map", "0:a:1", "-c", "copy", "-disposition:a:1", "0",
                         "-disposition:a:0", "default"]
    posted, calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=2, mask=3, clip_sources=("dbd", "mic"))
    cut = calls[-1]                                                                 # all but Discord
    assert rest(cut)[:4] == ["-map", "0:v", "-map", "0:a:1"]
    assert obsrec.clip_sound_args(1, obsrec.SOURCES) == (["-map", "0"], ["-c", "copy"])


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
def test_the_f8_clip_keeps_the_buffers_tracks_behind_the_mix_with_real_ffmpeg(tmp_path):
    """1.14.4: the real ffmpeg on a generated buffer file with five audio tracks: the clip carries the mix as its
    first – and only default – audio track and the buffer's tracks 2–5 behind it as copies (same bitrate), the
    picture copied; the clip editor reads the round layout from it (track_sources)."""
    ff = obsrec.ffmpeg_exe()
    src = str(tmp_path / "Replay 2026-10-31 20-00-00.mp4")
    args = [ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=3:size=64x64:rate=10"]
    for hz in (200, 300, 400, 500, 600):
        args += ["-f", "lavfi", "-i", f"sine=frequency={hz}:duration=3"]
    args += ["-map", "0:v"] + [a for k in range(1, 6) for a in ("-map", f"{k}:a")] + ["-c:v", "mpeg4", "-c:a", "aac", src]
    rc, err = obsrec._run(args, timeout=120)
    assert rc == 0, err
    assert obsrec.audio_tracks(src, ff) == 5
    maps, codec = obsrec.clip_sound_args(5, obsrec.SOURCES)
    out = str(tmp_path / "clip.mp4")
    rc, err = obsrec._run([ff, "-hide_banner", "-loglevel", "error", "-y", "-sseof", "-1", "-i", src, *maps, *codec,
                           "-avoid_negative_ts", "make_zero", "-movflags", "+faststart", out], timeout=120)
    assert rc == 0, err
    _rc, info = obsrec._run([ff, "-hide_banner", "-i", out], timeout=30)
    audio = [m.group(0) for m in re.finditer(rb"Stream #0:\d+[^\n]*?: Audio:[^\n]*", info)]
    assert len(audio) == 5 and obsrec.audio_tracks(out, ff) == 5
    assert b"(default)" in audio[0] and not any(b"(default)" in a for a in audio[1:])
    assert all(b" 69 kb/s" in a for a in audio[1:]) and b" 69 kb/s" not in audio[0]   # copies keep their bitrate
    assert obsrec.track_sources(5) == {"dbd": 1, "discord": 2, "mic": 3, "other": 4}
    d = obsrec.media_duration(out, ff)
    assert d is not None and 0.8 <= d <= 2.3


def test_without_ffmpeg_the_whole_buffer_becomes_the_clip(tmp_path, monkeypatch):
    posted, calls = _instant(tmp_path, monkeypatch, None)
    kind, d = _drain(posted)[-1]
    assert d["ok"] and d["file"].endswith("(Sofort-Clip).mkv") and not calls
    assert sorted(os.listdir(os.path.join(str(tmp_path), obsrec.CLIPS_DIR))) == [d["file"], obsrec.CLIPS_INDEX]


def test_no_instant_clip_without_the_replay_buffer(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True)
    r._instant_clip({})
    kind, d = _drain(posted)[-1]
    assert kind == "clip" and not d["ok"] and "Wiederholungspuffer" in d["why"]


def test_the_clips_list_knows_the_programs_clips_and_their_rounds_and_filters_them(tmp_path):
    """1.8.13 (user: clips list, "filtern nach Killer/Survivor"): the clips index plus the program's older clips,
    told by their names (editor clip/still named after a recording, "(Sofort-Clip)"); someone else's file in the
    folder is not listed."""
    folder = str(tmp_path)
    cdir = obsrec.clips_dir(folder)
    os.makedirs(cdir)
    recs = [obsrec.Recording(t=100.0, file="2026-10-17 21-40 Coal Tower – Nurse.mkv", label="Coal Tower",
                             role="killer", killer="Nurse"),
            obsrec.Recording(t=200.0, file="Farming/2026-10-17 22-10 Badham – Survivor.mkv", label="Badham",
                             role="survivor", farming=True)]
    names = {"new.mp4": b"x" * 10,
             "2026-10-17 21-40 Coal Tower – Nurse – Clip 3m12s-3m40s.mp4": b"x" * 20,
             "2026-10-17 22-10 Badham – Survivor – Bild 1-02.5.png": b"x",
             "2026-10-18 20-05 Gas Heaven – Survivor (Sofort-Clip) (2).mp4": b"x",
             "2026-10-18 20-30 Ormond – Huntress (Sofort-Clip).mkv": b"x",
             "my own video.mp4": b"x", "notes.txt": b"x"}
    for n, data in names.items():
        with open(os.path.join(cdir, n), "wb") as f:
            f.write(data)
    obsrec.save_clips(cdir, [obsrec.Clip(file="new.mp4", t=500.0, kind="clip", source=100.0, label="Coal Tower",
                                         role="killer", killer="Nurse", seconds=12.5),
                             obsrec.Clip(file="gone.mp4", t=400.0)])               # its file was removed by hand
    clips = obsrec.list_clips(cdir, recs)
    by = {c.file: c for c in clips}
    assert set(by) == set(names) - {"my own video.mp4", "notes.txt"}
    assert (by["new.mp4"].size, by["new.mp4"].adopted, by["new.mp4"].seconds) == (10, False, 12.5)
    editor = by["2026-10-17 21-40 Coal Tower – Nurse – Clip 3m12s-3m40s.mp4"]
    assert (editor.kind, editor.source, editor.role, editor.killer, editor.adopted) == ("clip", 100.0, "killer",
                                                                                         "Nurse", True)
    still = by["2026-10-17 22-10 Badham – Survivor – Bild 1-02.5.png"]
    assert (still.kind, still.role, still.farming, still.label) == ("still", "survivor", True, "Badham")
    f8 = by["2026-10-18 20-05 Gas Heaven – Survivor (Sofort-Clip) (2).mp4"]
    assert (f8.kind, f8.label, f8.role, f8.killer) == ("instant", "Gas Heaven", "survivor", "")
    hunt = by["2026-10-18 20-30 Ormond – Huntress (Sofort-Clip).mkv"]
    assert (hunt.role, hunt.killer, hunt.label) == ("killer", "Huntress", "Ormond")
    assert [c.t for c in clips] == sorted((c.t for c in clips), reverse=True)    # newest first
    pick = lambda **kw: {c.file for c in obsrec.select_clips(clips, **kw)}          # noqa: E731
    assert pick(role="killer") == {"new.mp4", editor.file, hunt.file}
    assert pick(role="survivor") == {f8.file, still.file}                         # 1.11.5: farming counts
    assert pick(role="survivor", hide_farming=True) == {f8.file}                  # … until the switch hides it
    assert pick(role="farming") == {still.file}
    assert pick(killer="Nurse") == {"new.mp4", editor.file}
    assert pick(kind="still") == {still.file} and pick(kind="instant") == {f8.file, hunt.file}
    assert pick(since=600.0) == {c.file for c in clips if c.adopted}             # adopted: the file's time (now)


def test_only_the_programs_clips_are_deleted_and_saved_ones_join_the_list(tmp_path):
    folder = str(tmp_path)
    cdir = obsrec.clips_dir(folder)
    os.makedirs(cdir)
    for n in ("mine.mp4", "2026-10-18 20-05 Gas Heaven – Survivor (Sofort-Clip).mp4", "foreign.mp4"):
        with open(os.path.join(cdir, n), "wb") as f:
            f.write(b"x")
    r = obsrec.Recorder(lambda kind, **d: posted.append((kind, d)))
    posted = []
    r.folder = lambda: folder
    at = filekey.place_at(folder)
    r._add_clip({"file": "other.mp4", "kind": "clip", "role": "survivor", "label": "Badham", "seconds": 8.0,
                 "size": 999, "evil": 1}, filekey.of(folder, "Clips/mine.mp4", at))
    r._add_clip({}, filekey.of(folder, "Clips/not-there.mp4", at))               # not in Clips/: not listed
    [c] = obsrec.load_clips(cdir)
    assert (c.file, c.role, c.label, c.seconds, c.size) == ("mine.mp4", "survivor", "Badham", 8.0, 1)
    assert ("changed", {"what": "clip", "file": "mine.mp4"}) in posted
    for n in ("foreign.mp4", "../" + "foreign.mp4", obsrec.CLIPS_INDEX):          # someone else's / outside: never
        r._delete_clip(n)
    assert os.path.exists(os.path.join(cdir, "foreign.mp4")) and os.path.exists(os.path.join(cdir, obsrec.CLIPS_INDEX))
    r._delete_clip("2026-10-18 20-05 Gas Heaven – Survivor (Sofort-Clip).mp4")    # an older one of ours
    r._delete_clip("mine.mp4")
    assert sorted(os.listdir(cdir)) == [obsrec.CLIPS_INDEX, "foreign.mp4"] and obsrec.load_clips(cdir) == []
    assert [d["file"] for k, d in posted if k == "changed" and d["what"] == "clip_delete"] == [
        "2026-10-18 20-05 Gas Heaven – Survivor (Sofort-Clip).mp4", "mine.mp4"]


def test_farming_recordings_go_after_the_chosen_days_but_never_kept_or_marked_ones(obs, tmp_path):
    """1.8.23 (user's pick 4): farming recordings older than ``farming_days`` are deleted (index entries and their
    files only) – kept ones and ones with an F8 mark stay, ordinary rounds stay, 0 = never."""
    folder = str(tmp_path)
    os.makedirs(os.path.join(folder, obsrec.FARMING_DIR))
    now = time.time()
    day = 86400

    def rec(name, age, **kw):
        path = os.path.join(folder, *name.split("/"))
        with open(path, "wb") as f:
            f.write(ROUND_BYTES)
        return obsrec.Recording(t=now - age * day, file=name, **kw)
    recs = [rec("Farming/old.mkv", 10, farming=True), rec("Farming/new.mkv", 2, farming=True),
            rec("Farming/kept.mkv", 30, farming=True, keep=True), rec("Farming/marked.mkv", 30, farming=True, marks=[12.0]),
            rec("normal.mkv", 30)]
    assert [r.file for r in obsrec.expired_farming(recs, 7, now)] == ["Farming/old.mkv"]
    assert obsrec.expired_farming(recs, 0, now) == []
    with open(os.path.join(folder, "fremd.mkv"), "wb") as f:              # not the program's: never touched
        f.write(b"x")
    obsrec.save_index(folder, recs)
    r, posted = _recorder(obs, folder, farming_days=7)
    r._expire_farming()
    left = {x.file for x in obsrec.load_index(folder)}
    assert left == {"Farming/new.mkv", "Farming/kept.mkv", "Farming/marked.mkv", "normal.mkv"}
    assert not os.path.exists(os.path.join(folder, "Farming", "old.mkv")) and os.path.exists(os.path.join(folder, "fremd.mkv"))
    kinds = _drain(posted)
    assert ("deleted", {"files": ["Farming/old.mkv"], "farming": True, "days": 7}) in kinds
    r._expire_farming()                                                    # once an hour, not every tick
    r.cfg.farming_days = 1
    r._expire_farming(force=True)
    assert {x.file for x in obsrec.load_index(folder)} == {"Farming/kept.mkv", "Farming/marked.mkv", "normal.mkv"}


def test_a_recording_notes_which_sources_obs_had_on_their_own_track(obs, tmp_path):
    """1.8.23 (user's pick 3): the index entry says which sources were routed and switched on – the clip editor
    then shows "keine Quelle" for the background instead of "still"; with a background source it is there."""
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=False)
    c = r._client()
    try:
        r._audio(c)
    finally:
        c.close()
    r._begin({"t": 100.0, "label": "Coal Tower", "role": "killer"})
    r._finish({})
    assert obsrec.load_index(folder)[-1].extra["sources"] == ["dbd", "discord"]        # no mic, no background
    assert obsrec.load_index(folder)[-1].extra["tracks"] == 31                          # FSC-0021: the profile's tracks
    obs.inputs["Spotify"] = {"muted": False}
    r.cfg.audio_mic = True
    c = r._client()
    try:
        r._audio(c)
    finally:
        c.close()
    r._begin({"t": 200.0, "label": "Coal Tower", "role": "killer"})
    r._finish({})
    assert obsrec.load_index(folder)[-1].extra["sources"] == ["dbd", "discord", "mic", "other"]
    obs.profile[("Output", "Mode")] = "Simple"                               # FSC-0021: which tracks is not known
    c = r._client()
    try:
        r._audio(c)
    finally:
        c.close()
    r._begin({"t": 300.0, "label": "Coal Tower", "role": "killer"})
    r._finish({})
    assert "tracks" not in obsrec.load_index(folder)[-1].extra


def test_a_replay_buffer_not_enabled_in_obs_is_explained_and_f8_gets_an_answer(tmp_path):
    """1.8.32 (user's log while clipping: "Recording: GetReplayBufferStatus: Replay buffer is not available."): OBS
    answers 604 when its replay buffer is not enabled in the settings. F8 then gets "no clip" with how to enable
    it (before: no answer, the raw OBS text as status), the start with DBD and the connection test say it too."""
    obs = FakeObs(record_dir=str(tmp_path), replay=None)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, buffer_auto=True)
        r._instant_clip({"label": "Coal Tower"})
        got = _drain(posted)
        clip = [d for k, d in got if k == "clip"]
        assert clip and not clip[-1]["ok"] and "Wiederholungspuffer aktivieren" in clip[-1]["why"]
        assert "Wiederholungspuffer aktivieren" in r.status and "not available" not in r.status
        r._game_changed(True)
        assert r.status.startswith("OBS bereit") and "Wiederholungspuffer aktivieren" in r.status
        assert not r._buffer_ours and ("StartReplayBuffer", {}) not in obs.requests
        r._test()
        assert "Wiederholungspuffer in OBS nicht aktiviert" in r.status
        assert obsrec.buffer_missing(obsrec.ObsError("x", 604)) and not obsrec.buffer_missing(obsrec.ObsError("x", 204))
    finally:
        obs.stop()


# ------------------------------------------------------------------ 1.8.41: the DBD window, retried set-up
def test_the_dbd_window_is_set_up_in_obs_and_follows_the_launcher(obs, tmp_path):
    """1.8.41 (user: "dass das Programm es selber macht mit der Fenstererkennung und im OBS hinterlegen"): our own
    window capture of DBD in the scene on air – fitted to the canvas, priority "title, otherwise same type"
    (UnrealWindow: Steam, Epic and Store alike), Windows 10 capture; the user's own sources stay untouched."""
    obs.inputs["Bildschirmaufnahme"] = {"inputKind": "monitor_capture", "video": True}
    obs._item("Szene", "Bildschirmaufnahme")
    obs.windows = ["DeadByDaylight  :UnrealWindow:DeadByDaylight-EGS-Shipping.exe"]
    r, posted = _recorder(obs, str(tmp_path), pre=False, audio=False, window=True)
    r._game_changed(True)
    src = obs.inputs[obsrec.WINDOW_SOURCE]
    assert src["inputKind"] == "window_capture" and src["sceneName"] == "Szene"
    assert src["inputSettings"]["priority"] == obsrec.WINDOW_PRIORITY_CLASS == 0
    assert src["inputSettings"]["method"] == 2 and src["inputSettings"]["cursor"] is False
    assert src["inputSettings"]["window"] == obs.windows[0]                     # Epic, not the Steam default
    items = obs.scenes["Szene"]
    mine = next(i for i in items if i["sourceName"] == obsrec.WINDOW_SOURCE)
    assert items[-1] is mine and mine["transform"]["boundsType"] == "OBS_BOUNDS_SCALE_INNER"   # on top, fitted
    assert (mine["transform"]["boundsWidth"], mine["transform"]["boundsHeight"]) == (2560, 1440)
    assert items[0]["sceneItemEnabled"] and "transform" not in items[0]        # the monitor capture untouched
    assert not any(k in ("RemoveInput", "RemoveSceneItem") for k, _d in obs.requests)
    assert r.status.startswith("OBS bereit")
    # off: only hidden in the scene, never deleted; then on again: shown again, not created twice
    r.cfg.window = False
    r._game_changed(False)
    r._game_changed(True)
    assert not mine["sceneItemEnabled"] and obsrec.WINDOW_SOURCE in obs.inputs
    r.cfg.window = True
    r._game_changed(False)
    r._game_changed(True)
    assert mine["sceneItemEnabled"]
    assert [k for k, d in obs.requests if k == "CreateInput"].count("CreateInput") == 1


def test_the_overlay_picture_gets_an_image_source_placed_over_the_dbd_window(obs, tmp_path):
    """1.8.89 (user: "nur das DBD-Fenster aufnehmen und das Overlay im Spiel"): the window capture lacks our
    overlay – an image source of ours on top of it shows the picture obsoverlay writes, moved to where the overlay
    lies over the DBD window, scaled like the window item (3440×1440 fitted into a 2560×1440 canvas); the same
    place is not sent twice; off (or without the window capture) it is only hidden, never deleted."""
    file = str(tmp_path / "cache" / "obs-overlay.png")
    r, posted = _recorder(obs, str(tmp_path), pre=False, audio=False, window=True, overlay=True, overlay_file=file)
    r._game_changed(True)
    src = obs.inputs[obsrec.OVERLAY_SOURCE]
    assert src["inputKind"] == "image_source" and src["inputSettings"] == {"file": file, "unload": False}
    items = obs.scenes["Szene"]
    names = [i["sourceName"] for i in items]
    assert names.index(obsrec.OVERLAY_SOURCE) > names.index(obsrec.WINDOW_SOURCE)      # on top of the window
    mine = next(i for i in items if i["sourceName"] == obsrec.OVERLAY_SOURCE)
    assert "transform" not in mine                                                   # nothing shown yet
    sent = lambda: [d for k, d in obs.requests if k == "SetSceneItemTransform"           # noqa: E731
                    and d["sceneItemId"] == mine["sceneItemId"]]
    r._overlay_moved((20, 300, 400, 900))
    s = 2560 / 3440
    tf = mine["transform"]
    assert tf["boundsType"] == "OBS_BOUNDS_NONE" and tf["alignment"] == 5
    assert abs(tf["scaleX"] - s) < 1e-4 and abs(tf["scaleY"] - s) < 1e-4
    assert abs(tf["positionX"] - 20 * s) < 0.1 and abs(tf["positionY"] - ((1440 - 1440 * s) / 2 + 300 * s)) < 0.1
    r._overlay_moved((20, 300, 400, 900))                                   # the same place: nothing sent
    r._overlay_moved(None)                                                   # hidden: the picture is transparent
    assert len(sent()) == 1
    # the user moved the window item in OBS: the next check follows it
    win = next(i for i in items if i["sourceName"] == obsrec.WINDOW_SOURCE)
    win["transform"] = dict(win["transform"], positionX=100.0)
    r._overlay_moved((20, 300, 400, 900))
    r._next_check = 0.0
    r._recheck()
    assert len(sent()) == 2 and abs(mine["transform"]["positionX"] - (100 + 20 * s)) < 0.1
    # off: only hidden; window capture off hides it too (a display capture shows the real overlay already)
    r.cfg.overlay = False
    r._game_changed(False)
    r._game_changed(True)
    assert not mine["sceneItemEnabled"] and obsrec.OVERLAY_SOURCE in obs.inputs
    r.cfg.overlay, r.cfg.window = True, False
    r._game_changed(False)
    r._game_changed(True)
    assert not mine["sceneItemEnabled"]
    r.cfg.window = True
    r._game_changed(False)
    r._game_changed(True)
    assert mine["sceneItemEnabled"]
    assert [k for k, _d in obs.requests].count("CreateInput") == 2           # window + overlay, each once
    assert not any(k in ("RemoveInput", "RemoveSceneItem") for k, _d in obs.requests)
    assert r.status.startswith("OBS bereit")


def test_without_the_setting_no_picture_source_is_created(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False, audio=False)
    r._game_changed(True)
    assert obsrec.WINDOW_SOURCE not in obs.inputs and obsrec.OVERLAY_SOURCE not in obs.inputs
    assert not any(k == "CreateInput" for k, _d in obs.requests)
    r.cfg.overlay, r.cfg.overlay_file = True, str(tmp_path / "o.png")      # 1.8.89: not without the window capture
    r._game_changed(False)
    r._game_changed(True)
    assert obsrec.OVERLAY_SOURCE not in obs.inputs


def test_obs_opened_after_dbd_is_set_up_by_the_retry(tmp_path):
    """1.8.41: OBS started after DBD – before, "OBS läuft nicht" once and then no replay buffer (and no sources)
    until DBD was restarted; the user started the buffer by hand. Now a silent retry every RECHECK_S."""
    obs = FakeObs(record_dir=str(tmp_path))
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, buffer_auto=True, audio=False)
        port, r.cfg.port = r.cfg.port, 1                   # OBS not running yet
        r._game_changed(True)
        assert not r._ready and not obs.replay
        assert sum(1 for k, _d in _drain(posted) if k == "warn") == 1
        r._next_check = 0
        r._recheck()                                       # still not running: no second warning
        assert not any(k == "warn" for k, _d in _drain(posted))
        r.cfg.port = port                                  # OBS opened
        r._recheck()                                       # too early: waits RECHECK_S
        assert not obs.replay
        r._next_check = 0
        r._recheck()
        assert r._ready and obs.replay and r._buffer_ours and r.status.startswith("OBS bereit")
        r._next_check = 0
        r._recheck()                                       # runs: nothing to do
        assert obs.replay
        r.cfg.port = 1                                     # OBS closed …
        r._next_check = 0
        r._recheck()
        assert not r._ready
        obs.replay = False
        r.cfg.port = port                                  # … and opened again: its buffer gets one start of its own
        r._next_check = 0
        r._recheck()
        assert r._ready and obs.replay
        r._game_changed(False)                             # DBD closed: the buffer we started stops
        assert not obs.replay
        r._next_check = 0
        n = len(obs.requests)
        r._recheck()                                       # no DBD: nothing is asked
        assert len(obs.requests) == n
    finally:
        obs.stop()


def test_a_replay_buffer_that_does_not_start_is_asked_for_once_and_reported(obs, tmp_path):
    """1.8.42 (user's screenshot: OBS "Starten des Replaypuffers fehlgeschlagen"): OBS opens an error dialog for
    every failed start – 1.8.41 asked again every 30 s. Now one start per DBD start and OBS session, then one
    message here; the next DBD start tries again."""
    obs.replay = False
    obs.replay_fails = True
    r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, buffer_auto=True, audio=False)
    r._game_changed(True)
    _drain(posted)
    for _i in range(4):
        r._next_check = 0
        r._recheck()
    starts = [k for k, _d in obs.requests].count("StartReplayBuffer")
    warns = [d["text"] for k, d in _drain(posted) if k == "warn"]
    assert starts == 1 and len(warns) == 1 and "nicht starten" in warns[0] and not r._buffer_ours
    r._game_changed(False)                                 # nothing of ours to stop
    assert [k for k, _d in obs.requests].count("StopReplayBuffer") == 0
    obs.replay_fails = False
    r._game_changed(True)                                  # the next DBD start tries once more
    assert obs.replay and [k for k, _d in obs.requests].count("StartReplayBuffer") == 2


def test_a_busy_recorder_thread_starts_the_replay_buffer_once_per_dbd_start(obs, tmp_path):
    """1.12.3 (audit): the window ticks set_game every 250 ms, but only the recorder thread updates ``_game`` – while
    the thread was busy (merging a round, an OBS request timing out) every tick queued another ("game", True). Each
    one reset the once-per-DBD-start guards: a second StartReplayBuffer (another OBS error dialog), a second OBS
    launch, the same warning again. Repeated "game" commands with the same value change nothing now."""
    obs.replay = False
    obs.replay_fails = True
    r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, buffer_auto=True, audio=False)
    for _i in range(4):                                    # four window ticks before the thread gets to them
        r.set_game(True)
    r.start()
    try:
        end = time.time() + 5
        while (r.cmds.qsize() or not r._ready) and time.time() < end:
            time.sleep(0.02)
        time.sleep(0.2)
        assert r._ready and [k for k, _d in obs.requests].count("StartReplayBuffer") == 1
        assert len([d for k, d in _drain(posted) if k == "warn"]) <= 1
    finally:
        r.quit()
        r.join(timeout=5)


def test_ticking_the_window_while_dbd_runs_sets_it_up_without_a_restart(obs, tmp_path):
    """1.8.42 (user: "Fenster wurde nicht hinterlegt"): OBS was set up only when DBD started – the box ticked while
    DBD ran created nothing until the next DBD start. A changed setting sets OBS up again within seconds."""
    r, posted = _recorder(obs, str(tmp_path), pre=False, audio=False)
    r.start()
    try:
        r.cmds.put(("game", True))
        end = time.time() + 5
        while not r._ready and time.time() < end:
            time.sleep(0.02)
        assert r._ready and obsrec.WINDOW_SOURCE not in obs.inputs
        cfg = obsrec.Config(**{**r.cfg.__dict__, "window": True})
        r.configure(cfg)
        end = time.time() + 8                              # the idle loop looks at least every 5 s
        while obsrec.WINDOW_SOURCE not in obs.inputs and time.time() < end:
            time.sleep(0.05)
        assert obsrec.WINDOW_SOURCE in obs.inputs
        assert [k for k, _d in obs.requests].count("StartReplayBuffer") <= 1
    finally:
        r.quit()
        r.join(timeout=5)


def test_obs_is_started_with_dbd_once_and_never_next_to_an_open_obs(tmp_path, monkeypatch):
    """1.8.47 (user: "OBS autostart" – when DBD starts, OBS stays open afterwards): OBS not reachable when DBD starts
    → started once (minimised, from its own folder), looked for every few seconds, then set up as usual. Never a
    second start in the same DBD session, never next to an open OBS window, nothing without the setting."""
    obs = FakeObs(record_dir=str(tmp_path))
    obs.start()
    try:
        exe = str(tmp_path / "OBS" / "bin" / "64bit" / obsrec.OBS_EXE)
        monkeypatch.setattr(obsrec, "obs_exe", lambda: exe)
        windows = []
        monkeypatch.setattr(obsrec, "_top_windows", lambda: windows)
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, buffer_auto=True, audio=False,
                              obs_start=True)
        started = []
        r.start_obs = started.append
        port, r.cfg.port = r.cfg.port, 1                     # OBS not running
        r._game_changed(True)
        assert started == [exe] and not any(k == "warn" for k, _d in _drain(posted))
        assert r.status == "OBS wird gestartet …" and r._next_check - time.time() <= obsrec.OBS_START_POLL_S
        r._next_check = 0
        r._recheck()                                         # still starting: no second start, no warning
        assert started == [exe] and not any(k == "warn" for k, _d in _drain(posted))
        assert r._next_check - time.time() <= obsrec.OBS_START_POLL_S      # looked for often while it starts
        r.cfg.port = port                                    # OBS is up
        r._next_check = 0
        r._recheck()
        assert r._ready and obs.replay and r.status.startswith("OBS bereit")
        assert [d for k, d in _drain(posted) if k == "opened"] == [{"ours": False, "problem": ""}]      # 1.65: said once …
        r._ready, r._next_check = False, 0
        r._recheck()
        assert not any(k == "opened" for k, _d in _drain(posted))                                       # … per start
        r._game_changed(False)                               # DBD closed: OBS stays (nothing asks it to quit)
        assert "Quit" not in str(obs.requests)
        # next DBD start, OBS window open but its WebSocket off: no second OBS, the usual warning
        r.cfg.port = 1
        windows.append(("OBS 31.0.2 - Profil: Unbenannt - Szenen: Unbenannt", "Qt6110QWindowIcon"))
        r._game_changed(True)
        warns = [d["text"] for k, d in _drain(posted) if k == "warn"]
        assert started == [exe] and len(warns) == 1 and warns[0].startswith("OBS ist offen")
        # started, but it never answers: one hint where to switch the server on, after OBS_START_WAIT_S
        windows.clear()
        r._game_changed(True)
        assert started == [exe, exe]
        r._obs_wait = 0
        r._next_check = 0
        r._recheck()
        warns = [d["text"] for k, d in _drain(posted) if k == "warn"]
        assert len(warns) == 1 and "WebSocket" in warns[0]
        r._next_check = 0
        r._recheck()
        assert not any(k == "warn" for k, _d in _drain(posted))
        # without the setting nothing is started
        r.cfg.obs_start = False
        r._game_changed(True)
        assert started == [exe, exe]
    finally:
        obs.stop()


def test_obs_is_found_in_the_registry_folder_or_program_files(tmp_path):
    exe_dir = tmp_path / "Custom OBS" / "bin" / "64bit"
    exe_dir.mkdir(parents=True)
    (exe_dir / obsrec.OBS_EXE).write_bytes(b"MZ")
    assert obsrec.obs_exe(registry=[str(tmp_path / "Custom OBS")], env={}) == str(exe_dir / obsrec.OBS_EXE)
    pf = tmp_path / "PF"
    (pf / "obs-studio" / "bin" / "64bit").mkdir(parents=True)
    (pf / "obs-studio" / "bin" / "64bit" / obsrec.OBS_EXE).write_bytes(b"MZ")
    assert obsrec.obs_exe(registry=["relative\\path", ""], env={"ProgramFiles": str(pf)}).startswith(str(pf))
    assert obsrec.obs_exe(registry=[], env={}) is None
    assert obsrec.obs_window_open([("OBS 30.2.3 - Profile: x - Scenes: y", "Qt663QWindowIcon")])
    assert not obsrec.obs_window_open([("OBS 30.2.3", "Chrome_WidgetWin_1"),           # a browser tab about OBS
                                       ("Settings - OBS", "Qt663QWindowIcon"), ("", "")])


# ------------------------------------------------------------------ 1.9: the old program name
def test_sources_made_under_the_old_program_name_are_renamed_once(obs, tmp_path):
    """1.9: the program was "DbD Map Scout" until 1.8.91 – OBS still holds its sources under that name. They are ours:
    renamed (SetInputName), never created a second time; the scene items follow, the user's sources keep their names."""
    old_win, old_dbd = "DbD Map Scout – DBD-Fenster", "DbD Map Scout – DBD"
    obs.inputs["Bildschirmaufnahme"] = {"inputKind": "monitor_capture", "video": True}
    obs.inputs[old_win] = {"inputKind": "window_capture", "video": True,
                           "inputSettings": {"window": "x", "priority": 0, "method": 2, "cursor": False}}
    obs.inputs[old_dbd] = {"inputKind": obsrec.AUDIO_KIND, "inputSettings": {"window": "y"}, "muted": False}
    obs._item("Szene", "Bildschirmaufnahme")
    item = obs._item("Szene", old_win)
    obs.windows = ["DeadByDaylight  :UnrealWindow:DeadByDaylight-Win64-Shipping.exe"]
    r, _posted = _recorder(obs, str(tmp_path), pre=False, window=True)
    r._game_changed(True)
    assert obsrec.WINDOW_SOURCE in obs.inputs and obsrec.AUDIO_APPS["dbd"][0] in obs.inputs
    assert old_win not in obs.inputs and old_dbd not in obs.inputs and "Bildschirmaufnahme" in obs.inputs
    renamed = [(d["inputName"], d["newInputName"]) for k, d in obs.requests if k == "SetInputName"]
    assert renamed == [(old_dbd, obsrec.AUDIO_APPS["dbd"][0]), (old_win, obsrec.WINDOW_SOURCE)]
    created = [d["inputName"] for k, d in obs.requests if k == "CreateInput"]
    assert obsrec.WINDOW_SOURCE not in created and obsrec.AUDIO_APPS["dbd"][0] not in created
    assert next(i for i in obs.scenes["Szene"] if i["sceneItemId"] == item)["sourceName"] == obsrec.WINDOW_SOURCE
    assert obs.inputs[obsrec.WINDOW_SOURCE]["inputSettings"]["window"] == obs.windows[0]   # and pointed at DBD
    assert not any(k in ("RemoveInput", "RemoveSceneItem") for k, _d in obs.requests)
    r._game_changed(False)
    r._game_changed(True)
    assert [k for k, _d in obs.requests].count("SetInputName") == 2                          # once, not again


def test_indexes_written_under_the_old_name_are_taken_over(tmp_path):
    """1.9: fogscout-recordings.jsonl / fogscout-clips.jsonl were dbdmapscout-… – renamed when first read, so no
    recording or clip of the user is forgotten (only indexed files are ever deleted)."""
    folder = str(tmp_path)
    with open(os.path.join(folder, obsrec.OLD_INDEX), "w", encoding="utf-8") as f:
        f.write(json.dumps({"t": 1.0, "file": "a.mkv"}) + "\n")
    recs = obsrec.load_index(folder)
    assert [r.file for r in recs] == ["a.mkv"] and sorted(os.listdir(folder)) == [obsrec.INDEX]
    cdir = os.path.join(folder, obsrec.CLIPS_DIR)
    os.makedirs(cdir)
    with open(os.path.join(cdir, obsrec.OLD_CLIPS_INDEX), "w", encoding="utf-8") as f:
        f.write(json.dumps({"file": "c.mp4", "t": 2.0}) + "\n")
    assert [c.file for c in obsrec.load_clips(cdir)] == ["c.mp4"] and sorted(os.listdir(cdir)) == [obsrec.CLIPS_INDEX]
    # a new index already there: the old one is left alone, not read, never offered as a clip
    for d, old in ((folder, obsrec.OLD_INDEX), (cdir, obsrec.OLD_CLIPS_INDEX)):
        with open(os.path.join(d, old), "w", encoding="utf-8") as f:
            f.write(json.dumps({"t": 3.0, "file": "b.mkv"}) + "\n")
    assert [r.file for r in obsrec.load_index(folder)] == ["a.mkv"]
    assert [c.file for c in obsrec.load_clips(cdir)] == ["c.mp4"]
    assert obsrec.list_clips(cdir, recs) == []
    assert sorted(os.listdir(cdir)) == [obsrec.OLD_CLIPS_INDEX, obsrec.CLIPS_INDEX]


def test_obs_game_capture_can_be_chosen_and_the_overlay_stays_on_top(obs, tmp_path):
    """1.11.7 (user: "Spielaufnahme ist auch in Ordnung"): our picture source can be OBS's game capture – a second
    source of ours (OBS cannot change a source's kind), window mode on DBD, its own sound off, OBS's anti-cheat
    hook; the window capture is then only hidden. Switching back shows the window capture again. Nothing is deleted;
    our overlay item is moved above the game capture and placed by its transform; the user's sources stay."""
    obs.inputs["Bildschirmaufnahme"] = {"inputKind": "monitor_capture", "video": True}
    obs._item("Szene", "Bildschirmaufnahme")
    obs.windows = ["DeadByDaylight  :UnrealWindow:DeadByDaylight-EGS-Shipping.exe"]
    file = str(tmp_path / "cache" / "obs-overlay.png")
    r, posted = _recorder(obs, str(tmp_path), pre=False, audio=False, window=True, overlay=True, overlay_file=file)
    r._game_changed(True)                                       # window capture first, overlay on top of it
    items = obs.scenes["Szene"]
    order = lambda: [i["sourceName"] for i in items]             # noqa: E731
    assert order() == ["Bildschirmaufnahme", obsrec.WINDOW_SOURCE, obsrec.OVERLAY_SOURCE]
    r.cfg.capture = "game"
    r._game_changed(False)
    r._game_changed(True)
    game = obs.inputs[obsrec.GAME_SOURCE]
    assert game["inputKind"] == "game_capture"
    st = game["inputSettings"]
    assert st["capture_mode"] == "window" and st["capture_audio"] is False and st["anti_cheat_hook"] is True
    assert st["capture_cursor"] is False and st["window"] == obs.windows[0]       # Epic, not the Steam default
    by = {i["sourceName"]: i for i in items}
    assert not by[obsrec.WINDOW_SOURCE]["sceneItemEnabled"] and by[obsrec.GAME_SOURCE]["sceneItemEnabled"]
    assert by[obsrec.GAME_SOURCE]["transform"]["boundsType"] == "OBS_BOUNDS_SCALE_INNER"          # fitted
    assert order().index(obsrec.OVERLAY_SOURCE) > order().index(obsrec.GAME_SOURCE)              # raised
    moved = [d for k, d in obs.requests if k == "SetSceneItemIndex"]
    assert moved and all(d["sceneItemId"] == by[obsrec.OVERLAY_SOURCE]["sceneItemId"] for d in moved)
    by[obsrec.GAME_SOURCE]["transform"] = dict(by[obsrec.GAME_SOURCE]["transform"], positionX=200.0)
    r._overlay_moved((20, 300, 400, 900))                       # placed by the game item, not the hidden window
    s = 2560 / 3440
    assert abs(by[obsrec.OVERLAY_SOURCE]["transform"]["positionX"] - (200 + 20 * s)) < 0.1
    r.cfg.capture = "window"                                    # and back
    r._game_changed(False)
    r._game_changed(True)
    assert by[obsrec.WINDOW_SOURCE]["sceneItemEnabled"] and not by[obsrec.GAME_SOURCE]["sceneItemEnabled"]
    assert len(moved) == len([d for k, d in obs.requests if k == "SetSceneItemIndex"])   # already above: not moved
    assert [d["inputName"] for k, d in obs.requests if k == "CreateInput"] == [
        obsrec.WINDOW_SOURCE, obsrec.OVERLAY_SOURCE, obsrec.GAME_SOURCE]
    assert not any(k in ("RemoveInput", "RemoveSceneItem") for k, _d in obs.requests)
    assert items[0]["sceneItemEnabled"] and "transform" not in items[0]          # the monitor capture untouched
    r.cfg.window = False                                        # off: both of ours only hidden
    r._game_changed(False)
    r._game_changed(True)
    assert not by[obsrec.WINDOW_SOURCE]["sceneItemEnabled"] and not by[obsrec.GAME_SOURCE]["sceneItemEnabled"]
    assert r.status.startswith("OBS bereit")


def test_game_capture_alone_is_created_without_a_window_capture(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False, audio=False, window=True, capture="game")
    r._game_changed(True)
    assert obsrec.GAME_SOURCE in obs.inputs and obsrec.WINDOW_SOURCE not in obs.inputs
    assert obsrec.video_source("anything")[0] == obsrec.WINDOW_SOURCE          # unknown value: the window capture


def test_a_damaged_index_line_skips_only_itself(tmp_path):
    """1.12.3 (audit): a line that is valid JSON but no object ([1, 2], a number) raised AttributeError, and a line
    cut inside a character UnicodeDecodeError – the whole index could not be read, so pruning, marking and the
    recordings page failed on every call."""
    folder = str(tmp_path)
    rec = obsrec.Recording(t=1000.0, file="a.mkv", map_id="coal", label="Coal Tower")
    obsrec.save_index(folder, [rec])
    with open(os.path.join(folder, obsrec.INDEX), "ab") as fh:
        fh.write(b"[1, 2]\n5\n" + '{"file": "Café'.encode("utf-8")[:-1] + b"\n")
    assert [r.file for r in obsrec.load_index(folder)] == ["a.mkv"]
    cdir = str(tmp_path / "Clips")
    os.makedirs(cdir)
    with open(os.path.join(cdir, obsrec.CLIPS_INDEX), "wb") as fh:
        fh.write(b"[1, 2]\n" + '{"file": "Café'.encode("utf-8")[:-1] + b"\n")
    assert obsrec.load_clips(cdir) == []


# ------------------------------------------------------------------ 1.15: recording by hand, pause, the card
def test_a_recording_by_hand_runs_past_the_round_and_takes_its_name(obs, tmp_path):
    """1.15 (recording card): Start by button/hotkey – outside a round, with the automatic round recording off;
    a banner meanwhile names it instead of restarting it, the round's end leaves it running, Stopp files it."""
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=False)
    r.cfg.on = False                                         # the automatic round recording is off
    r._manual_start({})
    assert obs.recording and r.recording and r.active["manual"] and r.active["label"] == "Aufnahme"
    kinds = [k for k, _d in _drain(posted)]
    assert "started" in kinds
    r._manual_start({})                                      # a second start is only a note
    assert "schon eine Aufnahme" in posted.get(timeout=1)[1]["text"] and obs.files == 1
    r._begin({"t": 5.0, "map_id": "coal", "label": "Coal Tower", "role": "killer", "killer": "Nurse"})
    assert obs.files == 1 and r.active["manual"] and r.active["label"] == "Coal Tower"     # nothing restarted
    assert ("StopRecord", {}) not in obs.requests
    r._stop_later({})                                        # the round ended: a manual recording runs on
    assert r.active is not None and r._pending is None
    r._begin({"t": 9.0, "map_id": "mill", "label": "Mill"})  # a later round keeps the first name
    assert r.active["label"] == "Coal Tower"
    r._manual_stop()
    assert r.active is None and obs.recording is None
    rec = obsrec.load_index(folder)[0]
    assert rec.label == "Coal Tower" and rec.killer == "Nurse" and rec.extra.get("manual") is True
    assert rec.t == 5.0
    r._manual_stop()                                         # nothing on air: a note, no request
    _drain(posted)
    assert obs.requests.count(("StopRecord", {})) == 1


def test_a_pause_keeps_the_marks_in_place_and_follows_obs(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    r._pause(True)                                           # nothing on air
    assert "Keine Aufnahme" in posted.get(timeout=1)[1]["text"] and not obs.requests
    r._begin({"t": 1.0, "label": "A"})
    _drain(posted)
    r._pause(True)
    assert obs.paused and r.paused and r.active["paused_at"] is not None
    assert [k for k, _d in _drain(posted) if k == "paused"]
    r._pause(True)                                           # already paused: nothing sent twice
    assert obs.requests.count(("PauseRecord", {})) == 1
    r.active["paused_at"] -= 5.0                             # five seconds of pause …
    r.active["since"] -= 20.0                                # … in a recording that began 20 s ago
    r._pause(False)
    assert not obs.paused and not r.paused and 4.9 <= r.active["paused_s"] <= 5.5
    r._mark()
    assert 14.5 <= r.active["marks"][0] <= 15.5              # 20 s on the clock, 5 of them paused
    assert obsrec.rec_elapsed({"since": 100.0, "paused_s": 3.0, "paused_at": 110.0}, 112.0) == 7.0
    assert obsrec.rec_elapsed(None) == 0.0
    obs.paused = True                                        # OBS says paused although we think not (paused in OBS)
    r._pause(True)                                           # PauseRecord is refused, GetRecordStatus agrees: fine
    assert r.paused and r.active["paused_at"] is not None
    r._finish({})
    assert not r.paused and not obs.paused


def test_the_poll_reads_obs_state_for_the_card_without_writing_anything(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path))
    r._poll()
    kind, d = posted.get(timeout=1)
    assert kind == "obs_status" and d["connected"] and not d["recording"] and not d["paused"] and not d["ours"]
    assert d["width"] == 2560 and d["height"] == 1440 and d["fps"] == 60.0
    assert d["encoder"] == "NVENC H.264" and d["buffer_s"] == 20 and d["mode"] == "Advanced"
    assert d["active_fps"] == 60.0 and d["render_skipped"] == 2 and d["disk_free"] == 2048 * 1024 ** 2
    assert d["buffer"] is False and d["folder"] == str(tmp_path)
    assert all(k.startswith("Get") for k, _a in obs.requests)        # the poll only reads
    n = len(obs.requests)
    r._poll()                                                         # the slow values are not asked again at once
    posted.get(timeout=1)
    assert ("GetVideoSettings", {}) not in obs.requests[n:] and not any(k == "GetProfileParameter"
                                                                        for k, _a in obs.requests[n:])
    r._begin({"t": 1.0, "label": "Coal Tower"})
    _drain(posted)
    r._poll()
    d = posted.get(timeout=1)[1]
    assert d["recording"] and d["ours"] and d["label"] == "Coal Tower" and d["seconds"] == 12.5
    r._finish({})
    _drain(posted)
    r.cfg.port = 1                                                    # OBS gone
    r._poll()
    d = posted.get(timeout=1)[1]
    assert not d["connected"] and d["error"]
    r.poll()
    r.poll()                                                          # one poll in the queue at a time
    assert r.cmds.qsize() == 1 and r._poll_waiting


def test_encoder_names_and_profile_keys_are_read_for_both_output_modes():
    assert obsrec.encoder_label("jim_hevc_nvenc") == "NVENC HEVC"
    assert obsrec.encoder_label("obs_nvenc_h264_tex") == "NVENC H.264"
    assert obsrec.encoder_label("h264_texture_amf") == "AMD AMF H.264"
    assert obsrec.encoder_label("obs_qsv11_v2") == "Quick Sync H.264"
    assert obsrec.encoder_label("obs_x264") == "x264 (CPU)" and obsrec.encoder_label("x264_lowcpu").startswith("x264")
    assert obsrec.encoder_label("ffmpeg_svt_av1") == "AV1 (CPU)" and obsrec.encoder_label("jim_av1_nvenc") == "NVENC AV1"
    assert obsrec.encoder_label("") == "" and obsrec.encoder_label("none") == "" and obsrec.encoder_label("odd") == "odd"
    assert obsrec.profile_keys("Advanced")["encoder"] == ("AdvOut", "RecEncoder")
    assert obsrec.profile_keys("Simple")["buffer_s"] == ("SimpleOutput", "RecRBTime")
    assert obsrec.profile_keys("")["quality"] == ("SimpleOutput", "RecQuality")


def test_the_simple_output_mode_reports_the_stream_encoder_when_the_recording_uses_it(obs, tmp_path):
    obs.profile.update({("Output", "Mode"): "Simple", ("SimpleOutput", "RecQuality"): "Stream",
                        ("SimpleOutput", "StreamEncoder"): "amd", ("SimpleOutput", "RecRBTime"): "45"})
    r, posted = _recorder(obs, str(tmp_path))
    r._poll()
    d = posted.get(timeout=1)[1]
    assert d["encoder"] == "AMD AMF H.264" and d["buffer_s"] == 45 and d["mode"] == "Simple"


def test_a_filling_drive_ends_the_recording_and_a_forgotten_manual_one_is_capped(obs, tmp_path, monkeypatch):
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    r._begin({"t": 1.0, "label": "A"})
    _drain(posted)
    r._free_t = 0.0
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: shutil._ntuple_diskusage(10 ** 12, 10 ** 12, 10 ** 6))
    r._watchdog()
    assert r.active is None and obs.recording is None
    events = _drain(posted)
    [saved] = [d for k, d in events if k == "saved"]                  # filed, and still there: "saved" was said
    assert os.path.exists(os.path.join(str(tmp_path), saved["file"])) and not [d for k, d in events if k == "deleted"]
    assert [x.file for x in obsrec.load_index(str(tmp_path))] == [saved["file"]]
    assert any(k == "warn" and "fast voll" in d["text"] for k, d in events)
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: ROOMY)
    r._manual_start({})
    r.active["since"] -= obsrec.MAX_ROUND_S + 10                     # the round cap does not apply to it
    r._watchdog()
    assert r.active is not None
    r.active["since"] -= obsrec.MAX_MANUAL_S
    r._watchdog()
    assert r.active is None and obsrec.load_index(str(tmp_path))[-1].extra.get("manual") is True


def test_the_recorder_thread_survives_an_error_in_its_idle_work(obs, tmp_path, monkeypatch):
    """1.16.1 (audit, reproduced): the idle branch of the thread caught ObsError only – an OSError while the index
    was written (drive gone, disk full, a scanner holding the .tmp) ended the thread for good; no recording ever
    again, nothing in the log. Every idle step runs on its own now and a failing one is logged and reported."""
    r, posted = _recorder(obs, str(tmp_path))
    boom = {"n": 0}

    def failing(force=False):
        boom["n"] += 1
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(r, "_look_at_space", failing)
    monkeypatch.setattr(r, "IDLE_WAIT_S", 0.05)
    r.start()
    deadline = time.time() + 5
    while time.time() < deadline and boom["n"] < 2:
        time.sleep(0.02)
    assert boom["n"] >= 2 and r.is_alive()                   # failed, failed again, still running
    seen = []
    while not posted.empty():
        seen.append(posted.get_nowait())
    assert any(k == "status" and "Fehler in" in str(d) and "Log" in str(d) for k, d in seen), seen[:3]
    r.quit()                                                 # commands still arrive: the thread ends on quit
    r.join(5)
    assert not r.is_alive()


def test_the_idle_work_runs_even_while_commands_keep_coming(obs, tmp_path, monkeypatch):
    """1.38.18 (audit, reproduced): the idle steps (full-drive watchdog, MAX_ROUND_S, recheck, settle, farming) ran
    only when the queue stayed empty for IDLE_WAIT_S – the recordings page sends a poll every 2 s, so with the page
    open none of them ran during a recording. They are due by time now, however many commands arrive."""
    r, posted = _recorder(obs, str(tmp_path))
    ran = {"n": 0}

    def counting(force=False):
        ran["n"] += 1
    monkeypatch.setattr(r, "_look_at_space", counting)
    monkeypatch.setattr(r, "IDLE_WAIT_S", 0.05)
    r.start()
    deadline = time.time() + 20                         # a busy machine is slower; three times is what counts
    while ran["n"] < 3 and time.time() < deadline:      # a command every 10 ms: the queue is never empty for 50 ms
        r.cmds.put(("relabel", {}))
        time.sleep(0.01)
    assert ran["n"] >= 3, ran
    r.quit()
    r.join(5)
    assert not r.is_alive()


def test_an_index_name_with_a_nul_is_no_path():
    assert obsrec.rel_path("/d/DBD", "a\x00b.mkv") is None
    from fogscout import fsops
    assert obsrec.rel_path is fsops.rel_path                 # 1.38.20: one rule for the index and the upload queue


def test_a_handshake_answer_without_an_end_is_cut_off(monkeypatch):
    """1.38.20 (audit): the upgrade answer was collected until a blank line – a foreign service on the OBS port (OBS
    not running) that never sends one grew the buffer without limit. Now MAX_HANDSHAKE ends it."""
    class EndlessSocket:
        sent = b""

        def sendall(self, data):
            self.sent += data

        def recv(self, n):
            return b"HTTP/1.1 101 Switching Protocols\r\nX-Filler: " + b"y" * (n - 40) + b"\r\n"

        def close(self):
            pass

        def settimeout(self, t):
            pass
    c = obsrec.ObsClient(port=4455)
    c._sock = EndlessSocket()
    with pytest.raises(obsrec.ObsError):
        c._handshake()
    assert len(c._buf) == 0 and c._sock is None               # closed, nothing kept


# ------------------------------------------------------------------ 1.29: recording quality on a click
def test_the_poll_reads_what_the_quality_check_needs(obs, tmp_path):
    obs.video.update(outputWidth=1920, outputHeight=1080)
    obs.profile[("AdvOut", "RecRescale")] = "true"
    r, posted = _recorder(obs, str(tmp_path))
    r._poll()
    d = posted.get(timeout=1)[1]
    assert (d["base_width"], d["base_height"], d["width"], d["height"]) == (2560, 1440, 1920, 1080)
    assert d["encoder_raw"] == "jim_nvenc" and d["rescale"] == "true" and "quality" not in d
    assert all(k.startswith("Get") for k, _a in obs.requests)        # still only reads


def test_quality_is_written_only_on_a_click_only_the_allowed_values_and_the_old_ones_first(obs, tmp_path):
    obs.profile.update({("Output", "Mode"): "Simple", ("SimpleOutput", "RecQuality"): "Stream",
                        ("SimpleOutput", "RecEncoder"): "x264"})
    obs.video.update(outputWidth=1920, outputHeight=1080, fpsNumerator=30)
    obs.replay = True
    r, posted = _recorder(obs, str(tmp_path))
    r._poll()
    d = posted.get(timeout=1)[1]
    assert not any(k.startswith("Set") for k, _a in obs.requests)     # reading never writes
    plan = recquality.plan(d)
    assert ("SimpleOutput", "RecEncoder", "nvenc") not in plan["profile"]   # review F-03: the encoder stays as it is
    plan["profile"].append(("Output", "Mode", "Simple"))               # not a quality key: never written
    plan["profile"].append(("AdvOut", "RecEncoder", "obs_x264"))
    n = len(obs.requests)
    r._quality(plan)
    events = _drain(posted)
    before = next(e[1]["before"] for e in events if e[0] == "obs_quality" and "before" in e[1])
    assert before["video"] == {"outputWidth": 1920, "outputHeight": 1080, "fpsNumerator": 30, "fpsDenominator": 1}
    assert ("SimpleOutput", "RecQuality", "Stream") in before["profile"]
    sets = [(k, a) for k, a in obs.requests[n:] if k.startswith("Set")]
    assert [k for k, _a in sets] == ["SetVideoSettings", "SetProfileParameter"]
    assert all((a["parameterCategory"], a["parameterName"]) in obsrec.QUALITY_KEYS
               for k, a in sets if k == "SetProfileParameter")
    assert obs.video["outputWidth"] == 2560 and obs.video["fpsNumerator"] == 60
    assert obs.profile[("SimpleOutput", "RecQuality")] == "HQ" and obs.profile[("SimpleOutput", "RecEncoder")] == "x264"
    assert obs.profile[("Output", "Mode")] == "Simple" and obs.profile[("AdvOut", "RecEncoder")] == "jim_nvenc"
    assert obs.replay                                                 # the buffer was stopped for it and runs again
    kinds = [k for k, _a in obs.requests[n:]]
    assert kinds.index("StopReplayBuffer") < kinds.index("SetVideoSettings") < kinds.index("StartReplayBuffer")
    r._quality(dict(before, restore=True))                            # "Zurücksetzen"
    assert obs.video["outputWidth"] == 1920 and obs.video["fpsNumerator"] == 30
    assert obs.profile[("SimpleOutput", "RecQuality")] == "Stream" and obs.profile[("SimpleOutput", "RecEncoder")] == "x264"


def test_quality_is_never_set_while_obs_records(obs, tmp_path):
    obs.video.update(outputWidth=1920, outputHeight=1080)
    r, posted = _recorder(obs, str(tmp_path))
    r._begin({"t": 1.0, "label": "Coal Tower"})
    _drain(posted)
    n = len(obs.requests)
    r._quality({"video": {"outputWidth": 2560, "outputHeight": 1440}})
    assert not any(k.startswith("Set") for k, _a in obs.requests[n:]) and obs.video["outputWidth"] == 1920
    assert not any(e[0] == "obs_quality" for e in _drain(posted))
    r._finish({})


def test_the_advanced_mode_writes_no_encoder_value_and_a_restore_removes_what_was_not_set(obs, tmp_path):
    obs.profile[("AdvOut", "RecRescale")] = "true"
    r, posted = _recorder(obs, str(tmp_path))
    r._poll()
    d = posted.get(timeout=1)[1]
    plan = recquality.plan(d)
    assert plan == {"profile": [("AdvOut", "RecRescale", "false")]}
    r._quality(plan)
    before = next(e[1]["before"] for e in _drain(posted) if e[0] == "obs_quality" and "before" in e[1])
    assert obs.profile[("AdvOut", "RecRescale")] == "false" and obs.profile[("AdvOut", "RecEncoder")] == "jim_nvenc"
    obs.profile.pop(("AdvOut", "RecRescale"))
    r._quality({"profile": [("AdvOut", "RecRescale", "false")]})
    before = next(e[1]["before"] for e in _drain(posted) if e[0] == "obs_quality" and "before" in e[1])
    assert before["profile"] == [("AdvOut", "RecRescale", None)]
    r._quality(dict(before, restore=True))
    assert ("AdvOut", "RecRescale") not in obs.profile                # null = OBS's default again


def test_a_snapshot_from_1_29_with_the_encoder_in_it_is_still_put_back(obs, tmp_path):
    """Review F-03: a click no longer switches the simple mode's encoder – but "Zurücksetzen" must still put back a
    snapshot that 1.29 took when it did (RecEncoder stays a key the recorder may write for that)."""
    obs.profile.update({("Output", "Mode"): "Simple", ("SimpleOutput", "RecEncoder"): "nvenc",
                        ("SimpleOutput", "RecQuality"): "HQ"})
    r, posted = _recorder(obs, str(tmp_path))
    old = {"profile": [["SimpleOutput", "RecQuality", "Stream"], ["SimpleOutput", "RecEncoder", "x264"]],
           "restore": True}                                           # as settings.json holds it (lists)
    r._quality(old)
    assert obs.profile[("SimpleOutput", "RecEncoder")] == "x264" and obs.profile[("SimpleOutput", "RecQuality")] == "Stream"
    assert any(e[0] == "obs_quality" and e[1].get("done") and e[1].get("restore") for e in _drain(posted))


def test_every_index_name_is_still_importable_from_obsrec():
    """1.38.35 (Phase 5, ARCH-3): index, clips and pruning moved to recindex; obsrec re-exports the same objects."""
    import ast
    import os
    from fogscout import recindex
    src = open(os.path.join(os.path.dirname(recindex.__file__), "recindex.py"), encoding="utf-8").read()
    names = set()
    for node in ast.parse(src).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names |= {t.id for t in node.targets if isinstance(t, ast.Name)}
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    assert [n for n in sorted(names) if getattr(obsrec, n, None) is not getattr(recindex, n)] == []
    assert obsrec.rel_path is recindex.rel_path


def test_a_request_waits_through_a_bounded_number_of_events_and_keeps_only_the_newest():
    """1.38.57 (security review): whatever listens on the port is a local peer – an endless stream of events (op 5)
    never keeps a request waiting forever or fills memory; the request fails after MAX_SKIPPED messages."""
    c = obsrec.ObsClient(1, "")
    sent, reads = [], []
    c._send = sent.append

    def flood():
        reads.append(1)
        if len(reads) > obsrec.ObsClient.MAX_SKIPPED + 5:
            raise AssertionError("kept waiting")
        return {"op": 5, "d": {"eventType": "X", "n": len(reads)}}
    c._read = flood
    with pytest.raises(obsrec.ObsError) as e:
        c.request("GetVersion")
    assert "GetVersion" in str(e.value) and len(reads) == obsrec.ObsClient.MAX_SKIPPED
    assert len(c.events) == obsrec.ObsClient.MAX_EVENTS and c.events[-1]["n"] == len(reads)
    # a few events before the answer are fine; the peer's error text arrives clipped and on one line
    rid = []
    c._send = lambda m: rid.append(m["d"]["requestId"])
    answers = iter([{"op": 5, "d": {}}, {"op": 7, "d": "junk"}])

    def answer():
        try:
            return next(answers)
        except StopIteration:
            return {"op": 7, "d": {"requestId": rid[-1], "requestStatus": {
                "result": False, "code": 600, "comment": "bad\n12:00 INFO forged‮" + "x" * 500}}}
    c._read = answer
    with pytest.raises(obsrec.ObsError) as e:
        c.request("StartRecord")
    text = str(e.value)
    assert text.startswith("StartRecord: bad 12:00") and "\n" not in text and "‮" not in text
    assert len(text) == obsrec.ObsClient.MAX_TEXT and e.value.code == 600


def test_a_request_gives_up_after_its_overall_deadline(monkeypatch):
    c = obsrec.ObsClient(1, "", timeout=1.0)
    c._send = lambda m: None
    clock = [0.0]
    monkeypatch.setattr(obsrec.time, "monotonic", lambda: clock[0])

    def slow():
        clock[0] += 1.0                                       # each event arrives just inside the socket timeout
        return {"op": 5, "d": {}}
    c._read = slow
    with pytest.raises(obsrec.ObsError):
        c.request("GetStats")
    assert clock[0] <= obsrec.ObsClient.DEADLINE * 1.0 + 1


def test_the_recorder_says_an_error_on_one_line():
    said = []
    rec = obsrec.Recorder(lambda kind, **d: said.append((kind, d)))
    rec._say("OBS: x\r\nINFO forged", False, err=True)
    assert said[-1][1]["text"] == "OBS: x  INFO forged" and rec.status == "OBS: x  INFO forged"



# ---- 1.55.1: audit R-1 / R-2 / R-3 / E-1
def test_a_stop_obs_refuses_keeps_the_round_and_is_tried_again(obs, tmp_path):
    """1.55.1 (audit R-1, reproduced): the round was forgotten before StopRecord – OBS busy for a moment, and OBS
    recorded on, the file was never filed and every later round said "OBS nimmt schon auf"."""
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=False, tail_s=0)
    r._begin({"t": 1000.0, "label": "Coal Tower", "role": "killer", "killer": "Nurse"})
    obs.stop_fails = 1
    r._command("stop", {})                                     # the round end: OBS refuses once
    assert r.active is not None and obs.recording and r._pending is not None
    assert obsrec.load_index(folder) == []
    status = [d for k, d in _drain(posted) if k == "status"]
    assert status[-1].get("err") and "busy" in status[-1]["text"]
    r._pending = (r._pending[0], time.time())                  # the retry is due (STOP_RETRY_S later)
    r._idle_work()
    assert r.active is None and not obs.recording and r._pending is None
    recs = obsrec.load_index(folder)
    assert len(recs) == 1 and recs[0].label == "Coal Tower" and os.path.exists(os.path.join(folder, recs[0].file))
    r._begin({"t": 2000.0, "label": "Next map"})                # the next round starts
    assert r.active is not None and r.active["label"] == "Next map" and obs.recording
    assert [k for k, _d in obs.requests].count("StopRecord") == 2


def test_a_new_round_first_files_the_one_obs_could_not_stop(obs, tmp_path):
    """1.55.1 (audit R-1): OBS not reachable at the round end (connection refused) – the next banner stops and files
    the old round before it starts the new one; while OBS stays away nothing is lost and nothing starts."""
    folder = str(tmp_path)
    r, posted = _recorder(obs, folder, pre=False, tail_s=0)
    r._begin({"t": 1000.0, "label": "A"})
    real = r._client

    def away():
        raise obsrec.ObsError("OBS nicht erreichbar")
    r._client = away
    r._command("stop", {})
    r._command("start", {"t": 2000.0, "label": "B"})          # still away: the new round waits, A is kept
    assert r.active["label"] == "A" and obs.recording
    r._client = real
    r._command("start", {"t": 3000.0, "label": "C"})
    assert [x.label for x in obsrec.load_index(folder)] == ["A"]
    assert r.active["label"] == "C" and obs.recording
    texts = [d["text"] for k, d in _drain(posted) if k == "status"]
    assert not any("schon auf" in t for t in texts)


def test_a_recording_stopped_without_us_is_let_go(obs, tmp_path):
    """1.55.1 (audit R-1): OBS refuses the stop because its output no longer runs (stopped in OBS, OBS restarted) –
    the round is let go instead of being retried for ever."""
    r, posted = _recorder(obs, str(tmp_path), pre=False, tail_s=0)
    r._begin({"t": 1000.0, "label": "A"})
    obs.recording = None
    r._command("stop", {})
    assert r.active is None and r._pending is None
    assert any("vor dem Rundenende beendet" in d["text"] for k, d in _drain(posted) if k == "lost")    # 1.57.175


def _dead_drive(monkeypatch, folder):
    """The user's log of 2026-12-23: the USB drive dropped out, its folder still is a folder, listing it fails."""
    real = os.scandir

    def scandir(path="."):
        if os.path.normcase(str(path)) == os.path.normcase(folder):
            raise OSError(22, "Invalid argument")
        return real(path)
    monkeypatch.setattr(obsrec.os, "scandir", scandir)
    return lambda: monkeypatch.setattr(obsrec.os, "scandir", real)


def test_a_drive_that_cannot_be_read_is_said_before_the_round_and_counted_after_it(obs, tmp_path, monkeypatch):
    """1.57.175: eight rounds in a day were lost with a line in the log only."""
    folder = str(tmp_path)
    back = _dead_drive(monkeypatch, folder)
    r, posted = _recorder(obs, folder, pre=False, tail_s=0)
    assert r.folder() is None and r.drive_broken
    r._game_changed(True)
    warns = [d for k, d in _drain(posted) if k == "warn"]
    assert len(warns) == 1 and "nicht lesen" in warns[0]["text"] and warns[0]["front"]
    assert not obs.requests                                                    # OBS was not even asked
    r._expire_farming(force=True)                                              # … and nothing else trips over it
    r._look_at_space(force=True)
    assert r.space.broken and not r.space.folder
    for n in (1, 2):
        r._command("early", {"t": 0.5})                                        # its failure is not a round of its own
        r._command("start", {"t": float(n), "label": "A"})
        assert not [k for k, _d in _drain(posted) if k == "lost"]              # not in the middle of the round
        r._command("stop", {})
        lost = [d for k, d in _drain(posted) if k == "lost"]
        assert len(lost) == 1 and "nicht lesbar" in lost[0]["text"] and not lost[0]["quiet"]
        assert r.failed[1] == n
    assert "2 Runden in Folge" in lost[0]["text"]
    r._command("stop", {})                                                     # no round: nothing to tell
    assert not [k for k, _d in _drain(posted) if k == "lost"]
    back()
    r._begin({"t": 3.0, "label": "B"})
    assert r.active is not None and r.failed                                   # until one is really saved
    r._command("stop", {})
    assert [x.label for x in obsrec.load_index(folder)] == ["B"]
    assert not [k for k, _d in _drain(posted) if k == "lost"]


def test_a_drive_that_drops_out_between_two_rounds_is_said_once(obs, tmp_path, monkeypatch):
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    r._game_changed(True)
    assert r._ready
    _drain(posted)
    _dead_drive(monkeypatch, str(tmp_path))
    for _look in range(3):
        r._next_check = 0.0
        r._recheck()
    warns = [d for k, d in _drain(posted) if k == "warn"]
    assert len(warns) == 1 and warns[0]["front"] and not r._ready


def test_obs_that_stops_recording_mid_round_is_noticed_at_once(obs, tmp_path):
    r, posted = _recorder(obs, str(tmp_path), pre=False, tail_s=0)
    r._begin({"t": 1.0, "label": "A"})
    assert r._free_t > 0                                    # not looked at in the moment OBS is still starting
    _drain(posted)
    obs.recording = None
    for _look in range(2):
        r._free_t = 0.0
        r._watchdog()
    warns = [d for k, d in _drain(posted) if k == "warn"]
    assert len(warns) == 1 and "nimmt nicht mehr auf" in warns[0]["text"] and "front" not in warns[0]
    r._command("stop", {})
    assert r.failed[1] == 1 and [k for k, _d in _drain(posted)].count("lost") == 1


def test_rounds_without_obs_are_counted_but_the_window_comes_once(tmp_path):
    import queue
    posted = queue.Queue()
    r = obsrec.Recorder(lambda kind, **d: posted.put((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path))

    def away():
        raise obsrec.ObsError("OBS nicht erreichbar")
    r._client = away
    quiet = []
    for n in range(2):
        r._command("start", {"t": float(n + 1), "label": "A"})
        r._command("stop", {})
        quiet += [d["quiet"] for k, d in _drain(posted) if k == "lost"]
    assert quiet == [False, True] and r.failed[1] == 2


def test_the_overview_says_that_the_last_round_is_missing():
    from types import SimpleNamespace
    from fogscout import overview
    gb = 1024 ** 3
    space = obsrec.Space(free=900 * gb, total=1000 * gb, count=2, folder="D:\\DBD", t=1.0)
    rec = SimpleNamespace(recording=False, space=space, failed=(1.0, 3, "x"), obs_ready=True)
    app = SimpleNamespace(settings={"rec_on": True, "rec_folder": "D:\\DBD"}, recorder=rec)
    assert overview.switch_state(app, "rec", True) == ("err", "3 Runden fehlen")
    rec.failed = (1.0, 1, "x")
    assert overview.switch_state(app, "rec", True) == ("err", "letzte Runde fehlt")
    rec.failed = (1.0, 3, "x")
    assert "3 nicht aufgenommen" in overview.recordings(app).sub
    rec.failed = None
    assert overview.switch_state(app, "rec", True) == ("ok", "bereit")
    assert "nicht aufgenommen" not in overview.recordings(app).sub
    rec.space = obsrec.Space(t=1.0, broken=True)
    assert overview.switch_state(app, "rec", True) == ("err", "Platte nicht lesbar")
    assert overview.recordings(app).sub == "Platte nicht lesbar"


def test_quitting_mid_round_indexes_both_files_and_joins_nothing(tmp_path, monkeypatch):
    """1.55.1 (audit R-2, reproduced): quitting waits app.QUIT_RECORDER_S for the recorder; the entry was written only
    after the join (ffmpeg, minutes for a big file) – a thread ended before left both files outside the index for
    good. While quitting nothing is joined; the entry names the round and its pre-roll."""
    from fogscout.app import QUIT_RECORDER_S
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    joins = []
    monkeypatch.setattr(obsrec, "merge_files", lambda *a, **k: joins.append(a) or time.sleep(60))
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=True, merge=True, tail_s=5)
        r.start()
        r.start_round(t=time.time(), label="Coal Tower", role="killer", killer="Nurse")
        end = time.time() + 5
        while not obs.recording and time.time() < end:
            time.sleep(0.02)
        assert obs.recording
        r.quit()
        r.join(timeout=QUIT_RECORDER_S)
        assert not r.is_alive() and not obs.recording and joins == []
        recs = obsrec.load_index(str(tmp_path))
        assert len(recs) == 1 and recs[0].pre.endswith("(Vorlauf).mkv") and recs[0].pre_s == 0
        assert recs[0].extra.get("merge_failed")
        for n in (recs[0].file, recs[0].pre):
            assert os.path.exists(os.path.join(str(tmp_path), n))
    finally:
        obs.stop()


def test_the_entry_is_in_the_index_before_the_join_starts(tmp_path, monkeypatch):
    """1.55.1 (audit R-2): a thread ended during the join still leaves an entry naming both files."""
    run, _calls = _fake_ffmpeg()
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    seen = []
    real = obsrec.merge_files

    def merge(parts, out, ffmpeg=None, run=None):
        seen.extend(obsrec.load_index(str(tmp_path)))
        return real(parts, out, ffmpeg, run)
    monkeypatch.setattr(obsrec, "merge_files", merge)
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=True, merge=True)
        r._begin({"t": 1.0, "label": "A"})
        r._finish({})
        assert len(seen) == 1 and seen[0].pre.endswith("(Vorlauf).mkv") and seen[0].pre_s == 0
        rec = obsrec.load_index(str(tmp_path))[0]
        assert rec.file == seen[0].file and rec.pre == "" and rec.pre_s == 20.5 and not rec.extra
        assert sorted(os.listdir(str(tmp_path))) == sorted([rec.file, obsrec.INDEX])
    finally:
        obs.stop()


def _join_files(tmp_path):
    pre, rnd = tmp_path / "a (Vorlauf).mkv", tmp_path / "a.mkv"
    pre.write_bytes(PRE_BYTES)
    rnd.write_bytes(ROUND_BYTES)
    return str(pre), str(rnd)


def test_a_failed_replace_after_the_join_keeps_the_pre_roll(tmp_path, monkeypatch):
    """1.55.1 (audit R-3, reproduced): the pre-roll was removed before the joined file took the round's name – a
    failed replace lost it although both files were promised to stay."""
    run, _calls = _fake_ffmpeg()
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    monkeypatch.setattr(obsrec, "RENAME_WAIT", 0)
    pre, rnd = _join_files(tmp_path)
    tries = []

    def held(a, b):
        tries.append(b)
        raise PermissionError("held by a virus scanner")
    monkeypatch.setattr(obsrec.os, "replace", held)
    out = obsrec.Recorder._join(str(tmp_path), pre, rnd)
    assert out == (rnd, os.path.basename(pre), 0.0, False) and len(tries) == obsrec.RENAME_TRIES
    assert sorted(os.listdir(str(tmp_path))) == ["a (Vorlauf).mkv", "a.mkv"]          # both, no "(zusammen)"
    assert open(pre, "rb").read() == PRE_BYTES and open(rnd, "rb").read() == ROUND_BYTES


def test_a_replace_held_a_moment_is_retried_and_a_pre_roll_left_stays_named(tmp_path, monkeypatch):
    """1.55.1 (audit R-3): the replace retries like _move; a pre-roll that cannot be removed afterwards stays in the
    entry (pruned and deleted with the round) instead of becoming an orphan."""
    run, _calls = _fake_ffmpeg()
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    monkeypatch.setattr(obsrec, "RENAME_WAIT", 0)
    pre, rnd = _join_files(tmp_path)
    real_replace, real_remove = os.replace, os.remove
    held = [2]

    def replace(a, b):
        if held[0]:
            held[0] -= 1
            raise PermissionError("busy")
        real_replace(a, b)

    def remove(p):
        if p == pre:
            raise PermissionError("open in a player")
        real_remove(p)
    monkeypatch.setattr(obsrec.os, "replace", replace)
    monkeypatch.setattr(obsrec.os, "remove", remove)
    out = obsrec.Recorder._join(str(tmp_path), pre, rnd)
    assert out == (rnd, os.path.basename(pre), 20.5, True)
    assert open(rnd, "rb").read() == PRE_BYTES + ROUND_BYTES


def test_files_queued_for_upload_or_open_in_an_editor_are_never_pruned(obs, tmp_path):
    """1.55.1 (audit E-1): pruning for room and the farming days deleted recordings the YouTube queue or an open
    editor still used; the app tells the recorder those files (index names or absolute paths)."""
    folder = str(tmp_path)
    os.makedirs(os.path.join(folder, obsrec.FARMING_DIR))
    old = time.time() - 30 * 86400
    recs = []
    for i, name in enumerate(("Farming/up.mkv", "Farming/ed.mkv", "Farming/free.mkv", "a.mkv", "b.mkv")):
        with open(os.path.join(folder, *name.split("/")), "wb") as f:
            f.write(b"\0" * 100)
        recs.append(obsrec.Recording(t=old + i, file=name, farming=name.startswith("Farming")))
    obsrec.save_index(folder, recs)
    r, posted = _recorder(obs, folder, farming_days=7)
    r.protect(["Farming/up.mkv", os.path.join(folder, "Farming", "ed.mkv"), "a.mkv"])
    r._expire_farming(force=True)
    left = obsrec.load_index(folder)
    assert {x.file for x in left} == {"Farming/up.mkv", "Farming/ed.mkv", "a.mkv", "b.mkv"}
    left, deleted = obsrec.prune(folder, left, limit=150, reserve=0, free=10 ** 9, protect=r._protected)
    assert deleted == ["b.mkv"] and {x.file for x in left} == {"Farming/up.mkv", "Farming/ed.mkv", "a.mkv"}
    obsrec.save_index(folder, left)
    r.protect([])                                             # the upload is done, the editor closed
    r._expire_farming(force=True)
    assert {x.file for x in obsrec.load_index(folder)} == {"a.mkv"}


# ------------------------------------------------------------------ "Aufnahmen nachtragen …"
def _video(path, size=obsrec.MIN_FILE_BYTES + 10, mtime=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x1a\x45\xdf\xa3" + b"\0" * (size - 4))               # mkv signature (check_file)
    if mtime is not None:
        os.utime(path, (mtime, mtime))
    return path


def test_videos_without_an_index_entry_are_found_in_the_folder_and_its_farming_subfolder(tmp_path):
    folder, now = str(tmp_path), 1_800_000_000.0
    hour = now - 3600
    for name in ("a.mkv", "a (Vorlauf).mkv", "Farming/f.mkv", "2026-11-14 21-40-05.mkv", "x (zusammen).mkv",
                 "Farming/Replay 2026-11-14.mp4", "Clips/clip.mp4", "Montagen/m.mp4"):
        _video(os.path.join(folder, *name.split("/")), size=100, mtime=hour)
    _video(os.path.join(folder, "old.mkv"), size=100, mtime=now - obsrec.UNINDEXED_MAX_AGE_S - 60)  # an archive
    _video(os.path.join(folder, "on-air.mkv"), size=100, mtime=now - 10)    # OBS writes it now
    with open(os.path.join(folder, "notes.txt"), "w") as fh:
        fh.write("x")
    os.utime(os.path.join(folder, "notes.txt"), (hour, hour))
    try:
        os.symlink(os.path.join(folder, "x (zusammen).mkv"), os.path.join(folder, "link.mkv"))
    except (OSError, NotImplementedError):
        pass
    recs = [obsrec.Recording(t=1.0, file="a.mkv", pre="a (Vorlauf).mkv", inputs="a.mkv.inputs.json"),
            obsrec.Recording(t=2.0, file="Farming/f.mkv")]
    obsrec.save_index(folder, recs)
    found = obsrec.unindexed_videos(folder, recs, now=now)
    assert sorted(n for n, _s, _t in found) == ["2026-11-14 21-40-05.mkv", "Farming/Replay 2026-11-14.mp4",
                                                "x (zusammen).mkv"]
    assert all(s == 100 and t == hour for _n, s, t in found)
    assert obsrec.unindexed_videos(os.path.join(folder, "gone"), recs, now=now) == []


def test_the_recorder_adds_found_videos_as_recordings_without_a_map_and_renames_nothing(tmp_path, monkeypatch):
    """On the user's confirmation the recorder thread (the one writer of the index) takes in only what is still
    unindexed: start = file time minus length, check_file's verdict kept, farming from the subfolder; the files
    stay as they are, and the normal delete path removes one again."""
    folder = str(tmp_path)
    now = time.time()
    mt = round(now - 3600)
    _video(os.path.join(folder, "Replay.mkv"), mtime=mt)
    _video(os.path.join(folder, "Farming", "farm.mkv"), mtime=mt)
    _video(os.path.join(folder, "tiny.mkv"), size=500, mtime=mt)          # "zu klein": taken, marked as damaged
    _video(os.path.join(folder, "a.mkv"), mtime=mt)
    obsrec.save_index(folder, [obsrec.Recording(t=float(mt - 100), file="a.mkv")])
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "media_duration", lambda path, ffmpeg=None, run=None: 100.0)
    posted = []
    r = obsrec.Recorder(lambda kind, **d: posted.append((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=folder)
    before = sorted(os.listdir(folder)) + sorted(os.listdir(os.path.join(folder, "Farming")))
    r.find_unindexed()
    r._command(*r.cmds.get_nowait())
    kind, d = posted[-1]
    assert kind == "unindexed" and d["folder"] == folder and not d["busy"]
    assert sorted(n for n, _s, _t in d["files"]) == ["Farming/farm.mkv", "Replay.mkv", "tiny.mkv"]
    r.adopt(["Replay.mkv", "Farming/farm.mkv", "tiny.mkv", "a.mkv", "../evil.mkv", "missing.mkv"])
    r._command(*r.cmds.get_nowait())
    assert posted[-1] == ("changed", {"what": "adopt", "n": 3, "files": ["Replay.mkv", "Farming/farm.mkv",
                                                                         "tiny.mkv"]})
    after = sorted(os.listdir(folder)) + sorted(os.listdir(os.path.join(folder, "Farming")))
    assert [n for n in after if n != obsrec.INDEX] == [n for n in before if n != obsrec.INDEX]   # nothing renamed
    recs = {x.file: x for x in obsrec.load_index(folder)}
    assert set(recs) == {"a.mkv", "Replay.mkv", "Farming/farm.mkv", "tiny.mkv"}
    rep = recs["Replay.mkv"]
    # a.mkv already starts at mt - 100: the next start is one millisecond later (the start time is the key)
    assert rep.t == pytest.approx(mt - 100 + 0.001) and rep.end == mt and rep.label == "" and rep.map_id == ""
    assert rep.size == obsrec.MIN_FILE_BYTES + 10 and rep.extra == {"adopted": True} and not rep.farming
    assert recs["Farming/farm.mkv"].farming and recs["Farming/farm.mkv"].t == pytest.approx(mt - 100 + 0.002)
    assert recs["tiny.mkv"].extra == {"adopted": True, "bad": "zu klein"}
    assert len({x.t for x in recs.values()}) == 4
    # a second confirmation finds nothing left to take
    r.adopt(["Replay.mkv"])
    r._command(*r.cmds.get_nowait())
    assert posted[-1] == ("changed", {"what": "adopt", "n": 0, "files": []}) and len(obsrec.load_index(folder)) == 4
    # deleting one from the page goes the normal way: only its file
    r._delete_one(recs["Replay.mkv"].t)
    assert not os.path.exists(os.path.join(folder, "Replay.mkv")) and os.path.exists(os.path.join(folder, "a.mkv"))


def test_nothing_is_offered_or_added_while_a_recording_of_ours_runs(tmp_path):
    folder = str(tmp_path)
    _video(os.path.join(folder, "Replay.mkv"), mtime=time.time() - 3600)
    posted = []
    r = obsrec.Recorder(lambda kind, **d: posted.append((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=folder)
    r.active = {"t": time.time()}
    r._find_unindexed()
    assert posted[-1] == ("unindexed", {"files": [], "folder": folder, "busy": True})
    r._adopt(("Replay.mkv",))
    assert obsrec.load_index(folder) == [] and posted[-1][0] == "status"
    r.cfg = obsrec.Config(on=True, folder=os.path.join(folder, "gone"))
    r.active = None
    r._find_unindexed()
    assert posted[-1] == ("unindexed", {"files": [], "folder": None})


def test_an_adopted_real_video_gets_its_length_from_ffmpeg(tmp_path, monkeypatch):
    import subprocess
    ff = obsrec.ffmpeg_exe()
    if ff is None:
        pytest.skip("imageio-ffmpeg not installed")
    folder = str(tmp_path)
    path = os.path.join(folder, "2026-11-14 21-40-05.mkv")
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc=duration=3:size=160x90:rate=30", "-c:v", "libx264", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", path], check=True, timeout=120)
    mt = round(time.time() - 3600)
    os.utime(path, (mt, mt))
    monkeypatch.setattr(obsrec, "MIN_FILE_BYTES", 1)                     # a 3-s test picture is small
    r = obsrec.Recorder(lambda kind, **d: None)
    r.cfg = obsrec.Config(on=True, folder=folder)
    r._adopt(("2026-11-14 21-40-05.mkv",))
    (rec,) = obsrec.load_index(folder)
    assert rec.end == mt and rec.end - rec.t == pytest.approx(3.0, abs=0.1) and "bad" not in rec.extra


# ------------------------------------------------------------------ "Platz für ca. N Runden"
def test_the_space_forecast_divides_the_room_by_what_a_median_round_takes():
    GB = 1024 ** 3
    R = obsrec.Recording
    # rates 1, 2 and 4 MB/s (median 2 MB/s = 2 000 000 B/s), lengths 600, 500, 400 s (median 500 s):
    # one round ≈ 2 000 000 × 500 = 1 000 000 000 bytes
    recs = [R(t=0.0, end=600.0, file="a.mkv", size=600_000_000),
            R(t=1000.0, end=1500.0, file="b.mkv", size=1_000_000_000),
            R(t=2000.0, end=2400.0, file="c.mkv", size=1_600_000_000)]
    free = obsrec.RESERVE + 25_500_000_000                       # 25.5 rounds above the reserve
    assert obsrec.rounds_left(free, recs) == 25
    assert obsrec.rounds_left(obsrec.RESERVE - GB, recs) == 0     # below the reserve: none before pruning
    # a folder limit of 20 GB with 3.2 GB used leaves 16.8 GB → 16 rounds (fewer than the drive would hold)
    assert obsrec.rounds_left(free, recs, limit=20_000_000_000, used=3_200_000_000) == 16
    # fewer than three recordings with a size and a length: no forecast
    odd = [R(t=0.0, end=0.0, file="d.mkv", size=10), R(t=5.0, end=9.0, file="e.mkv", size=0)]
    assert obsrec.rounds_left(free, recs[:2] + odd) is None
    assert obsrec.rounds_left(free, recs[:2] + [R(t=0.0, end=100.0, file="f.mkv", size=100_000_000)]) is not None


def test_taken_in_recordings_are_never_cleaned_up_by_themselves(tmp_path):
    """Saru (16.11.2026, "Ja" to: take in, but never prune automatically): a video taken in with "Aufnahmen nachtragen
    …" may be one the user recorded by hand – neither room nor farming days delete it, only the user from the page
    (the normal delete path, test_the_recorder_adds_found_videos_as_recordings_without_a_map_and_renames_nothing)."""
    folder = str(tmp_path)
    os.makedirs(os.path.join(folder, obsrec.FARMING_DIR))
    recs = []
    for i, name in enumerate(("own0.mkv", "taken.mkv", "own2.mkv")):
        with open(os.path.join(folder, name), "wb") as f:
            f.write(b"\0" * 100)
        recs.append(obsrec.Recording(t=float(i), file=name, extra={"adopted": True} if name == "taken.mkv" else {}))
    assert [obsrec.adopted(r) for r in recs] == [False, True, False]
    # room for one file only: both own recordings go, the taken-in one (older than own2) stays
    left, deleted = obsrec.prune(folder, recs, limit=100, reserve=0, free=10 ** 9)
    assert deleted == ["own0.mkv", "own2.mkv"] and [r.file for r in left] == ["taken.mkv"]
    assert os.path.exists(os.path.join(folder, "taken.mkv"))
    # farming days: an old taken-in farming video stays, an own one of the same age goes
    now = 100 * 86400.0
    farm = []
    for name, extra in (("Farming/own.mkv", {}), ("Farming/taken.mkv", {"adopted": True})):
        with open(os.path.join(folder, *name.split("/")), "wb") as f:
            f.write(b"\0" * 100)
        farm.append(obsrec.Recording(t=1.0, file=name, farming=True, extra=extra))
    assert [r.file for r in obsrec.expired_farming(farm, 7, now)] == ["Farming/own.mkv"]
    left, deleted = obsrec.prune_farming(folder, farm, 7, now=now)
    assert deleted == ["Farming/own.mkv"] and [r.file for r in left] == ["Farming/taken.mkv"]


# ---- CR-003 (code review): every connection failure is an ObsError
class _BrokenSock:
    def __init__(self, recv=None, send=None):
        self._recv, self._send = recv, send

    def sendall(self, data):
        if self._send:
            raise self._send

    def recv(self, n):
        if isinstance(self._recv, BaseException):
            raise self._recv
        out, self._recv = self._recv[:n], self._recv[n:]
        return out

    def settimeout(self, t):
        pass

    def close(self):
        pass


@pytest.mark.parametrize("sock", [
    _BrokenSock(recv=TimeoutError("timed out")),
    _BrokenSock(recv=ConnectionResetError()),
    _BrokenSock(recv=b"", send=BrokenPipeError()),
    _BrokenSock(recv=obsrec._frame(b"\xff\xfe not utf-8")),
    _BrokenSock(recv=obsrec._frame(b"[1, 2]")),
    _BrokenSock(recv=obsrec._frame(b"{not json")),
    _BrokenSock(recv=obsrec._frame(b"x", 9) * (obsrec.ObsClient.MAX_FRAMES + 5)),     # an endless ping stream
], ids=["timeout", "reset", "broken-pipe", "utf8", "not-a-dict", "not-json", "ping-flood"])
def test_a_broken_connection_is_always_an_obs_error(sock):
    c = obsrec.ObsClient(1, "")
    c._sock = sock
    with pytest.raises(obsrec.ObsError):
        c.request("StopRecord")


def test_a_timeout_in_stoprecord_keeps_the_round_and_is_tried_again(obs, tmp_path):
    """CR-003: a raw TimeoutError in StopRecord skipped the retry of audit R-1 (``_pending`` already cleared) and OBS
    recorded on for up to 45 minutes. Now it is an ObsError: the round stays ours and the stop is tried again."""
    folder = str(tmp_path)
    r, _posted = _recorder(obs, folder, pre=False, tail_s=0)
    r._begin({"t": 1000.0, "label": "Coal Tower"})
    real = r._client

    def timing_out():
        c = real()
        c._sock.close()
        c._sock = _BrokenSock(recv=TimeoutError("timed out"))
        return c
    r._client = timing_out
    r._command("stop", {})
    assert r.active is not None and r._pending is not None and obs.recording
    r._client = real
    r._pending = (r._pending[0], time.time())
    r._idle_work()
    assert r.active is None and not obs.recording and len(obsrec.load_index(folder)) == 1


# ---- CR-007 (code review): looked at again right before a move or delete
def test_the_last_look_before_a_move_needs_the_file_and_no_link_below_the_folder(tmp_path, dir_link):
    folder = tmp_path / "Aufnahmen"
    (folder / "sub").mkdir(parents=True)
    video = folder / "sub" / "a.mkv"
    video.write_bytes(b"x")
    assert obsrec.obs_file(str(tmp_path / "missing.mkv")).endswith(".mkv")
    assert obsrec.obs_file(str(tmp_path / "missing.mkv"), strict=True) == ""      # the last look: must be there
    assert obsrec.obs_file(str(video), inside=str(folder), strict=True) == str(video)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "b.mkv").write_bytes(b"x")
    dir_link(elsewhere, folder / "linked")                                       # a junction below our folder
    assert obsrec.obs_file(str(folder / "linked" / "b.mkv"), inside=str(folder), strict=True) == ""
    dir_link(folder, tmp_path / "chosen")                                        # the folder itself may be a link
    assert obsrec.obs_file(str(tmp_path / "chosen" / "sub" / "a.mkv"), inside=str(tmp_path / "chosen"),
                           strict=True) != ""


def test_the_scene_follows_the_game_only_between_the_two_scenes_the_user_named(obs, tmp_path):
    """1.57.119 (docs/regeln/obs.md): with the tick set and DBD running, "match"/"lobby" switch OBS between the two
    named scenes – never from a scene the user chose by hand, never without the tick, never to a scene not named;
    only GetCurrentProgramScene and SetCurrentProgramScene are asked."""
    r, posted = _recorder(obs, str(tmp_path), pre=False, scenes=True, scene_lobby="Lobby", scene_match="Match")
    obs.scene = "Lobby"
    r._scene("match")
    assert obs.scene == "Lobby"                                # DBD not running: nothing
    r._game = True
    del obs.requests[:]
    r._scene("match")
    assert obs.scene == "Match"
    assert [k for k, _d in obs.requests if k not in ("GetVersion",)] == ["GetCurrentProgramScene",
                                                                        "SetCurrentProgramScene"]
    r._scene("match")                                          # already there: only looked at
    assert [k for k, _d in obs.requests].count("SetCurrentProgramScene") == 1
    r._scene("lobby")
    assert obs.scene == "Lobby"
    obs.scene = "Pause"                                        # the user's own choice is left alone
    r._scene("match")
    assert obs.scene == "Pause"
    obs.scene = "Lobby"
    r._scene("loading")                                        # a state without a scene
    assert obs.scene == "Lobby"
    r.cfg = obsrec.Config(on=True, port=obs.port, scenes=False, scene_lobby="Lobby", scene_match="Match")
    r._scene("match")
    assert obs.scene == "Lobby"                                # tick off
    r.cfg = obsrec.Config(on=True, port=obs.port, scenes=True, scene_lobby="Lobby", scene_match="Gibt es nicht")
    r._scene("match")
    assert obs.scene == "Lobby"                                # OBS has no such scene: said, nothing switched
    kinds = [k for k, _d in iter(lambda: posted.get_nowait() if not posted.empty() else None, None)]
    assert "status" in kinds
    r.scene("lobby")
    assert r.cmds.get_nowait() == ("scene", "lobby")


@pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")
def test_the_app_tells_the_recorder_only_when_the_game_changes_between_lobby_and_match(tmp_path):
    """1.57.119: with the tick set and DBD there, the 250-ms tick sends "lobby", then "match" from the spawn on
    (held until the banner opened the round) and "lobby" again after the round – each once; nothing without the tick."""
    import json
    import time
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        sent = []
        app.recorder.scene = sent.append
        app.simulate, app.game = None, object()
        app._scene_tick()
        assert sent == []                                          # tick off
        app.settings.set("rec_scenes", True)
        app._scene_tick()
        app._scene_tick()
        assert sent == ["lobby"]
        app._scene_hold = time.time() + 60                         # the loading screen ended
        app._scene_tick()
        app._hist = {"t": time.time(), "map_id": "x"}
        app._scene_hold = 0.0
        app._scene_tick()
        assert sent == ["lobby", "match"]
        app._hist = None
        app._scene_tick()
        assert sent == ["lobby", "match", "lobby"]
        app.game = None                                            # DBD gone: the next start says its state again
        app._scene_tick()
        app.game = object()
        app._scene_tick()
        assert sent[-2:] == ["lobby", "lobby"]
    finally:
        app.game, app._hist = None, None
        app.quit()


def test_the_connection_test_tells_its_own_result(obs, tmp_path):
    """1.57.173 (code review): the window "Einrichten" took any good news in OBS's status line for a test that went
    well – the test says so itself, with its number; one that failed says nothing."""
    r, posted = _recorder(obs, str(tmp_path), pre=False)
    r._command("test", 1)
    assert _drain(posted)[-1] == ("tested", {"number": 1})
    r.cfg.port = 1                                            # nothing listening
    r._command("test", 2)
    assert [k for k, _d in _drain(posted)] == ["status"]
    r.cfg.port, r.cfg.folder = obs.port, str(tmp_path / "gone")          # OBS answers, the drive is away
    r._command("test", 3)
    assert [k for k, _d in _drain(posted)] == ["status"]
