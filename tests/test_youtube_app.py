"""1.10: the YouTube upload inside the program (Qt offscreen) – the settings card, the recordings tab's buttons and
right-click entries, the queue mirror, auto-upload of new clips and the index link when a video is done."""
import json
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import filekey, obsrec, ytupload  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


def _recordings(folder, t):
    """One recording and one clip in a recordings folder of their own."""
    os.makedirs(os.path.join(folder, obsrec.CLIPS_DIR))
    with open(os.path.join(folder, "2026-10-17 21-40 Coal Tower – Nurse.mkv"), "wb") as fh:
        fh.write(b"\x1a\x45\xdf\xa3" + b"\0" * 2000)
    with open(os.path.join(folder, obsrec.CLIPS_DIR, "clip1.mp4"), "wb") as fh:
        fh.write(b"\0" * 1000)
    obsrec.save_index(folder, [obsrec.Recording(t=t, file="2026-10-17 21-40 Coal Tower – Nurse.mkv", map_id="coal",
                                                label="Coal Tower", role="killer", killer="The Nurse", end=t + 600,
                                                size=2004)])
    obsrec.save_clips(os.path.join(folder, obsrec.CLIPS_DIR),
                      [obsrec.Clip(file="clip1.mp4", t=t + 100, kind="instant", source=t, label="Coal Tower",
                                   role="killer", killer="The Nurse", seconds=30.0, size=1000)])


def test_the_app_queues_rounds_on_request_and_clips_by_themselves(app_root, tmp_path, monkeypatch):
    from fogscout.app import App
    folder = str(tmp_path / "rec")
    t = time.mktime((2026, 10, 17, 21, 40, 0, 0, 0, -1))
    _recordings(folder, t)
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "rec_on": True, "rec_folder": folder}),
                                            encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    added, links = [], []
    try:
        monkeypatch.setattr(app.recorder, "folder", lambda: folder)
        monkeypatch.setattr(app.recorder, "set_link", lambda kind, rel, vid, *_a: links.append((kind, rel, vid)))
        monkeypatch.setattr(app.youtube, "add", lambda job: added.append(job))
        # the settings card is there, every widget the page names was made
        for key in ("st.more.youtube", "st.more.yt_on", "st.more.yt_sound", "st.more.yt_voices", "st.more.yt_id", "st.more.yt_secret", "st.more.yt_privacy",
                    "st.more.yt_login", "st.more.yt_logout", "st.more.yt_status", "st.more.yt_elsewhere", "st.more.yt_text", "st.more.yt_file",
                    "st.more.yt_pl_on", "st.more.yt_pl_load", "st.more.yt_pl_clip", "st.more.yt_pl_round"):
            assert key in app._qt_reg, key
        assert not app.yt_elsewhere_btn.winfo_manager()       # FSC-0087: there only while uploads wait for another folder
        # FSC-0021: one audio track goes up by default; the note on the voices says what the box does
        assert app.settings.get("youtube_one_sound") is True and "höchstens eine Tonspur" in app.yt_voices_var.get()
        app.yt_sound_var.set(False)
        app._youtube_setting()
        assert app.settings.get("youtube_one_sound") is False and "all ihren Tonspuren" in app.yt_voices_var.get()
        app.yt_sound_var.set(True)
        app._youtube_setting()
        # not connected: nothing can be uploaded, the menu entry is there but greyed
        app._rec_render(force=True)
        iid = next(iter(app._rec_rows))
        app.rec_table.selection_set(iid)
        app._rec_buttons()
        assert app.rec_yt_btn.cget("state") == "disabled"
        assert ("youtube", "Auf YouTube hochladen", False) in app._rec_menu_items()
        app._rec_youtube()
        assert added == []
        # connected (a refresh token is there): the round goes into the queue on request, with map/killer title
        app.youtube._refresh = "ref"
        app._rec_buttons()
        assert app.rec_yt_btn.cget("state") == "normal"
        app._rec_menu_act("youtube")
        assert len(added) == 1 and added[0].kind == "round" and added[0].rel == "2026-10-17 21-40 Coal Tower – Nurse.mkv"
        assert added[0].title == "Coal Tower – Nurse · 17.10.2026 21:40" and "10:00" in added[0].description
        assert app.rec_yt_btn.cget("state") == "disabled" and app._yt_mark(added[0].rel, "") == "…"   # queued once
        app._rec_render(force=True)
        assert app.rec_table.item(iid, "values")[6] == "▶…"                       # 1.12.2: the status column
        # clips: by hand through the clips tab …
        app.clip_table.selection_set("clip1.mp4")
        app._clip_buttons()
        assert app.clip_yt_btn.cget("state") == "normal"
        assert ("youtube", "Auf YouTube hochladen", True) in app._clip_menu_items()
        app._clip_youtube()
        assert added[1].kind == "clip" and added[1].rel == "Clips/clip1.mp4" and added[1].title.startswith("Clip: Coal Tower – Nurse")
        # 1.57.190 (review E-N2): a waiting one can be taken out again, then it can be queued once more
        cancel = ("yt_cancel", "Aus der YouTube-Warteschlange nehmen", True)
        assert cancel in app._clip_menu_items() and cancel in app._rec_menu_items()
        taken = []
        monkeypatch.setattr(app.youtube, "remove", lambda rel, only: taken.append(rel))
        app._clip_menu_act("yt_cancel")
        assert taken == ["Clips/clip1.mp4"] and cancel not in app._clip_menu_items()
        app._yt_queued.add("Clips/clip1.mp4")
        # … and by themselves only with the box ticked: a new F8 clip, a still never
        app._rec_event("clip", {"ok": True, "file": "clip2.mp4", "seconds": 30, "label": "Coal Tower", "role": "killer",
                                "killer": "The Nurse", "source": t})
        assert len(added) == 2
        clip2 = os.path.join(folder, obsrec.CLIPS_DIR, "clip2.mp4")
        with open(clip2, "wb") as fh:                                                    # FSC-0032: only a file that is there
            fh.write(b"\0" * 1000)
        key = filekey.of_clip(clip2, filekey.clip_place(clip2))
        app.yt_on_var.set(True)
        app._youtube_setting()
        assert app.settings.get("youtube_on") is True
        # … and never a whole buffer whose cut failed: said, not queued (nothing for the next start either), by hand it goes
        kept, shown = app.youtube.rows(), []
        monkeypatch.setattr(app, "_clip_toast", lambda *a: shown.append(a))
        app._rec_event("clip", {"ok": True, "whole": True, "file": "all.mkv", "seconds": 300, "label": "Coal Tower",
                                "role": "killer", "killer": "The Nurse", "source": t})
        assert len(added) == 2 and app.youtube.rows() == kept and "Clips/all.mkv" not in app._yt_queued
        assert shown == [("Clip nicht geschnitten", "Der ganze Puffer ist behalten: all.mkv", 5)]
        assert any("ganze Puffer ist behalten: all.mkv" in str(e) for e in app._log_entries)
        assert any("nur von Hand" in str(e) for e in app._log_entries)
        app._rec_event("clip", {"ok": True, "file": "clip2.mp4", "seconds": 30, "label": "Coal Tower", "role": "killer",
                                "killer": "The Nurse", "source": t, "key": key})
        assert added[2].rel == "Clips/clip2.mp4" and added[2].kind == "clip"
        app._yt_auto_clip("still.png", "Coal Tower", "killer", "The Nurse", t)
        app._yt_auto_clip("clip2.mp4", "Coal Tower", "killer", "The Nurse", t, key=key)        # already queued
        assert len(added) == 3
        # the thread says a video is done: the index gets the id, the log a line with the file – 1.38.57 (security
        # review): never the link (the log is pasted into issues; the link stays in the right-click menu)
        app._youtube_event("done", {"rel": "Clips/clip1.mp4", "kind": "clip", "id": "vid1", "url": "https://youtu.be/vid1"})
        assert links == [("clip", "Clips/clip1.mp4", "vid1")]
        assert any("clip1.mp4" in str(e) for e in app._log_entries)
        assert not any("vid1" in str(e) for e in app._log_entries)
        # the queue the thread reports is mirrored for the tables; it lies in a file of its own, not in the settings
        app._youtube_event("queue", [{"rel": "Clips/clip2.mp4", "kind": "clip"}])
        assert app.settings.get("youtube_queue") == [] and app.settings.get("youtube_quota") == {}
        assert app.youtube.store == os.path.join(app.data_dir, "youtube_queue.json")
        assert app._yt_queued == {"Clips/clip2.mp4"} and app._yt_mark("Clips/clip1.mp4", "") == ""
        # FSC-0021: a round asked for by right-click and not uploaded says why in the window; a clip by itself only the log
        told = []
        with monkeypatch.context() as m:                    # only here: the checks below look at the real message
            m.setattr(app, "_inform", lambda title, text: told.append(text))
            app._youtube_event("failed", {"rel": "Clips/clip2.mp4", "kind": "clip", "why": "x"})
            app._youtube_event("failed", {"rel": "r.mkv", "kind": "round", "why": "nicht trennen"})
        assert len(told) == 1 and "r.mkv" in told[0] and "nicht trennen" in told[0]
        # links of an uploaded clip: copy / open in the menu, no second upload
        app._clips_render(folder, obsrec.load_index(folder))
        c = app._clip_rows["clip1.mp4"]
        c.yt = "vid1"
        app.clip_table.selection_set("clip1.mp4")
        items = [i[0] for i in app._clip_menu_items() if i]
        assert "yt_link" in items and "yt_open" in items and "youtube" not in items
        copied = []
        app.root.clipboard_set = copied.append
        app._clip_menu_act("yt_link")
        assert copied == ["https://youtu.be/vid1"]
        # FSC-0057: once more only from the menu and after a question; the button stays grey, a no changes nothing
        app._clip_buttons()
        assert app.clip_yt_btn.cget("state") == "disabled"
        assert ("yt_again", "Erneut auf YouTube hochladen …", True) in app._clip_menu_items()
        app._clip_menu_act("yt_again")
        assert "clip1.mp4" in app._qt_question[1] and "bleibt auf YouTube" in app._qt_question[1] and len(added) == 3
        app._qt_answer(False)
        assert len(added) == 3 and app._yt_mark("Clips/clip1.mp4", c.yt) == "✓"
        # the thread learns about rounds (pause) and the folder once, not every tick
        app._yt_sent, app._yt_folder_at = None, 0.0
        sent = []
        # 1.51.1 (CI failure): the tick asks the upload thread whether uploads are on – the thread takes the setting
        # from its queue a moment after the tick box was set; on a busy runner the tick came first (folder "")
        deadline = time.time() + 30
        while not app.youtube.on and time.time() < deadline:
            time.sleep(0.02)
        assert app.youtube.on
        monkeypatch.setattr(app.youtube, "set_state",               # FSC-0021: all three at once
                            lambda p, _sources, f, _place: sent.extend((("pause", p), ("folder", f))))
        app._youtube_tick()
        app._youtube_tick()
        assert sent == [("pause", False), ("folder", folder)]
        # 1.11.2: paused from the lobby on while the game window is there – not without the game
        app._yt_sent, app.game, app._queue = None, object(), {"state": "lobby"}
        app._youtube_tick()
        assert sent[-2:] == [("pause", True), ("folder", folder)]
        app._yt_sent, app._queue = None, {"state": "idle"}
        app._youtube_tick()
        assert sent[-2:] == [("pause", False), ("folder", folder)]
        app._yt_sent, app._queue, app.game = None, {"state": "search"}, None
        app._youtube_tick()
        assert sent[-2:] == [("pause", False), ("folder", folder)]
        # 1.38.23 (project review PERF-7): with upload off and nothing queued, the tick never looks the folder up
        # (recorder.folder → find_folder: 26 drive letters on Windows, on the window's thread) – on, or with a queue, it does
        looked = []
        monkeypatch.setattr(app.recorder, "folder", lambda: looked.append(1) or folder)
        app.youtube.on, app.youtube.jobs, app._yt_folder_at = False, [], 0.0
        app._youtube_tick()
        assert looked == []
        app.youtube.jobs, app._yt_folder_at = [ytupload.Job(rel="Clips/x.mp4")], 0.0
        app._youtube_tick()
        assert looked == [1]
        app.youtube.on, app.youtube.jobs, app._yt_folder_at = True, [], 0.0
        app._youtube_tick()
        assert looked == [1, 1]
        # 1.10.1: the client file from Google fills both fields (the dialog starts in the download folder) …
        asked = []
        monkeypatch.setattr(app, "_qt_file", lambda mode, title, initial, cb, pattern="JSON (*.json)":
                            asked.append((mode, cb)))
        app._youtube_file()
        assert asked == [("open", app._youtube_file)]
        cfile = tmp_path / "client_secret_1234567890-abc.apps.googleusercontent.com.json"
        cfile.write_text(json.dumps({"installed": {"client_id": "1234567890-abc.apps.googleusercontent.com",
                                                   "client_secret": "GOCSPX-fromfile"}}), encoding="utf-8")
        app._youtube_file(str(cfile))
        assert app.yt_id_var.get() == "1234567890-abc.apps.googleusercontent.com"
        assert app.settings.get("youtube_client_id") == "1234567890-abc.apps.googleusercontent.com"
        assert ytupload.spotify.unprotect(app.settings.get("youtube_client_secret")) == "GOCSPX-fromfile"
        assert cfile.name in app.yt_status_var.get() and cfile.exists()
        assert not any("GOCSPX-fromfile" in str(e) for e in app._log_entries)
        # … a wrong file changes nothing and says why
        (tmp_path / "web.json").write_text(json.dumps({"web": {"client_id": "x", "client_secret": "y"}}), encoding="utf-8")
        app._youtube_file(str(tmp_path / "web.json"))
        assert app.yt_id_var.get() == "1234567890-abc.apps.googleusercontent.com"
        assert app._qt_question is not None and "Desktop-App" in app._qt_question[1]
        app._qt_question = None
        # 1.11: playlists – the thread lists them, the two choices fill, the pick is kept and handed on
        cfg = []
        monkeypatch.setattr(app.youtube, "configure", lambda *a, **kw: cfg.append((a, kw)))
        assert app.yt_pl_cbs["clip"].cget("values") == ["(keine)"] and app.yt_pl_vars["clip"].get() == "(keine)"
        app._youtube_event("playlists", {"ok": True, "why": "", "items": [["PL2", "Runden"], ["PL1", "Clips"], ["PL3", "Clips"]]})
        assert app.settings.get("youtube_playlist_names") == {"PL2": "Runden", "PL1": "Clips", "PL3": "Clips"}
        assert app.yt_pl_cbs["round"].cget("values") == ["(keine)", "Clips", "Clips (PL3)", "Runden"]
        assert "3 Playlists" in app.yt_status_var.get()
        app.yt_pl_var.set(True)
        app.yt_pl_vars["clip"].set("Clips")
        app.yt_pl_vars["round"].set("Runden")
        app._youtube_setting()
        assert app.settings.get("youtube_playlists") is True
        assert (app.settings.get("youtube_playlist_clip"), app.settings.get("youtube_playlist_round")) == ("PL1", "PL2")
        assert cfg[-1][1] == {"manage": True, "playlists": {"clip": "PL1", "round": "PL2"}, "one_sound": True,
                               "sources": obsrec.SOURCES}
        app._yt_playlists_fill()                                                    # re-filled: the pick stays
        assert app.yt_pl_vars["round"].get() == "Runden"
        app._youtube_event("playlist", {"rel": "Clips/clip1.mp4", "kind": "clip", "ok": True, "playlist": "PL1", "why": ""})
        assert any("clip1.mp4" in str(e) and "in die Playlist" in str(e) for e in app._log_entries)
        assert not any("„Clips“" in str(e) or "PL1" in str(e) for e in app._log_entries)       # never which one
        app._youtube_event("playlist", {"rel": "r.mkv", "kind": "round", "ok": False, "playlist": "PL2",
                                        "why": "Berechtigung fehlt"})
        assert any("Berechtigung fehlt" in str(e) for e in app._log_entries)
        app._youtube_event("playlists", {"ok": False, "why": "Insufficient Permission", "items": []})
        assert any("Insufficient Permission" in str(e) for e in app._log_entries)
        assert app.settings.get("youtube_playlist_names") == {"PL2": "Runden", "PL1": "Clips", "PL3": "Clips"}
        # the secret is stored protected, never plain
        app.yt_secret_var.set("GOCSPX-abc")
        app._youtube_setting()
        assert app.settings.get("youtube_client_secret") != "GOCSPX-abc" and \
            ytupload.spotify.unprotect(app.settings.get("youtube_client_secret")) == "GOCSPX-abc"
        from fogscout import diagnose
        line = next(ln for ln in diagnose.collect(app).splitlines() if ln.startswith("YouTube:"))
        assert "GOCSPX" not in line and "Warteschlange=" in line
    finally:
        app.quit()
