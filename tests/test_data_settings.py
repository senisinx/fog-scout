"""1.57.193: data, settings and export – each of these went wrong before."""
import json
import os
import types

from fogscout import clipedit, config, project, projectsave


# ------------------------------------------------------------------ a Discord export that cannot fit
def test_the_longest_clip_that_can_fit_is_known_before_ffmpeg_starts():
    assert 290 < clipedit.discord_max_seconds(10) < 310 and 740 < clipedit.discord_max_seconds(25) < 770
    assert clipedit.discord_too_long(200, 10) == ""
    assert "10 MB" in clipedit.discord_too_long(400, 10)
    calls = []
    ok, why = clipedit.cut("a.mp4", 0, 400, "out.mp4", "discord", ffmpeg="ffmpeg", run=lambda a: calls.append(a),
                           target_mb=10, info=clipedit.Info(600, 1920, 1080, 60.0, 1))
    assert not ok and why == clipedit.discord_too_long(400, 10) and calls == []
    edit = clipedit.Edit([clipedit.Part(0, 200), clipedit.Part(300, 500)])
    ok, why = clipedit.export("a.mp4", edit, "out.mp4", "discord", ffmpeg="ffmpeg", run=lambda a: calls.append(a),
                              target_mb=10, info=clipedit.Info(600, 1920, 1080, 60.0, 1))
    assert not ok and why == clipedit.discord_too_long(400, 10) and calls == []


def test_a_second_try_over_the_limit_is_not_published(tmp_path):
    out = str(tmp_path / "clip.mp4")
    calls = []

    def run(args):
        calls.append(args)
        with open(args[-1], "wb") as fh:           # the rate control overshoots both times
            fh.write(b"x" * (2 * 1024 * 1024))
        return 0, b""
    ok, why = clipedit.cut("a.mp4", 0, 20, out, "discord", ffmpeg="ffmpeg", run=run, target_mb=1,
                           info=clipedit.Info(60, 1920, 1080, 60.0, 1))
    assert not ok and "1 MB" in why and len(calls) == 2
    assert not os.path.exists(out) and not [n for n in os.listdir(tmp_path) if n != "clip.mp4"]


def test_a_second_try_under_the_users_limit_is_kept(tmp_path):
    out, sizes = str(tmp_path / "clip.mp4"), [int(1.5 * 1024 * 1024), int(0.9 * 1024 * 1024)]

    def run(args):
        with open(args[-1], "wb") as fh:
            fh.write(b"x" * sizes.pop(0))
        return 0, b""
    ok, _why = clipedit.cut("a.mp4", 0, 20, out, "discord", ffmpeg="ffmpeg", run=run, target_mb=1,
                            info=clipedit.Info(60, 1920, 1080, 60.0, 1))
    assert ok and os.path.getsize(out) == int(0.9 * 1024 * 1024)


# ------------------------------------------------------------------ settings.json locked at the start
def test_a_locked_settings_file_is_neither_broken_nor_written(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"languages": ["en"]}), encoding="utf-8")
    monkeypatch.setattr(config.time, "sleep", lambda s: None)

    def locked(*a, **k):
        raise PermissionError(13, "locked by a backup program")
    monkeypatch.setattr(config, "open", locked, raising=False)
    s = config.Settings(str(path))
    monkeypatch.undo()
    assert s.locked and s.frozen and s.load_error and not s.save()
    assert not (tmp_path / "settings.json.broken").exists()
    assert json.loads(path.read_text(encoding="utf-8")) == {"languages": ["en"]}


def test_a_short_lock_is_waited_out(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"languages": ["en"]}), encoding="utf-8")
    real, left, waited = open, [3], []
    monkeypatch.setattr(config.time, "sleep", waited.append)

    def flaky(*a, **k):
        if left[0]:
            left[0] -= 1
            raise PermissionError(13, "locked")
        return real(*a, **k)
    monkeypatch.setattr(config, "open", flaky, raising=False)
    s = config.Settings(str(path))
    assert not s.locked and not s.load_error and s["languages"] == ["en"]
    assert len(waited) == 3 and sum(config.LOCK_WAITS) <= 4.0


def test_keep_and_reset_leaves_a_locked_file_alone(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    path.write_text('{"languages": ["en"]}', encoding="utf-8")
    monkeypatch.setattr(config, "_read_json", lambda p: (_ for _ in ()).throw(PermissionError(13, "locked")))
    assert config.keep_and_reset(str(path)) is False
    assert path.read_text(encoding="utf-8") == '{"languages": ["en"]}' and not (tmp_path / "settings.json.broken").exists()


# ------------------------------------------------------------------ the import replaces the notes: a copy first
def _importer(tmp_path, monkeypatch):
    from fogscout import app_settings, restart
    monkeypatch.setattr(restart, "spawn_helper", lambda root: False)
    st = config.Settings(str(tmp_path / "settings.json"))
    st.data["map_notes"] = {"ormond": "Shack links"}
    app = types.SimpleNamespace(settings=st, data_dir=str(tmp_path), root_dir=str(tmp_path), told=[], logs=[])
    app._restart_blocked = lambda title: False
    app._quit_phase1 = lambda again: True
    app._inform = lambda title, text: app.told.append(text)
    app._log = lambda text, cat: app.logs.append(text)
    app.quit = lambda: None
    app._settings_replaced = app_settings.SettingsTab._settings_replaced.__get__(app)
    return app, app_settings.SettingsTab._import_settings_go.__get__(app)


def test_the_import_keeps_a_copy_of_the_notes_first(tmp_path, monkeypatch):
    app, go = _importer(tmp_path, monkeypatch)
    new = config.copy.deepcopy(app.settings.data)
    new["map_notes"] = {}
    go(str(tmp_path / "other.json"), new)
    (kept,) = os.listdir(tmp_path / "backup")
    assert json.loads((tmp_path / "backup" / kept).read_text(encoding="utf-8"))["map_notes"] == {"ormond": "Shack links"}
    assert app.settings.data["map_notes"] == {}


def test_no_copy_no_import(tmp_path, monkeypatch):
    app, go = _importer(tmp_path, monkeypatch)
    monkeypatch.setattr(config, "save_before_reset", lambda data, folder: (_ for _ in ()).throw(OSError("full")))
    new = config.copy.deepcopy(app.settings.data)
    new["map_notes"] = {}
    go(str(tmp_path / "other.json"), new)
    assert app.settings.data["map_notes"] == {"ormond": "Shack links"} and app.told and "full" in app.told[0]


# ------------------------------------------------------------------ a save cut off between backup and new file
def _project_bytes(pid, file="Runde 1.mp4", size=1000, seq=3):
    return json.dumps({"format": project.FORMAT, "version": 2, "id": pid, "saved": 1_700_000_000.0,
                       "rev": {"seq": seq}, "source": {"file": file, "size": size}}).encode("utf-8")


def test_a_cut_off_save_is_found_for_its_recording_only(tmp_path):
    pid = project.new_id()
    main = os.path.join(str(tmp_path), project.file_name2("Runde 1.mp4", pid))
    tmp = os.path.join(str(tmp_path), "." + os.path.basename(main) + ".4711.abcd1234.tmp")
    with open(tmp, "wb") as fh:
        fh.write(_project_bytes(pid))
    other = os.path.join(str(tmp_path), "." + project.file_name2("Runde 2.mp4", pid) + ".4711.ffff0000.tmp")
    with open(other, "wb") as fh:
        fh.write(_project_bytes(pid, file="Runde 2.mp4"))
    (found,) = projectsave.interrupted(str(tmp_path), {"file": "Runde 1.mp4", "size": 1000})
    assert found[0] == tmp and found[1] == main and found[2].id == pid
    assert projectsave.interrupted(str(tmp_path), {"file": "Runde 1.mp4", "size": 999}) == []
    with open(main, "wb") as fh:                   # the project file is there: a normal leftover, not offered
        fh.write(_project_bytes(pid))
    assert projectsave.interrupted(str(tmp_path), {"file": "Runde 1.mp4", "size": 1000}) == []


def test_restoring_never_replaces_a_file_and_keeps_the_temp_as_a_backup(tmp_path):
    pid = project.new_id()
    main = os.path.join(str(tmp_path), project.file_name2("Runde 1.mp4", pid))
    tmp = os.path.join(str(tmp_path), "." + os.path.basename(main) + ".4711.abcd1234.tmp")
    with open(tmp, "wb") as fh:
        fh.write(_project_bytes(pid))
    projectsave.restore_copy(tmp, main)
    assert open(main, "rb").read() == _project_bytes(pid)
    try:
        projectsave.restore_copy(tmp, main)
        raise AssertionError("replaced")
    except FileExistsError:
        pass
    assert projectsave.adopt_leftovers(main, b"k" * 32, "writer") == 1 and not os.path.exists(tmp)
    assert os.listdir(projectsave.backup_folder(main))


def test_the_editor_offers_a_cut_off_save_and_takes_it_only_on_a_click():
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout",
                            "editorproject.py"), encoding="utf-8").read()
    resolve = src[src.index("    def _resolve_now("):src.index("    def _edit_locked(")]
    assert "self._offer_interrupted()" in resolve
    offer = src[src.index("    def _offer_interrupted("):src.index("    def _restore_interrupted(")]
    assert "restore_copy" not in offer and "_load_entry" not in offer          # only offered
    choice = src[src.index("    def _notice_choice("):src.index("    def _detach(")]
    assert 'ident == "restore_interrupted"' in choice
