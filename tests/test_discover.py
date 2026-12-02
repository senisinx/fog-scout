"""1.57.132: the overview's card "Schon ausprobiert?" (overview.DISCOVER / discover, SettingsTab._discover)."""
import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import overview  # noqa: E402
from fogscout.app_settings import SettingsTab  # noqa: E402


def test_the_card_shows_the_first_feature_neither_used_nor_clicked_away():
    st = {"overlay": {}}
    assert overview.discover(st)[0] == overview.DISCOVER[0][0]
    st["overlay"]["show_loadouts"] = True                       # used: never offered
    assert overview.discover(st)[0] == overview.DISCOVER[1][0]
    st["discover_dismissed"] = [overview.DISCOVER[1][0]]        # clicked away
    assert overview.discover(st)[0] == overview.DISCOVER[2][0]
    assert overview.discover(st, in_round=True) is None         # never while a round runs
    st["discover_dismissed"] = [k for k, *_r in overview.DISCOVER]
    assert overview.discover(st) is None


def test_every_feature_counts_as_used_by_its_own_setting():
    keys = [k for k, *_r in overview.DISCOVER]
    assert len(keys) == len(set(keys))
    used = {"overlay": {"show_loadouts": True, "show_timers": True, "show_charts": True, "show_duel": True,
                        "show_inputs": True},
            "rec_on": True, "map_notes": {"coal": "x"}, "palette_recent": ["p:stats"]}
    assert overview.discover(used) is None
    assert overview.discover({"killer_notes": {"The Nurse": "x"}, "overlay": {}})[0] == "loadouts"


def test_the_buttons_open_the_place_hide_one_or_all():
    shown, picked, saved = [], [], []
    st = {}
    app = SimpleNamespace(settings=SimpleNamespace(get=st.get, set=st.__setitem__),
                          qt=SimpleNamespace(show_page=shown.append, focus_search=lambda: shown.append("search")),
                          _select=picked.append, _reveal_rec=lambda: shown.append("rec"),
                          _save_soon=lambda: saved.append(1))
    SettingsTab._discover(app, "discover_open", "loadouts")
    SettingsTab._discover(app, "discover_open", "timers")
    SettingsTab._discover(app, "discover_open", "rec")
    SettingsTab._discover(app, "discover_open", "palette")
    assert shown == ["overlay", "timers", "rec", "search"] and picked == ["loadouts"] and not saved
    SettingsTab._discover(app, "discover_hide", "duel")
    SettingsTab._discover(app, "discover_hide", "duel")
    assert st["discover_dismissed"] == ["duel"]
    SettingsTab._discover(app, "discover_off", None)
    assert st["discover_dismissed"] == [k for k, *_r in overview.DISCOVER]
