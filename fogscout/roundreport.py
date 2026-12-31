"""The round report (1.57.176): the course of one round as data for the statistics part "Rundenbericht" – pure, no Qt.

Drawn from what the program already keeps with a normal round (``history.Round.events`` = the survivor list's changes,
``Round.points`` = the score events counted top right); nothing new is read. The survivor list is read from pixels:
a missed look is a missing event, so the report shows what was recognised and never fills a gap.

``video_second`` finds a moment of the round in its recording: the events next to the video ("<file>.events.json") are
the same list in seconds of the file, so the two are laid over each other – pauses and a pre-roll included."""
from __future__ import annotations

import difflib
from dataclasses import dataclass, field

from .builds import _title
from .charts import CAT_NAMES, KILLER_CATS, SCORE_CAP, SURVIVOR_CATS
from .dashboard import Tile, _bp
from .i18n import N_, _
from .textnorm import fmt_duration

KIND_NAMES = {"hit": N_("Treffer"), "down": N_("am Boden"), "hook": N_("Haken"), "unhook": N_("abgehängt"),
              "gone": N_("tot/entkommen"), "chase": N_("Chase-Ende")}          # the words of the editor's moments
ROWS = 4
LEAD_S = 4.0               # a jump lands this long before the event – what led to it is seen
MIN_MATCH = 2              # so many events must agree before a place in the video is believed …
MATCH_SHARE = 0.6          # … and this share of the video's
OFFSET_SLACK_S = 1.5       # the offset may not grow between two events (a pause only makes it smaller)


@dataclass
class Course:
    seconds: float
    rows: list = field(default_factory=list)       # [(name, [(second, kind)], [(from, to)] on the hook)]
    points: list = field(default_factory=list)     # [(category name, [(second, points, the game's own word)])]


def has_course(r) -> bool:
    return bool(r is not None and (r.events or r.points))


def row_name(row: int, role: str) -> str:
    """DBD lists the own survivor first; a killer sees four others. 0 = no survivor (a chase timed by hotkey)."""
    if row == 0:
        return "–"
    return _("Du") if row == 1 and role == "survivor" else _("Survivor {n}", n=row)


def hooked(events) -> list:
    """The stretches one survivor hung, from its events [(second, kind)] in time order: from a hook (a second stage
    goes on) to the unhook or the death. Any other event in between, or none at all, means the unhook was missed –
    then the end is not known and no stretch is claimed (it ran over minutes, longer than anybody can hang)."""
    out, since = [], None
    for t, kind in events:
        if kind == "hook":
            since = t if since is None else since
        elif since is not None:
            if kind in ("unhook", "gone"):
                out.append((since, t))
            since = None
    return out


def course(r) -> Course | None:
    """The round's lanes; None when nothing was kept."""
    if not has_course(r):
        return None
    c = Course(max(float(r.seconds), 1.0))
    if r.events:
        for row in range(1, ROWS + 1):
            ev = [(t, k) for t, k, w in r.events if w == row]
            c.rows.append((row_name(row, r.role), ev, hooked(ev)))
        chases = [(t, k) for t, k, w in r.events if w == 0]
        if chases:
            c.rows.append((_("Chase-Uhr"), chases, []))
    found = {p[1] for p in r.points or ()}
    cats = {"killer": KILLER_CATS, "survivor": SURVIVOR_CATS}.get(r.role, KILLER_CATS + SURVIVOR_CATS)
    for cat in cats:
        if cat in found:
            c.points.append((_(CAT_NAMES[cat]), [(p[0], p[2], p[3]) for p in r.points if p[1] == cat]))
    return c


def lines(r) -> list:
    """The events as table rows [(second, what, who)], in time order."""
    return [(t, _(KIND_NAMES[k]), row_name(w, r.role)) for t, k, w in r.events or ()]


def video_lines(game, marks, role: str) -> list:
    """FSC-0124: what happened in a recording as [(second of the file, kind, what, who)], in time order: ``game`` from
    "<file>.events.json" [(second, kind, row)], ``marks`` the F8 moments (kind "mark", nobody's)."""
    out = [(float(t), k, _(KIND_NAMES[k]), row_name(row, role) if row else "") for t, k, row in game or () if k in KIND_NAMES]
    out += [(float(t), "mark", _("F8-Marke"), "") for t in marks or ()]
    return sorted(out, key=lambda x: x[0])


def facts(r, m=None) -> list:
    """FSC-0124: what is known of the round ``r`` and its official match ``m`` as [(what, value)] – only what is, no name of a
    player. Role, map and result are the caller's: it knows what the other pages say there."""
    out = []

    def add(what, value):
        if value:
            out.append((what, value))
    names = lambda items: " · ".join(_title(x[1]) for x in items if len(x) > 1 and x[1])       # noqa: E731
    if r is not None:
        add(_("Wartezeit"), fmt_duration(r.wait) if r.wait is not None else "")
    if m is not None:
        add(_("Bloodpoints"), _bp(m.bp) if m.bp > 0 else "")
    if r is not None and r.score:
        add(_("Punkte"), " · ".join(f"{_(CAT_NAMES[c])} {'MAX' if n >= SCORE_CAP else f'{n / 1000:.1f}k'}"
                                    for c, n in ((c, r.score[c]) for c in CAT_NAMES if c in r.score)))
    if m is not None:
        add(_("Perks"), names(m.perks))
        add(_("Item"), names([m.power]) if m.role == "survivor" else "")
        add(_("Add-ons"), names(m.addons))
        add(_("Opfergabe"), names([m.offering]))
    if r is not None and r.sys:
        add(_("Systemwerte"), " · ".join(f"{name} {r.sys[key]:.0f}{unit}" for key, name, unit in (
            ("fps", "FPS", ""), ("gpu_temp", "GPU", " °C"), ("cpu_temp", "CPU", " °C")) if key in r.sys))
    return out


def tiles(r) -> list:
    """First hit / down / hook and how many of each – of what was recognised; none without events."""
    if not r.events:
        return []
    out = []
    for kind, title in (("hit", N_("Erster Treffer")), ("down", N_("Erster Down")), ("hook", N_("Erster Haken"))):
        times = [t for t, k, _w in r.events if k == kind]
        out.append(Tile(_(title), fmt_duration(times[0]) if times else "–", _("{n} erkannt", n=len(times))))
    return out


def anchors(events, game) -> list:
    """[(second of the round, second of the file)] of the events both lists have; [] when they do not fit together
    (another round's file, too few events)."""
    if not events or not game:
        return []
    a, b = [(k, w) for _t, k, w in events], [(k, w) for _t, k, w in game]
    out = []
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        out += [(float(events[i + x][0]), float(game[j + x][0])) for x in range(n)]
    if len(out) < MIN_MATCH or len(out) < MATCH_SHARE * len(b):
        return []
    offs = [v - t for t, v in out]
    if any(y > x + OFFSET_SLACK_S for x, y in zip(offs, offs[1:])):
        return []
    return out


def video_second(t: float, events, game, lead: float = LEAD_S) -> float | None:
    """Where second ``t`` of the round is in its recording, ``lead`` seconds earlier; None when it is not known."""
    pairs = anchors(events, game)
    if not pairs:
        return None
    at = next((p for p in reversed(pairs) if p[0] <= t), pairs[0])
    return max(0.0, t + at[1] - at[0] - lead)
