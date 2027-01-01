"""Everything the page "Übersicht" of the Qt window shows, collected from the running App (no Qt calls).

Called on the main thread from App._tick_overlay (4×/s); the only expensive part – rounds and official
matches from the files – comes from App._joined(), which is cached by file time.
"""
from __future__ import annotations

import datetime
import logging
import time
import types
from collections import namedtuple
from dataclasses import dataclass, field

from . import askai, dashboard, history, obsrec, official, records, regions, roundresult, scope, sysview, theme, tour
from .catalog import round_map as shown
from .i18n import N_, _
from .lobby import killer_label
from .status import DOT_STYLE, user_state
from .textnorm import fmt_duration, roman

log = logging.getLogger("fogscout")
LAST_ROUNDS = 5
OBS_STATE_FRESH_S = 60.0     # 1.24.3: OBS's state from the recordings page counts this long (only that page asks)
DAYS = 14                 # 1.11.14: the overview's chart "Runden pro Tag" covers this many days, today the last
WEEKDAYS = (N_("Montag"), N_("Dienstag"), N_("Mittwoch"), N_("Donnerstag"), N_("Freitag"), N_("Samstag"),
            N_("Sonntag"))


@dataclass
class Fact:
    """One value of the map card or one tile: title, big value, small line below, bar 0..1, colour."""
    title: str
    value: str = "–"
    sub: str = ""
    frac: float | None = None
    colour: object = None
    action: str = ""          # 1.2.15: a small button on the fact (posted to the App), "" = none
    action_label: str = ""
    open: str = ""            # 1.38.53: a click on the tile shows what it counts (App._open_tile), "" = none


@dataclass
class Switch:
    """1.14: one tick box of the card "Schnell ein/aus" – a setting the user wants off (or on) for a moment."""
    key: str
    label: str
    on: bool
    enabled: bool = True
    level: str = ""                           # 1.24: ok | warn | err | off – "" = nothing to say (switch_state)
    state: str = ""                           # 1.24: the words under the box ("OBS nicht erreichbar")
    group: str = ""                           # 1.57.128: the heading it stands under (SWITCH_GROUPS), "" = none


# 1.57.128 (user picked draft E – "neun Schalter ohne Ordnung"): the card "Funktionen" in three groups
# FSC-0081: the switches of "Minimal" stand in no group, their card is called "Im Spiel"
SWITCH_GROUPS = (
    (N_("Erkennung und Aufnahme"), ("detect", "rec", "notify")),
    (N_("Im Spiel sichtbar"), ("sysinfo", "today", "media", "inputs", "timers", "duel")),
    (N_("Verbindungen"), ("spotify", "youtube")),
)


@dataclass
class Op:
    """1.57.76: one column of "Betrieb" – detection, recording, PC and connection: a word on how it is (``level`` ok |
    warn | err | off | "" colours it), up to three name/value rows and one button (``action`` posted to the App)."""
    title: str
    state: str = ""
    level: str = ""
    rows: tuple = ()
    action: str = ""
    action_label: str = ""
    arg: str = ""


@dataclass
class Question:
    """FSC-0097: the line about a round whose result nobody knows for sure (round_question)."""
    text: str
    t: float = 0.0                            # the round asked about, 0 = none left (only "Rückgängig")
    answers: list = field(default_factory=list)        # [(button, Round.verdict it means, tooltip)]
    more: str = ""                            # "noch 2 offen"
    every: str = ""                           # target of "Alle ansehen" (dashboard.rounds_target), "" = not shown
    undo: str = ""                            # tooltip of "Rückgängig", "" = nothing to take back


@dataclass
class Hint:
    """FSC-0094: the line at the top that offers the match data or the introduction (hint). A click posts ("hint", (key, yes))."""
    key: str                                  # "match" | "tour"
    title: str
    text: str
    yes: str                                  # its two buttons with their tooltips
    yes_tip: str
    no_tip: str


@dataclass
class Overview:
    status_kind: str = "idle"                 # DOT style: ok | warn | err | info | idle
    status_text: str = ""
    map_label: str = ""                       # "" = no map yet
    map_line: str = ""                        # realm · how it was found
    queue: str = ""                           # search / lobby / custom game
    headline: str = ""                        # 1.57.76: the big line – the map, or what the game does now
    ops: list = field(default_factory=list)   # 1.57.76: the three columns of "Betrieb" (Op)
    thumb_rev: int = 0
    facts: list = field(default_factory=list)          # round time, role
    actions: dict = field(default_factory=dict)        # name -> (enabled, label) / None = not shown
    primary: str | None = None                # 1.24: the action drawn as the main one (primary_action) – or none
    switches: list = field(default_factory=list)       # 1.14: Switch per feature the overview can flip
    note: str = ""                            # doubtful detection
    unknown: str = ""                         # banner without a known map
    ask: Question | None = None               # FSC-0097: the newest round without a clear result – the user says it
    hint: Hint | None = None                  # FSC-0094: of ask, hint and discover only one is there (one_card)
    today: list = field(default_factory=list)
    today_note: str = ""
    system: list = field(default_factory=list)         # [(label, text, frac | None, colour | None)]
    system_note: str = ""
    rounds: list = field(default_factory=list)         # [RoundRow(map, right-hand text, t, recording path)]
    log_alert: bool = False
    week: list = field(default_factory=list)           # 1.8.83: this week against the last one (Facts); [] = no rounds
    week_note: str = ""
    discover: tuple | None = None             # 1.57.132: (key, title, sentence) of the card "Schon ausprobiert?"
    charts: object = None                     # 1.57.92: Charts – more diagrams below the numbers
    days: dict = field(default_factory=dict)  # 1.11.14: chart data (trendchart panel "killer") – {} = no round in DAYS
    dark: bool = True
    scope: str = ""                           # FSC-0081: what was chosen last, and why it is not there yet
    scope_note: str = ""
    scope_waits: bool = True                  # … for the end of the round; else it could not be saved


# 1.57.132 (analysis: much is off by default and the setup assistant names none of it): one feature at a time on
# the overview until it is used or clicked away – key, title, sentence, "is it used?" (settings -> bool)
def _ov(key):
    return lambda st: bool((st.get("overlay") or {}).get(key))


DISCOVER = (
    ("loadouts", N_("Loadouts der Mitspieler"),
     N_("Zeigt Perks, Items und Add-ons der anderen Survivor neben ihrer Zeile im HUD – gelesen aus dem Pausenmenü, "
        "ohne dass Fog Scout eine Taste drückt."), _ov("show_loadouts")),
    ("timers", N_("Timer und Haken-Stufen"),
     N_("Vier Countdowns für Decisive Strike, Borrowed Time & Co.; auf Wunsch startet der Unhook-Timer von selbst "
        "und als Killer stehen die Haken-Stufen jedes Survivors darunter."), _ov("show_timers")),
    ("rec", N_("Jede Runde aufnehmen"),
     N_("Mit OBS oder ohne nimmt Fog Scout jede Runde auf, benennt die Datei nach Map und Killer, setzt mit F8 Marken und "
        "räumt alte Aufnahmen nach Grösse auf."), lambda st: bool(st.get("rec_on"))),
    ("charts", N_("Diagramme im Spiel"),
     N_("Bis zu sechs kleine Diagramme im Balken: Punkte, Kills heute, die letzten zehn Runden, FPS …"),
     _ov("show_charts")),
    ("duel", N_("1v1-Anzeigetafel"),
     N_("Eine Chase-Uhr wie beim Fussball: deine Zeit gegen die des Gegners, per Taste gestartet und gewechselt."),
     _ov("show_duel")),
    ("inputs", N_("Eingaben im Spiel"),
     N_("Zeigt, welche Tasten, Maustasten oder Gamepad-Knöpfe gerade gedrückt sind – auch für Aufnahmen und Clips."),
     _ov("show_inputs")),
    ("notes", N_("Notizen je Map und Killer"),
     N_("Ein paar Zeilen zu einer Map oder einem Killer, die im Spiel unter der Karte stehen, sobald die Map "
        "erkannt ist."), lambda st: bool(st.get("map_notes") or st.get("killer_notes"))),
    ("palette", N_("Befehlspalette"),
     N_("Strg+F findet Seiten, Einstellungen, Maps und deine letzten Runden – und führt Befehle direkt aus."),
     lambda st: bool(st.get("palette_recent"))),
)


def discover(settings, in_round: bool = False):
    """1.57.132: the one feature the card "Schon ausprobiert?" shows – the first of DISCOVER that is neither used
    nor clicked away, as (key, title, sentence); None while a round runs or when nothing is left."""
    if in_round:
        return None
    gone = set(settings.get("discover_dismissed") or ())
    for key, title, text, used in DISCOVER:
        if key not in gone and not used(settings):
            return key, _(title), _(text)
    return None


def one_card(settings, ask=None, matches=(), in_round: bool = False, touring: bool = False) -> str:
    """FSC-0094: which card the overview shows – one at a time: a round's result to confirm, the match data, the
    introduction, "Schon ausprobiert?"; "" = none. While a round runs, the introduction is open or the first setup is not
    finished ("Einrichtung fortsetzen" stands in the navigation) nothing is offered."""
    if ask:
        return "ask"
    if in_round or touring or settings.get("setup_open"):
        return ""
    if not matches and settings.get("official_hint", True):
        return "match"
    if tour.state(settings.get("tour_state")) not in tour.ENDS:
        return "tour"
    return "discover" if discover(settings) else ""


def hint(key: str, settings) -> Hint | None:
    """The words of the cards "match" and "tour" (one_card)."""
    if key == "match":
        return Hint(key, _("Genaue Kills und Escapes"),
                    _("Die Zahlen kommen von der Stats-Seite. Eine Anleitung führt dich Schritt für Schritt hin, das dauert ein "
                      "paar Minuten."), _("Jetzt einrichten"), _("Öffnet die Anleitung für die Match-Daten."),
                    _("Der Hinweis kommt nicht wieder. Die Anleitung findest du unter „Hilfe“."))
    if key != "tour":
        return None
    gone = _("Der Hinweis kommt nicht wieder. Die Einführung findest du unter „Hilfe“.")
    if settings.get("tour_state") == "running":
        return Hint(key, _("Einführung fortsetzen?"), _("Es geht dort weiter, wo du aufgehört hast."), _("Weitermachen"),
                    _("Zeigt die nächste Station der Einführung."), gone)
    return Hint(key, _("Neu: kurze Einführung"),
                _("In rund zwei Minuten durch das Wichtigste. An deinen Einstellungen ändert sich nichts."), _("Zeigen"),
                _("Startet die Einführung."), gone)


def _tour_card(app, o: Overview) -> None:
    """With "Minimal" (FSC-0081): of the cards only the introduction."""
    layer = getattr(getattr(app, "qt", None), "tour", None)
    if getattr(app, "_hist", None) is None and not app.settings.get("setup_open") and not (layer is not None and layer.running()) \
            and tour.state(app.settings.get("tour_state")) not in tour.ENDS:
        o.hint = hint("tour", app.settings)


def _cards(app, o: Overview, now: float, j) -> None:
    """The one card on display into ``o`` (one_card)."""
    ask = round_question(app, now)
    layer = getattr(getattr(app, "qt", None), "tour", None)
    key = one_card(app.settings, ask, getattr(j, "matches", None) or (), getattr(app, "_hist", None) is not None,
                   layer is not None and layer.running())
    if key == "ask":
        o.ask = ask
    elif key == "discover":
        o.discover = discover(app.settings)
    else:
        o.hint = hint(key, app.settings)


_cards_failed = set()                         # errors of _cards already in the log (it is asked 4×/s)


def headline(app, label: str) -> str:
    """1.57.76 (user picked the drafts B and C): the overview's big line follows the game – the map on display, else
    the lobby / the search, the end of a round, or that DBD does not run."""
    if label:
        return label
    if app.game is None and not app.simulate:
        return _("Dead by Daylight läuft nicht")
    state = (app._queue or {}).get("state")
    if state == "search":
        return _("Suche läuft")
    if state == "lobby":
        return _("In der Lobby")
    if state == "custom":
        return _("Custom Game – Lobby")
    if app.hidden_after_match:
        return _("Runde beendet")
    return _("Wartet auf das Map-Banner")


def ops(app, now: float, is_win: bool) -> list:
    """1.57.76: detection, recording, PC and server regions – each as one word, a few values and one button."""
    g = app.game
    if not app.settings.get("auto_detect", True):
        det = (_("aus"), "off")
    elif g is None and not app.simulate:
        det = (_("wartet auf DBD"), "")
    elif app.overlay.has_map():
        det = (_("Map erkannt"), "ok")
    else:
        det = (_("bereit"), "ok")
    langs = ", ".join(str(c).upper() for c in (app.settings.get("languages") or ())[:4]) or "–"
    window = f"{g.width} × {g.height}" if g is not None and getattr(g, "width", 0) else "–"
    out = [Op(_("Erkennung"), det[0], det[1], ((_("Fenster"), window), (_("Spielsprachen"), langs)))]   # "Scannen"
    #                                                                       stands in the card above already
    rec = recordings(app)
    if rec is None:
        out.append(Op(_("Aufnahme"), _("aus"), "off", (), "rec_setup", _("Aufnahmen einrichten …")))
    else:
        level, words = switch_state(app, "rec", True, is_win)
        if getattr(app.recorder, "recording", False):
            level, words = "err", _("nimmt auf")
        out.append(Op(_("Aufnahme"), words or _("bereit"), level or "ok",
                      ((_("Platz"), rec.value), (_("Aufnahmen"), rec.sub.split(" · ")[0] if rec.sub else "–")),
                      rec.action or "tile_open", rec.action_label or _("Aufnahmen öffnen"),
                      "" if rec.action else "page:recordings"))
    s = app.sysmon.snapshot
    fresh = is_win and app.sysmon.active and now - s.t <= 3
    if fresh:
        worst = max(sysview.level("gpu", s.gpu_temp), sysview.level("cpu", s.cpu_temp), sysview.level("spot", s.gpu_hot),
                    2 if (s.throttle or s.cpu_throttle) else 0)
        pc = ((_("im grünen Bereich"), "ok"), (_("warm"), "warn"), (_("heiss"), "err"))[worst]
        temps = " / ".join(f"{t:.0f} °C" if t is not None else "–" for t in (s.gpu_temp, s.cpu_temp))
        rows = (("FPS", f"{s.fps:.0f}" if s.fps is not None else "–"), ("GPU / CPU", temps))
    else:
        pc = (_("keine Werte ohne Spiel"), "")
        rows = (("FPS", "–"), ("GPU / CPU", "–"))
    out.append(Op(_("PC und Server"), pc[0], pc[1], rows + ((_("Regionen"), regions_words(app)[0]),),
                  "server_page", _("Server-Tab öffnen")))
    return out


def regions_words(app) -> tuple:
    """1.57.196: (words, level) – which server regions the hosts file allows, as last read (App.srv_state); "off"
    while nothing is blocked or known."""
    states = (getattr(app, "srv_state", None) or {}).get("regions") or {}
    known = [states[c] for c, _n, _g in regions.REGIONS if c in states]
    if not known:
        return "–", "off"
    free = sum(s == "frei" for s in known)
    if free == len(known):
        return _("alle erlaubt"), "off"
    return _("{free} von {total} erlaubt", free=free, total=len(known)), "ok"


def status_rows(app, now: float, is_win: bool) -> list:
    """1.57.80 (user picked draft D "Einklappbar"): the rows under the state at the navigation's foot –
    [(title, words, level)] for OBS and the server regions; level "ok"/"warn"/"err"/"off". Only values held anyway.
    FSC-0099: the first is "Aufnahme" while Fog Scout records by itself; a click goes by the place (qt_window.NavFoot).
    FSC-0081: none with "Minimal"."""
    if scope.minimal(app.settings):
        return []
    if not app.settings.get("rec_on", False):
        obs = (_("aus"), "off")
    elif getattr(app.recorder, "recording", False):
        obs = (_("nimmt auf"), "err")
    else:
        level, words = switch_state(app, "rec", True, is_win)
        obs = (words or _("bereit"), level or "ok")
    rows = [(_("Aufnahme") if obsrec.by_itself(app.recorder) else "OBS", obs[0], obs[1]), (_("Server"), *regions_words(app))]
    up = upload_row(app)
    return [*rows, up] if up else rows


def upload_row(app):
    """Test round 1.65 (user: "etwas visuelles … wenn etwas darauf wartet auf yt hochgeladen zu werden"): the line "YouTube" for as long as
    something is still to be sent: (title, words, level, why it waits)."""
    n = len(getattr(app, "_yt_queued", ())) - len(getattr(app, "_yt_up", ()))
    if n < 1:
        return None
    sent, why = getattr(app, "_yt_sent_pct", None), str(getattr(getattr(app, "youtube", None), "status", "") or "")
    words = _("lädt hoch, {pct} %", pct=sent) if sent is not None else _("{n} Videos warten", n=n) if n > 1 else _("1 Video wartet")
    return "YouTube", words, "ok" if sent is not None else "warn", why


def _num(v: float, digits: int = 1) -> str:
    return f"{v:.{digits}f}"


def map_facts(app, now: float) -> list:
    r = app.round
    if r.start_t is None:
        timer = Fact(_("Rundenzeit"))
    elif r.running:
        timer = Fact(_("Rundenzeit"), fmt_duration(r.elapsed(now)), _("läuft"))
    else:
        timer = Fact(_("Rundenzeit"), fmt_duration(r.elapsed(0)), _("letzte Runde"))
    hist, q = app._hist or {}, app._queue
    role = hist.get("role") or q.get("role")
    killer = hist.get("killer") or q.get("killer")
    if role == "killer" and killer:
        who = Fact(_("Rolle"), killer_label(app._killer_of(killer)), _("Killer"))
    elif role:
        who = Fact(_("Rolle"), app._role_name(role))
    else:
        who = Fact(_("Rolle"))
    return [timer, who]


def actions(app) -> dict:
    has_map = app.overlay.has_map()
    on = app.user_visible and not app.hidden_after_match and not app.menu_paused
    # 1.66.3: a button that can do nothing now is not shown (it was greyed out); without a map: "Map wählen"
    out = {"scan": (True, _("Scannen")),
           "choose": None if has_map else (True, _("Map wählen …")),
           "rotate": (True, _("Drehen")) if app.current is not None else None,     # 1.24: sign drawn (qt_icons)
           "toggle": (True, _("Karte ausblenden") if on else _("Karte einblenden")) if has_map else None,
           "reject": (True, _("Falsch erkannt")) if app.current is not None and app.source == "auto"
           and not app.hidden_after_match else None,
           "confirm": None, "layout": None, "floor": None,
           # 1.8.18: the master switch, always there
           "power": (True, _("Overlay ausschalten") if app.settings.get("overlay_on", True) else _("Overlay einschalten"))}
    if not app.settings.get("overlay_on", True):
        out["toggle"] = None                     # nothing to hide or show while the overlay is off
    u = app._unsure
    if u and u.get("shown"):
        out["confirm"] = (True, _("Stimmt"))
    vs = app._layouts()
    if len(vs) >= 2:
        out["layout"] = (True, _("Layout {n} von {total}", n=roman(app.current[1]), total=roman(vs[-1]))
                         + (" " + _("(unsicher)") if app._layout_unsure else ""))
    floors = app.overlay.floors() if app.current else []
    if floors:
        f = app._floor
        out["floor"] = (True, (_("Etage {n} von {total}", n=f + 1, total=len(floors)) if f is not None
                               else _("Beide Etagen")))
    return out


def primary_action(app, acts: dict) -> str | None:
    """1.24 (phase 2): the one button drawn as the main action – only when the player has to do something: confirm
    a doubtful map ("Stimmt"), or pick one while the automatic detection is off. Otherwise none: the map comes by
    itself, and "Scannen" is a fallback, not the next step (it was always the accent button before)."""
    if acts.get("confirm"):
        return "confirm"
    if acts.get("choose") and not app.settings.get("auto_detect", True):
        return "choose"
    return None


_LINK_STATES = {"linked": ("ok", N_("verbunden")), "login_needed": ("warn", N_("Anmeldung nötig")),
                "error": ("err", N_("Fehler – Details im Log")), "linking": ("off", N_("verbindet …")),
                "no_id": ("warn", N_("keine Client-ID"))}


def _obs_asked(app) -> dict | None:
    """OBS's state from the recordings page (only that page asks), while it is fresh – OBS started later: no stale
    warning."""
    fresh = time.time() - float(getattr(app, "_obs_state_t", 0.0) or 0.0) <= OBS_STATE_FRESH_S
    return getattr(app, "_obs_state", None) if fresh else None


def obs_connected(app) -> bool:
    """1.61.12: OBS answers now – what the recordings page heard, else the recorder while DBD runs."""
    obs = _obs_asked(app)
    if obs is not None:
        return bool(obs.get("connected"))
    return getattr(getattr(app, "recorder", None), "obs_ready", None) is True


def switch_state(app, key: str, on: bool, is_win: bool = True) -> tuple[str, str]:
    """1.24 (phase 2, prompt_phase2.md): (level, words) under a box of „Funktionen“ – whether the feature works now
    and, if not, what is missing. Only values the program has anyway (worker status, recorder, links); ("", "") = nothing to say. Off is just "aus" – the box says the rest."""
    if not on:
        return "off", _("aus")
    if key == "detect":
        if getattr(app, "_worker_problem", False):        # 1.55.3: the worker's flag, not the translated words
            return "err", _("Fehler – Details im Log")
        if getattr(app, "game", None) is None and not getattr(app, "simulate", False):
            return "off", _("wartet auf DBD")
        return "ok", _("aktiv")
    if key == "rec":
        rec = getattr(app, "recorder", None)
        if rec is None:
            return "", ""
        if getattr(rec, "recording", False):
            return "ok", _("nimmt auf")
        sp = getattr(rec, "space", None)
        if sp is not None and sp.t and not sp.folder:
            if getattr(sp, "broken", False):
                return "err", _("Platte nicht lesbar")
            return "warn", (_("Platte nicht angeschlossen") if app.settings.get("rec_folder") else _("kein Ordner gewählt"))
        if getattr(rec, "failed", None):                         # 1.57.175: until a round is saved again
            n = rec.failed[1]
            return "err", _("{n} Runden fehlen", n=n) if n > 1 else _("letzte Runde fehlt")
        obs, own = _obs_asked(app), obsrec.by_itself(rec)
        if own and obs is not None and not obs.get("connected") and not obs.get("error"):
            return "off", _("wartet auf DBD")
        if obs is not None:
            return ("ok", _("bereit")) if obs.get("connected") else ("warn", _("nicht bereit") if own else _("OBS nicht erreichbar"))
        ready = getattr(rec, "obs_ready", None)        # 1.24.5 (review): the recorder's own answer while DBD runs –
        if ready is True:                               # never "bereit" without knowing
            return "ok", _("bereit")
        if ready is False:
            return "warn", _("nicht bereit") if own else _("OBS nicht verbunden")
        return "off", _("wartet auf DBD")
    if key == "sysinfo":
        if not is_win:
            return "off", _("nur unter Windows")
        mon = getattr(app, "sysmon", None)
        if mon is None or not getattr(mon, "active", False):
            return "off", _("wartet auf DBD")
        # 1.24.5 (review): the reading of now, not "seen once" – HWiNFO closed mid-session says so; never seen: only
        # after HWINFO_WAIT_S (App._hwinfo_told, the same moment the log says it), not in the first second
        snap = getattr(mon, "snapshot", None)
        if snap is None or time.time() - float(getattr(snap, "t", 0.0) or 0.0) > 3 or getattr(snap, "hwinfo", False):
            return "ok", _("aktiv")
        if getattr(mon, "hwinfo_seen", False) or getattr(app, "_hwinfo_told", False):
            return "warn", _("HWiNFO fehlt")
        return "ok", _("aktiv")
    if key == "inputs":                                       # 1.39: reading only while a round runs
        if not is_win:
            return "off", _("nur unter Windows")
        reader = getattr(app, "inputs", None)
        return ("ok", _("aktiv")) if getattr(reader, "allowed", False) else ("off", _("wartet auf eine Runde"))
    if key == "media":
        err = getattr(getattr(app, "media", None), "error", "")
        return ("warn", _("Mediensteuerung nicht verfügbar")) if err else ("", "")
    if key in ("spotify", "youtube"):
        level, words = _LINK_STATES.get(getattr(getattr(app, key, None), "state", ""), ("", ""))
        return level, _(words) if words else ""
    return "", ""


LINKS = (("obs", "OBS"), ("spotify", "Spotify"), ("youtube", "YouTube"), ("claude", N_("{ki}")))


def link_name(app, key: str) -> str:
    """1.61.12 (user: "Claude – nicht eingerichtet" though nobody had picked it): the service that is there from the
    start has its name here only once it is set up; another one was picked by the user."""
    if (key == "claude" and app.settings.get("ai_service", askai.DEFAULT_SERVICE) == askai.DEFAULT_SERVICE
            and not getattr(app, "ai_set_up", lambda: False)() and not askai.blocked()):
        return _("KI-Dienst")
    return _(dict(LINKS)[key])


def connections(app, is_win: bool = True) -> list:
    """1.57.89 (draft B of the settings): one line per connection – [(key, name, words, level)]: off, not set up
    (no id), or what switch_state says of it now. Only values the program holds anyway."""
    st = app.settings
    out = []
    for key, _name in LINKS:
        name = link_name(app, key)
        if key == "obs":
            if obsrec.by_itself(getattr(app, "recorder", None)):       # FSC-0099
                out.append((key, name, _("nicht benutzt"), "off"))
                continue
            on, ready, state = bool(st.get("rec_on", False)), True, "rec"
        elif key == "claude":
            on = any(st.get(k, False) for k in ("claude_on", "claude_editor", "claude_image", "claude_frame",
                                                "claude_stats"))
            ready, state = getattr(app, "ai_set_up", lambda: False)(), ""       # FSC-0016: key and notice
            if on and askai.blocked():                        # FSC-0028 (Codex 21): the settings were replaced
                out.append((key, name, _("Neustart nötig"), "warn"))
                continue
        else:
            on, ready, state = bool(st.get(f"{key}_on", False)), bool(st.get(f"{key}_client_id")), key
        if not on:
            words, level = _("aus"), "off"
        elif not ready:
            words, level = _("nicht eingerichtet"), "warn"
        else:
            level, words = switch_state(app, state, True, is_win) if state else ("ok", "")
            words, level = words or _("an"), level or "ok"
        out.append((key, name, words, level))
    return out


def switches(app, is_win: bool = True) -> list:
    """1.14 (user: "in der Übersicht Knöpfe … wo man schnell Sachen ausschalten kann (OBS-Aufnahmen etc.)"): the
    card "Schnell ein/aus". Every entry is the same setting as its box on the settings/overlay/server page
    (App.quick_switch flips that box); a connection shows up only once it is set up (client id), recordings once
    OBS has a folder or is on – a switch that can do nothing useful is not shown (like actions())."""
    st = app.settings
    o = st.get("overlay") or {}
    if scope.minimal(st):                                      # FSC-0081
        timer = bool(o.get("show_timer", True)) and bool(o.get("show_info", True))
        level, words = switch_state(app, "detect", bool(st.get("auto_detect", True)), is_win)
        return [Switch(key, name, on, level="ok" if on else "off", state=_("an") if on else _("aus")) for key, name, on in (
            ("map", _("Karte zeigen"), bool(o.get("show_map", True))), ("timer", _("Rundenzeit zeigen"), timer))] \
            + [Switch("detect", _("Automatische Erkennung"), bool(st.get("auto_detect", True)), level=level, state=words)]
    out = [Switch("detect", _("Automatische Erkennung"), bool(st.get("auto_detect", True)))]
    if st.get("rec_on", False) or st.get("rec_folder"):
        out.append(Switch("rec", _("Aufnahmen mit Fog Scout") if obsrec.by_itself(getattr(app, "recorder", None))
                          else _("Aufnahmen mit OBS"), bool(st.get("rec_on", False))))
    out.append(Switch("notify", _("Lobby-Meldung"), bool(st.get("lobby_notify", True))))
    out.append(Switch("sysinfo", _("Systemwerte im Spiel"), st.get("sysinfo", "off") != "off"))
    out.append(Switch("today", _("„Heute“ im Spiel"), bool(o.get("show_today", True))))
    out.append(Switch("media", _("Musik im Spiel"), bool(o.get("show_media", True))))
    out.append(Switch("inputs", _("Eingaben im Spiel"), bool(o.get("show_inputs", False))))       # 1.39
    out.append(Switch("timers", _("Timer im Spiel"), bool(o.get("show_timers", False))))          # 1.57.127
    out.append(Switch("duel", _("1v1-Anzeigetafel"), bool(o.get("show_duel", False))))
    if st.get("spotify_client_id"):
        out.append(Switch("spotify", _("Spotify „Als nächstes“"), bool(st.get("spotify_on", False))))
    if st.get("youtube_client_id"):
        out.append(Switch("youtube", _("YouTube-Upload"), bool(st.get("youtube_on", False))))
    order = {k: (g, i) for g, (_name, keys) in enumerate(SWITCH_GROUPS) for i, k in enumerate(keys)}
    names = {k: name for name, keys in SWITCH_GROUPS for k in keys}
    out.sort(key=lambda sw: order.get(sw.key, (len(SWITCH_GROUPS), 0)))     # 1.57.128: group by group
    for sw in out:                                             # 1.24: does it work now – and if not, why
        sw.group = _(names[sw.key]) if sw.key in names else ""
        sw.level, sw.state = switch_state(app, sw.key, sw.on, is_win)
        if sw.on and not sw.state:                             # 1.24.7 (visual QA): every box says something –
            sw.state = _("an")                                 # no empty band, the row's boxes on one height
    return out


def _setup_fact() -> Fact:
    """The tile "Stats-Seite" while the match data were never set up. 1.24.7 (visual QA): no big "–" and a short
    button – "Match-Daten einrichten …" was cut off at 1280 px; the title says what is set up."""
    return Fact(_("Stats-Seite"), "", _("nicht eingerichtet"), action="official_setup", action_label=_("Einrichten …"))


def sync_fact(j):
    """1.57.130: the tile "Stats-Seite" once the match data are set up but many rounds are not on the page yet – it
    keeps only its newest 30 (official.open_rounds); yellow from official.REMIND_AT. None below OPEN_TILE_AT."""
    if not getattr(j, "matches", None):
        return None
    n = official.open_rounds(j.rounds, j.matches)
    if n < official.OPEN_TILE_AT:
        return None
    return Fact(_("Stats-Seite"), str(n), _("Runden noch nicht abgeglichen – die Seite zeigt nur die letzten 30"),
                colour=theme.DOT["warn"] if n >= official.REMIND_AT else None, action="official_sync",
                action_label=_("Abgleichen …"))


def rounds_parts(d: dict) -> str:
    """1.38.52 (user's screenshot: "Rounds 20 · 0 killer / 0 survivor" beside 20 farming rounds): what today's round
    count is made of – only the parts that are there, adding up to the count: killer and survivor (normal rounds),
    farming, custom games and normal rounds whose role was not read. ``d`` = history.today()."""
    custom = d.get("custom", 0)
    unknown = d["count"] - d["killer"] - d["survivor"] - d["farming"] - custom
    parts = [(d["killer"], _("{n}× Killer", n=d["killer"])), (d["survivor"], _("{n}× Survivor", n=d["survivor"])),
             (d["farming"], _("{n}× Farming", n=d["farming"])), (custom, _("{n}× Custom Game", n=custom)),
             (unknown, _("{n}× ohne Rolle", n=unknown))]
    return " · ".join(text for n, text in parts if n > 0)


def today(app, now: float) -> tuple[list, str]:
    j = app._joined()
    d = history.today(history.own(j.rounds), now)       # FSC-0026: today = what Fog Scout saw itself
    day = history.period_start("day", now)
    mine = [r for r in history.own(j.rounds) if r.t >= day and id(r) in j.off]
    s = official.summary([j.off[id(r)] for r in mine if history.normal(r)])
    rec = recordings(app)
    ask = farming_question(app)
    sync = sync_fact(j)                        # 1.57.130: many rounds not on the stats page yet
    if not d["count"]:                         # 1.8.75: one line instead of four tiles with "–" (user review)
        tiles = [Fact(_("Runden"), "0", _("Noch keine Runden heute"))]
        if not getattr(j, "matches", None):    # never set up – say where (it hides under "Mehr")
            tiles.append(_setup_fact())
        return tiles + ([sync] if sync else []) + ([rec] if rec else []) + ([ask] if ask else []), ""
    rounds = Fact(_("Runden"), str(d["count"]), rounds_parts(d), open="day:last:all")
    farm = None
    if d["farming"]:                           # 1.8.56: farming rounds apart; 1.8.87: bloodpoints per hour
        b = dashboard.bp_rate([(r, j.off[id(r)]) for r in mine if r.farming and not r.custom])
        if b.per_hour:
            farm = Fact(_("Farming"), dashboard._bp(b.per_hour) + "/h",
                        _("{n} Farming-Runden · Ø {bp} BP", n=d["farming"],
                          bp=dashboard._bp(b.per_round) if b.rounds else "–"), open="day:farming:all")
        else:                                  # 1.24.1: no "–" as the big value – the count, and why no BP/h
            farm = Fact(_("Farming"), str(d["farming"]), _("Runden · BP/h erst mit Match-Daten"), open="day:farming:all")
    if s["killer"]:
        kills = Fact(_("Ø Kills"), _num(s["kills"]), _("4K: {n} von {total}", n=s["four"], total=s["killer"]),
                     frac=s["kills"] / 4, open="day:last:killer")
    elif getattr(j, "matches", None):
        kills = None                           # 1.24 (phase 2): set up, nothing for today yet – no tile of "–"
    else:                                      # 1.2.15: never set up – say where; 1.24.1: the same tile as
        kills = _setup_fact()                                                                    # without rounds
    if s["survivor"]:
        esc = Fact(_("Entkommen"), f"{s['escaped']:.0%}",
                   _("{n} Survivor-Runden", n=s["survivor"]) + " · " + _("{n} normal", n=d["normal"]),
                   frac=s["escaped"], open="day:last:survivor")
    else:
        esc = None                             # 1.24: no tile that only says "–"
    wait = Fact(_("Ø Wartezeit"), fmt_duration(d["wait"]) if d["wait"] is not None else "–",
                _("Ping {ms} ms", ms=f"{d['ping']:.0f}") if d["ping"] is not None else "", open="day:wait:all")
    if d["wait"] is None and d["ping"] is None:
        wait = None
    note = _("Spielzeit heute: {time}", time=fmt_duration(d["total"]))
    tiles = [t for t in (rounds, sync, kills, esc, farm, wait, rec) if t is not None]
    return tiles + ([ask] if ask else []), note


UNDO_S = 60.0             # FSC-0097: how long the last answer can be taken back in its line
ANSWERED = {"W": N_("als gewonnen gezählt"), "L": N_("als verloren gezählt"), "X": N_("wird nicht gezählt")}


def round_name(app, r, now: float) -> str:
    """"Coal Tower · Survivor · 22:14" – with the day when it is not today's."""
    who = killer_label(r.killer) if r.role == "killer" and r.killer else app._role_name(r.role)
    day = "" if r.t >= history.period_start("day", now) else "%d.%m. "
    return " · ".join(x for x in (shown(r.map), who, time.strftime(day + "%H:%M", time.localtime(r.t))) if x)


def round_question(app, now: float):
    """FSC-0097: the newest round that counts in no streak yet because its result is not sure (roundresult.questions),
    with a guess where the screen gave one, and "Rückgängig" for the answer just given (App._asked: start, verdict,
    when). None: nothing to ask or to take back – the line takes no room. Never over the game: this page only."""
    j = app._joined()
    found = roundresult.questions(j.rounds, j.off, now)
    undo, asked = "", getattr(app, "_asked", None)
    if asked is not None and 0 <= now - asked[2] <= UNDO_S:
        r = next((r for r in reversed(j.rounds) if r.t == asked[0]), None)
        if r is not None and r.verdict == asked[1] and id(r) not in j.off:       # not changed or known since
            undo = round_name(app, r, now) + " · " + _(ANSWERED[asked[1]])
    if not found:
        return Question(undo, undo=_("Nimmt deine letzte Antwort zurück: {round}", round=undo)) if undo else None
    r, call = found[0]
    won, lost, out = (_("Zählt die Runde in den Serien als gewonnen, bis die Stats-Seite sie kennt."),
                      _("Zählt die Runde in den Serien als verloren, bis die Stats-Seite sie kennt."),
                      _("Die Runde zählt in keiner Serie. Ändern kannst du das unter Statistik → Letzte Runden."))
    if call.win is None:
        guess, answers = _("Ergebnis unbekannt"), [(_("Gewonnen"), "W", won), (_("Verloren"), "L", lost)]
    elif call.win:
        guess = _("wahrscheinlich {result}", result=_("entkommen") if r.role == "survivor" else _("gewonnen"))
        answers = [(_("Stimmt"), "W", won), (_("Nein, verloren"), "L", lost)]
    else:
        guess = _("wahrscheinlich {result}", result=_("tot") if r.role == "survivor" else _("verloren"))
        answers = [(_("Stimmt"), "L", lost), (_("Nein, gewonnen"), "W", won)]
    more = len(found) - 1
    return Question(round_name(app, r, now) + " · " + guess, r.t, answers + [(_("Nicht zählen"), "X", out)],
                    _("noch {n} offen", n=more) if more else "",
                    dashboard.rounds_target([r.t for r, _c in found]).replace("rounds:", "asked:", 1) if more else "",
                    _("Nimmt deine letzte Antwort zurück: {round}", round=undo) if undo else "")


def farming_question(app):
    """1.8.88: a tile for the rounds that look like farming (StatsTab._stats_farm_candidates: custom games the
    stats page lists as public, runs of short rounds against the same character) – the user decides, nothing
    is marked by itself. None without candidates."""
    candidates = getattr(app, "_stats_farm_candidates", None)
    found = candidates() if candidates else []
    if not found:
        return None
    return Fact(_("Farming?"), str(len(found)), _("Runden sehen nach Farming aus"), action="farm_suggest",
                action_label=_("Farming prüfen …"))


def _week_part(j, lo: float, hi: float) -> dict:
    """The normal rounds of [lo, hi) with their official matches: count, Ø kills, escape share, Ø wait, bloodpoints."""
    rs = [r for r in history.select(j.rounds, since=lo) if r.t < hi and history.normal(r)]
    s = official.summary([j.off[id(r)] for r in rs if id(r) in j.off])
    waits = [r.wait for r in rs if r.wait is not None]
    return {"count": len(rs), "kills": s["kills"] if s["killer"] else None,
            "escaped": s["escaped"] if s["survivor"] else None,
            "wait": sum(waits) / len(waits) if waits else None, "bp": s["bp"] if s["bp_matches"] else None}


def _delta(now, last, fmt, scale: float = 1.0) -> str:
    """"▲ 3" / "▼ 0.3" / "±0" between two values, "" when one is missing."""
    if now is None or last is None:
        return ""
    d = (now - last) * scale
    if abs(d) < 0.05:
        return "±0"
    return ("▲ " if d > 0 else "▼ ") + fmt(abs(d))


def _week_fact(title: str, now, last, fmt, delta_fmt=None, scale: float = 1.0, open: str = "") -> Fact:
    sub = _("Vorwoche {value}", value=fmt(last) if last is not None else "–")
    d = _delta(now, last, delta_fmt or fmt, scale)
    return Fact(title, fmt(now) if now is not None else "–", sub + (" · " + d if d else ""), open=open)


def week(app, now: float) -> tuple[list, str]:
    """1.8.83 (UI review idea 6): this calendar week (Monday to now) against the week before, one tile per value
    with last week's value and the change below. ([], "") while neither week has a normal round."""
    j = app._joined()
    start = history.period_start("week", now)
    # 1.55.5 (review F10): the Monday before by the calendar – a week with a clock change has 167 or 169 hours
    this, last = _week_part(j, start, now + 1), _week_part(j, history.period_start("week", start - 1), start)
    if not this["count"] and not last["count"]:
        return [], ""
    pct = lambda v: f"{v:.0%}"
    tiles = [_week_fact(_("Runden"), this["count"], last["count"], str, delta_fmt=lambda d: f"{d:.0f}",
                        open="week:last:all")]
    # 1.24 (phase 2): a value neither week has (no match data, no waiting time) gets no tile of "– / Vorwoche –"
    # 1.38.53: a click on a tile shows its rounds (App._open_tile)
    for title, key, fmt, kw in ((_("Ø Kills"), "kills", _num, {"open": "week:last:killer"}),
                                (_("Entkommen"), "escaped", pct,
                                 {"delta_fmt": lambda d: _("{n} Pkt.", n=f"{d:.0f}"), "scale": 100.0,
                                  "open": "week:last:survivor"}),
                                (_("Ø Wartezeit"), "wait", fmt_duration, {"open": "week:wait:all"}),
                                (_("Bloodpoints"), "bp", dashboard._bp, {"open": "week:bp:all"})):
        if this[key] is not None or last[key] is not None:
            tiles.append(_week_fact(title, this[key], last[key], fmt, **kw))
    return tiles, _("Montag bis jetzt gegenüber der Vorwoche (Mo–So); Custom und Farming zählen nicht.")


def session_text(j, now: float, gap: float = records.SESSION_GAP, since: float = 0.0) -> tuple[str, str] | None:
    """1.38.27 (project review F1): the session that just ended – rounds within ``gap`` of each other, the last of
    them ending before ``now`` – as (title, one line): rounds, play time, Ø kills / escaped / bloodpoints where
    the official data has them. None without a normal round. Pure."""
    j = types.SimpleNamespace(rounds=history.own(j.rounds), off=j.off)        # FSC-0026: like "Heute"
    normal = [r for r in j.rounds if history.normal(r) and r.t <= now]
    ss = records.sessions(normal, gap)
    if not ss:
        return None
    start, end, n = ss[-1]
    if end < since:                 # 1.57.174: today only custom games or farming – that session was another day's
        return None
    part = _week_part(j, start, end + 1)
    bits = [_("{n} Runden", n=n) if n != 1 else _("1 Runde"), fmt_duration(max(0.0, end - start))]
    if part["kills"] is not None:
        bits.append(_("Ø {kills} Kills", kills=f"{part['kills']:.1f}"))
    if part["escaped"] is not None:
        bits.append(_("{share} entkommen", share=f"{part['escaped']:.0%}"))
    if part["bp"] is not None:
        bits.append(_("{bp} BP", bp=dashboard._bp(part["bp"])))
    # FSC-0097: asked on the overview – here only that there is something to say, no message of its own
    ask = sum(r.t >= start for r, _c in roundresult.questions(j.rounds, j.off, now + roundresult.ASK_AFTER_S))
    if ask:
        bits.append(_("{n} Runden brauchen dein Ergebnis", n=ask) if ask != 1 else _("1 Runde braucht dein Ergebnis"))
    return _("Sitzung beendet"), " · ".join(bits)


def _gb(n: float) -> str:
    gb = n / 1024 ** 3
    return f"{gb / 1024:.2f} TB" if gb >= 1000 else f"{gb:.0f} GB"


def recordings(app) -> Fact | None:
    """1.4.2: the tile "Aufnahmen" – room on the recording drive, how many rounds, the oldest (user's wish 9).
    None while recording is off. The numbers come from the recorder thread (obsrec.Space), nothing is measured here."""
    if not app.settings.get("rec_on", False):
        return None
    sp = app.recorder.space
    if not sp.t:                                   # the recorder thread has not looked yet (first seconds)
        return Fact(_("Aufnahmen"), "–", _("Platz wird gemessen …"))
    if not sp.folder:
        why = _("Platte nicht angeschlossen") if app.settings.get("rec_folder") else _("kein Ordner gewählt")
        if getattr(sp, "broken", False):
            why = _("Platte nicht lesbar")
        return Fact(_("Aufnahmen"), "–", why, colour=theme.DOT["err" if getattr(sp, "broken", False) else "warn"],
                    action="rec_setup",
                    action_label=_("Aufnahmen einrichten …"))
    if not sp.total:
        return Fact(_("Aufnahmen"), "–", _("Platz wird gemessen …"))
    bits = [_("{n} Runden", n=sp.count) if sp.count != 1 else _("1 Runde"), _gb(sp.used)]
    failed = getattr(app.recorder, "failed", None)
    if failed:                                     # 1.57.175: rounds in a row without a recording
        bits.insert(1, _("{n} nicht aufgenommen", n=failed[1]))
    if sp.marked:
        bits.append(_("{n} mit Marke", n=sp.marked))
    if sp.oldest:
        bits.append(_("älteste {date}", date=time.strftime("%d.%m.", time.localtime(sp.oldest))))
    if sp.farming_free is not None:                # FSC-0132: their folder is on another drive
        bits.append(_("Farming: {size} frei", size=_gb(sp.farming_free)))
    low = min(sp.free, sp.farming_free if sp.farming_free is not None else sp.free) < obsrec.RESERVE
    colour = theme.DOT["err"] if failed or sp.free < obsrec.MIN_FREE else theme.DOT["warn"] if low else None
    return Fact(_("Aufnahmen"), _("{size} frei", size=_gb(sp.free)), " · ".join(bits),
                frac=1 - sp.free / sp.total, colour=colour, open="page:recordings")


def self_row(app):
    """1.11.3 (user: "wie viel Leistung braucht das Programm alleine?"): the program's own CPU share and memory as
    the last row of the system card – shown whatever the system values' switch says, on every platform."""
    own = getattr(app, "selfload", None)
    text = own.text() if own is not None else ""
    if not text:
        return None
    return ("Fog Scout", text, min(1.0, own.current.cpu / 100), "")


def system(app, now: float, is_win: bool) -> tuple[list, str]:
    rows, note = _system_rows(app, now, is_win)
    own = self_row(app)
    if own is not None:
        rows.append(own)
    return rows, note


LEVELS = ("", "warn", "err")          # of a value in the system card: nothing to say, yellow, red


def _system_rows(app, now: float, is_win: bool) -> tuple[list, str]:
    if app.settings.get("sysinfo", "off") == "off":
        return [], _("Systemwerte sind aus (Tab Overlay → Systemwerte).")
    if not is_win:
        return [], _("Systemwerte gibt es nur unter Windows.")
    s = app.sysmon.snapshot
    if not app.sysmon.active or now - s.t > 3:
        return [], _("Erscheinen, sobald DBD läuft.")
    rows = []
    # same order as the in-game card (sysinfo.hud_rows): CPU, GPU, hot spot/MEM, VRAM, RAM (1.7.5, user: "why are
    # GPU/CPU/hot spot in another place here?")
    for name, temp, load, power in (("CPU", s.cpu_temp, s.cpu_load, None), ("GPU", s.gpu_temp, s.gpu_load, s.gpu_power)):
        parts = ([f"{temp:.0f} °C"] if temp is not None else []) + ([f"{load:.0f} %"] if load is not None else []) \
            + ([f"{power:.0f} W"] if power is not None else
               [_("{n} % Leistung", n=f"{s.gpu_share:.0f}")] if name == "GPU" and s.gpu_share is not None else [])
        if parts:
            rows.append((name, " · ".join(parts), None if load is None else load / 100,
                         LEVELS[sysview.level(name.lower(), temp)]))
    for name, t in (("Hotspot", s.gpu_hot), ("MEM", s.gpu_mem)):
        if t is not None:
            rows.append((name, f"{t:.0f} °C", None, LEVELS[sysview.level("spot", t)]))
    for name, used, total in (("VRAM", s.vram_used, s.vram_total), ("RAM", s.ram_used, s.ram_total)):
        if used is not None and total:
            rows.append((name, f"{used:.1f} / {total:.0f} GB", used / total, LEVELS[sysview.level("full", used / total)]))
    note = ""
    if s.throttle:
        note = _("GPU DROSSELT (TEMP.)") if s.throttle == "thermal" else _("GPU DROSSELT (HW)")
    if not s.hwinfo and not getattr(app.sysmon, "hwinfo_seen", False):     # 1.8.86: say what is missing, and why
        hw = _("HWiNFO läuft nicht: CPU-Temperatur, CPU-Leistung und FPS fehlen.")
        note = f"{note} · {hw}" if note else hw
    return rows, note


CHART_DAYS = 30            # 1.57.92: the overview's charts look at this many days
CHART_MAPS = 5             # … the most played maps shown
CHART_KILLS = 12           # … the last killer rounds with a result


@dataclass
class Charts:
    """1.57.92 (user: "Bau verschiedene Diagramme ein"): what the overview draws below the numbers, all from the
    rounds and matches the statistics hold anyway. A part without data is empty/None – its card is not shown."""
    times: object = None                        # dashboard.Grid: rounds by weekday × time of day
    maps: list = field(default_factory=list)    # [(map shown, rounds, results)]
    maps_max: int = 1
    kills: list = field(default_factory=list)   # [(kills, label, tip)] oldest first – qt_views.CountBars
    roles: list = field(default_factory=list)   # [(role name, rounds, "")] – MapBars
    roles_max: int = 1


def charts(app, now: float) -> Charts:
    j = app._joined()
    first = history.period_start(f"{CHART_DAYS}d", now)       # FSC-0047: whole days, also when the clocks change
    rounds = [r for r in j.rounds if r.t >= first]
    c = Charts()
    if not rounds:
        return c
    pairs = [(r, j.off[id(r)]) for r in rounds if id(r) in j.off and not r.custom]
    grid = dashboard.play_grid(rounds)
    c.times = grid if grid.rows else None
    c.maps = [(shown(name), n, res) for name, n, res in dashboard.map_rows(rounds, pairs, CHART_MAPS)]
    c.maps_max = max((n for _m, n, _r in c.maps), default=1)
    counts = {}
    for r in rounds:
        who = _("Custom Game") if r.custom else app._role_name(r.role) or _("ohne Rolle")
        counts[who] = counts.get(who, 0) + 1
    c.roles = [(who, n, "") for who, n in sorted(counts.items(), key=lambda x: (-x[1], x[0]))]
    c.roles_max = max(counts.values())
    done = [(r, official.kills(m)) for r, m in pairs if r.role == "killer"]
    for r, k in sorted((x for x in done if x[1] is not None), key=lambda x: x[0].t)[-CHART_KILLS:]:
        when = time.strftime("%d.%m. %H:%M", time.localtime(r.t))
        who = killer_label(r.killer) if r.killer else _("Killer")
        c.kills.append((k, time.strftime("%d.%m.", time.localtime(r.t)),
                        _("{when} · {who} · {map}: {n} Kills", when=when, who=who, map=shown(r.map), n=k)))
    return c


def days(app, now: float) -> dict:
    """1.11.14 (user picked "Übersicht: freie Fläche nutzen"): rounds per day over the last DAYS days as one chart
    panel (trendchart format, drawn by qt_views.Chart) – {} while none of those days has a round."""
    j = app._joined()
    start = history.period_start("day", now)
    day0 = datetime.date.fromtimestamp(start) - datetime.timedelta(days=DAYS - 1)
    first = time.mktime(day0.timetuple())
    counts = [[0, 0, 0] for _i in range(DAYS)]               # all, killer, survivor
    for r in j.rounds:
        i = (datetime.date.fromtimestamp(r.t) - day0).days if r.t >= first else DAYS      # 1.57.174: by date (DST)
        if i < DAYS:                                           # FSC-0047: a day to come is not today
            counts[i][0] += 1
            counts[i][1] += r.role == "killer"
            counts[i][2] += r.role == "survivor"
    if not any(c[0] for c in counts):
        return {}
    bars = []
    for i, (n, k, s) in enumerate(counts):
        t = (day0 + datetime.timedelta(days=i)).timetuple()
        when = _(WEEKDAYS[t.tm_wday])[:2] + time.strftime(" %d.%m.", t)
        bars.append((n or None, time.strftime("%d.", t),
                     _("{when}: {n} Runden ({k} Killer, {s} Survivor)", when=when, n=n, k=k, s=s) if n else ""))
    top = max(c[0] for c in counts)
    step = next((s for s in (1, 2, 5, 10, 20, 25, 50, 100) if -(-top // s) <= 4), 100 * -(-top // 400))  # round
    peak = step * -(-top // step)                                                                    # grid lines
    # 1.17: both roles together – a neutral colour, not the killer blue
    return {"rounds": {"title": _("Runden pro Tag – letzte {n} Tage", n=DAYS), "bars": bars, "max": peak,
                       "ticks": [(v, str(v)) for v in range(0, peak + 1, step)],
                       "last": str(counts[-1][0]) if counts[-1][0] else "", "empty": ""}}


# 1.17.1: a row of "Letzte Runden" – click → statistics, ▶ → its recording (None: none or the file is gone);
# 1.50: ``map`` in the language of the user interface, ``label`` the stored English one
RoundRow = namedtuple("RoundRow", "map text t recording label", defaults=("",))


def last_rounds(app, n: int = LAST_ROUNDS) -> list:
    j = app._joined()
    find = getattr(app, "_recording_for", None)        # same start time = the round's recording (obsrec index)
    out = []
    for r in sorted(j.rounds, key=lambda r: r.t, reverse=True)[:n]:
        if r.custom:
            who = _("Custom Game")
        elif r.role == "killer" and r.killer:
            who = killer_label(r.killer)
        else:
            who = app._role_name(r.role)
        if r.farming and not r.custom:
            who = (who + " · " if who else "") + _("Farming")
        if r.match_only:
            who = (who + " · " if who else "") + _("nur Match-Daten")
        res = app._official_result(j.off.get(id(r)), r)      # FSC-0097: the same word as under „Letzte Runden“
        parts = [p for p in (who, res if res != "–" else "", fmt_duration(r.seconds)) if p]
        out.append(RoundRow(shown(r.map), " · ".join(parts), r.t, find(r.t) if find else None, r.map))
    return out


def overview_model(app, now: float, is_win: bool) -> Overview:
    o = Overview()
    m = app.catalog.maps.get(app.current[0]) if app.current else None
    label = m.shown_label(app.current[1]) if m else ""
    st = user_state(app._worker_status, problem=getattr(app, "_worker_problem", False),
                    auto_detect=bool(app.settings.get("auto_detect", True)),
                    game_found=app.game is not None, simulate=bool(app.simulate), has_map=app.overlay.has_map(),
                    map_label=label, visible_wanted=app.user_visible,
                    hidden_after_match=app.hidden_after_match or app.round_over,
                    menu_paused=app.menu_paused)
    o.status_kind, o.status_text = DOT_STYLE[st.kind], st.text
    if m:
        o.map_label = label
        o.map_line = " · ".join(t for t in (app.catalog.realm_display(m), getattr(app, "_detail", "")) if t)
    else:
        o.map_line = _("Erscheint automatisch, sobald im Match das Map-Banner kommt – oder von Hand über "
                       "„Map wählen“.")
    o.queue = app._queue_text(now)
    o.thumb_rev = getattr(app, "_thumb_rev", 0)
    o.facts = map_facts(app, now)
    o.headline = headline(app, label)
    minimal = scope.minimal(app.settings)
    o.scope, o.scope_note = scope.wanted(app.settings), app._scope_words() if hasattr(app, "_scope_words") else ""
    o.scope_waits = not hasattr(app, "_minimal") or app._minimal() != (o.scope == scope.MINIMAL)
    if not minimal:
        o.ops = ops(app, now, is_win)
    o.actions = actions(app)
    o.primary = primary_action(app, o.actions)
    o.switches = switches(app, is_win)
    u = app._unsure
    if u and u.get("shown"):
        o.note = _("Unsicher erkannt: {map} (gelesen „{name}“)", map=u["label"], name=u["name"])
    if app._unknown:
        o.unknown = _("Unbekannte Map gelesen: „{text}“", text=app._unknown[0])
    o.dark = bool(app.settings.get("dark_mode", True))
    o.log_alert = bool(getattr(app, "_log_alert", False))
    if minimal:                             # FSC-0081: no round is counted or joined for what is not shown
        _tour_card(app, o)
        return o
    j = app._joined()                       # today and the last rounds: again only when the files or the minute change
    cache = getattr(app, "_ov_cache", None)
    if cache is None or cache[0] is not j or cache[1] != int(now // 60):
        cache = app._ov_cache = (j, int(now // 60), today(app, now), last_rounds(app), week(app, now),
                                 days(app, now), charts(app, now))
    (o.today, o.today_note), o.rounds, (o.week, o.week_note), o.days = cache[2], cache[3], cache[4], cache[5]
    o.charts = cache[6]
    o.system, o.system_note = system(app, now, is_win)
    try:
        _cards(app, o, now, j)
    except Exception as e:                   # never the end of the start: the page without a card
        if repr(e) not in _cards_failed:
            _cards_failed.add(repr(e))
            log.exception("Übersicht: Karte")
    if o.hint is not None and o.hint.key == "match":      # the line at the top offers the same: one of the two at a time
        o.today = [f for f in o.today if f.action != "official_setup"]
    return o
