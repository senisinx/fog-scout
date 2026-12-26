"""No test looks into the user's real download folder (FSC-0006): the lock of ``conftest.py`` holds. Without the
setting ``official_dir`` the program reads the userscript's files from that folder and deletes them."""
import ast
import ctypes
import json
import os
import sys
import time
import types

import pytest

from fogscout import official

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _export(folder) -> str:
    """A file as the userscript saves it, in ``folder``."""
    now = time.time()
    path = os.path.join(str(folder), official.PREFIX + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"format": official.FORMAT, "version": 1, "script": 5, "exported": now, "matches": [
            {"start": now - 3600, "map": "Coal Tower", "custom": False, "opponents": [],
             "player": {"role": "VE_Slasher", "character": "The Nurse", "status": None, "seconds": 600,
                        "bp": 20000}}]}, fh)
    return path


def _real_folder_with_an_export(tmp_path, monkeypatch, real_downloads_dir) -> str:
    """A home of the test's own: its download folder is the one the program finds by itself, and an export lies in
    it. -> the file"""
    home = tmp_path / "home"
    folder = home / "Downloads"
    folder.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    if sys.platform == "win32":             # Windows names the folder, not the environment: unknown -> ~/Downloads
        monkeypatch.setattr(ctypes.windll.shell32, "SHGetKnownFolderPath", lambda *_a: 1)
    assert real_downloads_dir() == str(folder)                # where the program would look without the lock
    return _export(folder)


def test_the_download_folder_of_a_test_is_an_empty_one_of_its_own(tmp_path_factory, real_downloads_dir):
    folder, base = official.downloads_dir(), str(tmp_path_factory.getbasetemp())
    assert folder != base and os.path.commonpath([base, folder]) == base
    assert os.path.isdir(folder) and os.listdir(folder) == []
    assert official.downloads_dir() == folder                 # one folder for the whole test
    assert real_downloads_dir is not official.downloads_dir


def test_nothing_finds_the_download_folder_past_the_lock():
    """The lock replaces ``official.downloads_dir``. A module that took the function when it was loaded
    (``from .official import downloads_dir`` outside a function) would keep the real one, and so would one that
    asks Windows, Qt or the home folder itself."""
    kept, found = [], []
    package = os.path.join(ROOT, "fogscout")
    for name in sorted(n for n in os.listdir(package) if n.endswith(".py")):
        with open(os.path.join(package, name), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        later = {id(n) for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
                 for n in ast.walk(f)}                       # resolved when the function runs: the lock's folder
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and id(node) not in later \
                    and any(a.name == "downloads_dir" for a in node.names):
                kept.append(name)
            if (isinstance(node, ast.Constant) and node.value == "Downloads") \
                    or (isinstance(node, ast.Attribute) and node.attr == "DownloadLocation"):
                found.append(name)
    assert kept == [] and found == ["official.py"]


def test_the_programs_look_leaves_an_export_in_the_real_folder_alone(tmp_path, monkeypatch, real_downloads_dir):
    """The whole program is started by tests on Linux only, so this says it on every system: the tick of the program
    with its own choice of the folder and its own reading."""
    from fogscout import app_stats
    export = _real_folder_with_an_export(tmp_path, monkeypatch, real_downloads_dir)
    store, took = str(tmp_path / official.FILE), []
    idle = types.SimpleNamespace(update=lambda now, running: False)
    program = types.SimpleNamespace(settings={}, game=None, simulate=True, _off_open=idle, _session_end=idle,
                                    _off_remind=idle, _off_watch=official.FolderWatch(), _off_next=0.0,
                                    _off_fast_until=0.0)
    program._official_folder = lambda: app_stats.StatsTab._official_folder(program)
    program._official_take = lambda: took.append(official.take_downloads(program._official_folder(), store,
                                                                        time.time()))
    app_stats.StatsTab._official_tick(program)
    own = program._official_folder()
    assert [t.files for t in took] == [0] and own == official.downloads_dir()     # it looked – into its own folder
    assert os.path.exists(export) and official.load(store) == []
    mine = _export(own)                                       # and the same look does take a file from there
    program._off_next, program._off_fast_until = 0.0, time.time() + 300
    app_stats.StatsTab._official_tick(program)
    assert took[-1].files == 1 and not os.path.exists(mine) and len(official.load(store)) == 1
    assert os.path.exists(export)


def test_a_whole_app_and_a_tick_leave_an_export_in_the_real_folder_alone(tmp_path, monkeypatch, real_downloads_dir):
    """Before, such a test read the file into its throw-away data folder and deleted it."""
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    export = _real_folder_with_an_export(tmp_path, monkeypatch, real_downloads_dir)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    from fogscout.app import App
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.toast.show = lambda title, text: None
        app._off_next, app._off_fast_until = 0.0, time.time() + 300      # as after opening the stats page: it looks
        app._tick_overlay(reschedule=False)
        own = app._official_folder()
        assert app._off_next > 0.0 and own == official.downloads_dir() and os.listdir(own) == []
        assert os.path.exists(export) and official.load(app._official_path()) == []
        mine = _export(own)                                   # and the same tick does take a file from there
        app._off_next = 0.0
        app._tick_overlay(reschedule=False)
        assert not os.path.exists(mine) and len(official.load(app._official_path())) == 1
        assert os.path.exists(export)
    finally:
        app.quit()
