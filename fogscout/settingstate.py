"""What the page "Einstellungen" says about itself (no Qt): what differs from the first start and how to get back there, a
short state and one sentence per area, and the facts for the boards beside "Aufnahmen" and "Hotkeys".

Back to the default means: the same acts a user's clicks would send (("act", (key, value)) …) – every check, question and
consequence stays that of a click. What says yes to something for others or holds access (own microphone, uploads, AI
services, folders, sign-ins, keys) is never listed here.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field, replace

from . import obsrec, qt_theme, settingspec
from .appconst import HOTKEY_LABELS
from .config import DEFAULTS
from .hotkeys import game_only, pretty
from .i18n import N_, _
from .textnorm import fmt_duration

# a tick box or switch -> its setting (value as stored)
CHECKS = {
    "st.table": None, "st.tray": "tray", "st.own_files": "own_file_window", "st.autostart": "autostart", "st.update": "auto_update",
    "st.det_auto": "auto_detect", "st.det_hide": "hide_after_match", "st.det_menu": "pause_in_menus", "st.det_score": "score_track",
    "st.det_hud": "hud_result", "st.det_wgc": "window_capture", "det.lang_auto": "game_lang_auto",
    "st.lobby_notify": "lobby_notify", "st.lobby_remind": "lobby_remind", "st.notify_background_only": "notify_background_only",
    "st.bp_cap_notify": "bp_cap_notify", "st.banner_missed_notify": "banner_missed_notify", "st.session_notify": "session_notify",
    "st.official_remind": "official_remind", "st.more.off_notify": "official_notify",
    "st.more.off_open": "official_open_after_dbd", "st.more.farm_cross": "farming_crossplay",
    "st.more.rec_on": "rec_on", "st.more.rec_early": "rec_early", "st.more.rec_pre": "rec_pre", "st.more.rec_merge": "rec_merge",
    "st.more.rec_window": "rec_window", "st.more.rec_overlay": "rec_overlay", "st.more.rec_audio": "rec_audio",
    "st.more.rec_audio_dbd": "rec_audio_dbd", "st.more.rec_audio_discord": "rec_audio_discord",
    "st.more.rec_audio_desktop": "rec_audio_desktop", "st.more.rec_audio_mic": "rec_audio_mic", "st.more.rec_tracks": "rec_tracks",
    "st.more.rec_instant": "rec_instant", "st.more.rec_clip_notify": "rec_clip_notify", "st.more.rec_autosave": "editor_autosave",
    "st.more.rec_farming": "rec_farming_dir", "st.more.rec_obs_start": "rec_obs_start", "st.more.rec_buffer": "rec_buffer_auto",
    "st.more.rec_scenes": "rec_scenes", "st.more.sp_on": "spotify_on", "st.more.yt_sound": "youtube_one_sound",
    "st.more.yt_pl_on": "youtube_playlists",
}
# a choice -> (its setting, the App's list of (value, words))
COMBOS = {
    "st.lang": ("ui_language", "_ui_langs"), "st.zoom": ("ui_zoom", "_zooms"), "st.motion": ("ui_motion", "_motions"),
    "st.more.farm_region": ("farming_region", "_farm_regions"),
    "st.more.rec_limit": ("rec_limit_gb", "_rec_limits"), "st.more.rec_tail": ("rec_tail_s", "_rec_tails"),
    "st.more.rec_clip": ("rec_clip_s", "_rec_clips"), "st.more.rec_farming_days": ("rec_farming_days", "_rec_farming_days"),
    "st.more.rec_own_device": ("rec_own_mic_id", "_rec_mics"),
    "st.more.yt_privacy": ("youtube_privacy", "_yt_privacies"),
}
# a row whose choices below belong to it: its own switch (or "") and the ticks
TOGETHER = {
    "languages": ("", tuple(f"det.lang.{c}" for c in settingspec.LANG_NAMES)),
    "st.more.rec_overlay": ("st.more.rec_overlay", tuple(f"st.more.rec_ov_{k}" for k in (
        "map", "text", "hud", "today", "music", "loadouts", "charts", "timers", "duel"))),
    "st.more.rec_audio": ("st.more.rec_audio", tuple(f"st.more.rec_audio_{k}" for k in ("dbd", "discord", "desktop", "mic"))),
    "st.more.rec_instant": ("st.more.rec_instant", tuple(f"st.more.rec_clip_{k}" for k in ("dbd", "other"))),    # voices: never by "back"
}
# what does nothing (and is greyed out) without the switch above it: not counted while that one is off, and it goes back with it
NEEDS = {"st.more.rec_overlay": "st.more.rec_window"}
NOTIFY = ("st.lobby_notify", "st.lobby_remind", "st.bp_cap_notify", "st.banner_missed_notify", "st.session_notify",
          "st.official_remind", "st.more.off_notify")
TRACKS = {"pc": N_("PC-Ton"), "dbd": N_("DBD"), "desktop": N_("Übriger PC-Ton"), "discord": N_("Discord"), "mic": N_("Mikrofon"),
          "other": N_("Hintergrund"), "all": N_("Alles zusammen")}


@dataclass(frozen=True)
class Change:
    id: str                     # settingspec.row_id
    area: str                   # frame key of its area
    name: str
    default: str                # in words
    now: str
    acts: tuple = field(default=())        # ((kind, args), …) for post(); () = it cannot be set right now


def default_on(key: str) -> bool:
    """Whether the tick box ``key`` is on at the first start."""
    if key.startswith("det.lang.") and key != "det.lang_auto":
        return key[len("det.lang."):] in DEFAULTS["languages"]
    if key.startswith("st.more.rec_ov_"):
        return key[len("st.more.rec_ov_"):] not in DEFAULTS["rec_overlay_off"]
    if key.startswith("st.more.rec_clip_") and key != "st.more.rec_clip_notify":
        return key[len("st.more.rec_clip_"):] in DEFAULTS["rec_clip_sources"]
    return bool(DEFAULTS[CHECKS[key]]) if CHECKS[key] else False


def default_choice(app, key: str) -> str | None:
    """The words of the choice ``key`` at the first start; None: not one with a default here."""
    if key == "st.dark":
        k = "light" if not DEFAULTS["dark_mode"] else "oled" if DEFAULTS["oled_black"] else "dark"
        return dict(app._appearances).get(k)
    if key == "st.update_mode":
        return dict(app._update_modes)["off" if not DEFAULTS["auto_update"] else "auto" if DEFAULTS["update_auto"] else "ask"]
    if key == "st.more.rec_source":
        return app._rec_sources[DEFAULTS["rec_source"]]
    if key in COMBOS:
        name, lst = COMBOS[key]
        return dict(getattr(app, lst)).get(DEFAULTS[name])
    return None


def _on_off(on) -> str:
    return _("Ein") if on else _("Aus")


def _usable(st) -> bool:
    return bool(st) and bool(st.get("enabled", True))


def _short(key, words, values):
    """A choice's words as its row shows them (settingspec.SHORT)."""
    short = settingspec.SHORT.get(key)
    if short and words in values and values.index(words) < len(short):
        return _(short[values.index(words)])
    return words


def _names(keys, states) -> str:
    names = [settingspec.LANG_NAMES.get(k[len("det.lang."):]) or states.get(k, {}).get("text", "") for k in keys]
    return ", ".join(names[:3]) + (f" +{len(names) - 3}" if len(names) > 3 else "")


def _group(app, rid, states):
    """(default words, now, acts) of a row with ticks below it; None while it is as at the first start."""
    own, ticks = TOGETHER[rid]
    ticks = [k for k in ticks if states.get(k, {}).get("visible", True) and k in states]
    now = {k: bool(states[k].get("value")) for k in ticks}
    first = {k: default_on(k) for k in ticks}
    is_on, was_on = (bool(states[own].get("value")), default_on(own)) if own else (True, True)
    acts = [("act", (k, first[k])) for k in sorted(ticks, key=lambda k: not first[k]) if now[k] != first[k]]
    combo = "st.more.rec_clip" if rid == "st.more.rec_instant" else None
    words = [None, None]
    if combo:
        first_words = default_choice(app, combo)
        words = [first_words, states[combo].get("value", "")]
        if words[0] != words[1]:
            acts.append(("act", (combo, first_words)))
    if not is_on and not was_on:
        return None                                      # off as at the start: what it would record does not count
    if is_on != was_on:
        # what is greyed out without the switch is set while it is on
        acts = acts + [("act", (own, was_on))] if is_on else [("act", (own, was_on))] + acts
    if not acts:
        return None

    def say(on, picked, extra):
        if not on:
            return _("Aus")
        listed = [k for k in ticks if picked[k]]
        if rid == "st.more.rec_overlay":
            return _("{n} von {total}", n=len(listed), total=len(ticks))
        base = _names(listed, states) or _("nichts")
        return f"{extra}, {base}" if extra and extra != "–" and picked != other(picked) else extra or base

    def other(picked):
        return first if picked is now else now
    return say(was_on, first, words[0]), say(is_on, now, words[1]), acts


def changes(app, states, gone=frozenset()) -> list:
    """[Change] in the order of the page: every row on show that differs from the first start. ``states``: the UI model's
    widgets as app_qt.ui_state gives them (their words are in the language of now). ``gone``: settingspec.gone – not counted."""
    out = []
    st, seen = app.settings, set()
    for area, item in settingspec.rows(settingspec.SPEC):
        rid, name, o = settingspec.row_id(item), _(item[1]) if item[1] else "", item[3]
        if rid in seen or rid in gone or o.get("only") and not states.get(o["only"], {}).get("visible", True):
            continue
        seen.add(rid)
        if rid in NEEDS and not states.get(NEEDS[rid], {}).get("value"):
            continue
        got = None
        state = states.get(rid, {})
        if rid.startswith("st.hk."):
            key = rid[len("st.hk."):]
            now, first = (st["hotkeys"].get(key) or ""), DEFAULTS["hotkeys"].get(key, "")
            name = states.get(rid + ".label", {}).get("text", "")
            if now != first:
                got = (pretty(first) if first else _("Ohne"), pretty(now) if now else _("Ohne"), [("hk_menu", (rid, "default"))])
        elif rid in TOGETHER:
            if all(k in states for k in TOGETHER[rid][1]) and state.get("visible", True):
                got = _group(app, rid, states)
        elif not state or not state.get("visible", True):
            continue
        elif rid == "st.swatches":
            first = qt_theme.norm_hex(qt_theme.SWATCHES[0])
            if state.get("current") not in (None, first):
                got = (_("Gold"), state["current"], [("act", (rid, qt_theme.SWATCHES[0]))])
        elif rid == "st.det_rate":
            first = DEFAULTS["scans_per_second"]
            if round(float(state.get("value", first))) != round(first):
                got = (str(round(first)), _("{n} pro Sekunde", n=round(float(state["value"]))), [("act", (rid, round(first)))])
        elif rid in CHECKS:
            now, first = bool(state.get("value")), default_on(rid)
            if now != first and (state.get("enabled", True) or now):
                got = (_on_off(first), _on_off(now), [("act", (rid, first))])
        else:
            first, now = default_choice(app, rid), state.get("value", "")
            if first is not None and now and now != first:
                values = state.get("values", [])
                got = (_short(rid, first, values), _short(rid, now, values), [("act", (rid, first))])
        if got:
            usable = rid.startswith("st.hk.") or rid == "languages" or _usable(state)
            out.append(Change(rid, area, name, got[0], got[1], tuple(got[2]) if usable else ()))
    for i, c in enumerate(out):
        if c.id in NEEDS.values() and c.acts:                # first what hangs on it: afterwards it could not be reached any more
            out[i] = replace(c, acts=tuple(a for d in out if NEEDS.get(d.id) == c.id for a in d.acts) + c.acts)
    return out


# ---------------------------------------------------------------- how it stands
def day_words(t: float, clock=True, now: float | None = None) -> str:
    """"heute, 21:47" / "gestern, 21:47" / "12.12., 21:47"."""
    now = time.time() if now is None else now
    day, today = time.localtime(t), time.localtime(now)
    if day[:3] == today[:3]:
        words = _("heute")
    elif day[:3] == time.localtime(now - 86400)[:3]:
        words = _("gestern")
    else:
        words = time.strftime("%d.%m.", day) if day[0] == today[0] else time.strftime("%d.%m.%Y", day)
    return f"{words}, {time.strftime('%H:%M', day)}" if clock else words


def _iso_day(day: str) -> str:
    """'2026-12-31' (backups.status) in words, without a time; "" for none."""
    try:
        return day_words(time.mktime(time.strptime(day, "%Y-%m-%d")) + 43200, clock=False)
    except (ValueError, OverflowError):
        return ""


def last_recording(recs) -> dict | None:
    """The newest recording of the index as the board shows it – only what the index says, no file is opened."""
    r = max(recs, key=lambda r: r.t, default=None)
    if r is None:
        return None
    pre = max(0.0, float(r.pre_s or 0.0))
    seconds = max(0.0, float(r.end or 0.0) - r.t) + pre if r.end else 0.0
    mask = obsrec.round_tracks(r.extra)
    if isinstance(mask, obsrec.Named):
        tracks = tuple(s for s in mask if s in TRACKS)
    elif type(mask) is int and 0 < mask < 64:
        back = {num: s for s, nums in obsrec.SOURCE_TRACKS.items() for num in nums[1:]}
        tracks = tuple(back[n] for n in range(2, 7) if mask >> (n - 1) & 1 and n in back) or ("all",)
    else:
        tracks = tuple(s for s in (r.extra or {}).get("sources") or () if s in TRACKS)
    marks = tuple(float(m) for m in r.marks if isinstance(m, (int, float)) and 0 <= m <= (seconds or 1e9))
    return {"t": r.t, "seconds": seconds, "pre": pre if pre < seconds else 0.0, "marks": marks, "size": r.size, "name": r.label or "",
            "tracks": tuple(_(TRACKS[s]) for s in tracks)}


def hotkey_facts(hotkeys: dict, gone=frozenset()) -> dict:
    """{used, free, double, front, combos} of the hotkeys there are (``gone``: rows that are not)."""
    combos = {k: (hotkeys.get(k) or "") for k, _l in HOTKEY_LABELS if "st.hk." + k not in gone}
    used = [c for c in combos.values() if c]
    return {"total": len(combos), "used": len(used), "free": len(combos) - len(used), "double": len(used) - len(set(used)),
            "front": sum(game_only(c) for c in used), "combos": tuple(sorted(set(used)))}


def size_words(n: float) -> str:
    """Whole numbers throughout, so that sizes beside each other read alike."""
    gb = n / 1024 ** 3
    return f"{gb / 1024:.2f} TB" if gb >= 1000 else f"{gb:.0f} GB" if gb >= 1 else f"{n / 1024 ** 2:.0f} MB"


def facts(app, states, version, links, regions, backup, behind, recs, is_win=True, gone=frozenset(), map_words="") -> dict:
    """Everything show_facts of the page takes. ``links``: overview.connections, ``regions``: overview.regions_words,
    ``backup``: backups.status, ``behind``: rounds the stats page has not been asked about (None: never set up), ``recs``:
    the index of the recordings. FSC-0081: ``gone`` the rows the scope in effect does not have, ``map_words`` the sentence of
    "Karte im Spiel"."""
    done = changes(app, states, gone)
    value = lambda key: bool(states.get(key, {}).get("value"))                     # noqa: E731
    hk = hotkey_facts(app.settings["hotkeys"], gone)
    notes = [value(k) for k in NOTIFY if k not in gone]
    langs = [k for k in TOGETHER["languages"][1] if value(k)]
    own = states.get(settingspec.OWN, {}).get("visible", False) and not states.get(settingspec.OBS, {}).get("visible", True)
    who = "Fog Scout" if own else "OBS"
    fine = sum(level == "ok" for _k, _n, _w, level in links)
    copy = _iso_day(backup[1])
    space = app.recorder.space
    last = last_recording(recs)
    ov = [k for k in TOGETHER["st.more.rec_overlay"][1] if value(k)]
    sound = [k for k in TOGETHER["st.more.rec_audio"][1] if value(k)]
    words = {
        "st.more.backup_hint": (_("zuletzt {day}", day=copy) if copy else _("noch keine"), ""),
        "st.upd_status": (version, ""),
        "languages": (_names(langs, states) or _("keine"), ""),
        "st.more.rec_overlay": (_("{n} von {total}", n=len(ov), total=len(TOGETHER["st.more.rec_overlay"][1]))
                                if value("st.more.rec_overlay") else "", ""),
        "st.more.rec_audio": (_names(sound, states) if value("st.more.rec_audio") else "", ""),
        "st.more.off_sum": ("" if behind is None else _("{n} fehlen", n=behind) if behind else _("alles abgeglichen"), ""),
        "server": regions,
    }
    on = value("st.more.rec_on")
    rec_words = (_("Runden werden nicht aufgenommen.") if not on else
                 _("Jede Runde wird mit {name} aufgenommen, {size} frei.", name=who, size=size_words(space.free)) if space.total else
                 _("Jede Runde wird mit {name} aufgenommen.", name=who))
    areas = {
        settingspec.MAP_TAB: ("", "", map_words),
        "st.tab.general": ("", "", _("Fog Scout {version}, letzte Sicherung {day}.", version=version, day=copy) if copy else
                           _("Fog Scout {version}, noch keine Sicherung.", version=version)),
        "st.tab.detect": (_("ein") if value("st.det_auto") else _("aus"), "" if value("st.det_auto") else "warn",
                          _("Maps werden von selbst erkannt.") if value("st.det_auto") else _("Maps werden nicht von selbst erkannt.")),
        "st.tab.notify": (_("{n} von {total}", n=sum(notes), total=len(notes)), "",
                          _("{n} von {total} Meldungen sind ein.", n=sum(notes), total=len(notes))),
        "st.tab.rec": (who if on else _("aus"), "", rec_words),
        "st.tab.data": (_("{n} fehlen", n=behind) if behind else "", "warn" if behind else "",
                        _("Noch keine offiziellen Match-Daten.") if behind is None else
                        _("{n} Runden seit dem letzten Abgleich.", n=behind) if behind else _("Alle Runden sind abgeglichen.")),
        "st.tab.links": (_("{n} von {total}", n=fine, total=len(links)), "",
                         _("{n} von {total} Diensten verbunden, Spielserver: {words}.", n=fine, total=len(links), words=regions[0])
                         if regions[0] not in ("", "–") else _("{n} von {total} Diensten verbunden.", n=fine, total=len(links))) if links else
        ("", "", _("Spielserver") + ": " + regions[0] if regions[0] != "–" else ""),
        "st.tab.hotkeys": (str(hk["used"]), "warn" if hk["double"] else "",
                           (_("{n} von {total} Hotkeys belegt, keiner doppelt.", n=hk["used"], total=hk["total"]) if not hk["double"]
                            else _("{n} von {total} Hotkeys belegt, {double} doppelt.", n=hk["used"], total=hk["total"], double=hk["double"]))),
        "st.tab.about": (version, "", _("Kostenlos und offen, ein Fan-Projekt.")),
    }
    disk = None
    if space.total and space.folder:
        limit = float(app.settings.get("rec_limit_gb") or 0) * 1024 ** 3
        used = space.used - space.elsewhere                    # the limit counts per drive (FSC-0132)
        disk = (used / limit if limit else 1 - space.free / space.total,
                _("{used} belegt, {free} frei. Voll? Dann gehen die ältesten.", used=size_words(used), free=size_words(space.free))
                + (" " + _("Farming: {size} frei", size=size_words(space.farming_free)) if space.farming_free is not None else ""))
    if last is None:
        rows = ()
    else:
        rows = ((_("Letzte Aufnahme"), day_words(last["t"])), (_("Länge"), fmt_duration(last["seconds"]) if last["seconds"] else "–"),
                (_("Marken"), str(len(last["marks"]))), (_("Grösse"), size_words(last["size"]) if last["size"] else "–"))
    return {"words": words, "last": {"st.link.obs": day_words(last["t"]) if last is not None and not own else ""}, "areas": areas,
            "changed": done, "disk": disk,
            "board": {"st.tab.rec": {"last": last, "rows": rows},
                      "st.tab.hotkeys": {"combos": hk["combos"], "rows": (
                          (_("Belegt"), str(hk["used"])), (_("Ohne Taste"), str(hk["free"])), (_("Doppelt"), str(hk["double"])),
                          (_("Nur solange DBD vorne ist"), str(hk["front"])))}}}
