"""1.57.194: connections and privacy – each of these went wrong before."""
import os
import random
import sys
import time
import types

import pytest

from fogscout import config, connwatch, history, official, statsclaude


# ------------------------------------------------------------------ disconnecting: the stored token goes first
class _Queue:
    def __init__(self, settings):
        self.settings, self.seen = settings, []

    def logout(self):
        self.seen.append(("logout", self.settings.get("youtube_token"), self.settings.get("spotify_token"),
                          dict(self.settings.get("youtube_playlist_names") or {})))


def _app(tmp_path):
    st = config.Settings(str(tmp_path / "settings.json"))
    st.data.update(youtube_token="enc:old", spotify_token="enc:old", youtube_playlist_names={"PL1": "Clips"},
                   youtube_playlist_clip="PL1", youtube_playlist_round="PL1", youtube_client_id="id.apps",
                   youtube_client_secret="enc:secret")
    app = types.SimpleNamespace(settings=st, yt_pl_vars={"clip": None, "round": None}, filled=[])
    app._save_soon = lambda: None
    app._yt_playlists_fill = lambda: app.filled.append(1)
    app.youtube = app.spotify = _Queue(st)
    return app


def test_disconnecting_youtube_drops_the_token_and_the_playlists_before_the_thread_hears_of_it(tmp_path):
    from fogscout.app_youtube import YouTubeUpload
    app = _app(tmp_path)
    YouTubeUpload._youtube_logout(app)
    assert app.youtube.seen == [("logout", "", "enc:old", {})]          # cleared before it was queued
    st = app.settings
    assert st["youtube_playlist_clip"] == st["youtube_playlist_round"] == "" and app.filled
    assert st["youtube_client_id"] == "id.apps" and st["youtube_client_secret"] == "enc:secret"   # the user's client


def test_disconnecting_spotify_drops_the_token_before_the_thread_hears_of_it(tmp_path):
    from fogscout.app_spotify import SpotifyUpNext
    app = _app(tmp_path)
    SpotifyUpNext._spotify_logout(app)
    assert app.spotify.seen == [("logout", "enc:old", "", {"PL1": "Clips"})]


def test_the_youtube_playlists_are_not_exported(tmp_path):
    st = config.Settings(str(tmp_path / "settings.json"))
    st.data.update(youtube_playlist_names={"PL1": "Clips"}, youtube_playlist_clip="PL1", youtube_playlist_round="PL1")
    out = tmp_path / "export.json"
    config.export_settings(st.data, str(out))
    text = out.read_text(encoding="utf-8")
    assert "PL1" not in text and "youtube_playlist_" not in text


# ------------------------------------------------------------------ statistics: no rest of a single round
def _round(t, map_, role, killer="", region="eu-central-1"):
    return history.Round(t=t, seconds=600, map_id=map_.lower(), map=map_, region=region, role=role,
                         killer=killer, wait=60.0, ping=40.0)


PARTITIONS = {"by_role": None, "by_region": None, "by_time_of_day": None, "by_weekday": None,
              "killer_by_own_killer": "killer", "killer_by_map": "killer", "survivor_by_map": "survivor",
              "survivor_by_opposing_killer": "survivor"}


def _rests(rounds, data):
    """Per partitioning kind: the rounds of its reference minus the rounds of the groups shown."""
    used = [r for r in rounds if not r.custom]
    out = {}
    for kind, role in PARTITIONS.items():
        shown = data.get(kind, {})
        if not shown:                    # nothing of the kind sent: its rounds are only in by_role (checked there)
            continue
        ref = sum(1 for r in used if role is None or r.role == role)
        out[kind] = ref - sum(g["n"] for g in shown.values())
    return out


def test_one_small_group_left_cannot_be_worked_out_from_the_total():
    base = time.mktime((2026, 11, 2, 20, 0, 0, 0, 0, -1))
    rounds = [_round(base + i * 900, "Coal Tower", "killer", "The Nurse", "eu-central-1") for i in range(4)]
    rounds.append(_round(base + 9000, "Coal Tower", "killer", "The Nurse", "us-east-1"))   # one round in us-east-1
    data = statsclaude.summary(rounds, {})
    assert "by_region" not in data                       # eu-central-1 shown = 5 − 4: that round's own values
    assert all(rest == 0 or rest >= statsclaude.MIN_GROUP for rest in _rests(rounds, data).values())


def test_no_kind_leaves_a_rest_of_one_round():
    rng = random.Random(4)
    maps, killers = ("Coal Tower", "Ormond", "Haddonfield", "Gideon"), ("The Nurse", "The Blight", "The Hag")
    regions = ("eu-central-1", "us-east-1", "ap-south-1", "")
    for case in range(60):
        base = time.mktime((2026, 11, 2, 0, 0, 0, 0, 0, -1))
        rounds = [_round(base + rng.randrange(0, 7 * 86400), rng.choice(maps), rng.choice(("killer", "survivor")),
                         rng.choice(killers), rng.choice(regions)) for _ in range(rng.randrange(2, 14))]
        for r in rounds:
            if r.role == "survivor":
                r.killer = ""
        data = statsclaude.summary(rounds, {})
        for kind, rest in _rests(rounds, data).items():
            assert rest == 0 or rest >= statsclaude.MIN_GROUP, (case, kind, rest)
        week = statsclaude.week(rounds, {}, base + 7 * 86400)
        for part in week.values():
            assert all(not (0 < n < statsclaude.MIN_GROUP) for t in part.values() if isinstance(t, dict)
                       for g in t.values() if isinstance(g, dict) for n in [g.get("n", 2)])


def test_a_perk_group_leaves_no_single_round_outside_it():
    base = time.mktime((2026, 11, 2, 20, 0, 0, 0, 0, -1))
    rounds = [_round(base + i * 900, "Coal Tower", "killer", "The Nurse") for i in range(3)]
    off = {}
    for i, r in enumerate(rounds):
        perks = [[1, "Pop Goes the Weasel"]] + ([[2, "Hex: Ruin"]] if i else [])     # one round without Ruin
        off[id(r)] = official.Match(t=r.t, map=r.map, role="killer", character="The Nurse", bp=30000, perks=perks,
                                    opp=[official.Player("survivor", "Meg Thomas", "Escaped")])
    data = statsclaude.summary(rounds, off)
    perks = data.get("killer_by_own_perk", {})
    assert "Pop Goes the Weasel" in perks and "Hex: Ruin" not in perks       # all 3 minus Ruin's 2 = the one round


# ------------------------------------------------------------------ the capture's control file
def test_stopping_deletes_the_control_file_and_writes_nothing_through_a_link(tmp_path, monkeypatch):
    w = connwatch.ConnectionWatch()
    written = []
    real_open = open

    def spy(path, mode="r", *a, **k):
        if "w" in mode:
            written.append(path)
        return real_open(path, mode, *a, **k)
    monkeypatch.setattr("builtins.open", spy)
    control, result = tmp_path / "fogscout-net-abcdef.json", tmp_path / "fogscout-netres-abcdef.json"
    control.write_text('{"stop": false}', encoding="utf-8")
    result.write_text("{}", encoding="utf-8")
    w.control, w.result, w.proc = str(control), str(result), None
    w.stop()
    assert not control.exists() and not result.exists() and written == []      # deleted, never written again
    assert connwatch.netwatch.why_stop(str(control), time.time()) == "gone"     # the helper ends on a missing file


def test_the_control_file_is_refreshed_only_as_a_plain_file():
    src = open(connwatch.__file__, encoding="utf-8").read()
    poll = src[src.index("    def poll("):src.index("        t2 = time.perf_counter()", src.index("    def poll("))]
    assert "fsops.foreign_name(self.control)" in poll
    assert poll.index("foreign_name(self.control)") < poll.index("os.utime(self.control)")
    remove = src[src.index("def _remove("):]
    assert "fsops.delete_inside(" in remove and "os.remove(" not in remove.split("\n\n\n")[0]


# ------------------------------------------------------------------ the single-instance objects: by their owner
def test_restart_and_the_show_event_check_the_owner():
    from fogscout import restart
    src = open(restart.__file__, encoding="utf-8").read()
    running = src[src.index("def _program_running("):src.index("def _kernel32(")]
    assert "admin_owned(h)" in running
    create = src[src.index("def show_event_create("):src.index("def show_requested(")]
    assert "ERROR_ALREADY_EXISTS" in create and "admin_owned(h)" in create
    ask = src[src.index("def ask_running_copy_to_show("):src.index("def wait_and_start(")]
    assert "admin_owned(h)" in ask
    from fogscout import __main__ as m
    assert m._admin_owned(None) is False and restart.admin_owned(None) is False


@pytest.mark.skipif(sys.platform != "win32", reason="Windows kernel objects")
def test_a_mutex_of_a_normal_program_does_not_keep_an_elevated_helper_waiting():
    import ctypes
    from fogscout import restart
    name = f"Local\\FogScout.Test.{os.getpid()}.{time.time_ns()}"
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.restype = ctypes.c_void_p
    h = k32.CreateMutexW(None, False, name)
    try:
        assert restart._program_running(name, elevated=False)
        from fogscout.launch import elevated
        if not elevated():                               # made by this normal process: no administrator owns it
            assert not restart._program_running(name, elevated=True)
    finally:
        k32.CloseHandle(ctypes.c_void_p(h))
