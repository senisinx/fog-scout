"""1.57.174: what the audit found in the program as a whole – each of these failed before."""
import json
import os
import sys
import types

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


@pytest.fixture
def app(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    from fogscout.app import App
    a = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        yield a
    finally:
        a.quit()


def _detected(app, mid):
    from fogscout.worker import Event
    app._dispatch(Event("detected", dict(lobby=None, map_id=mid, variant=1, probability=1.0, variant_probability=1.0,
                                         name_text="x", realm_text="y")))


def test_the_same_map_again_is_a_new_round_for_the_worker_too(app):
    mid = list(app.catalog.maps)[0]
    _detected(app, mid)
    gen = app._watch_gen
    _detected(app, mid)                                        # later looks at the same banner: the same round
    assert app._watch_gen == gen
    app.round.start_t -= 1200                                  # its end was missed; twenty minutes later
    _detected(app, mid)
    assert app._watch_gen == gen + 1 and app.worker.watch_gen[0] == app._watch_gen


def test_a_scan_that_finds_the_only_map_of_a_realm_opens_the_round(app):
    count = {}
    for m in app.catalog.maps.values():
        count.setdefault(m.realm, []).append(m.id)
    realm, ids = next((r, i) for r, i in count.items() if len(i) == 1)
    app._scan_result({"hits": [types.SimpleNamespace(kind="realm", realm=realm, text="x")], "seconds": 1.0})
    assert app.current[0] == ids[0] and app._hist is not None


def test_counting_the_points_switched_off_takes_them_from_the_screen(app):
    shown = []
    app.overlay.set_score = lambda items: shown.append(bool(items))
    app._score_now = {"objective": 5000}
    app._update_score()
    app.score_var.set(False)
    app._detect_flags_changed()
    assert shown == [True, False]


def test_the_last_game_language_cannot_be_unticked_unseen(app):
    for v in app.lang_vars.values():
        v.set(False)
    app._langs_changed()
    assert app.settings["languages"] == ["en"] and app.lang_vars["en"].get()


def test_a_round_that_is_over_is_not_taken_for_a_wrong_detection(app):
    _detected(app, list(app.catalog.maps)[0])
    app.round_over = True
    app.reject_detection()
    assert not app.hidden_after_match and not getattr(app, "_rejected", None)


def test_only_one_look_for_updates_runs_and_none_once_switched_off(app, monkeypatch):
    from fogscout import app_settings
    started = []
    monkeypatch.setattr(app_settings.threading, "Thread",
                        lambda **k: types.SimpleNamespace(start=lambda: started.append(k["name"])))
    app.settings.set("auto_update", False)
    app.check_update(quiet=True)
    assert started == []
    app.check_update()
    app.check_update()
    assert started == ["update-check"]
    app._update_checked("current", "aktuell", False)
    app.check_update()
    assert len(started) == 2


def test_a_simulated_start_leaves_the_tasks_of_windows_alone(app, monkeypatch):
    from fogscout import app_settings
    calls = []
    monkeypatch.setattr(app_settings, "IS_WIN", True)
    monkeypatch.setattr(app_settings, "is_admin", lambda: True)
    for name in ("ensure", "ensure_autostart"):
        monkeypatch.setattr(app_settings.autostart, name, lambda *a, _n=name, **k: calls.append(_n))
    monkeypatch.setattr(app_settings.autostart, "task_exists", lambda name: False)
    app._setup_then_read_autostart()
    assert calls == []


def test_the_overlay_test_ends_with_the_overlay_switched_off(app):
    app.test_overlay()
    assert app._test_map and app.current
    app._place_overlay()
    app._overlay_all_off()
    assert app.current is None and not app._forced


def test_the_media_are_not_asked_while_the_overlay_is_off(app):
    app.media.active = app.spotify.active = True
    app._overlay_all_off()
    assert not app.media.active and not app.spotify.active

