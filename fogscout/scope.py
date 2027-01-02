"""What belongs to "Minimal" and what only to "Alles" (pure, FSC-0081): one list of every function with its switches,
hotkeys, pages and settings rows. ``minimal=True`` stays in both.

"Minimal" switches the existing settings off and remembers their values in ``data[KEPT]`` – only in memory: a file always
holds the values of "Alles" and beside them which scope is wanted (``full``). So one write holds both, a crash between two
steps loses nothing, a backup shows nothing it did not show before, and what is new after an update is switched off and
remembered at the start like everything else (``config.Settings``). A function with a ``choice`` can be added to "Minimal":
a setting of its own, which "Alles" does not know and "Minimal" never takes from it."""
from __future__ import annotations

from dataclasses import dataclass

ALL, MINIMAL = "all", "minimal"
KEY = "scope"                   # the setting: what the user wants
KEPT = "scope_kept"             # {path: [value] or [] (there was none)} while "Minimal" is in effect; never in a file


@dataclass(frozen=True)
class Feature:
    """``off``: {path: the value that means off}, a path is a key or "overlay.<key>". ``keys``: its other tick boxes, which
    change nothing while it is off. ``rows``: settingspec.row_id; those of ``hotkeys`` ("st.hk.<name>") come by themselves.
    ``commands``: of the search (PaletteMixin._palette_actions), ``places``: whatsnew.PLACES, ``chapters``: tour.CHAPTERS – each
    chapter's command comes by itself. ``choice``: the setting that adds it to "Minimal" (its one ``off`` is a tick box then)."""
    id: str
    minimal: bool = False
    off: tuple = ()
    keys: tuple = ()
    hotkeys: tuple = ()
    pages: tuple = ()
    rows: tuple = ()
    commands: tuple = ()
    places: tuple = ()
    chapters: tuple = ()
    choice: str = ""


def _f(id_, minimal=False, off=None, choice="", **names):
    return Feature(id_, minimal, tuple((off or {}).items()), choice=choice, **{k: tuple(v.split()) for k, v in names.items()})


def _ov(names: str) -> str:
    return " ".join("overlay." + n for n in names.split())


def _rows(prefix: str, names: str) -> str:
    return " ".join(prefix + n for n in names.split())


SERVER = "server"               # page, row …: hidden too, but for a region the user has set (``visible``)
FEATURES = (
    # ---- both
    _f("program", True, pages="overview settings log", places="settings", chapters="intro overview settings log",
       commands="update diagnose setup tour back forward",
       keys="dark_mode oled_black nav_collapsed show_advanced tray autostart auto_update update_auto welcome_seen setup_open "
            "tour_ask tour_new own_file_window",
       rows=_rows("st.", "scope lang dark swatches table zoom motion own_files card_hint autostart tray setup_again upd_status update_mode "
                         "update more.backup_hint more.archive more.export more.dir more.clear_hist more.reset_all hk_defaults "
                         "version more.selftest_state contact.text contact.github")),
    _f("detection", True, hotkeys="scan_now reject_map", commands="confirm scan choose reject power",
       keys="auto_detect hide_after_match pause_in_menus window_capture game_lang_auto save_debug_images corpus_save",
       rows="st.det_auto st.det_hide st.det_menu languages det.lang_auto st.more.aliases st.det_wgc st.det_rate"),
    _f("map", True, pages="maps", places="maps", chapters="maps", commands="toggle rotate layout floor test edit",
       hotkeys="toggle_overlay next_variant prev_map next_map edit_position bigger smaller rotate_map next_floor",
       keys="overlay_on overlay_small_off layout_per_size layout_auto_preset " + _ov(
           "native_window only_when_game_focused show_caption show_timer transparent keep_in_bar cards_same_width fill_bar "
           "grow_past_bar same_size show_name floor_auto show_map show_info map_backdrop bar_limits_on bar_limits_same fade")),
    _f("notices", True, keys="banner_missed_notify notify_background_only",
       rows="st.banner_missed_notify st.notify_background_only st.notify_text"),
    # ---- on the map's card
    _f("waiting", off={"overlay.show_waiting": False}),
    _f("record", off={"overlay.show_record": False, "overlay.show_streak": False, "overlay.show_last_round": False},
       hotkeys="streak_win streak_loss"),
    _f("notes", off={"overlay.show_notes": False}),
    _f("score", off={"overlay.show_score": False, "score_track": False}, rows="st.det_score"),
    # hud_result: the survivor list looked at all through the round, and the word of the result screen
    _f("hooks", off={"hud_result": False, "overlay.hook_row": False, "overlay.timers_auto_unhook": False,
                     "overlay.chase_stop_on_down": False}, rows="st.det_hud"),
    # ---- the other elements
    _f("elements", pages="overlay", places="overlay", chapters="overlay"),
    _f("sysinfo", off={"sysinfo": "off"}, keys=_ov("hud_backdrop")),
    _f("today", off={"overlay.show_today": False}, keys=_ov("today_backdrop today_streak")),
    _f("music", off={"overlay.show_media": False},
       keys=_ov("media_progress media_cover media_videos media_accent media_remaining media_backdrop media_fade")),
    _f("inputs", off={"overlay.show_inputs": False}, keys="inputs_told inputs_record " + _ov("inputs_backdrop")),
    _f("loadouts", off={"overlay.show_loadouts": False}, choice="minimal_loadouts",
       keys="loadouts_told " + _ov("loadouts_items loadouts_offering")),
    _f("charts", off={"overlay.show_charts": False}, keys=_ov("charts_backdrop charts_dense")),
    _f("timers", off={"overlay.show_timers": False}, keys=_ov("timers_backdrop timers_sound"), pages="timers",
       places="timers", chapters="timers",
       hotkeys="timer_1 timer_2 timer_3 timer_4 timer_clear"),
    _f("duel", off={"overlay.show_duel": False}, pages="duel", places="duel", chapters="duel",
       hotkeys="chase_toggle chase_swap chase_reset"),
    # ---- messages
    _f("lobby", off={"lobby_notify": False, "lobby_remind": False}, rows="st.lobby_notify st.lobby_remind"),
    _f("bloodpoints", off={"bp_cap_notify": False}, rows="st.bp_cap_notify"),
    _f("session", off={"session_notify": False}, rows="st.session_notify"),
    _f("matchdata", off={"official_remind": False, "official_notify": False, "official_open_after_dbd": False},
       keys="official_hint farming_crossplay", places="match",
       rows="st.official_remind " + _rows("st.more.", "off_notify off_sum off_open off_guide farm_cross farm_region farm_opp "
                                                      "resave structure")),
    # ---- recordings and what talks to somebody else
    _f("recordings", off={"rec_on": False, "rec_scenes": False}, pages="recordings",
       places="rec obs recordings", chapters="recordings editor", commands="record clip",
       hotkeys="mark_clip record_toggle record_pause",
       keys="player_part rec_own_told rec_own_pc rec_own_dbd rec_own_other rec_own_discord rec_own_mic rec_pre rec_buffer_auto rec_obs_start rec_window "
            "rec_overlay rec_merge rec_farming_dir rec_early rec_instant rec_clip_notify rec_audio rec_audio_dbd "
            "rec_audio_discord rec_audio_desktop rec_audio_mic rec_voices_told rec_tracks clip_sound clips_hide_shared "
            "clip_censor_on editor_autosave",
       rows="st.link.obs st.more.obs_own " + _rows(
           "st.more.rec_", "source on folder limit early tail pre merge window overlay audio tracks own_picture own_hint "
                           "own_device instant clip_notify clips_folder autosave farming farming_folder farming_days obs_start "
                           "buffer scenes link_hint")),
    _f("youtube", off={"youtube_on": False}, keys="youtube_one_sound youtube_playlists",
       rows="st.link.youtube st.more.yt_on st.more.yt_privacy st.more.yt_sound st.more.yt_pl_on"),
    _f("spotify", off={"spotify_on": False}, rows="st.link.spotify st.more.sp_on"),
    _f("ai", off={"claude_on": False, "claude_editor": False, "claude_image": False, "claude_frame": False,
                  "claude_stats": False}, keys="openai_told gemini_told", commands="claude_week claude_build",
       rows="st.link.claude " + _rows("st.more.cl_", "service model on stats editor frame image")),
    _f(SERVER, pages="server", rows="server", places="server", chapters="server"),
    # ---- pages
    _f("stats", keys="hide_farming", pages="stats", places="stats", chapters="stats"),
    _f("calc", keys="calc_steps", pages="calc", places="calc", chapters="calc"),
)
OFF = {path: off for f in FEATURES if not f.minimal for path, off in f.off}
CHOICES = tuple(f.choice for f in FEATURES if f.choice)
# steps of App._tick_overlay with nothing to do while "Minimal" is in effect (app_scope's steps leave each at rest)
IDLE_STEPS = frozenset(("_joined_ahead_tick", "_rec_tick", "_scene_tick", "_youtube_tick"))


def _hidden(kind: str) -> frozenset:
    return frozenset(n for f in FEATURES if not f.minimal for n in getattr(f, kind))


# what "Minimal" does not show (the window, step M2) – ask with ``visible``
HIDDEN_PAGES, HIDDEN_HOTKEYS, HIDDEN_PLACES, HIDDEN_CHAPTERS = map(_hidden, ("pages", "hotkeys", "places", "chapters"))
HIDDEN_SETTINGS = _hidden("rows") | {"st.hk." + h for h in HIDDEN_HOTKEYS}
HIDDEN_COMMANDS = _hidden("commands") | {"tour." + c for c in HIDDEN_CHAPTERS}


# ---- the switches
def named(data) -> str:
    """What was chosen: MINIMAL, ALL, or "" – never yet (a first start; works as "Alles"). Who had Fog Scout before there
    was a choice has chosen "Alles"."""
    value = data.get(KEY, ALL)
    return value if value in ("", ALL, MINIMAL) else ALL


def wanted(data) -> str:
    """The scope the settings ask for."""
    return MINIMAL if data.get(KEY) == MINIMAL else ALL


def minimal(data) -> bool:
    """Is "Minimal" in effect (``data``: config.Settings or its dict)? It can be wanted and still wait for a round's end."""
    return isinstance(data.get(KEPT), dict)


def extra(id_: str) -> Feature:
    """The function ``id_`` that can be added to "Minimal"."""
    return next(f for f in FEATURES if f.id == id_ and f.choice)


def has(data, id_: str) -> bool:
    """Is the function ``id_`` there now? Only then it has its window, its thread … – it can still be switched off there."""
    return not minimal(data) or any(f.id == id_ and (f.minimal or f.choice and data.get(f.choice) is True) for f in FEATURES)


def _values(data) -> dict:
    """{path: value} that "Minimal" keeps: everything off, but what was added to it."""
    return {**OFF, **{path: True for f in FEATURES if f.choice and data.get(f.choice) is True for path, _off in f.off}}


def _place(data: dict, path: str) -> tuple:
    head, _dot, key = path.rpartition(".")
    return (data.setdefault(head, {}), key) if head else (data, key)


def hold(data: dict) -> None:
    """Every function of "Alles" off (``_values``), its values remembered – what is remembered already stays as it is."""
    kept = data.setdefault(KEPT, {})
    for path, value in _values(data).items():
        place, key = _place(data, path)
        if path not in kept:
            kept[path] = [place[key]] if key in place else []
        place[key] = value


def minimise(data: dict) -> None:
    hold(data)
    data[KEY] = MINIMAL


def restore(data: dict) -> None:
    """Every remembered value back, one that was not there is gone again."""
    for path, was in (data.pop(KEPT, None) or {}).items():
        place, key = _place(data, path)
        if was:
            place[key] = was[0]
        else:
            place.pop(key, None)
    data[KEY] = ALL


def full(data: dict) -> dict:
    """``data`` with the values of "Alles", as a file holds it: a new dict when "Minimal" is in effect (not a deep one)."""
    if not minimal(data):
        return data
    out = dict(data, overlay=dict(data.get("overlay") or {}))
    restore(out)
    out[KEY] = named(data)
    return out


def get(data: dict, path: str, default=None):
    """The value of "Alles", whatever is in effect."""
    was = data[KEPT].get(path) if minimal(data) else None
    if was is not None:
        return was[0] if was else default
    return now(data, path, default)


def put(data: dict, path: str, value) -> None:
    """… and a new one: what is off stays off (a layout of another window size brings the system values along)."""
    if minimal(data) and path in data[KEPT]:
        data[KEPT][path] = [value]
    else:
        place, key = _place(data, path)
        place[key] = value


def now(data: dict, path: str, default=None):
    """The value in effect."""
    place, key = _place(data, path)
    return place.get(key, default)


def holds(data, key: str) -> bool:
    """Is ``key`` a switch "Minimal" keeps off now?"""
    return key in OFF and minimal(data)


# ---- what is to be seen (the window's part, step M2)
def region_set(data, codes) -> bool:
    """Did the user pick server regions, and not all of ``codes`` (regions.REGIONS)? From the settings, never from the hosts file."""
    picked = data.get("regions_selected")
    return isinstance(picked, list) and bool(picked) and any(c not in picked for c in codes)


def visible(data, names, gone, region: bool = False) -> tuple:
    """Those of ``names`` that are there now, in their order; ``gone``: one of the HIDDEN_ sets. ``region`` (``region_set``):
    the way to the servers stays open."""
    return tuple(n for n in names if n not in gone or region and n == SERVER) if minimal(data) else tuple(names)
