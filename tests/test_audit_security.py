"""1.57.174: what the audit of the whole program found on the security side – each of these was reproduced first."""
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import autostart, clipedit, config, fsops, history, icon, launch, obsoverlay, official, statsclaude, update  # noqa: E402
from fogscout import ytupload as yt  # noqa: E402


def _twin(tmp_path, name):
    """A file of someone else's that a second name ``name`` (a hard link – no special right needed) points at."""
    victim = tmp_path / "victim.txt"
    victim.write_bytes(b"not ours")
    os.link(victim, tmp_path / name)
    return victim


def test_no_net_or_qt_variable_of_the_user_reaches_the_elevated_program():
    """Reproduced on Windows: the elevated PowerShell loaded the DLL named in COR_PROFILER_PATH, Qt the one named in
    QT_OPENGL_DLL – both from HKCU\\Environment, which any program of the user may write."""
    evil = {"COR_ENABLE_PROFILING": "1", "COR_PROFILER": "{1}", "cor_profiler_path": "C:/evil.dll",
            "CORECLR_PROFILER_PATH_64": "C:/evil.dll", "COMPlus_InstallRoot": "C:/evil", "DOTNET_STARTUP_HOOKS": "C:/evil.dll"}
    qt = {"QT_OPENGL_DLL": "C:/evil.dll", "QT_WIDGETS_RHI": "1", "QT_WIDGETS_RHI_BACKEND": "opengl", "QML_IMPORT_PATH": "C:/evil"}
    good = {"PATH": "C:/Windows", "QT_SCALE_FACTOR": "1.5", "QT_QPA_PLATFORM": "offscreen"}
    assert launch.clean_elevated_environment({**evil, **qt, **good}, "") == good
    assert update._clean_environment({**evil, "PATH": "x"}) == {"PATH": "x"}
    assert not set(autostart.powershell_env({**evil, "PATH": "x"})) - {"PATH", "PSModulePath"}


@pytest.mark.skipif(sys.platform != "win32", reason="PowerShell of Windows")
def test_powershell_really_starts_without_the_users_profiler():
    env = autostart.powershell_env({**os.environ, "COR_ENABLE_PROFILING": "1", "COR_PROFILER": "{1}"})
    out = subprocess.run([autostart._system_exe("WindowsPowerShell", "v1.0", "powershell.exe"), "-NoProfile", "-NonInteractive",
                          "-Command", "[string]$env:COR_ENABLE_PROFILING + '|' + [string]$env:COR_PROFILER"],
                         env=env, capture_output=True, text=True, timeout=60)
    assert out.stdout.strip() == "|"


def test_the_programs_own_files_are_never_written_through_a_second_name(tmp_path):
    """settings.json.broken, the icon's and the OBS picture's temp file had names known in advance."""
    victim = _twin(tmp_path, "settings.json.broken")
    (tmp_path / "settings.json").write_text("{broken", encoding="utf-8")
    assert config.Settings(str(tmp_path / "settings.json")).load_error
    assert victim.read_bytes() == b"not ours"
    assert (tmp_path / "settings.json.broken").read_text(encoding="utf-8") == "{broken"
    os.link(victim, tmp_path / (icon.FILE + ".tmp"))
    assert os.path.getsize(icon.ensure_ico(str(tmp_path))) > 0 and victim.read_bytes() == b"not ours"
    w = obsoverlay.Writer(str(tmp_path / "cache" / "obs.png"))
    os.makedirs(tmp_path / "cache")
    os.link(victim, tmp_path / "cache" / "obs.png.tmp")
    w._write([], (0, 0))
    assert (tmp_path / "cache" / "obs.png").stat().st_size > 0 and victim.read_bytes() == b"not ours"


def test_ffmpeg_never_writes_onto_a_second_name(tmp_path):
    victim = _twin(tmp_path, "clip.mp4.tmp")
    ran = []
    ok, _why = clipedit.cut(str(tmp_path / "a.mp4"), 0, 2, str(tmp_path / "clip.mp4"), ffmpeg="ffmpeg",
                            run=lambda a: (ran.append(a), (0, b""))[1])
    assert not ok and not ran and victim.read_bytes() == b"not ours"
    assert not fsops.foreign_name(str(tmp_path / "free")) and fsops.foreign_name(str(tmp_path))


def test_a_copy_that_begins_after_a_timed_box_is_cut_exactly(tmp_path):
    """A stream copy begins at the key frame before the start: the seconds a box had hidden were in the clip."""
    seen = []

    def run(a):
        seen.append(a)
        return 1, b""
    info = clipedit.Info(duration=60.0, width=320, height=180, fps=30.0)

    def copied(boxes):
        seen.clear()
        clipedit.cut(str(tmp_path / "a.mp4"), 10.1, 20.0, str(tmp_path / "o.mp4"), "copy", "ffmpeg", run=run, info=info,
                     censor=boxes)
        return "copy" in seen[0]
    assert copied([])
    assert not copied([(0.0, 0.5, 0.2, 0.2, 5.0, 10.0)])
    assert "-filter_complex" not in seen[0]                                    # exact, and nothing drawn (CR-012)
    assert copied([(0.0, 0.5, 0.2, 0.2, 40.0, 50.0)])                          # a box far behind it: still a copy


def test_claude_never_gets_the_result_of_one_round_out_of_a_group_of_two():
    """One killer and one survivor round are two rounds – "all" held the kills of the one, the escape of the other."""
    def played(i, role, kills=0, bp=0, wait=None, ping=None):
        r = history.Round(t=1.8e9 + i, seconds=600 + 100 * i, map_id="", map="", role=role, wait=wait, ping=ping)
        opp = [official.Player("survivor", "Meg Thomas", "Sacrificed" if n < kills else "Escaped") for n in range(4)]
        return r, official.Match(t=r.t, map="", role=role, bp=bp, status="Escaped",
                                 opp=opp if role == "killer" else [official.Player("killer", "The Nurse")])
    pair = [played(0, "killer", 4, 30000, 55.0, 20.0), played(1, "survivor")]
    assert statsclaude.summary([r for r, _m in pair], {id(r): m for r, m in pair})["all"] == {
        "n": 2, "n_official": 2, "minutes": 10.8}
    pair = [played(0, "killer", 4), played(1, "killer", 1), played(2, "killer", 1), played(3, "killer", 4)]
    group = statsclaude.summary([r for r, _m in pair], {id(r): m for r, m in pair})["all"]
    assert group["kills"] == 2.5 and group["four_k"] == 0.5


def test_the_youtube_client_id_stays_on_this_pc(tmp_path):
    """PRIVACY.md says so; the export and the ZIP held it."""
    config.export_settings({"youtube_client_id": "1-a.apps.googleusercontent.com", "scans_per_second": 5}, str(tmp_path / "e.json"))
    assert "youtube_client_id" not in (tmp_path / "e.json").read_text(encoding="utf-8")


# ---- the upload queue
def _uploader(folder, monkeypatch):
    up = yt.Uploader(lambda *_a: None, opener=lambda url: False)            # not started: driven by hand
    up.folder = str(folder)
    monkeypatch.setattr(up, "_access", lambda: "token")
    sent = {"opened": 0, "bytes": b""}

    def start(*_a):
        sent["opened"] += 1
        return yt.ENDPOINTS["upload"] + "?upload_id=1"

    def chunk(_access, _session, path, start_, size, chunk=None, source=None, stop=None):
        with source() as fh:
            fh.seek(start_)
            sent["bytes"] += fh.read(4)
        return ("more", start_ + 4) if start_ + 4 < size else ("done", "vid")
    monkeypatch.setattr(yt, "start_upload", start)
    monkeypatch.setattr(yt, "send_chunk", chunk)
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)                            # one piece per tick
    up.client_id, up.secret, up._refresh = "123456789012-abcdefghijklmnop.apps.googleusercontent.com", "s", "r"
    return up, sent


def test_a_video_whose_session_is_open_goes_on_when_the_days_quota_is_used(tmp_path, monkeypatch):
    """The session is the insert the quota counts – counted once more for every tick, the sixth video of a day stopped
    after its first piece and went on the next day."""
    (tmp_path / "a.mp4").write_bytes(b"12345678")
    up, sent = _uploader(tmp_path, monkeypatch)
    for _ in range(yt.UPLOADS_DAY - 1):
        up.quota.spend(yt.time.time())
    up.jobs = [yt.Job(rel="a.mp4")]
    up._tick()
    assert len(up.jobs) == 1 and sent["bytes"] == b"1234"
    up._tick()
    assert not up.jobs and sent["bytes"] == b"12345678" and sent["opened"] == 1
    up.jobs = [yt.Job(rel="a.mp4")]                                          # the next one really waits
    up._tick()
    assert len(up.jobs) == 1 and sent["opened"] == 1


def test_another_video_under_the_queued_name_is_never_uploaded(tmp_path, monkeypatch):
    """The queue holds names relative to the recordings folder: another folder chosen while it waited, and that
    folder's video of the same name went up under the first one's title."""
    for d, data in (("a", b"mine"), ("b", b"private!")):
        (tmp_path / d).mkdir()
        (tmp_path / d / "clip.mp4").write_bytes(data)
    up, sent = _uploader(tmp_path / "b", monkeypatch)
    up.jobs = [yt.Job(rel="clip.mp4", ident=yt.identity(os.stat(tmp_path / "a" / "clip.mp4")))]
    up._tick()
    assert not up.jobs and not sent["opened"] and not sent["bytes"]


def test_the_upload_reads_nothing_through_a_link_and_only_videos(tmp_path, monkeypatch, dir_link):
    (tmp_path / "rec").mkdir()
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "secret.mp4").write_bytes(b"secret")
    dir_link(tmp_path / "out", tmp_path / "rec" / "Clips")
    up, sent = _uploader(tmp_path / "rec", monkeypatch)
    up.jobs = [yt.Job(rel="Clips/secret.mp4")]
    up._tick()
    assert not up.jobs and not sent["opened"] and not sent["bytes"]
    with pytest.raises(OSError):
        fsops.open_inside(str(tmp_path / "rec"), str(tmp_path / "rec" / "Clips" / "secret.mp4"))
    assert yt.Job.from_dict({"rel": "settings.json"}) is None and yt.Job.from_dict({"rel": "a.mp4"}) is not None
