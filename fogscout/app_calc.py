"""Mixin of the page "Rechner" (1.51, Saru: "einen Art Rechner bei dem ich verschiedene Perks kombinieren kann … für
beide Seiten … Diminishing returns … für mehrere Leute die Builds angeben"; 1.52: "für alle Elemente von Diminishing
Returns … Haste, Repair, Vault", only as many builds as Survivors, every modifier listed, the best next perk, two
builds side by side): up to four Survivor builds and one Killer build for one area at a time – the arithmetic is
gencalc.py, the numbers perkdata.json. Everything stays on this PC; the builds are kept in the setting ``calc``.
FSC-0115 (draft "B"): the areas as buttons, a card per build with its places, and the shelf – every perk of the game with
what it changes for the place picked (drawn by qt_boards from ``_calc_view``); builds saved by name (``calc_builds``).
FSC-0125 (draft "A"): the areas stand at the shelf with how many perks act there, a sentence beside the number, proposals with
their conditions (calcadvice.py, counted in a thread), the rest opens below the page on a click."""
from __future__ import annotations

import logging
import os
import threading
import time
from dataclasses import replace

from . import calcadvice, gencalc, official, perkicons, perkinfo, shuffle
from . import uimodel as ui
from .i18n import CODES, N_, _, current
from .lobby import killer_label, killer_label_en, resolve_killer
from .textnorm import fold_any

log = logging.getLogger(__name__)
NONE = "—"
SLOTS = 4                                     # perks per build
ADDON_SLOTS = 2                               # add-ons of an item or of the Killer's power
EXAMPLE_SURVIVOR = ("Prove Thyself",)          # 1.57.95: "Beispiel laden"
EXAMPLE_KILLER = ("Corrupt Intervention",)
TIP_ROWS = 6                                  # 1.57.95: proposals of "Bester nächster Perk" with a button each
GREAT_CHOICES = (0, 25, 50, 75, 100)          # % of Skill Checks hit Great
MISS_CHOICES = (0, 5, 10, 20)                 # % missed
KICK_CHOICES = (0, 1, 2, 3, 4)
KICK_AT_CHOICES = (25, 50, 75, 90)            # % progress when the Killer comes
AWAY_CHOICES = (0, 10, 20, 30, 45, 60)        # s the Survivors stay away after a kick
WALK_CHOICES = (0, 5, 10, 20)                 # s between two Generators
STACK_CHOICES = (100, 50, 0)                  # % of a Survivor perk's Tokens that count (0 = one Token)
COUNT_CHOICES = tuple(range(0, 14))
LEVERS = 3                                    # FSC-0125: assumptions beside the shelf: those that change the result most
PERCENT_OPTS = ("great", "miss", "kick_at")   # … chosen in %, counted as a share
ADVICE_WAIT_S = 0.12                          # several changes in a row: only the last one is counted
ADVICE_KEPT = 16                              # answers kept: back and forth between two builds counts nothing anew
OPT_NAMES = {"n": N_("Survivor im Team"), "great": N_("Great Checks"), "miss": N_("Verfehlt"), "kicks": N_("Kicks je Generator"),
             "kick_at": N_("Killer kommt bei"), "away": N_("Weg nach Kick"), "walk": N_("Laufweg")}
REPAIR_OPTS = ("great", "miss", "kicks", "kick_at", "away", "walk")       # asked only for Generators
CALC_DEFAULTS = {"area": gencalc.REPAIR, "n": 4, "survivors": [[[], ""] for _i in range(gencalc.MAX_SURVIVORS)],
                 "killer": [], "counts": {}, "killer_name": "", "killer_addons": [], "great": 50, "miss": 0, "kicks": 1, "kick_at": 50, "away": 20, "walk": 0,
                 "stacks": 100, "diminishing": True, "compare": None, "metric": {}}

AREAS = {
    "repair": N_("Reparieren (Generatoren)"),
    "heal": N_("Heilen und Erholen"),
    "move": N_("Bewegung (Haste, Hindered)"),
    "vault": N_("Vaults (Fenster, Paletten)"),
    "objects": N_("Totems, Truhen, Tore"),
    "hook": N_("Haken (Befreien, Sabotieren)"),
    "k_move": N_("Killer: Bewegung"),
    "k_action": N_("Killer: Aktionen"),
    "k_attack": N_("Killer: Erholung nach Angriffen"),
}
SHORT_AREAS = {                               # FSC-0115: the areas as buttons (their full names are the tooltips)
    "repair": N_("Reparieren"), "heal": N_("Heilen"), "move": N_("Bewegung"), "vault": N_("Vaults"),
    "objects": N_("Totems, Tore"), "hook": N_("Am Haken"), "k_move": N_("Killer: Bewegung"), "k_action": N_("Aktionen"),
    "k_attack": N_("Angriffe"),
}
GREAT_KINDS = ("great_scale", "check_chance", "team_check_chance", "others_check_bonus")   # their worth hangs on the hits
METRICS = {                                   # what the big number is, Generators
    "all": N_("Fünf Generatoren, alle zusammen"), "split": N_("Fünf Generatoren, jeder allein"),
    "one": N_("Ein Generator, alle zusammen"),
}
GENERATORS = "ABCD"                         # the Generators of a team that shares out (the Survivors have the numbers)
NO_NUMBER = {"zero": "±0", "area": N_("wirkt hier nicht"), "open": N_("nicht berechnet"), "none": N_("kein Einfluss"),
             "plain": N_("nicht berechnet")}
STEP_NAMES = {"base": N_("Keine Perks"), "perks": N_("Survivor-Perks"), "tools": N_("Items und Add-ons"),
              "kick": N_("Kicks des Killers"), "power": N_("Add-ons des Killers"), "total": N_("Dein Ergebnis")}
ROWS = {
    "heal_other": N_("Andere heilen"), "heal_dying": N_("Sterbende aufheben"),
    "heal_self": N_("Sich selbst heilen (Med-Kit)"), "recover": N_("Erholen am Boden (bis 95 %)"),
    "run": N_("Rennen"), "walk": N_("Gehen"), "crouch": N_("Ducken"), "crawl": N_("Kriechen"),
    "window_fast": N_("Fenster, schnell"), "window_medium": N_("Fenster, mittel"),
    "window_slow": N_("Fenster, langsam"), "pallet_fast": N_("Palette, schnell"),
    "pallet_slow": N_("Palette, langsam"),
    "cleanse": N_("Totem reinigen"), "bless": N_("Totem segnen"), "bless_hex": N_("Hex-Totem segnen"),
    "chest": N_("Truhe öffnen"), "gate": N_("Ausgangstor öffnen"),
    "unhook": N_("Befreien"), "sabotage": N_("Haken sabotieren"),
    "k460": N_("Killer mit 4,6 m/s"), "k440": N_("Killer mit 4,4 m/s"), "k385": N_("Killer mit 3,85 m/s"),
    "carry": N_("Tragen"), "kbase": N_("Grundgeschwindigkeit"),
    "kvault": N_("Fenster-Vault"), "break": N_("Palette oder Wand zerstören"),
    "damage": N_("Generator beschädigen"), "locker": N_("Spind durchsuchen"),
    "pickup": N_("Aufheben und Ablegen"), "hooking": N_("Aufhängen"),
    "hit": N_("Nach einem Treffer"), "miss": N_("Nach einem Fehlschlag"),
}
# when a modifier holds (perkdata.json "when") – the calculator counts every condition as met
WHEN = {
    "injured": N_("verletzt"), "healthy": N_("gesund"), "gates": N_("Tore mit Strom"),
    "boon": N_("im Boon-Bereich"), "hex": N_("solange das Hex-Totem steht"), "trigger": N_("nach Auslösung"),
    "near": N_("in Reichweite"), "unhook": N_("nach einer Befreiung"), "obsession": N_("mit der Obsession"),
    "terror": N_("im Terrorradius"), "tokens": N_("{n} Tokens"),
    "hurt": N_("{n} verletzt, sterbend oder am Haken"), "hooks": N_("{n} Hakenstufen"),
    "alive": N_("{n} Survivor am Leben"),
}


# what "Anzahl" means for a Killer perk (perkdata.json has the same in English, as documentation)
COUNT_MEANS = {
    "Thanatophobia": N_("verletzte, sterbende oder aufgehängte Survivor"),
    "Dying Light / Cull the Weak": N_("Tokens (Haken an anderen als der Obsession)"),
    "Hex: Pentimento": N_("neu entzündete Totems"),
    "Distressing": N_("1 = die Survivor sind im Terrorradius"),
    "Scourge Hook: Weeping Wounds": N_("1 = die Survivor leiden nach dem Heilen unter dem Effekt"),
    "Pop Goes the Weasel": N_("Kicks mit aktivem Perk (20 % statt 5 %)"),
    "Scourge Hook: Pain Resonance": N_("Haken, die diesen Generator treffen"),
    "Surge": N_("Downs per Basisangriff in 32 m um diesen Generator"),
    "Eruption": N_("Downs, während dieser Generator markiert ist"),
    "Turn Back the Clock": N_("Einsätze auf diesen Generator"),
    "Undone": N_("Tokens beim ersten Kick"),
    "Deadlock / No Holds Barred": N_("so oft wird dieser Generator blockiert"),
    "Dead Man's Switch": N_("so oft wird dieser Generator blockiert"),
    "Grim Embrace": N_("erste Haken (1–3)"),
    "Corrupt Intervention": N_("1 = dieser Generator ist am Start blockiert"),
}
# FSC-0125: when a perk acts on a Generator (perkdata.json says it in English, as documentation); the others of the Killer count
# something (COUNT_MEANS)
WITH_OTHERS = N_("nur mit weiteren Survivorn am selben Generator")
PLAYED = N_("nach der Performance, solange sie wirkt")
KICKED = N_("nach einem Kick")
REPAIR_WHEN = {
    "Prove Thyself": WITH_OTHERS, "Teamwork: Full Circuit": WITH_OTHERS, "Teamwork: Soft-Spoken": WITH_OTHERS,
    "Resilience": WHEN["injured"], "Deadline": WHEN["injured"],
    "Déjà Vu": N_("an den drei Generatoren, die am nächsten beieinander stehen"),
    "Overzealous (Dull Totem)": N_("nach einem gereinigten oder gesegneten Totem, bis zur nächsten Verletzung"),
    "Overzealous (Hex Totem)": N_("nach einem gereinigten oder gesegneten Hex-Totem, bis zur nächsten Verletzung"),
    "Friendly Competition": N_("{s} s lang nach einem gemeinsam fertigen Generator"),
    "Boon: Steadfast": WHEN["boon"], "Hyperfocus": N_("nur mit Great Skill Checks in Folge"),
    "Invocation: Weaving Spiders": N_("nach der Invocation im Keller"),
    "Specialist": N_("mit allen Tokens aus Truhen"), "Fast Track": N_("mit allen Tokens aus Befreiungen"),
    "Technician": N_("nur bei verfehlten Skill Checks"),
    "One-Two-Three-Four!": PLAYED, "Bardic Inspiration": N_("nach der Performance, nur bei den anderen"),
    "Overcharge": KICKED, "Call of Brine": KICKED, "Hex: Ruin": WHEN["hex"], "Unnerving Presence": WHEN["terror"],
    "Hex: Huntress Lullaby": WHEN["hex"],
}
PARTLY = {0.5: "½", 0.25: "¼", 0.125: "⅛"}    # what of a perk counts after diminishing returns, on its place
FIGURES = 4                                   # numbers beside the large one, at most – and every name they can have
FIGURE_NAMES = (N_("ohne Killer"), N_("der Killer kostet"), N_("fünf, alle zusammen"), N_("ein Generator, alle"), N_("fünf, jeder allein"),
                N_("fünf, wie aufgeteilt"), N_("ein Generator, allein"),
                N_("Grundwert"), N_("Tempo"))
TOKENS = N_("Tokens des Perks")               # every other Killer perk that counts Tokens (perkdata.json "max_n")


# what a perk does, in the program's words (the numbers come from perkdata.json) – by the entry's "kind"
EFFECTS = {
    "self": N_("+{p} % Tempo"),
    "self_with_others": N_("+{p} % Tempo, wenn mindestens ein weiterer Survivor mitrepariert"),
    "team_per_other": N_("+{p} % Tempo je weiterem Survivor am Generator (höchstens {max} %), für alle dort"),
    "team": N_("+{p} % Tempo für alle am Generator; er regressiert halb so schnell"),
    "team_timed": N_("+{p} % Tempo für alle, {s} s lang nach einem gemeinsam fertigen Generator"),
    "great_scale": N_("jeder Great Skill Check in Folge bringt {p} % mehr Bonus (bis {n} Tokens)"),
    "requirement_all": N_("jeder Generator braucht {v} Ladungen weniger"),
    "requirement_once": N_("ein Generator braucht {v} Ladungen weniger"),
    "slow": N_("−{p} % Tempo je Anzahl (höchstens {max} %)"),
    "slow_first": N_("−{first} % Tempo beim ersten, −{p} % je weiterem (höchstens {max} %)"),
    "kick_loss": N_("ein Kick nimmt {total} % statt {base} %"),
    "overcharge": N_("ein Kick nimmt {p} % mehr; die Regression steigt in {s} s von {a} % auf {b} %"),
    "regress_mult": N_("Regression mit {p} % für {s} s nach dem Kick"),
    "ruin": N_("Regression mit {p} %, solange niemand repariert"),
    "instant": N_("nimmt dem Generator sofort {p} %"),
    "undone": N_("der erste Kick nimmt {p} % mehr je Token und blockiert {s} s je Token"),
    "block": N_("blockiert den Generator {s} s"),
    # 1.55.2: Skill Checks (the odds as percentage points of the chance per second, see gencalc)
    "check_chance": N_("Skill Checks kommen öfter: +{p} Prozentpunkte Chance je Sekunde"),
    "team_check_chance": N_("Skill Checks kommen für alle am Generator öfter: +{p} Prozentpunkte Chance je Sekunde"),
    "enemy_check_chance": N_("Skill Checks der Survivor kommen öfter: +{p} Prozentpunkte Chance je Sekunde"),
    "check_fail": N_("ein verfehlter Skill Check kostet {p} % Fortschritt mehr"),
    "enemy_check_fail": N_("ein verfehlter Skill Check kostet die Survivor {p} % Fortschritt mehr"),      # 1.56.5
    "others_check_bonus": N_("jeder erfolgreiche Skill Check der anderen bringt im Mittel +{p} % Fortschritt (W20)"),
}
FAIL_LESS = N_("ein verfehlter Skill Check kostet {p} % weniger Fortschritt")     # Deadline ("fail_mult")
PER_TOKEN_CHANCE = N_("+{p} Prozentpunkte Skill-Check-Chance je Token")           # 1.55.2: Hyperfocus


def _pct(v) -> str:
    return f"{v * 100:g}"


def effect_text(entry: dict, mech: dict | None = None) -> str:
    """One line on what the perk ``entry`` (of perkdata.json) does in the calculation."""
    kind = entry.get("kind", "")
    text = EFFECTS.get(kind)
    if not text:
        return ""
    base = (mech or {}).get("kick_loss", 0.05)
    args = {"p": _pct(entry.get("value", entry.get("per", 0))), "max": _pct(entry.get("max", 0)),
            "s": f"{entry.get('seconds', entry.get('block', 0)):g}", "n": entry.get("tokens", 0),
            "v": f"{entry.get('value', 0):g}", "first": _pct(entry.get("first", 0)),
            "total": _pct(base + entry.get("value", 0)), "base": _pct(base),
            "a": _pct(entry.get("from", 0)), "b": _pct(entry.get("to", 0))}
    if kind in ("regress_mult", "ruin"):
        args["p"] = _pct(entry.get("value", 1))
    if kind == "slow" and entry.get("full_at"):
        return _(text, **args) + " · " + _("{p} % bei {n}", p=_pct(entry["full"]), n=entry["full_at"])
    if entry.get("chance_per_token"):
        return _(text, **args) + " · " + _(PER_TOKEN_CHANCE, p=_pct(entry["chance_per_token"]))
    if "fail_mult" in entry:
        return _(text, **args) + " · " + _(FAIL_LESS, p=_pct(1 - entry["fail_mult"]))
    return _(text, **args)


def addon_text(entry: dict, data) -> str:
    """One line on what a toolbox add-on does to a Generator ("" = nothing there)."""
    if entry.get("repair"):
        return _("+{p} % Tempo mit dem Werkzeugkasten (Add-on: zählt voll)", p=_pct(entry["repair"]))
    if entry.get("charges"):
        return _("+{n} Ladungen im Werkzeugkasten", n=f"{entry['charges']:g}")
    if entry.get("part"):
        return _(EFFECTS["requirement_once"], v=f"{data.addons['Brand New Part']['value']:g}")
    if entry.get("no_checks"):
        return _("keine regulären Skill Checks, solange der Werkzeugkasten läuft")
    return ""


def _secs(v) -> str:
    return _("{n} s", n=v)


def _stack_label(v) -> str:
    return _("alle") if v >= 100 else _("die Hälfte") if v > 0 else _("eine")


def when_text(part) -> str:
    """The condition of a modifier in words: "verletzt · 12 s lang"."""
    bits = []
    if part.when in WHEN and (part.when != "tokens" or part.stacks):
        bits.append(_(WHEN[part.when], n=part.stacks))
    if part.seconds:
        bits.append(_("{s} s lang", s=f"{part.seconds:g}"))
    return " · ".join(bits)


def condition_text(d, name: str, area: str, row: str = "", count: int = 0) -> str:
    """What must hold for the perk to act there: "verletzt", "nach Auslösung · 3 s lang"; "" = always. ``count``: how many the
    calculator puts in for a Killer perk that counts something."""
    bits = []
    for code, most, seconds in calcadvice.condition(d, name, area, row):
        if area == gencalc.REPAIR:
            if code in REPAIR_WHEN:
                bits.append(_(REPAIR_WHEN[code], s=f"{d.survivor.get(code, {}).get('seconds', 0):g}"))
            elif COUNT_MEANS.get(code):
                bits.append(_("gerechnet mit {n} ({what})", n=count, what=_(COUNT_MEANS[code])))
            continue
        n = min(count, most) if count else most
        words = [_(WHEN[code], n=n)] if code in WHEN and (n or "{n}" not in WHEN[code]) else []
        bits.append(", ".join(words + ([_("{s} s lang", s=f"{seconds:g}")] if seconds else [])))
    return " · ".join(dict.fromkeys(b for b in bits if b))


def signed_pct(v: float) -> str:
    """+50 % / −20 % (a typographic minus, no trailing zeros)."""
    return ("+" if v >= 0 else "−") + f"{abs(v) * 100:.3g} %"


def check_text(base: float, now: float) -> str:
    """A Skill Check value of one Survivor (odds per second, a share of the Generator): "8 %", or "8 % → 28 %"
    when the perks change it (three significant digits: Hyperfocus gives an expected value)."""
    one = f"{base * 100:.3g} %"
    return one if abs(now - base) < 1e-9 else f"{one} → {now * 100:.3g} %"


CHECK_LINES = (          # 1.56.4: shown only when a chosen perk changes the value for someone
    ("fail", N_("Ein verfehlter Skill Check kostet (Anteil am Generator): {odds}")),
    ("great", N_("Ein Great Skill Check bringt (Anteil am Generator, im Mittel): {odds}")),
    ("extra", N_("Jeder erfolgreiche Skill Check bringt zusätzlich (Anteil am Generator, im Mittel): {odds}")))


def value_text(kind: str, v) -> str:
    if v is None:
        return "–"
    return f"{v:.2f} m/s" if kind == "speed" else f"{v:.2f} s"


def delta_text(kind: str, now, old) -> str:
    """Now against Build A: "−1.20 s" (for times less is faster), "=" when the same."""
    if now is None or old is None:
        return "–"
    d = now - old
    if abs(d) < 0.005:
        return "="
    unit = " m/s" if kind == "speed" else " s"
    return ("+" if d > 0 else "−") + f"{abs(d):.2f}" + unit


def effect_value(kind: str, delta: float) -> str:
    """What one thing changes, short: "−36 s", "−8.1 s", "+3:20" on Generators, "−1.20 s", "+0.20 m/s" or "+40 %" (a row without
    a base value) elsewhere. ``kind``: "gen", "time", "speed", "factor"."""
    sign, v = "+" if delta >= 0 else "−", abs(delta)
    if kind == "factor":
        return signed_pct(delta)
    if kind != "gen":
        return ("< 0.01" if 0 < v < 0.005 else f"{sign}{v:.2f}") + (" m/s" if kind == "speed" else " s")
    if 0 < v < 0.05:                     # the user saw "Saves 0.0 s": it is something, only less than is shown
        return "< 0.1 s"
    return sign + (gencalc.fmt(v) if v >= 59.5 else f"{v:.0f} s" if v >= 9.95 else f"{v:.1f} s")


def unsigned(kind: str, delta: float) -> str:
    """effect_value in a sentence that says itself whether it saves or costs."""
    return effect_value(kind, delta).lstrip("+−")


class Tip(str):
    """What is said when one points at a thing, as plain words; ``card``: the same in parts, as qt_calc.TipCard draws it."""
    card = None


def _time_delta(now, old) -> str:
    if now is None or old is None:
        return "–"
    d = int(round(now)) - int(round(old))
    return "=" if d == 0 else ("+" if d > 0 else "−") + gencalc.fmt(abs(d))


class CalcTab:
    """The page "Rechner" (AutoPage from this tab's structure)."""

    def _calc_data(self):
        data = self.__dict__.get("_calc_loaded")
        if data is None:
            data = self._calc_loaded = gencalc.load()
        return data

    def _calc_state(self) -> dict:
        saved = self.settings.get("calc") if isinstance(self.settings.get("calc"), dict) else {}
        st = {**CALC_DEFAULTS, **saved}
        if st["area"] not in self._calc_data().areas:
            st["area"] = gencalc.REPAIR
        return st

    def _calc_icons(self):
        icons = self.__dict__.get("_calc_icon_index")
        if icons is None:
            icons = self._calc_icon_index = perkicons.Index(perkicons.folders(self.data_dir))
        return icons

    def _calc_choice(self, parent, var, values, width=10):
        """A choice of the assumptions: a new value reckons everything anew."""
        c = ui.Combobox(parent, textvariable=var, values=values, state="readonly", width=width)
        c.bind("<<ComboboxSelected>>", lambda e: self._calc_changed())
        return c

    # ---- 1.57.120: shuffle (shuffle.py) – only shows a result, nothing is chosen in the game
    def _shuffle_box(self, parent):
        box = ui.LabelFrame(parent, text=_("Würfeln"), padding=8)
        box.pack(fill="x", pady=(8, 0))
        row = ui.Frame(box)
        row.pack(fill="x")
        ui.Button(row, text=_("Killer würfeln"), command=self.shuffle_killer).pack(side="left")
        ui.Button(row, text=_("Killer-Perks würfeln"), command=lambda: self.shuffle_perks("K")).pack(
            side="left", padx=(8, 0))
        ui.Button(row, text=_("Survivor-Perks würfeln"), command=lambda: self.shuffle_perks("S")).pack(
            side="left", padx=(8, 0))
        self.shuffle_var = ui.StringVar(value=_("Noch nichts gewürfelt."))
        ui.Label(box, textvariable=self.shuffle_var, wraplength=640).pack(anchor="w", pady=(6, 0))
        self.shuffle_left_var = ui.StringVar(value=self._shuffle_left_text())
        ui.Label(box, textvariable=self.shuffle_left_var, style="Dim.TLabel", wraplength=640).pack(anchor="w")
        return box

    def _shuffle_left_text(self) -> str:
        pool = shuffle.killers()
        used = [k for k in self.settings.get("shuffle_used") or [] if k in pool]
        return _("Killer-Runde: noch {n} von {total} – jeder kommt einmal dran, dann beginnt sie neu.",
                 n=len(pool) - len(used), total=len(pool))

    def shuffle_killer(self) -> None:
        """A random Killer that did not have its turn yet in this round of the roulette (settings shuffle_used)."""
        pick, used = shuffle.draw_killer(shuffle.killers(), self.settings.get("shuffle_used") or [])
        if pick is None:
            return
        self.settings.set("shuffle_used", used)
        text = _("Killer: {name}", name=killer_label(pick))
        self._shuffle_show(text)

    def shuffle_perks(self, side: str) -> None:
        """Four random perks of the side ("K" / "S")."""
        picks = shuffle.draw_perks(side)
        if not picks:
            return
        who = _("Killer-Perks") if side == "K" else _("Survivor-Perks")
        self._shuffle_show(f"{who}: " + " · ".join(picks))

    def _shuffle_show(self, text: str) -> None:
        if hasattr(self, "shuffle_var"):
            self.shuffle_var.set(text)
            self.shuffle_left_var.set(self._shuffle_left_text())
        self._log(_("Gewürfelt – {text}", text=text), "System")

    def _tab_calc(self):
        """FSC-0115 (draft "B"): the areas as buttons, the answer, a card per build with its places, and the shelf – every
        perk of the game with what it would change, for the place picked. What is chosen lives in the variables; the cards
        are drawn by qt_boards from ``_calc_view``."""
        outer, f = self._scroll_tab()
        d, st = self._calc_data(), self._calc_state()
        self._calc_place, self._calc_pick, self._calc_subject, self._calc_only = (0, "perk", 0), "", 0, False
        self._calc_surv_place = self._calc_place             # the Survivor's place picked last
        self._calc_clip = None                              # what was copied: (kind, "K" / "S", name) or ("build", its name, values)
        self._calc_puts = 0                                 # how often something was put in: the shelf's search is over then
        self._calc_rev, self._calc_seen, self._calc_store_open, self._calc_loadout_key = 0, None, False, None
        self._calc_open, self._calc_gained, self._calc_undo, self._calc_openers = "", [], None, {}
        self._calc_advice, self._calc_advice_key, self._calc_advice_job, self._calc_advices = None, "", 0, {}
        self._calc_metrics = {k: v for k, v in st["metric"].items() if isinstance(k, str) and isinstance(v, str)} \
            if isinstance(st["metric"], dict) else {}
        self.calc_area_ids = [a for a in d.areas if a in AREAS]
        self.calc_area_var = ui.StringVar(value=_(AREAS[st["area"]]))

        self.calc_head = head = ui.Frame(f)
        head.pack(fill="x")
        head._dbdms_titlerow = True                          # beside the page's title where both fit
        self.calc_store_btn = b = ui.Button(head, text=_("Meine Builds"), command=self._calc_store_flip)
        ui.pressed(b, lambda: self._calc_store_open).pack(side="left")
        self.calc_loadout_btn = ui.Button(head, text=_("Letztes Loadout übernehmen"), command=self._calc_loadout_use)
        if os.path.isfile(self._official_path()):            # known now: a button that goes after the first look moves the page
            self.calc_loadout_btn.pack(side="left", padx=(8, 0), before=self.calc_store_btn)
        ui.Button(head, text=_("Build speichern"), command=self._calc_store_save).pack(side="left", padx=(8, 0))
        ui.Button(head, text=_("Rechner zurücksetzen"), command=self._calc_clear).pack(side="left", padx=(8, 0))
        self._calc_store_box(f)
        self._calc_answer_box(f)

        desk = ui.Frame(f)
        desk.pack(fill="x", pady=(8, 0))
        cards = {"builds": self._calc_painted(desk, "builds", self._calc_place_act),
                 "shelf": self._calc_painted(desk, "shelf", self._calc_shelf_act),
                 "advice": self._calc_painted(desk, "advice", self._calc_advice_act), "detail": self._calc_detail_box(desk),
                 "gains": self._calc_painted(desk, "gains", self._calc_place_act)}
        self.calc_builds, self.calc_shelf = cards["builds"], cards["shelf"]      # the introduction points at them (tour)
        self._calc_choices(st)
        cards.update(levers=self._calc_levers_box(desk), more=self._calc_more_box(desk))
        self._calc_folds = {"assume": self._calc_assume_box(desk, st), "times": self._calc_times_box(desk),
                            "parts": self._calc_parts_box(desk), "effects": self._calc_effects_box(desk),
                            "tips": self._calc_tips_box(desk), "shuffle": self._shuffle_box(desk), "sources": self._calc_sources_box(desk)}
        for name in self._calc_openers:
            self._calc_folds[name]._dbdms_opens = True
        cards.update(self._calc_folds)
        self._calc_folds_place()
        ui.board(desk, "desk", names={str(w): name for name, w in cards.items()}, folds=tuple(self._calc_folds), openers=self._calc_openers)
        self._calc_tidy()
        self._calc_render()
        return outer

    def _calc_answer_box(self, parent):
        """The number with its name, the sentence beside it, the figures at its right; below them how it comes about."""
        rf = ui.Frame(parent)
        rf.pack(fill="x", pady=(8, 0))
        self.calc_answer = box = ui.Frame(rf)
        box.pack(fill="x")
        self.calc_metric_var = ui.StringVar(value="")
        self.calc_metric_box = c = ui.Combobox(box, textvariable=self.calc_metric_var, values=[], state="readonly", width=30)
        c._dbdms_name = _("Was die grosse Zahl zeigt")
        c.bind("<<ComboboxSelected>>", lambda e: self._calc_metric_picked())
        c.pack(anchor="w")
        self._calc_painted(box, "result")
        self._calc_painted(box, "says")
        self._calc_painted(box, "figures")
        row = ui.Frame(box)
        row.pack(fill="x")
        self.calc_steps_btn = ui.Button(row, text=_("So kommt die Zeit zustande"), command=self._calc_steps_flip)
        self.calc_steps_btn.pack(side="left")
        ui.Button(row, text=_("Vergleich merken"), command=self._calc_keep).pack(side="left", padx=(8, 0))
        self.calc_drop_btn = ui.Button(row, text=_("Vergleich beenden"), command=self._calc_drop)     # there with a Build A only
        self.calc_drop_btn.pack(side="left", padx=(8, 0))
        ui.board(box, "answer")
        self.calc_steps = self._calc_painted(rf, "steps")
        self.calc_steps_note = ui.Label(rf, style="Dim.TLabel", wraplength=640, text=_(
            "Die Balken zählen der Reihe nach. „Was bringt am meisten?“ zeigt dagegen, was ohne das Teil allein anders wäre – "
            "darum können sich die Zahlen unterscheiden."))
        self.calc_steps_note.pack(anchor="w")
        ui.board(rf, "panel")

    def _calc_levers_box(self, parent):
        """FSC-0125: the assumptions that change this result most, each with what its next value would do; all of them open
        below. The choices are the same ones as there (``calc_opts``)."""
        self.calc_levers = box = ui.LabelFrame(parent, text=_("Annahmen"), padding=8)
        box.pack(fill="x", pady=(8, 0))
        row = ui.Frame(box)
        row.pack(fill="x")
        self.calc_lever_rows, self._calc_lever_keys, self._calc_lever_last = [], [], ""
        for k in range(LEVERS):
            r = ui.Frame(row)
            r.pack(side="left")
            name, value, hint = ui.StringVar(value=""), ui.StringVar(value=""), ui.StringVar(value="")
            ui.Label(r, textvariable=name).pack(anchor="w")
            c = ui.Combobox(r, textvariable=value, values=[], state="readonly", width=8)
            c.bind("<<ComboboxSelected>>", lambda e, k=k: self._calc_lever_set(k))
            c.pack(anchor="w")
            ui.Label(r, textvariable=hint, style="Dim.TLabel").pack(anchor="w")
            self.calc_lever_rows.append((r, name, c, value, hint))
        self._calc_open_button(row, "assume", _("Alle Annahmen")).pack(side="right")
        ui.board(row, "levers")
        return box

    def _calc_open_button(self, parent, name: str, text: str):
        """A button that opens one of the cards below the page (one at a time) and closes it again."""
        b = ui.Button(parent, text=text, command=lambda: self._calc_open_card(name))
        self._calc_openers[name] = str(b)
        return ui.pressed(b, lambda: self._calc_open == name)

    def _calc_more_box(self, parent):
        """What one looks up now and then: a button each, the card opens below."""
        row = ui.Frame(parent)
        row.pack(fill="x", pady=(8, 0))
        for name, text in (("times", _("Alle Ergebnisse")), ("parts", _("Aufschlüsselung")), ("effects", _("Was die Perks tun")),
                           ("tips", _("Bester nächster Perk")), ("shuffle", _("Würfeln")), ("sources", _("Quellen und Regeln"))):
            b = self._calc_open_button(row, name, text)
            b.pack(side="left", padx=(0, 8))
            if name == "effects":
                self.calc_effects_btn = b
                del self._calc_openers[name]                 # greyed in most areas: nothing the search may lead to
        return row

    def _calc_open_card(self, name: str):
        self._calc_open = "" if self._calc_open == name else name
        if self._calc_open == "tips":
            self._calc_tips_show()
        self._calc_folds_place()

    def _calc_folds_place(self):
        for name, w in self._calc_folds.items():
            if name == self._calc_open and not w.winfo_manager():
                w.pack(fill="x", pady=(8, 0))
            elif name != self._calc_open and w.winfo_manager():
                w.pack_forget()

    def _calc_sources_box(self, parent):
        box = ui.LabelFrame(parent, text=_("Quellen und Regeln"), padding=8)
        box.pack(fill="x", pady=(8, 0))
        self.calc_area_var_hint = ui.StringVar(value="")
        self.calc_plain_var = ui.StringVar(value="")         # 1.54: chosen things that change nothing computed
        self.calc_source_var = ui.StringVar(value="")
        for text in ({"textvariable": self.calc_area_var_hint}, {"textvariable": self.calc_plain_var},
                     {"text": _("Bedingte Perks zählen als aktiv (z. B. Resilience = verletzt, Hope = Tore mit Strom); die "
                                "Bedingung steht in der Aufschlüsselung. Ein Werkzeugkasten wirkt beim Reparieren und "
                                "Sabotieren, ein Med-Kit beim Heilen; Add-ons zählen voll (keine Diminishing Returns).")},
                     {"text": _("Add-ons: alle des gewählten Killers. Berechnet werden die mit Haste, Hindered, Mangled oder "
                                "Aktionstempo; die Kraft selbst zählt nur dort mit, wo ein gewähltes Add-on sie verstärkt.")},
                     {"textvariable": self.calc_source_var},
                     {"text": _("Perk-Bilder: eigene Bilder (PNG oder WebP, benannt wie der Perk) im Ordner „{folder}“ des "
                                "Datenordners erscheinen nach dem nächsten Start in den Auswahllisten.",
                                folder=perkicons.USER_FOLDER)}):
            ui.Label(box, style="Dim.TLabel", wraplength=640, **text).pack(anchor="w", pady=(4, 0))
        return box

    def _calc_painted(self, parent, what: str, act=None):
        """A part drawn by qt_boards (VIEWS) from ``_calc_view()[what]``; its clicks go to ``act``."""
        w = ui.Painted(parent, source=lambda: self._calc_view()[what], command=act)
        ui.look(w, what).pack(fill="x")
        return w

    def _calc_choices(self, st):
        """The variables behind the places: per Survivor (four perks, item) and two add-ons, the same for the Killer."""
        d = self._calc_data()
        items = gencalc.item_names(d)

        def some(names, count, ok=lambda n: True):
            got = [str(n) for n in names if n and ok(str(n))][:count]
            return [ui.StringVar(value=n) for n in got + [NONE] * (count - len(got))]
        self.calc_surv, self.calc_item_addons = [], []
        for i in range(gencalc.MAX_SURVIVORS):
            perks, tool, had = self._calc_entry((st["survivors"] + [[[], ""]] * 4)[i])
            self.calc_surv.append((some([self._calc_shown(p) for p in perks], SLOTS, lambda n: self._calc_known(n, "S")),
                                   ui.StringVar(value=tool if tool in items else NONE)))
            self.calc_item_addons.append(some(had, ADDON_SLOTS))         # _calc_tidy checks them
        self.calc_killer_var = ui.StringVar(value=st["killer_name"] if st["killer_name"] in d.killers else NONE)
        self.calc_killer_addons = some(st["killer_addons"] if isinstance(st["killer_addons"], list) else [], ADDON_SLOTS)
        counts = st["counts"] if isinstance(st["counts"], dict) else {}
        by_shown = {self._calc_shown(str(k)): v for k, v in counts.items()}
        killer = some([self._calc_shown(str(p)) for p in st["killer"]], SLOTS, lambda n: self._calc_known(n, "K"))
        for v, (nv, row) in zip(killer, self._calc_count_rows):
            nv.set(str(by_shown.get(v.get(), self._calc_count_default(v.get()))))
        self.calc_kill = [(v, nv, ui.StringVar(value="")) for v, (nv, _row) in zip(killer, self._calc_count_rows)]
        self.calc_count_boxes = [row for _nv, row in self._calc_count_rows]

    def _calc_detail_box(self, parent):
        """What the thing picked on the shelf – or in the place – does, its count or Tokens, and what to do with it."""
        box = ui.Frame(parent)
        box.pack(fill="x")
        self._calc_painted(box, "detail")
        opts = ui.Frame(box)                                 # one line at a time: the room for it is always there
        opts.pack(fill="x")
        st = self._calc_state()
        labels = [_stack_label(c) for c in STACK_CHOICES]
        self.calc_tokens = []                                # per build: (its line, the choice, the perks it is for)
        for i in range(gencalc.MAX_SURVIVORS):
            r = ui.Frame(opts)
            cur = self._calc_tokens((st["survivors"] + [[[], ""]] * 4)[i], st.get("stacks"))
            sv = ui.StringVar(value=labels[STACK_CHOICES.index(cur)])
            ui.Label(r, text=_("Tokens")).pack(side="left")
            self._calc_choice(r, sv, labels).pack(side="left", padx=(6, 0))
            r.pack(fill="x")
            self.calc_tokens.append((r, sv, ui.StringVar(value="")))
        self.calc_gens = [ui.StringVar(value=str(g)) for g in self._calc_gens_of(st)]
        self._calc_count_rows = []
        for _i in range(SLOTS):
            r = ui.Frame(opts)
            nv = ui.StringVar(value="1")
            ui.Label(r, text=_("Anzahl")).pack(side="left")
            self._calc_choice(r, nv, [str(x) for x in COUNT_CHOICES], width=4).pack(side="left", padx=(6, 0))
            r.pack(fill="x")
            self._calc_count_rows.append((nv, r))
        row = ui.Frame(box)
        row.pack(fill="x")
        self.calc_put_btn = ui.primary(ui.Button(row, text=_("Einsetzen"), command=self._calc_put_shown))
        self.calc_put_btn._dbdms_tip = lambda: _("Setzt das Gezeigte in den gewählten Platz. Geht auch mit einem Doppelklick auf "
                                                 "das Feld.")
        self.calc_put_btn.pack(side="left")
        self.calc_all_btn = ui.Button(row, text=_("Für alle"), command=self._calc_put_all)
        self.calc_all_btn.pack(side="left", padx=(8, 0))
        self.calc_out_btn = ui.Button(row, text=_("Herausnehmen"), command=self._calc_take_out)
        self.calc_out_btn.pack(side="left", padx=(8, 0))
        self.calc_same_btn = ui.Button(row, text=_("Für alle übernehmen"), command=self._calc_same_for_all)
        self.calc_same_btn.pack(side="left", padx=(8, 0))
        return ui.board(box, "detail")

    def _calc_assume_box(self, parent, st):
        af = ui.LabelFrame(parent, text=_("Annahmen"), padding=8)
        af.pack(fill="x", pady=(8, 0))
        self.calc_opts, self.calc_opt_rows = {}, {}
        self.calc_opt_grid = grid = ui.Frame(af)
        grid.pack(fill="x")
        self.calc_n_var = ui.StringVar(value=str(st["n"]) if st["n"] in range(1, 5) else "4")
        percent = "{} %".format
        rows = [("n", (1, 2, 3, 4), str), ("great", GREAT_CHOICES, percent), ("miss", MISS_CHOICES, percent), ("kicks", KICK_CHOICES, str),
                ("kick_at", KICK_AT_CHOICES, percent), ("away", AWAY_CHOICES, _secs), ("walk", WALK_CHOICES, _secs)]
        for key, choices, show in rows:
            label = OPT_NAMES[key]
            r = ui.Frame(grid)
            r.pack(side="left", padx=(0, 14), pady=(0, 4))
            ui.Label(r, text=_(label), style="Dim.TLabel").pack(anchor="w")
            labels = [show(c) for c in choices]
            if key == "n":
                v = self.calc_n_var
            else:
                cur = st.get(key, CALC_DEFAULTS[key])
                v = ui.StringVar(value=labels[choices.index(cur)] if cur in choices else labels[0])
                self.calc_opts[key] = (v, choices, labels)
                self.calc_opt_rows[key] = r
            c = self._calc_choice(r, v, labels)
            c._dbdms_name = _(label)
            c.pack(anchor="w")
        ui.board(grid, "choices")
        self.calc_kick_hint = ui.Label(
            af, text=_("Kicks und die Anzahl je Killer-Perk gelten für jeden Generator einzeln."),
            style="Dim.TLabel", wraplength=620)
        self.calc_kick_hint.pack(anchor="w")
        row = ui.Frame(af)
        row.pack(fill="x", pady=(2, 0))
        self.calc_dr_var = ui.BooleanVar(value=bool(st.get("diminishing", True)))
        self.calc_dr_box = ui.Checkbutton(row, text=_("Diminishing Returns anwenden"), variable=self.calc_dr_var,
                                          command=self._calc_changed)
        self.calc_dr_box.pack(side="left")
        ui.Button(row, text=_("Beispiel laden"), command=self._calc_example).pack(side="left", padx=(16, 0))
        return af

    def _calc_times_box(self, parent):
        rf = ui.LabelFrame(parent, text=_("Alle Ergebnisse"), padding=8)
        rf.pack(fill="x", pady=(8, 0))
        t = ui.Treeview(rf, columns=("calm", "killer"), show="tree headings", height=6, selectmode="none")
        t.heading("#0", text=_("Situation"), anchor="w")
        t.pack(fill="x")
        self.calc_tree = t
        self.calc_compare_var = ui.StringVar(value="")
        self.calc_rates_var = ui.StringVar(value="")
        self.calc_note_var = ui.StringVar(value="")
        for var in (self.calc_compare_var, self.calc_rates_var, self.calc_note_var):
            ui.Label(rf, textvariable=var, style="Dim.TLabel", wraplength=640).pack(anchor="w", pady=(4, 0))
        return rf

    def _calc_tips_box(self, parent):
        nf = ui.LabelFrame(parent, text=_("Bester nächster Perk"), padding=8)
        nf.pack(fill="x", pady=(8, 0))
        self.calc_tip_rows, self._calc_tips_now = [], []     # 1.57.95: each proposal with "Einsetzen"
        for k in range(TIP_ROWS):
            r = ui.Frame(nf)
            tv = ui.StringVar(value="")
            ui.Button(r, text=_("Einsetzen"), command=lambda k=k: self._calc_tip_use(k)).pack(side="right")
            ui.Label(r, textvariable=tv, wraplength=520, justify="left").pack(side="left")
            self.calc_tip_rows.append((r, tv))
        self.calc_tips_var = ui.StringVar(value="")          # what cannot be put in: "kein freier Platz", …
        self.calc_tips_label = ui.Label(nf, textvariable=self.calc_tips_var, wraplength=640, justify="left")
        self.calc_tips_label.pack(anchor="w")
        return nf

    def _calc_parts_box(self, parent):
        bf = ui.LabelFrame(parent, text=_("Aufschlüsselung"), padding=8)
        bf.pack(fill="x", pady=(8, 0))
        b = ui.Treeview(bf, columns=("value", "weight", "counted", "when"), show="tree headings", height=8,
                        selectmode="none")
        b.heading("#0", text=_("Quelle"), anchor="w")
        b.heading("value", text=_("Nennwert"), anchor="e")
        b.heading("weight", text=_("zählt zu"), anchor="e")
        b.heading("counted", text=_("wirkt mit"), anchor="e")
        b.heading("when", text=_("Bedingung"), anchor="w")
        b.column("#0", width=250, stretch=False)
        b.column("value", width=80, anchor="e", stretch=False)
        b.column("weight", width=70, anchor="e", stretch=False)
        b.column("counted", width=80, anchor="e", stretch=False)
        b.column("when", width=160, anchor="w", stretch=True)
        b._dbdms_empty = _("Noch kein Perk gewählt, der in diesem Bereich wirkt.")
        b.pack(fill="x")
        self.calc_parts_tree = b
        ui.Label(bf, text=_("Von mehreren Boni (oder Mali) auf dasselbe zählt der grösste voll, der zweite zur "
                            "Hälfte, der dritte zu 25 %, der vierte zu 12,5 %, jeder weitere zu 5 % (seit Patch "
                            "9.6.0). Boni werden addiert, Mali multipliziert."),
                 style="Dim.TLabel", wraplength=640).pack(anchor="w", pady=(6, 0))
        return bf

    def _calc_effects_box(self, parent):
        self.calc_effects_frame = ef = ui.LabelFrame(parent, text=_("Was die gewählten Perks tun"), padding=8)
        ef.pack(fill="x", pady=(8, 0))
        self.calc_effects_var = ui.StringVar(value="")
        ui.Label(ef, textvariable=self.calc_effects_var, wraplength=640, justify="left").pack(anchor="w")
        return ef

    # ---------------------------------------------------------------- saved builds and the last loadout
    def _calc_store_box(self, parent):
        self.calc_store = box = ui.LabelFrame(parent, text=_("Meine Builds"), padding=8)
        box.pack(fill="x", pady=(8, 0))
        row = ui.Frame(box)
        row.pack(fill="x")
        self.calc_store_var = ui.StringVar(value="")
        self.calc_store_pick = ui.Combobox(row, textvariable=self.calc_store_var, values=[], state="readonly", width=30)
        self.calc_store_pick._dbdms_name = _("Gespeicherter Build")
        self.calc_store_pick.pack(side="left")
        self.calc_store_load = ui.Button(row, text=_("In die gewählte Karte laden"), command=self._calc_store_use)
        self.calc_store_load.pack(side="left", padx=(8, 0))
        self.calc_store_del = ui.danger(ui.Button(row, text=_("Build löschen"), command=self._calc_store_drop))
        self.calc_store_del.pack(side="left", padx=(8, 0))
        row = ui.Frame(box)
        row.pack(fill="x", pady=(6, 0))
        self.calc_name_var = ui.StringVar(value="")
        e = ui.Entry(row, textvariable=self.calc_name_var, width=30)
        e._dbdms_placeholder = _("Name des Builds")
        e.pack(side="left")
        self.calc_store_msg = ui.StringVar(value="")
        ui.Label(row, textvariable=self.calc_store_msg, style="Dim.TLabel", wraplength=420).pack(side="left", padx=(8, 0))
        self._calc_store_show()
        self._calc_store_place()

    def _calc_store_side(self) -> str:
        return "K" if self._calc_place[0] == gencalc.KILLER else "S"

    def _calc_store_label(self, b: dict) -> str:
        return (_("Killer") if b["side"] == "K" else _("Survivor")) + ": " + b["name"]

    def _calc_store_show(self):
        """The card shown or not, its list of saved builds, what can be done with it."""
        builds = self.settings.get("calc_builds") or []
        labels = [self._calc_store_label(b) for b in builds]
        self.calc_store_pick.configure(values=labels)
        if self.calc_store_var.get() not in labels:
            self.calc_store_var.set(labels[0] if labels else "")
        for w in (self.calc_store_pick, self.calc_store_load, self.calc_store_del):
            w.state(["!disabled" if labels else "disabled"])

    def _calc_store_flip(self):
        self._calc_store_open = not self._calc_store_open
        self._calc_store_place()

    def _calc_store_place(self):
        if self._calc_store_open and not self.calc_store.winfo_manager():
            self.calc_store.pack(fill="x", pady=(8, 0), after=self.calc_head)
        elif not self._calc_store_open and self.calc_store.winfo_manager():
            self.calc_store.pack_forget()

    def _calc_store_picked(self):
        builds = self.settings.get("calc_builds") or []
        return next((b for b in builds if self._calc_store_label(b) == self.calc_store_var.get()), None)

    def _calc_store_save(self):
        """"Build speichern": the build of the card picked, under the name typed – or one made of what is in it. The same name
        again replaces that build."""
        who = self._calc_place[0]
        perks, item, addons = self._calc_places(who)
        b = {"side": self._calc_store_side(), "perks": [v.get() for v in perks if v.get() != NONE],
             "item": item.get() if item.get() != NONE else "", "addons": [v.get() for v in addons if v.get() != NONE]}
        self._calc_store_open = True                         # what happened is said there
        self._calc_store_place()
        if not (b["perks"] or b["item"]):
            self.calc_store_msg.set(_("In dieser Karte ist noch nichts gewählt."))
            return
        name = " ".join(self.calc_name_var.get().split()) or b["item"] or " + ".join(b["perks"][:2])
        b = {"name": name, **b}
        old = [x for x in self.settings.get("calc_builds") or []
               if (x["side"], x["name"].lower()) != (b["side"], name[:gencalc.NAME_MAX].lower())]
        if len(old) >= gencalc.BUILDS_MAX:
            self.calc_store_msg.set(_("Mehr als {n} Builds lassen sich nicht speichern – zuerst einen löschen.",
                                      n=gencalc.BUILDS_MAX))
            return
        found = gencalc.clean_builds([b] + old)
        self.settings.set("calc_builds", found)
        self._save_soon()
        self.calc_name_var.set("")
        self.calc_store_var.set(self._calc_store_label(found[0]))
        self.calc_store_msg.set(_("Gespeichert: {name}", name=found[0]["name"]))
        self._calc_store_show()

    def _calc_store_use(self):
        b = self._calc_store_picked()
        if b is not None:
            self._calc_fill(b["side"], b["perks"], b["item"], b["addons"])
            self.calc_store_msg.set(_("Geladen: {name}", name=b["name"]))

    def _calc_store_drop(self):
        b = self._calc_store_picked()
        if b is None:
            return

        def go():
            self.settings.set("calc_builds", [x for x in self.settings.get("calc_builds") or [] if x is not b and x != b])
            self._save_soon()
            self.calc_store_msg.set(_("Gelöscht: {name}", name=b["name"]))
            self._calc_store_show()
        self._ask(_("Build löschen"), _("„{name}“ aus den gespeicherten Builds löschen?", name=b["name"]), go,
                  ok_text=_("Löschen"), danger=True)

    def _calc_fill(self, side: str, perks, item: str, addons):
        """A whole build into the card picked – of the other side: into the Killer's card, or that of the last Survivor."""
        who = self._calc_place[0]
        if side == "K":
            who = gencalc.KILLER
        elif who == gencalc.KILLER:
            who = self._calc_subject
        slots, tv, avs = self._calc_places(who)
        names = [self._calc_shown(p) for p in perks]
        names = [n for n in names if self._calc_known(n, side)]
        for k, v in enumerate(slots):
            v.set(names[k] if k < len(names) else NONE)
        d = self._calc_data()
        tv.set(item if item in (d.killers if side == "K" else gencalc.item_names(d)) else NONE)
        for k, v in enumerate(avs):
            v.set(addons[k] if k < len(addons) else NONE)
        if side == "K":
            for v, nv, _mv in self.calc_kill:
                nv.set(str(self._calc_count_default(v.get())))
        self._calc_place, self._calc_pick = (who, "perk", 0), ""
        self._calc_changed()

    def _calc_last_loadout(self):
        """(side, perks, item or Killer, add-ons) of the newest official match with a loadout, None without one. A perk is
        known by its English name or the documented one of any language (the page was read in the game's)."""
        since = official.since_of(self.settings.get("matches_since")) or 0.0           # deleted ones stay deleted
        m = max((m for m in official.load(self._official_path()) if m.perks and m.t >= since), key=lambda m: m.t, default=None)
        if m is None:
            return None
        side = "K" if m.role == "killer" else "S"
        names = self._calc_page_names(side)
        perks = [names[k] for k in (fold_any(p[1]) for p in m.perks if len(p) > 1) if k in names]
        d = self._calc_data()
        if side == "K":
            who = resolve_killer(m.character, self.settings.get("killer_aliases", {}))
            who = who if who in d.killers else ""
            fits = gencalc.killer_addon_names(d, who)
        else:
            item = fold_any(m.power[1]) if m.power and len(m.power) > 1 else ""
            who = next((n for n in gencalc.item_names(d) if fold_any(n) == item), "")
            fits = gencalc.item_addon_names(d, who)
        have = {fold_any(a[1]) for a in m.addons if len(a) > 1}
        return (side, perks, who, [a for a in fits if fold_any(a) in have]) if perks else None

    @staticmethod
    def _calc_page_names(side: str) -> dict:
        out = {}
        for lang in CODES:
            for n in perkinfo.names(side):
                out.setdefault(fold_any(perkinfo.title(n, lang)), n)
        out.update({fold_any(n): n for n in perkinfo.names(side)})
        return out

    def _calc_loadout_check(self):
        """"Letztes Loadout übernehmen" is there only with imported match data; looked up once per state of those."""
        try:
            st = os.stat(self._official_path())
            key = (st.st_mtime_ns, st.st_size)
        except OSError:
            key = ()
        if key == self._calc_loadout_key:
            return
        self._calc_loadout_key = key
        self._calc_loadout = self._calc_last_loadout() if key else None
        shown = bool(self.calc_loadout_btn.winfo_manager())
        if self._calc_loadout and not shown:
            self.calc_loadout_btn.pack(side="left", padx=(8, 0), before=self.calc_store_btn)
        elif not self._calc_loadout and shown:
            self.calc_loadout_btn.pack_forget()

    def _calc_loadout_use(self):
        got = self.__dict__.get("_calc_loadout")
        if got:
            self._calc_fill(*got)

    # ---------------------------------------------------------------- reading the page
    def _calc_known(self, name: str, side: str) -> bool:
        """A perk of this side: one of the game's, whether the calculator has a number for it or not, or an older name."""
        d = self._calc_data()
        own = d.survivor if side == "S" else d.killer
        return name in own or d.perks.get(name, {}).get("side") == side or name in perkinfo.names(side)

    @staticmethod
    def _calc_shown(name: str) -> str:
        """The game's name of what the calculator counts under two ("Dying Light / Cull the Weak" → "Dying Light")."""
        return name.split(" / ")[0]

    @staticmethod
    def _calc_entry(entry) -> tuple:
        """(perks, item, add-ons) of a saved Survivor entry – older settings have no add-ons."""
        try:
            perks, item = list(entry[0]), str(entry[1] or "")
            addons = [str(a) for a in entry[2]] if len(entry) > 2 else []
        except (TypeError, ValueError, IndexError):
            return [], "", []
        return perks, item, addons

    @staticmethod
    def _calc_tokens(entry, default=None) -> int:
        """The Token choice of a saved Survivor entry (a value of STACK_CHOICES); an entry from before 1.55 has
        none: the one choice all Survivors shared then."""
        try:
            value = int(entry[3]) if len(entry) > 3 else int(default)
        except (TypeError, ValueError, IndexError):
            value = CALC_DEFAULTS["stacks"]
        return value if value in STACK_CHOICES else CALC_DEFAULTS["stacks"]

    def _calc_count_default(self, name: str) -> int:
        d = self._calc_data()
        name = gencalc.calc_name(d, name)
        if name in d.killer:
            return int(d.killer[name].get("default", 1))
        return gencalc.max_stacks(d, name) or 1

    def _calc_counts_what(self, name: str) -> str:
        """What the "Anzahl" of a Killer perk counts, "" when it counts nothing."""
        real = gencalc.calc_name(self._calc_data(), name)
        what = COUNT_MEANS.get(real) or (TOKENS if gencalc.max_stacks(self._calc_data(), real) else "")
        return _(what) if what else ""

    def _calc_area(self) -> str:
        labels = [_(AREAS[a]) for a in self.calc_area_ids]
        cur = self.calc_area_var.get()
        return self.calc_area_ids[labels.index(cur)] if cur in labels else gencalc.REPAIR

    def _calc_read(self) -> dict:
        """What the page says now, in the shape of the setting ``calc`` (without the kept Build A)."""
        try:
            n = max(1, min(4, int(self.calc_n_var.get())))
        except ValueError:
            n = 4
        opts = {}
        for key, (v, choices, labels) in self.calc_opts.items():
            opts[key] = choices[labels.index(v.get())] if v.get() in labels else CALC_DEFAULTS[key]
        return {"area": self._calc_area(), "n": n,
                "survivors": [[[v.get() for v in vars_ if v.get() != NONE], tv.get() if tv.get() != NONE else "",
                               [av.get() for av in slots if av.get() != NONE], self._calc_token_choice(sv)]
                              for (vars_, tv), slots, (_tr, sv, _nv) in zip(self.calc_surv, self.calc_item_addons,
                                                                            self.calc_tokens)],
                "killer": [v.get() for v, _nv, _mv in self.calc_kill if v.get() != NONE],
                "killer_name": self.calc_killer_var.get() if self.calc_killer_var.get() != NONE else "",
                "killer_addons": [av.get() for av in self.calc_killer_addons if av.get() != NONE],
                "counts": {v.get(): nv.get() for v, nv, _mv in self.calc_kill if v.get() != NONE},
                **opts, "gens": [int(v.get()) for v in self.calc_gens], "diminishing": bool(self.calc_dr_var.get()), "metric": dict(self._calc_metrics)}

    @staticmethod
    def _calc_gens_of(st: dict) -> list:
        """At which Generator each Survivor of a state is (0 = A); what makes no sense: all together."""
        gens = st.get("gens")
        if not isinstance(gens, list):
            return [0] * gencalc.MAX_SURVIVORS
        gens = [g if type(g) is int and 0 <= g < len(GENERATORS) else 0 for g in (gens + [0] * 4)[:gencalc.MAX_SURVIVORS]]
        return gencalc.numbered(gens)

    def _calc_groups(self) -> list:
        """Who repairs together now: [[0, 2], [1]], in the order of their Generators."""
        n, groups = self._calc_read()["n"], {}
        for i, v in enumerate(self.calc_gens[:n]):
            groups.setdefault(int(v.get()), []).append(i)
        return [groups[g] for g in sorted(groups)]

    def _calc_gen_act(self, what: str, who: int, to):
        """The user: „paare angeben wer zusammen arbeitet statt nur works alone … damit man auch 3er gruppen etc machen kann“.
        ("gen": ``who`` goes to the Generator ``to``, None = to one of its own; "split": the whole team shares out as ``to`` says,
        (2, 2) = the first two and the last two)."""
        n = self._calc_read()["n"]
        gens = [int(v.get()) for v in self.calc_gens]
        if what == "split":
            if to not in gencalc.splits(n):
                return
            gens[:n] = [g for g, size in enumerate(to) for _i in range(size)]
        elif 0 <= who < n and (to is None or to in gens[:n]):
            gens[who] = max(gens) + 1 if to is None else to
        for v, g in zip(self.calc_gens, gencalc.numbered(gens)):
            v.set(str(g))
        self._calc_changed()

    def _calc_metric_name(self, metric: str, short: bool = False) -> str:
        """What a number of the Generators is called – as the team shares out."""
        groups = self._calc_groups()
        if metric == "split" or len(groups) < 2:
            return _({"all": N_("fünf, alle zusammen"), "one": N_("ein Generator, alle"), "split": N_("fünf, jeder allein")}[metric]
                     if short else METRICS[metric])
        if metric == "all":
            return _("fünf, wie aufgeteilt") if short else _("Fünf Generatoren, wie aufgeteilt")
        most = max(map(len, groups))
        if most == 1:
            return _("ein Generator, allein") if short else _("Ein Generator, allein")
        return _("ein Generator, zu {n}.", n=most) if short else _("Ein Generator, {n} Survivor", n=most)

    @staticmethod
    def _calc_token_choice(var) -> int:
        labels = [_stack_label(c) for c in STACK_CHOICES]
        return STACK_CHOICES[labels.index(var.get())] if var.get() in labels else CALC_DEFAULTS["stacks"]

    def _calc_build(self, st: dict):
        """(team, Killer, Scenario) of a state as ``_calc_read`` gives it (also the kept Build A)."""
        d = self._calc_data()
        try:
            n = max(1, min(4, int(st.get("n", 4))))
        except (TypeError, ValueError):
            n = 4
        team = []
        gens = self._calc_gens_of(st)
        for i, entry in enumerate((list(st.get("survivors") or []) + [[[], ""]] * 4)[:n]):
            perks, item, addons = self._calc_entry(entry)
            perks = tuple(gencalc.calc_name(d, p) for p in perks if self._calc_known(p, "S"))
            kind = gencalc.item_kind(d, item)
            team.append(gencalc.Survivor(perks, item if kind == "toolbox" else "",
                                         medkit=item if kind == "medkit" else "", addons=tuple(addons),
                                         item=item if kind not in ("", "toolbox", "medkit") else "",
                                         stacks=self._calc_tokens(entry, st.get("stacks")) / 100, gen=gens[i]))
        names = tuple(gencalc.calc_name(d, p) for p in st.get("killer") or [] if self._calc_known(p, "K"))
        counts = {}
        for name, value in (st.get("counts") or {}).items():
            try:
                counts[gencalc.calc_name(d, name)] = int(value)
            except (TypeError, ValueError):
                pass

        def num(key):
            try:
                return float(st.get(key, CALC_DEFAULTS[key]))
            except (TypeError, ValueError):
                return float(CALC_DEFAULTS[key])
        scen = gencalc.Scenario(great=num("great") / 100, miss=num("miss") / 100,
                                diminishing=bool(st.get("diminishing", True)), kicks=int(num("kicks")),
                                kick_at=num("kick_at") / 100, away=num("away"), walk=num("walk"),
                                stacks=num("stacks") / 100)
        name = str(st.get("killer_name") or "")
        addons = tuple(str(a) for a in st.get("killer_addons") or [])
        return team, gencalc.Killer(names, counts, name if name in d.killers else "", addons), scen

    def _calc_same(self, name: str) -> str:
        """What makes two choices the same perk: its name – the two kinds of Overzealous are one perk, and so are
        two names of one perk (perkinfo.origin: Batteries Included and Gaining Steam)."""
        d = self._calc_data()
        return (d.survivor.get(name) or d.killer.get(name) or {}).get("group") or perkinfo.origin(self._calc_shown(name))

    # ---------------------------------------------------------------- the places of the builds
    def _calc_places(self, who: int) -> tuple:
        """(perk variables, variable of the item or of the Killer's name, add-on variables) of a build."""
        if who == gencalc.KILLER:
            return [v for v, _nv, _mv in self.calc_kill], self.calc_killer_var, self.calc_killer_addons
        return self.calc_surv[who][0], self.calc_surv[who][1], self.calc_item_addons[who]

    def _calc_var(self, place=None):
        who, kind, slot = place or self._calc_place
        perks, item, addons = self._calc_places(who)
        return item if kind == "item" else (perks if kind == "perk" else addons)[slot]

    def _calc_place_act(self, value):
        """A click in a build (or on a row of "Was bringt am meisten?"): the place to fill next, or empty it."""
        what, who, kind, slot = value
        if what in ("gen", "split"):
            self._calc_gen_act(what, who, slot)
            return
        if not (who == gencalc.KILLER or 0 <= who < len(self.calc_surv)):
            return
        if what == "clear":
            self._calc_put((who, kind, slot), NONE)
            return
        if what in ("copy", "copyall"):
            self._calc_copy(who, None if what == "copyall" else (kind, slot))
            return
        if what in ("paste", "pasteall"):
            self._calc_paste(who, None if what == "pasteall" else (kind, slot))
            return
        self._calc_place, self._calc_pick = (who, kind, slot), ""
        if who != gencalc.KILLER:
            self._calc_subject = who
        self._calc_render()

    # ---- copy and paste (the user: „damit man bei mehreren Survivor die das gleiche zb spielen nicht einzel machen muss oder ich zb
    #      ein Perk copy machen kann und in die jeweiligen felder pasten kann“)
    def _calc_copy(self, who: int, place=None):
        """What is in ``place`` (kind, slot) of a build, None = the whole build of a Survivor."""
        if place is not None:
            name = self._calc_var((who, *place)).get()
            clip = (place[0], "K" if who == gencalc.KILLER else "S", name) if name != NONE else None
        else:
            clip = ("build", _("Build von Survivor {n}", n=who + 1), self._calc_build_values(who)) if who != gencalc.KILLER else None
        if clip is not None:
            self._calc_clip = clip
            self._calc_rev += 1

    def _calc_build_vars(self, who: int) -> list:
        perks, item, addons = self._calc_places(who)
        return [*perks, item, *addons, self.calc_tokens[who][1]]

    def _calc_build_values(self, who: int) -> tuple:
        return tuple(v.get() for v in self._calc_build_vars(who))

    def _calc_clip_to(self, who: int, place=None) -> tuple | None:
        """Where in build ``who`` what was copied can go: (kind, slot) – ``place``: only there –, ("build", 0) for a whole one, None:
        nowhere. A perk is in a build once, an add-on fits its item."""
        if self._calc_clip is None:
            return None
        kind, side, name = self._calc_clip
        if kind == "build":
            return ("build", 0) if who != gencalc.KILLER and self._calc_build_values(who) != name else None
        if side != ("K" if who == gencalc.KILLER else "S") or place is not None and place[0] != kind:
            return None
        perks, item, addons = self._calc_places(who)
        if kind == "item":
            return ("item", 0) if item.get() != name else None
        fits = gencalc.killer_addon_names if side == "K" else gencalc.item_addon_names
        if kind == "addon" and name not in fits(self._calc_data(), item.get()):
            return None
        same = self._calc_same if kind == "perk" else str
        there = ["" if v.get() == NONE else same(v.get()) for v in (perks if kind == "perk" else addons)]
        at = place[1] if place is not None else next((i for i, x in enumerate(there) if not x), None)
        return (kind, at) if at is not None and same(name) not in there else None

    def _calc_paste(self, who: int, place=None):
        to = self._calc_clip_to(who, place)
        if to is None:
            return
        if who != gencalc.KILLER:
            self._calc_subject = who
        if to[0] != "build":
            self._calc_put((who, *to), self._calc_clip[2])
            return
        before, tokens = self._calc_snapshot(), self.calc_tokens[who][1]
        rest = [(tokens, tokens.get())]
        for v, value in zip(self._calc_build_vars(who), self._calc_clip[2]):
            v.set(value)
        self._calc_place, self._calc_pick = (who, "perk", 0), ""
        self._calc_undo = {"before": before, "after": self._calc_snapshot(), "title": _("Survivor {n}", n=who + 1), "rest": rest,
                           "says": _("{name} eingefügt.", name=self._calc_clip[1])}
        self._calc_changed()

    def _calc_shelf_act(self, value):
        """The shelf: ("pick", name) shows it, ("put", name) puts it into the place, ("copy", name), ("tab", kind), ("only", on),
        ("area", id)."""
        what, arg = value
        who = self._calc_place[0]
        if what == "tab":
            free = next((i for i in range(SLOTS if arg == "perk" else ADDON_SLOTS)
                         if arg != "item" and self._calc_var((who, arg, i)).get() == NONE), 0)
            self._calc_place, self._calc_pick = (who, arg, free), ""
            self._calc_render()
        elif what == "only":
            self._calc_only = bool(arg)
            self._calc_rev += 1
        elif what == "area":
            if arg in self.calc_area_ids and arg != self._calc_area():
                self._calc_side_pick(self._calc_data().areas[arg]["side"])
                self._calc_area_pick(arg)
        elif arg in self._calc_shelf_names():
            if what == "copy":                               # the user: „und auch das ich von unten der perk liste kopieren kann“
                self._calc_clip = (self._calc_place[1], "K" if who == gencalc.KILLER else "S", arg)
                self._calc_rev += 1
            elif what == "put":
                self._calc_put(self._calc_place, arg, go_on=True)
            else:
                self._calc_pick = arg
                self._calc_render()

    def _calc_put(self, place, name: str, go_on=False):
        """``go_on``: the next free place is picked then (the user: „soll es direkt auf das nächste springen“ – the perk picked next
        took the place of this one)."""
        var = self._calc_var(place)
        var.set(name)
        self._calc_place, self._calc_pick = place, ""
        who, kind, slot = place
        if who == gencalc.KILLER and kind == "perk":         # its usual count
            self.calc_kill[slot][1].set(str(self._calc_count_default(name)) if name != NONE else "1")
        if go_on:
            self._calc_go_on()
        self._calc_changed()

    def _calc_go_on(self):
        """The next free place of the build: of the same kind first, then what follows on its card; a full build keeps its place."""
        self._calc_tidy()                                    # (another item: its add-ons are out)
        self._calc_puts += 1
        who, kind, slot = self._calc_place
        perks, item, addons = self._calc_places(who)
        fits = gencalc.killer_addon_names if who == gencalc.KILLER else gencalc.item_addon_names
        rows = {"perk": perks, "item": [item], "addon": addons if fits(self._calc_data(), item.get()) else []}
        at = list(rows).index(kind)
        for what in (*list(rows)[at:], *list(rows)[:at]):
            n, first = len(rows[what]), slot + 1 if what == kind else 0
            free = next((i % n for i in range(first, first + n) if rows[what][i % n].get() == NONE), None)
            if free is not None:
                self._calc_place = (who, what, free)
                return

    def _calc_put_shown(self):
        name = self._calc_view()["detail"].get("name")
        if name:
            self._calc_put(self._calc_place, name, go_on=True)

    def _calc_take_out(self):
        self._calc_put(self._calc_place, NONE)

    def _calc_put_all(self):
        """"Für alle": the thing on display into the build of every Survivor of the team who has a place for it."""
        name, (who, kind) = self._calc_view()["detail"].get("name"), self._calc_place[:2]
        if not name or who == gencalc.KILLER:
            return
        for i in range(self._calc_read()["n"]):
            perks, item, addons = self._calc_places(i)
            if kind == "item":
                item.set(name)
                continue
            vars_ = perks if kind == "perk" else addons
            if kind == "perk" and any(self._calc_same(v.get()) == self._calc_same(name) for v in vars_):
                continue
            free = self._calc_var() if i == who else next((v for v in vars_ if v.get() == NONE), None)
            if free is not None and not (kind == "addon" and name not in gencalc.item_addon_names(self._calc_data(), item.get())):
                free.set(name)
        self._calc_pick = ""
        if self._calc_var().get() != NONE:
            self._calc_go_on()
        self._calc_changed()

    def _calc_shelf_names(self) -> list:
        """What can go into the place picked: a perk is in a build once (1.53.1, Saru: "kann ein Survivor 2x dasselbe Perk
        haben. Das macht keinen Sinn"), an add-on fits the item or the Killer and is there once."""
        d, (who, kind, slot) = self._calc_data(), self._calc_place
        perks, item, addons = self._calc_places(who)
        if kind == "item":
            return sorted(d.killers, key=str.lower) if who == gencalc.KILLER else gencalc.item_names(d)
        if kind == "addon":
            names = gencalc.killer_addon_names(d, item.get()) if who == gencalc.KILLER else gencalc.item_addon_names(d, item.get())
            return [n for n in names if n not in {v.get() for i, v in enumerate(addons) if i != slot}]
        taken = {self._calc_same(v.get()) for i, v in enumerate(perks) if i != slot and v.get() != NONE}
        return [n for n in gencalc.shelf_perks(d, "K" if who == gencalc.KILLER else "S") if self._calc_same(n) not in taken]

    def _calc_tidy(self):
        """What cannot be is taken out: a perk a second time in one build, an add-on that does not fit the item or the Killer,
        the same add-on twice."""
        d = self._calc_data()
        for who in (*range(len(self.calc_surv)), gencalc.KILLER):
            perks, item, addons = self._calc_places(who)
            taken = set()
            for var in perks:
                if var.get() != NONE and self._calc_same(var.get()) in taken:
                    var.set(NONE)
                taken.add(self._calc_same(var.get()))
            names = gencalc.killer_addon_names(d, item.get()) if who == gencalc.KILLER else gencalc.item_addon_names(d, item.get())
            taken = set()
            for var in addons:
                if var.get() != NONE and (var.get() not in names or var.get() in taken):
                    var.set(NONE)
                taken.add(var.get())

    def _calc_changed(self):
        self._calc_tidy()
        st = self._calc_read()
        st["compare"] = self._calc_state().get("compare")
        self.settings.set("calc", st)
        self._save_soon()
        self._calc_render()

    def _calc_side_pick(self, side: str):
        """FSC-0125: an area is about one side: the place picked is one of its builds, so the shelf and the proposals speak of
        the same places as the sentence. One of that side stays."""
        if side == ("K" if self._calc_place[0] == gencalc.KILLER else "S"):
            return
        if side == "K":
            free = (i for i, (v, _nv, _mv) in enumerate(self.calc_kill) if v.get() == NONE)
            self._calc_place = (gencalc.KILLER, "perk", next(free, 0))
        else:
            there = self._calc_surv_place[0] < self._calc_read()["n"]
            self._calc_place = self._calc_surv_place if there else (0, "perk", 0)
            self._calc_subject = self._calc_place[0]

    def _calc_area_pick(self, area: str):
        self.calc_area_var.set(_(AREAS[area]))
        self._calc_pick = ""
        self._calc_changed()

    def _calc_metric(self, area: str, killer=None) -> str:
        """What the big number of the area is: what was chosen there last, else the first of them."""
        ids = gencalc.metrics(self._calc_data(), area, killer)
        return self._calc_metrics[area] if self._calc_metrics.get(area) in ids else ids[0]

    def _calc_metric_picked(self):
        labels, ids = self._calc_metric_list
        if self.calc_metric_var.get() in labels:
            self._calc_metrics[self._calc_area()] = ids[labels.index(self.calc_metric_var.get())]
            self._calc_changed()

    def _calc_steps_flip(self):
        self.settings.set("calc_steps", not self.settings.get("calc_steps"))
        self._save_soon()
        self._calc_steps_place()
        self._calc_rev += 1

    def _calc_steps_place(self):
        on = bool(self.settings.get("calc_steps"))
        speed = self._calc_data().areas[self._calc_area()].get("kind") == "speed"
        self.calc_steps_btn.configure(text=_("So kommt das Tempo zustande") if speed else _("So kommt die Zeit zustande"))
        ui.glyph(self.calc_steps_btn, "chevron_down" if on else "chevron_right")
        if on and not self.calc_steps.winfo_manager():
            self.calc_steps.pack(fill="x")
            self.calc_steps_note.pack(anchor="w")
        elif not on and self.calc_steps.winfo_manager():
            self.calc_steps.pack_forget()
            self.calc_steps_note.pack_forget()

    def calc_tip_lines(self) -> list:
        """Every line of "Bester nächster Perk" as shown: the proposals (each with "Einsetzen"), then the notes."""
        rows = [tv.get() for r, tv in self.calc_tip_rows if r.winfo_manager()]
        return rows + [ln for ln in self.calc_tips_var.get().split("\n") if ln]

    def _calc_tip_use(self, k: int):
        """"Einsetzen" beside a proposal: the perk into the first free place of the build it is for."""
        if k >= len(self._calc_tips_now):
            return
        side, tip = self._calc_tips_now[k]
        if side == "S":
            who = min(max(int(getattr(tip, "who", 0) or 0), 0), len(self.calc_surv) - 1)
            places = self.calc_surv[who][0]
        else:
            places = [v for v, _nv, _mv in self.calc_kill]
        free = next((v for v in places if v.get() == NONE), None)
        name = self._calc_shown(tip.name)
        if free is None or any(self._calc_same(v.get()) == self._calc_same(name) for v in places):
            return
        free.set(name)
        if side == "K":                    # 1.57.174: with the count the proposal was reckoned with
            self.calc_kill[places.index(free)][1].set(str(self._calc_count_default(name)))
        self._calc_changed()

    def _calc_same_for_all(self):
        """"Für alle übernehmen": the build of the Survivor picked – perks, item, add-ons – for every Survivor of the team."""
        me = max(0, self._calc_place[0]) if self._calc_place[0] != gencalc.KILLER else self._calc_subject
        vars_, tv = self.calc_surv[me]
        for i, ((other, otv), slots) in enumerate(zip(self.calc_surv, self.calc_item_addons)):
            if i == me:
                continue
            for src, dst in zip(vars_, other):
                dst.set(src.get())
            otv.set(tv.get())
            for src, dst in zip(self.calc_item_addons[me], slots):
                dst.set(src.get())
        self._calc_changed()

    def _calc_example(self):
        """"Beispiel laden": a common case to see what the page does – four Survivors on the Generators, the first
        with Prove Thyself and a toolbox, against a Killer with Corrupt Intervention. Only names the data has."""
        d = self._calc_data()
        self._calc_reset()
        self.calc_area_var.set(_(AREAS[gencalc.REPAIR]))
        self.calc_n_var.set("4")
        for var, name in zip(self.calc_surv[0][0], EXAMPLE_SURVIVOR):
            if self._calc_known(name, "S"):
                var.set(name)
        tool = next((n for n in gencalc.item_names(d) if gencalc.item_kind(d, n) == "toolbox"), None)
        if tool:
            self.calc_surv[0][1].set(tool)
        for (v, _nv, _mv), name in zip(self.calc_kill, EXAMPLE_KILLER):
            if self._calc_known(name, "K"):
                v.set(name)
        self._calc_changed()

    def _calc_keep(self):
        """Keep what is chosen now as Build A; the result then shows it beside every change."""
        st = self._calc_read()
        st["compare"] = {k: v for k, v in st.items() if k != "area"}
        self.settings.set("calc", st)
        self._save_soon()
        self._calc_render()

    def _calc_drop(self):
        st = self._calc_read()
        st["compare"] = None
        self.settings.set("calc", st)
        self._save_soon()
        self._calc_render()

    def _calc_clear(self):
        """„Rechner zurücksetzen“, which the card "Vorschläge" takes back: builds, assumptions and what was kept for comparison."""
        rest = [self.calc_n_var, self.calc_dr_var, *self.calc_gens, *(sv for _tr, sv, _nv in self.calc_tokens), *(v for v, _c, _l in self.calc_opts.values())]
        before, rest = self._calc_snapshot(), [(v, v.get()) for v in rest]
        kept = (self.settings.get("calc") or {}).get("compare")
        self._calc_reset()
        if before != self._calc_snapshot() or kept or any(v.get() != value for v, value in rest):
            self._calc_undo = {"before": before, "after": self._calc_snapshot(), "title": _("Rechner zurückgesetzt"),
                               "says": _("Alle Builds sind leer, die Annahmen stehen auf den Startwerten."), "rest": rest, "compare": kept}
            self._calc_render()

    def _calc_reset(self):
        """All builds and assumptions back to the start values (the area stays)."""
        self.calc_n_var.set(str(CALC_DEFAULTS["n"]))
        for vars_, tv in self.calc_surv:
            for v in vars_:
                v.set(NONE)
            tv.set(NONE)
        for v, nv, _mv in self.calc_kill:
            v.set(NONE)
            nv.set("1")
        for _tr, sv, _nv in self.calc_tokens:
            sv.set(_stack_label(CALC_DEFAULTS["stacks"]))
        self.calc_killer_var.set(NONE)
        for slots in self.calc_item_addons + [self.calc_killer_addons]:
            for var in slots:
                var.set(NONE)
        self._calc_place, self._calc_pick, self._calc_subject = (0, "perk", 0), "", 0
        for key, (v, choices, labels) in self.calc_opts.items():
            v.set(labels[choices.index(CALC_DEFAULTS[key])])
        self.calc_dr_var.set(True)
        for v in self.calc_gens:
            v.set("0")
        self._calc_tidy()
        self.settings.set("calc", {**self._calc_read(), "compare": None})
        self._save_soon()
        self._calc_render()

    def _calc_effects(self, d, team, killer) -> str:
        """One line per chosen perk and toolbox (each once): what it does to a Generator."""
        lines, seen = [], set()
        for s in team:
            for name in s.perks:
                if name not in seen and name in d.survivor:
                    seen.add(name)
                    lines.append(f"{self._calc_shown(name)} – {effect_text(d.survivor[name], d.mech)}")
            if s.toolbox in d.toolboxes and s.toolbox not in seen:
                seen.add(s.toolbox)
                e = d.toolboxes[s.toolbox]
                lines.append(f"{s.toolbox} – " + _("+{p} % Tempo, bis {n} Ladungen übertragen sind",
                                                   p=_pct(e["bonus"]), n=f"{gencalc.tool_charges(d, s):g}"))
            for a in gencalc.item_addons(d, s):               # 1.53: what the toolbox's add-ons do to a Generator
                text = addon_text(a, d)
                if text and a["name"] not in seen:
                    seen.add(a["name"])
                    lines.append(f"{a['name']} – {text}")
        for name in killer.perks:
            if name not in seen and name in d.killer:
                seen.add(name)
                lines.append(f"{self._calc_shown(name)} – {effect_text(d.killer[name], d.mech)}")
        return "\n".join(lines) if lines else _("Noch kein Perk gewählt.")

    # ---------------------------------------------------------------- what the page shows for the area
    def _calc_arrange(self, area: str, n: int):
        """Only what the area and the team size need: the assumptions asked here, the count or the Tokens of the place on
        display, what the big number can be."""
        d = self._calc_data()
        self._calc_tidy()
        who, kind, slot = self._calc_place
        if who != gencalc.KILLER and who >= n:               # a Survivor who is not in the team any more
            self._calc_place, self._calc_pick = (0, "perk", 0), ""
            who, kind, slot = self._calc_place
        if who != gencalc.KILLER:
            self._calc_surv_place = self._calc_place
        self._calc_subject = min(self._calc_subject, n - 1)
        lines = []
        chosen = gencalc.Killer(name=self.calc_killer_var.get(), addons=tuple(v.get() for v in self.calc_killer_addons))
        plain = gencalc.plain_addons(d, killer=chosen)
        if plain:                                            # in a place, but nothing the calculator works out
            lines.append(_("Killer") + ": " + ", ".join(plain))
        for i, ((_vars, tv), slots) in enumerate(zip(self.calc_surv, self.calc_item_addons)):
            if i >= n or tv.get() == NONE:
                continue
            plain = gencalc.plain_addons(d, tv.get(), tuple(v.get() for v in slots))
            if gencalc.item_kind(d, tv.get()) not in ("toolbox", "medkit"):
                plain = [tv.get()] + plain                   # a flashlight, key, map or fog vial: no speed at all
            if plain:
                lines.append(_("Survivor {n}", n=i + 1) + ": " + ", ".join(plain))
        self.calc_plain_var.set(_("Ohne berechenbare Wirkung: {names}.", names=" · ".join(lines)) if lines else "")
        repair = area == gencalc.REPAIR
        # one of these lines at a time, for the place on display (the card keeps the room for it)
        for i, ((vars_, _tv), (row, _sv, nv)) in enumerate(zip(self.calc_surv, self.calc_tokens)):
            counting = [v.get() for v in vars_ if v.get() != NONE and
                        gencalc.max_stacks(d, gencalc.calc_name(d, v.get()))]
            nv.set(", ".join(counting))
            self._calc_place_row(row, bool(counting) and i == who and not repair)
        for i, ((v, _nv, mv), row) in enumerate(zip(self.calc_kill, self.calc_count_boxes)):
            what = self._calc_counts_what(v.get()) if v.get() != NONE else ""
            mv.set(_("Anzahl = {what}", what=what) if what else "")
            self._calc_place_row(row, bool(what) and (who, kind, slot) == (gencalc.KILLER, "perk", i)
                                 and not self._calc_pick)
        for key, r in self.calc_opt_rows.items():
            if repair and not r.winfo_manager():             # in their order: all of them come and go together
                r.pack(side="left", padx=(0, 14), pady=(0, 4))
            elif not repair and r.winfo_manager():
                r.pack_forget()
        if repair and not self.calc_kick_hint.winfo_manager():
            self.calc_kick_hint.pack(anchor="w", after=self.calc_opt_grid)
        elif not repair and self.calc_kick_hint.winfo_manager():
            self.calc_kick_hint.pack_forget()
        self.calc_effects_btn.state(["!disabled" if repair else "disabled"])        # it is about Generators
        if not repair and self._calc_open == "effects":
            self._calc_open_card("effects")
        ids = gencalc.metrics(d, area, chosen)
        rows = {r["id"]: r.get("label", "") for r in gencalc.area_rows(d, area, chosen)} if not repair else {}
        labels = [self._calc_metric_name(i) if repair else self._calc_row(i, rows.get(i, "")) for i in ids]
        self._calc_metric_list = (labels, ids)
        if list(self.calc_metric_box.cget("values") or ()) != labels:
            self.calc_metric_box.configure(values=labels)
        self.calc_metric_var.set(labels[ids.index(self._calc_metric(area, chosen))])
        self._calc_steps_place()

    @staticmethod
    def _calc_place_row(row, want: bool):
        if want and not row.winfo_manager():
            row.pack(fill="x")
        elif not want and row.winfo_manager():
            row.pack_forget()

    def _calc_columns(self, columns):
        """The result table's columns for this area: [(id, heading)], numbers right-aligned."""
        t = self.calc_tree
        if tuple(t.cget("columns")) != tuple(c for c, _h in columns):
            t.configure(columns=tuple(c for c, _h in columns))
        wide = len(columns) > 3                              # with Build A: five columns must fit beside the name
        t.column("#0", width=230 if wide else 190, stretch=True)
        for c, head in columns:
            t.heading(c, text=head, anchor="e")
            t.column(c, width=100, anchor="e", stretch=False)

    @staticmethod
    def _calc_row(row: str, label: str = "") -> str:
        """The name of a result row; a Killer's own speeds carry the wiki's name of the mode ("Cloaked")."""
        if row.startswith("kalt"):
            return label or row
        name = _(ROWS.get(row, row))
        return f"{name} ({label})" if label and row == "kbase" else name

    def _calc_who(self, subject: int, many: bool) -> str:
        if subject == gencalc.KILLER:
            return _("Killer")
        return _("Survivor {n}", n=subject + 1) if many else ""

    def _calc_tip_lines(self, d, area, tips, team, killer) -> str:
        kind = d.areas[area].get("kind")
        lines = []
        for side, title in (("S", _("Survivor")), ("K", _("Killer"))):
            full = all(len(s.perks) >= SLOTS for s in team) if side == "S" else len(killer.perks) >= SLOTS
            if full:
                lines.append(_("{side}: kein freier Platz im Build.", side=title))
                continue
            if not tips[side]:
                lines.append(_("{side}: kein weiterer Perk ändert hier etwas.", side=title))
                continue
            for tip in tips[side]:
                who = _(" für Survivor {n}", n=tip.who + 1) if side == "S" and len(team) > 1 else ""
                if area == gencalc.REPAIR:
                    what = _("ein Generator, alle zusammen: {a} → {b}", a=gencalc.fmt(tip.before),
                             b=gencalc.fmt(tip.after))
                else:
                    what = self._calc_row(tip.row)
                    if len(team) > 1 and tip.subject != gencalc.KILLER and (side == "K" or tip.subject != tip.who):
                        what = _("Survivor {n}", n=tip.subject + 1) + " · " + what      # someone else's row
                    if tip.before is not None and tip.after is not None:
                        what += f": {value_text(kind, tip.before)} → {value_text(kind, tip.after)}"
                lines.append(f"{title}: {self._calc_shown(tip.name)}{who} – {what}")
        return "\n".join(lines)

    def _calc_part_rows(self, tree, groups):
        """``groups``: [(heading, factor, [Part], Line or None)] → the breakdown table (a heading row, its
        modifiers below). With the line, a timed speed modifier also says what it is worth in metres (1.55)."""
        tree.delete(*tree.get_children())
        for gi, (head, mult, parts, line) in enumerate(groups):
            if not parts:
                continue
            top = tree.insert("", "end", iid=f"g{gi}", text=head, open=True,
                              values=("", "", _("Tempo {p} %", p=f"{mult * 100:.4g}"), ""))
            for pi, p in enumerate(parts):
                if p.beaten:                              # 1.54.1: of one group only the strongest counts
                    values = (signed_pct(p.value), "0 %", "—", _("nur {name} zählt", name=self._calc_shown(p.beaten)))
                elif p.cap is not None:
                    values = ("", "", _("höchstens {p}", p=signed_pct(p.cap)), when_text(p))
                else:
                    share = _("Add-on: 100 %") if p.exempt else f"{p.weight * 100:g} %"
                    when = when_text(p)
                    m = gencalc.metres(line, p) if line is not None else None
                    if m is not None:                        # "nach Auslösung · 3 s lang · +6 m"
                        when += " · " + ("+" if m >= 0 else "−") + f"{abs(m):.3g} m"
                    values = (signed_pct(p.value), share, signed_pct(p.counted), when)
                tree.insert(top, "end", iid=f"g{gi}p{pi}", text=self._calc_shown(p.source), values=values)

    # ---------------------------------------------------------------- the result
    def _calc_render(self):
        d = self._calc_data()
        st = self._calc_read()
        area, n = st["area"], st["n"]
        self._calc_arrange(area, n)
        team, killer, scen = self._calc_build(st)
        kept = self._calc_state().get("compare")
        old = self._calc_build(kept) if isinstance(kept, dict) else None
        self._calc_now = (st, area, team, killer, scen, old)
        self._calc_rev += 1                                  # the views reckon anew when the page asks for them (_calc_view)
        self.calc_drop_btn.state(["!disabled" if old else "disabled"])
        if old and not self.calc_drop_btn.winfo_manager():
            self.calc_drop_btn.pack(side="left", padx=(8, 0))
        elif not old and self.calc_drop_btn.winfo_manager():
            self.calc_drop_btn.pack_forget()
        self.calc_compare_var.set(
            _("Build A ist gemerkt: die Spalten „Build A“ und „Unterschied“ zeigen ihn neben dem, was jetzt gewählt "
              "ist (− = jetzt schneller bzw. kürzer).") if old else "")
        if self._calc_open == "tips":
            self._calc_tips_show()
        if area == gencalc.REPAIR:
            self._calc_render_repair(d, team, killer, scen, old)
        else:
            self._calc_render_area(d, area, team, killer, scen, old)

    def _calc_tips_show(self):
        """"Bester nächster Perk": reckoned only while its card is open."""
        d, (area, team, killer, scen) = self._calc_data(), self._calc_now[1:5]
        tips = gencalc.suggest(d, area, team, killer, scen, slots=SLOTS)
        lines = self._calc_tip_lines(d, area, tips, team, killer).split("\n")
        usable = [(side, tip) for side in ("S", "K") for tip in tips[side]
                  if not (all(len(s.perks) >= SLOTS for s in team) if side == "S" else len(killer.perks) >= SLOTS)]
        texts = [ln for ln in lines if ln]
        self._calc_tips_now = usable[:TIP_ROWS]
        notes = []                                          # the lines that are no proposal: said below the rows
        it = iter(texts)
        shown = []
        for side, title in (("S", _("Survivor")), ("K", _("Killer"))):
            mine = [x for x in usable if x[0] == side]
            for _x in (mine or [None]):
                line = next(it, "")
                (shown if mine else notes).append(line)
        for k, (r, tv) in enumerate(self.calc_tip_rows):
            want = k < len(self._calc_tips_now) and k < len(shown)
            tv.set(shown[k] if want else "")
            if want and not r.winfo_manager():
                r.pack(fill="x", pady=(0, 4), before=self.calc_tips_label)
            elif not want and r.winfo_manager():
                r.pack_forget()
        self.calc_tips_var.set("\n".join(shown[TIP_ROWS:] + notes))

    def _calc_render_repair(self, d, team, killer, scen, old):
        self.calc_area_var_hint.set(_("Ein Generator braucht 90 Ladungen, ein Survivor schafft 1 pro Sekunde; jeder "
                                      "weitere am selben Generator kostet alle 15 % Tempo."))
        self.calc_effects_var.set(self._calc_effects(d, team, killer))
        columns = [("calm", _("ohne Killer")), ("killer", _("mit Killer"))]
        if old:
            columns += [("a", _("Build A")), ("delta", _("Unterschied"))]
        self._calc_columns(columns)
        t = self.calc_tree
        t.delete(*t.get_children())
        calm_scen = gencalc.Scenario(**{**scen.__dict__, "kicks": 0})
        sizes = gencalc.by_size(d, team, killer, scen)
        old_sizes = gencalc.by_size(d, old[0], old[1], old[2]) if old else []

        def cells(calm, hard, was):
            extra = (gencalc.fmt(was), _time_delta(hard, was)) if old else ()
            return (gencalc.fmt(calm), gencalc.fmt(hard)) + extra

        for k, calm, hard in sizes:
            was = old_sizes[k - 1][2].seconds if k <= len(old_sizes) else None
            t.insert("", "end", iid=f"k{k}", text=_("Ein Generator, {n} Survivor", n=k) if k > 1
                     else _("Ein Generator, Survivor 1 allein"), values=cells(calm.seconds, hard.seconds, was))
        for iid, text, fn in (("all", self._calc_metric_name("all"), gencalc.five_together),
                              ("split", _("Fünf Generatoren, jeder allein"), gencalc.five_split)):
            was = fn(d, old[0], old[1], old[2]) if old else None
            t.insert("", "end", iid=iid, text=text,
                     values=cells(fn(d, team, None, calm_scen), fn(d, team, killer, scen), was))
        last = sizes[-1][2] if sizes else None
        speeds = " · ".join(_("S{n}: {v} c/s", n=i + 1, v=f"{r:.2f}") for i, r in enumerate(last.rates)) \
            if last else ""
        rates = [_("Tempo am Generator (Ladungen pro Sekunde, Grundwert 1): {speeds}", speeds=speeds)] \
            if speeds else []
        # 1.56.4 (Saru): what the chosen perks make of the Skill Check odds – the number the times are counted with
        def per_survivor(pairs) -> str:                     # no words: the same in every language
            return " · ".join(f"S{i + 1}: {check_text(base, now)}" for i, (base, now) in enumerate(pairs))
        odds = per_survivor(gencalc.check_chances(d, team, killer, scen))
        if odds:
            rates.append(_("Skill-Check-Chance je Sekunde (mit den gewählten Perks): {odds}", odds=odds))
        values = gencalc.check_values(d, team, killer, scen)
        for key, text in CHECK_LINES:
            pairs = [v[key] for v in values]
            if any(abs(now - base) > 1e-9 for base, now in pairs):
                rates.append(_(text, odds=per_survivor(pairs)))
        self.calc_rates_var.set("\n".join(rates))
        notes = []
        if last:
            if last.events:
                notes.append(_("Der Killer nimmt dem Generator {lost} Ladungen (Regressions-Ereignisse: {events}).",
                               lost=f"{last.lost:.1f}", events=last.events))
            if last.notes:
                notes.append(_("Eingerechnet: {what}.", what=", ".join(last.notes)))
        other = gencalc.Scenario(**{**scen.__dict__, "diminishing": not scen.diminishing, "kicks": 0})
        alt = gencalc.one_generator(d, team, None, other).seconds
        if alt is not None and sizes:
            notes.append(_("Mit Diminishing Returns: {on} · ohne: {off} (ein Generator, alle, ohne Killer).",
                           on=gencalc.fmt(sizes[-1][1].seconds if scen.diminishing else alt),
                           off=gencalc.fmt(alt if scen.diminishing else sizes[-1][1].seconds)))
        self.calc_note_var.set(" ".join(notes))
        groups = []
        for i in range(len(team)):
            here = next(len(g) for g in gencalc.parties(team) if i in g)
            coop = max(0.0, 1.0 - d.mech["coop_penalty"] * (here - 1))
            parts = gencalc.repair_parts(d, team, i, killer, scen)
            head = _("Survivor {n}", n=i + 1) + (" · " + _("zu {k}. am Generator: ×{c}", k=here,
                                                           c=f"{coop:.2f}") if here > 1 else " · " + _("allein") if len(team) > 1 else "")
            groups.append((head, gencalc.factor(parts) * coop, parts, None))
        self._calc_part_rows(self.calc_parts_tree, groups)
        self.calc_source_var.set(_("Werte aus dem Dead by Daylight Wiki (deadbydaylight.wiki.gg, Stand {date}), nach "
                                   "jedem Patch zu prüfen. Nicht berechnet: {names}.",
                                   date=d.retrieved, names=", ".join(d.not_modelled)))

    def _calc_render_area(self, d, area, team, killer, scen, old):
        kind = d.areas[area]["kind"]
        self.calc_area_var_hint.set(
            _("Geschwindigkeit in m/s. Für Haste zusammen mit Hindered nennt das Wiki keine eigene Formel – "
              "gerechnet wird wie bei Aktionen (Annahme).") if kind == "speed" else
            _("Zeit je Aktion; ohne Grundwert im Wiki steht nur das Tempo da."))
        columns = [("base", _("Grundwert")), ("now", _("Ergebnis")), ("speed", _("Tempo (relativ)"))]
        if old:
            columns += [("a", _("Build A")), ("delta", _("Unterschied"))]
        self._calc_columns(columns)
        lines = gencalc.area_lines(d, area, team, killer, scen)
        was = {}
        if old:
            was = {(ln.subject, ln.row): ln for ln in gencalc.area_lines(d, area, old[0], old[1], old[2])}
        many = len(team) > 1
        t = self.calc_tree
        t.delete(*t.get_children())
        for ln in lines:
            who = self._calc_who(ln.subject, many) if ln.subject != gencalc.KILLER else ""
            text = (who + " · " if who else "") + self._calc_row(ln.row, ln.label)
            values = (value_text(kind, ln.base), value_text(kind, ln.result), f"{ln.mult * 100:.4g} %")
            if old:
                prev = was.get((ln.subject, ln.row))
                if prev is None:
                    values += ("–", "–")
                elif ln.base is None:
                    values += (f"{prev.mult * 100:.4g} %", "=" if abs(prev.mult - ln.mult) < 1e-9 else
                               signed_pct(ln.mult - prev.mult))
                else:
                    values += (value_text(kind, prev.result), delta_text(kind, ln.result, prev.result))
            t.insert("", "end", iid=f"{ln.subject}:{ln.row}", text=text, values=values)
        self.calc_rates_var.set("")
        other = gencalc.Scenario(**{**scen.__dict__, "diminishing": not scen.diminishing})
        alt = {(ln.subject, ln.row): ln for ln in gencalc.area_lines(d, area, team, killer, other)}
        most = max(lines, key=lambda ln: abs(alt[(ln.subject, ln.row)].mult - ln.mult), default=None)
        note = ""
        if most is not None and abs(alt[(most.subject, most.row)].mult - most.mult) > 1e-9:
            on, off = (most, alt[(most.subject, most.row)]) if scen.diminishing else \
                (alt[(most.subject, most.row)], most)
            who = self._calc_who(most.subject, many) if most.subject != gencalc.KILLER else ""
            note = _("Mit Diminishing Returns: {on} · ohne: {off} ({what}).",
                     on=value_text(kind, on.result) if on.base is not None else f"{on.mult * 100:.4g} %",
                     off=value_text(kind, off.result) if off.base is not None else f"{off.mult * 100:.4g} %",
                     what=(who + " · " if who else "") + self._calc_row(most.row, most.label))
        self.calc_note_var.set(note)
        # the breakdown: rows of one subject with the same modifiers share a heading
        groups, index = [], {}
        for ln in lines:
            if not ln.parts:
                continue
            timed = ln.kind == "speed" and any(p.seconds for p in ln.parts)     # metres differ by the row's speed
            key = (ln.subject, ln.base if timed else None,
                   tuple((p.source, p.value, p.weight, p.when, p.seconds, p.cap, p.exempt, p.beaten)
                         for p in ln.parts))
            if key in index:
                groups[index[key]][0].append(self._calc_row(ln.row, ln.label))
                continue
            index[key] = len(groups)
            groups.append(([self._calc_row(ln.row, ln.label)], ln.mult, ln.parts, ln.subject, ln))
        shown = []
        for rows, mult, parts, subject, ln in groups:
            who = self._calc_who(subject, many) if subject != gencalc.KILLER else ""
            names = ", ".join(rows) if len(rows) <= 2 else rows[0] + " " + _("+ {n} weitere", n=len(rows) - 1)
            shown.append(((who + " · " if who else "") + names, mult, parts, ln))   # a long line widens the table
        self._calc_part_rows(self.calc_parts_tree, shown)
        self.calc_source_var.set(_("Werte aus dem Dead by Daylight Wiki (deadbydaylight.wiki.gg, Stand {date}), nach "
                                   "jedem Patch zu prüfen. Nicht berechnet: {names}.",
                                   date=d.retrieved, names=", ".join(d.not_modelled_areas)))

    # ---------------------------------------------------------------- what qt_boards draws
    def _calc_view(self) -> dict:
        """{part: its data} for the state now, reckoned when the page asks for it and kept until something changes – at the
        start of the program nobody looks at it."""
        self._calc_loadout_check()
        if self._calc_seen is None or self._calc_seen[0] != self._calc_rev:
            self._calc_seen = (self._calc_rev, self._calc_views())
        return self._calc_seen[1]

    def _calc_pic(self, name: str, kind: str, who: int = 0):
        """The picture file of a thing; of two names of one perk the other's where this one has none (Gaining Steam)."""
        if kind == "item" and who == gencalc.KILLER:
            return None
        find, sort = self._calc_icons().find, {"perk": "perks", "item": "items"}.get(kind, kind)
        return find(name, sort) or (next(filter(None, (find(n, sort) for n in perkinfo.twins(name))), None) if kind == "perk" else None)

    def _calc_local(self, name: str, kind: str = "perk") -> str:
        """The documented name of a perk or a Killer in the program's language, "" where it is the English one."""
        if kind == "item" and name in self._calc_data().killers:
            title, base = killer_label(name), killer_label_en(name)
        else:
            base = name.split(" (")[0]
            title = perkinfo.title(base, current()) if kind == "perk" else base
        return title if title != base else ""

    def _calc_kind(self, area: str, row: str) -> str:
        """How a change of this row is written (effect_value)."""
        if area == gencalc.REPAIR:
            return "gen"
        d = self._calc_data()
        base = next((r.get("base") for r in gencalc.area_rows(d, area, self._calc_now[3]) if r["id"] == row), None)
        return "factor" if base is None else "speed" if d.areas[area]["kind"] == "speed" else "time"

    def _calc_views(self) -> dict:
        d = self._calc_data()
        st, area, team, killer, scen, old = self._calc_now
        metric = self._calc_metric(area, killer)
        subject = self._calc_subject
        self._calc_gained = []                               # gencalc.Gain of every row of "gains"
        out = {"result": self._calc_result(d, area, metric, team, killer, scen, old, subject),
               "steps": self._calc_step_rows(d, area, metric, team, killer, scen, subject)}
        shelf, effects = self._calc_shelf(d, area, metric, team, killer, scen, subject)
        out["shelf"] = shelf
        out["detail"] = self._calc_detail(area, metric, shelf, effects, scen)
        out["gains"], tips = self._calc_gains(d, area, metric, team, killer, scen, subject)
        out["builds"] = {**self._calc_cards(d, area, metric, team, killer, scen), "tips": tips}
        self._calc_more_views(out, d, area, metric, team, killer, scen, subject)
        placed = self._calc_var().get()
        name, survivor = out["detail"]["name"], self._calc_place[0] != gencalc.KILLER
        self.calc_put_btn.state(["!disabled" if name and name != placed else "disabled"])
        self.calc_out_btn.state(["!disabled" if placed != NONE else "disabled"])
        self.calc_all_btn.state(["!disabled" if name and survivor and st["n"] > 1 else "disabled"])
        self.calc_same_btn.state(["!disabled" if survivor and st["n"] > 1 else "disabled"])
        return out

    def _calc_number_text(self, area: str, metric: str, v) -> str:
        kind = self._calc_kind(area, metric)
        if v is None:
            return "–"
        return gencalc.fmt(v) if kind == "gen" else f"{v * 100:.4g} %" if kind == "factor" else value_text(kind, v)

    def _calc_result(self, d, area, metric, team, killer, scen, old, subject) -> dict:
        """The big number and the ones beside it: [(label, text, state)]."""
        def num(m, t=team, k=killer, sc=scen, who=subject):
            return gencalc.number(d, area, m, t, k, sc, who)
        now, figures, who = num(metric), [], ""
        if area == gencalc.REPAIR:
            calm = num(metric, k=None, sc=gencalc.Scenario(**{**scen.__dict__, "kicks": 0}))
            figures.append((_("ohne Killer"), gencalc.fmt(calm), ""))
            cost = None if now is None or calm is None else now - calm
            figures.append((_("der Killer kostet"), "–" if cost is None else ("+" if cost >= 0 else "−") + gencalc.fmt(abs(cost)),
                            "err" if cost and cost > 0.5 else ""))
            figures += [(self._calc_metric_name(m, True), gencalc.fmt(num(m)), "") for m in ("all", "one", "split") if m != metric]
        else:
            lines = [ln for ln in gencalc.area_lines(d, area, team, killer, scen) if ln.row == metric]
            mine = next((ln for ln in lines if ln.subject in (subject, gencalc.KILLER)), None)
            who = self._calc_who(mine.subject, len(team) > 1) if mine is not None else ""
            if mine is not None and mine.base is not None:
                figures += [(_("Grundwert"), value_text(d.areas[area]["kind"], mine.base), ""),
                            (_("Tempo"), f"{mine.mult * 100:.4g} %", "")]
            # (the numbers of the others of the team stand on their cards: _calc_cards)
        if old:
            was = gencalc.number(d, area, metric, *old, subject) if metric in gencalc.metrics(d, area, old[1]) else None
            kind = self._calc_kind(area, metric)
            diff = None if now is None or was is None else now - was
            same = diff is None or abs(diff) < gencalc.SAME
            better = not same and (diff > 0 if kind in ("factor", "speed") else diff < 0)
            figures += [(_("Build A"), self._calc_number_text(area, metric, was), ""),
                        (_("Unterschied"), ("–" if diff is None else "=") if same else effect_value(kind, diff),
                         "" if same else "ok" if better else "err")]
        return {"big": self._calc_number_text(area, metric, now), "who": who, "figures": figures}

    def _calc_step_rows(self, d, area, metric, team, killer, scen, subject) -> dict:
        """The bars of "So kommt die Zeit zustande": [(label, start, end, text, state)], a row for each stage whether it does
        something or not – choosing a perk moves nothing below. ``top`` = the end of the scale."""
        if not self.settings.get("calc_steps"):
            return {"rows": [], "top": 1.0, "empty": ""}
        steps = gencalc.steps(d, area, metric, team, killer, scen, subject)
        if not steps:
            return {"rows": [], "top": 1.0, "empty": _("Ohne Grundwert gibt es hier nichts, was sich zusammensetzt.")}
        kind, repair = self._calc_kind(area, metric), area == gencalc.REPAIR
        by, perks = {s.kind: s for s in steps if s.kind != "perk"}, [s for s in steps if s.kind == "perk"]
        rows, last = [], by["base"].end
        faster = (lambda x: x > 0) if kind == "speed" else (lambda x: x < 0)

        def bar(label, s):
            nonlocal last
            a, b = (s.start, s.end) if s else (last, last)
            last = b
            change = b - a
            still = abs(change) < gencalc.SAME
            rows.append((label, a, b, "" if s is None else "±0" if still else effect_value(kind, change),
                         "" if still else "ok" if faster(change) else "err"))
        first = by["base"]
        rows.append((_(STEP_NAMES["base"]), 0.0, first.end, self._calc_number_text(area, metric, first.end), "base"))
        for k in ("perks", "tools") + (("kick",) if repair else ("power",)):
            bar(_(STEP_NAMES[k]), by.get(k))
        for i in range(SLOTS):
            bar(self._calc_shown(perks[i].name) if i < len(perks) else _("Killer-Perk {n}", n=i + 1),
                perks[i] if i < len(perks) else None)
        end = by["total"].end
        rows.append((_(STEP_NAMES["total"]), 0.0, end, self._calc_number_text(area, metric, end), "total"))
        return {"rows": rows, "top": max(max(r[1], r[2]) for r in rows) or 1.0, "empty": ""}

    def _calc_cards(self, d, area, metric, team, killer, scen) -> dict:
        """The cards of the builds: [{"who", "title", "right", "red", "places": [(kind, slot, name, picture, words)]}]."""
        rates, groups = {}, self._calc_groups()
        for group in gencalc.parties(team) if area == gencalc.REPAIR else []:
            rates.update(zip(group, gencalc.one_generator(d, [team[i] for i in group], killer, scen, everyone=team).rates))
        killer_area = d.areas[area]["side"] == "K"
        cards = []
        for who in (gencalc.KILLER, *range(len(team))):
            perks, item, addons = self._calc_places(who)
            title, short = _("Survivor {n}", n=who + 1) if who != gencalc.KILLER else _("Killer"), f"S{who + 1}"
            share = None
            if rates and who != gencalc.KILLER and len(team) > 1:
                at = next(k for k, g in enumerate(groups) if who in g)
                share = {"at": at, "groups": groups, "splits": gencalc.splits(len(team))}
                if groups[at] == [who]:
                    title = f"{title} · {_('allein')}"
            places = [("perk", i, v, _("Perk {n}", n=i + 1)) for i, v in enumerate(perks)]
            places += [("item", 0, item, _("Item") if who != gencalc.KILLER else _("Killer wählen"))]
            places += [("addon", i, v, _("Add-on {n}", n=i + 1)) for i, v in enumerate(addons)]
            right = ""
            if rates and who != gencalc.KILLER:
                right = f"{rates[who]:.2f} c/s"
            elif not rates and (who == gencalc.KILLER) == killer_area:
                right = self._calc_number_text(area, metric, gencalc.number(d, area, metric, team, killer, scen, who))
            clip, survivor = self._calc_clip, who != gencalc.KILLER
            cards.append({"who": who, "title": title, "short": short, "share": share, "right": right,
                          "clip": "" if clip is None else clip[1 if clip[0] == "build" else 2],
                          "copy": survivor and any(v.get() != NONE for v in (*perks, item, *addons)), "paste": self._calc_clip_to(who) is not None,
                          "pastes": {p[:2] for p in places if self._calc_clip_to(who, p[:2]) is not None}, "places": [
                (kind, i, "" if v.get() == NONE else v.get(),
                 None if v.get() == NONE else self._calc_pic(v.get(), kind, who), what) for kind, i, v, what in places]})
        return {"cards": cards, "place": self._calc_place}

    def _calc_shelf(self, d, area, metric, team, killer, scen, subject) -> tuple:
        """The shelf for the place picked, and its effects by name."""
        who, kind, slot = self._calc_place
        names = self._calc_shelf_names()
        mine = who == gencalc.KILLER
        b = killer if mine else team[who]
        perks, item, _addons = self._calc_places(who)
        if kind == "perk":                                   # the place counts as empty: what is in it is measured too
            at = sum(1 for v in perks[:slot] if v.get() != NONE)
            b = replace(b, perks=tuple(p for i, p in enumerate(b.perks) if i != at)) if perks[slot].get() != NONE else b
        elif kind == "addon":
            b = replace(b, addons=tuple(a for a in b.addons if a != self._calc_var().get()))
        elif not mine:
            b = gencalc.carry(d, replace(b, addons=()), "")
        whose = _("Killer") if mine else _("Survivor {n}", n=who + 1)
        if mine and kind == "item":
            effects = [gencalc.Effect(n, "") for n in names]
        else:
            effects = gencalc.shelf(d, area, metric, team if mine else [b if i == who else s for i, s in enumerate(team)],
                                    b if mine else killer, scen, who, kind, names, subject)
        top = max((abs(e.delta) for e in effects if e.state == "acts"), default=0.0) or 1.0
        tiles = []
        for e in effects:
            value, word, level = "", _(NO_NUMBER[e.state]) if e.state in NO_NUMBER else "", ""
            if e.state in ("acts", "row"):
                value = effect_value(self._calc_kind(area, e.row), e.delta)
                level = "ok" if e.good else "err"
                if e.state == "row":
                    word = self._calc_row(e.row)
                elif e.subject not in (subject, gencalc.KILLER) and area != gencalc.REPAIR:
                    value = f"S{e.subject + 1} {value}"
            elif e.state == "" and mine:
                word = f"{d.killers[e.name].get('speed', 0):.2f} m/s" if d.killers[e.name].get("speed") else ""
            tiles.append((e.name, self._calc_local(e.name, kind), self._calc_pic(e.name, kind, who), e.state,
                          abs(e.delta) / top if e.state == "acts" else 0.0, value, level, word))
        title = {"perk": _("Perk für {who}, Platz {n}", who=whose, n=slot + 1),
                 "addon": _("Add-on für {who}, Platz {n}", who=whose, n=slot + 1),
                 "item": _("Killer wählen") if mine else _("Item für {who}", who=whose)}[kind]
        empty = ""
        if not names:
            empty = _("Zuerst oben den Killer wählen – seine Add-ons stehen dann hier.") if mine else \
                _("Für dieses Item gibt es keine Add-ons.") if item.get() != NONE else \
                _("Zuerst ein Item wählen – seine Add-ons stehen dann hier.")
        shown = self._calc_pick or self._calc_var().get()
        if shown == NONE or shown not in names:
            shown = tiles[0][0] if tiles and tiles[0][3] in ("acts", "zero", "row") else ""
        tips = {e.name: self._calc_tip(e, kind, who, area, metric) for e in effects}
        return ({"title": title, "tiles": tiles, "tips": tips, "tab": kind, "red": mine, "pick": shown, "only": self._calc_only, "puts": self._calc_puts,
                 "empty": empty,
                 "tabs": [("perk", _("Perks"), ""), ("item", *((_("Killer"), _("Items")) if mine else (_("Items"), _("Killer")))),
                          ("addon", _("Add-ons"), "")]},
                {e.name: e for e in effects})

    def _calc_words(self, e, kind: str, who: int, area: str, metric: str) -> tuple:
        """(what a thing does to the result as (before, number, after), its level, what it does in the game)."""
        d, name = self._calc_data(), e.name
        labels, ids = self._calc_metric_list
        what = labels[ids.index(metric)]
        level, says = "", ("", "", "")
        if e.state in ("acts", "row"):
            level = "ok" if e.good else "err"
            row_kind = self._calc_kind(area, e.row)
            if e.state == "row":
                what = self._calc_row(e.row)
            if e.subject != gencalc.KILLER and area != gencalc.REPAIR and len(self._calc_now[2]) > 1:
                what = _("Survivor {n}", n=e.subject + 1) + " · " + what
            if row_kind in ("gen", "time"):
                text = N_("Spart {t} bei „{what}“.") if e.delta < 0 else N_("Kostet {t} bei „{what}“.")
                value = unsigned(row_kind, e.delta)                                         # as on its tile, without the sign
            else:
                text, value = N_("Ändert „{what}“ um {t}."), effect_value(row_kind, e.delta)
            before, _mark, after = _(text, t="\0", what=what).partition("\0")
            says = (before, value, after)
        elif e.state == "zero":
            says = (_("Zählt hier mit, ändert mit diesen Builds aber nichts."), "", "")
        elif e.state == "area":
            says = (_("Wirkt nicht auf dieses Ergebnis, sondern in einem anderen Bereich."), "", "")
        elif e.state == "plain":
            says = (_("Ohne berechenbare Wirkung."), "", "")
        elif e.state in ("open", "none"):
            says = (perkinfo.reason(name, current()) or _(NO_NUMBER[e.state]), "", "")
        elif d.killers.get(name, {}).get("speed"):
            says = (_("Grundgeschwindigkeit") + ": ", f"{d.killers[name]['speed']:.2f} m/s", "")
        does = perkinfo.effect(name.split(" (")[0], current()) if kind == "perk" else ""
        if kind == "addon" and who != gencalc.KILLER and area == gencalc.REPAIR:
            does = addon_text(d.item_addons.get(name, {}), d)
        return says, level, does

    def _calc_tip(self, e, kind: str, who: int, area: str, metric: str) -> Tip:
        """The tooltip of a thing on the shelf or in a build: its names, what it does, what that does to the result – the
        sentences of the card beside the shelf."""
        says, level, does = self._calc_words(e, kind, who, area, metric)
        local, mine = self._calc_local(e.name, kind), who == gencalc.KILLER
        tip = Tip("\n".join(x for x in (f"{e.name} – {local}" if local else e.name, does, "".join(says)) if x))
        what = {"perk": _("Perk"), "addon": _("Add-on"), "item": _("Killer") if mine else _("Item")}[kind]
        whose = _("Killer") if mine else _("Survivor {n}", n=who + 1)
        tip.card = {"kind": kind, "name": e.name, "local": local, "path": self._calc_pic(e.name, kind, who), "red": mine,
                    "what": what if what == whose else f"{what} · {whose}", "does": does, "says": says, "level": level, "order": (),
                    "note": "", "tiny": e.state in ("acts", "row") and "< " in says[1]}
        return tip

    def _calc_detail(self, area, metric, shelf, effects, scen) -> dict:
        """What the card beside the shelf says about the thing picked."""
        d, (who, kind) = self._calc_data(), self._calc_place[:2]
        name, mine = shelf["pick"], who == gencalc.KILLER
        if not name:
            return {"name": "", "local": "", "pic": None, "kind": kind, "red": mine, "says": (shelf["empty"] or _(
                "Auf ein Feld klicken: hier steht, was es bringt."), "", ""), "level": "", "does": "", "basis": ""}
        says, level, does = self._calc_words(effects[name], kind, who, area, metric)
        basis = ""
        real = gencalc.calc_name(d, name)
        if area == gencalc.REPAIR and kind == "perk" and not mine:
            entry = d.survivor.get(real) or {}
            if entry.get("kind") in GREAT_KINDS or entry.get("chance_per_token"):
                basis = _("Rechnet mit {n} % Great Skill Checks.", n=f"{scen.great * 100:g}")
        elif mine and kind == "perk" and self._calc_counts_what(name):
            basis = _("Anzahl = {what}", what=self._calc_counts_what(name))
        elif not mine and area != gencalc.REPAIR and self.calc_tokens[who][2].get():
            basis = _("Tokens: {names}", names=self.calc_tokens[who][2].get())
        return {"name": name, "local": self._calc_local(name, kind), "pic": self._calc_pic(name, kind, who), "kind": kind, "red": mine,
                "says": says, "level": level, "does": does, "basis": basis}

    def _calc_gains(self, d, area, metric, team, killer, scen, subject) -> tuple:
        """("Was bringt am meisten?": everything chosen with what it brings now, the largest first; {its place: its tooltip})."""
        where = {}
        for who in (*range(len(team)), gencalc.KILLER):
            perks, _item, addons = self._calc_places(who)
            where[(who, "perk")] = [i for i, v in enumerate(perks) if v.get() != NONE]
            where[(who, "addon")] = [i for i, v in enumerate(addons) if v.get() != NONE]
        rows, tips = [], {}
        power = self._calc_places(gencalc.KILLER)[1].get()
        if power != NONE:
            tips[(gencalc.KILLER, "item", 0)] = self._calc_tip(gencalc.Effect(power, ""), "item", gencalc.KILLER, area, metric)
        for g in gencalc.gains(d, area, metric, team, killer, scen, subject):
            place = (g.who, g.kind, 0 if g.kind == "item" else where[(g.who, g.kind)][g.slot])
            name, e = self._calc_var(place).get(), g.effect
            tips[place] = self._calc_tip(replace(e, name=name), g.kind, g.who, area, metric)
            tag = _("Killer") if g.who == gencalc.KILLER else f"S{g.who + 1}"
            text, level = "±0", ""
            if e.state in ("acts", "row"):
                text, level = effect_value(self._calc_kind(area, e.row), e.delta), "ok" if e.good else "err"
                if e.state == "row":
                    tag += " · " + self._calc_row(e.row)
            self._calc_gained.append(g)
            rows.append((place, name, tag, self._calc_pic(name, g.kind, g.who), text, level))
        return {"title": _("Was bringt am meisten?"), "rows": rows, "place": self._calc_place, "tips": tips,
                "empty": _("Noch nichts gewählt. Was in den Builds steckt, erscheint hier nach seiner Wirkung sortiert.")}, tips

    # ---------------------------------------------------------------- FSC-0125: what the page says by itself
    def _calc_more_views(self, out, d, area, metric, team, killer, scen, subject):
        """What the drawn parts show beyond the numbers: the sentence, the areas of the shelf, the marks on the places, the
        bars of what brings most, the proposals and the assumptions that matter."""
        works = {}

        def acts_in(name):                                   # 180 perks ask, most of them on every change
            if name not in works:
                works[name] = calcadvice.works_in(d, name)
            return works[name]
        # every name one of them can have and how many there are at most: another area moves nothing (qt_calc.FiguresView)
        compared = [_("Build A"), _("Unterschied")] if self._calc_now[5] else []
        out["figures"] = {"figures": out["result"]["figures"], "most": FIGURES + len(compared), "names": [_(t) for t in FIGURE_NAMES] + compared}
        out["says"] = {"text": self._calc_sentence(d, area, metric, team, killer, scen, subject)}
        out["shelf"].update(self._calc_shelf_areas(d, area, team, killer, acts_in, out["shelf"]))
        tips = out["builds"]["tips"]
        for card in out["builds"]["cards"]:
            marks, who = card.setdefault("marks", {}), card["who"]
            for kind, slot, name, _pic, _what in card["places"]:
                if not name or kind == "addon" or kind == "item" and who == gencalc.KILLER:
                    continue
                if kind == "perk" and area not in acts_in(name):
                    marks[(kind, slot)] = ("off", "", _("wirkt hier nicht"))
                    continue
                known = gencalc.calc_name(d, name) if kind == "perk" else name
                share, order = calcadvice.share_in(d, area, team, killer, scen, who, known)
                if kind == "perk" and share < 1.0:
                    marks[(kind, slot)] = ("part", PARTLY.get(share, f"{share * 100:g} %"), _("zählt hier nur zu {p} %", p=f"{share * 100:g}"))
                if len(order) > 1 and (who, kind, slot) in tips:
                    tips[(who, kind, slot)] = self._calc_order(d, who, order, known, tips[(who, kind, slot)], area)
        sizes = [abs(x.effect.delta) if x.effect.state == "acts" else 0.0 for x in self._calc_gained]
        top = max(sizes, default=0.0) or 1.0
        def idle(x) -> bool:
            return not x.effect.delta and (x.kind != "perk" or area not in acts_in(x.effect.name))
        out["gains"]["rows"] = [(*r[:4], _("wirkt hier nicht") if idle(x) else r[4], r[5], size / top)
                                for r, x, size in zip(out["gains"]["rows"], self._calc_gained, sizes)]
        self._calc_levers_show(d, area, metric, team, killer, scen)
        self._calc_advice_ask(area, metric, team, killer, scen, subject)
        out["advice"] = self._calc_advice_rows()

    def _calc_order(self, d, who: int, order, this: str, tip: Tip, area: str) -> Tip:
        """``tip`` with the order in which things count in the build of ``who``, one a line, ``this`` one marked; a teammate's with
        whose it is – "2. Prove Thyself (Survivor 1): 50 %" (the user: „evtl wenn man drüber hoverd zeigt es die reihenfolge an“).
        What saves next to nothing says why: the next one takes its place."""
        def has(i):
            perks, item, _addons = self._calc_places(i)
            return {item.get(), *(gencalc.calc_name(d, v.get()) for v in perks)}
        out, rows, items = [_("Reihenfolge – das Stärkste zählt ganz:")], [], gencalc.item_names(d)
        near = next((g for g in self._calc_groups() if who in g), ()) if area == gencalc.REPAIR else range(len(self.calc_surv))
        for n, (name, share) in enumerate(order, 1):
            other = None if name in has(who) or who == gencalc.KILLER else \
                next((i for i in near if i != who and name in has(i)), None)
            whose = "" if other is None else " (" + _("Survivor {n}", n=other + 1) + ")"
            out.append(f"{n}. {calcadvice.shown(name)}{whose}: {share * 100:g} %" + (" ◂" if name == this else ""))
            kind = "item" if name in items else "perk"
            rows.append({"name": calcadvice.shown(name), "whose": whose.strip(" ()"), "share": share, "this": name == this, "kind": kind,
                         "path": self._calc_pic(calcadvice.shown(name), kind, who), "red": who == gencalc.KILLER})
        at, note = next((i for i, r in enumerate(rows) if r["this"]), len(rows)), ""
        if tip.card["tiny"] and at + 1 < len(rows) and rows[at + 1]["share"] < rows[at]["share"]:
            after = rows[at + 1]
            note = _("Ohne {name} zählt {other} mehr: {a} % statt {b} %.", name=rows[at]["name"], other=after["name"],
                     a=f"{rows[at]['share'] * 100:g}", b=f"{after['share'] * 100:g}")
        new = Tip("\n".join([tip, *([note] if note else []), *out]))
        new.card = {**tip.card, "order": tuple(rows), "title": out[0].rstrip(":："), "note": note}
        return new

    def _calc_sentence(self, d, area, metric, team, killer, scen, subject) -> str:
        """The number in words: who brings most, what the other side costs, what is still free."""
        x = calcadvice.summary(d, area, metric, team, killer, scen, self._calc_gained, subject)
        repair, says = area == gencalc.REPAIR, []

        def size(delta) -> str:
            return (unsigned if repair else effect_value)(self._calc_kind(area, metric), delta)
        if x.best:
            says.append(_("{name} spart am meisten: {t}.", name=x.best[0], t=size(x.best[1])) if repair else
                        _("{name} hilft am meisten: {t}.", name=x.best[0], t=size(x.best[1])))
        else:
            says.append(_("Keiner der gewählten Perks hilft hier.") if x.chosen else _("Noch kein Perk gewählt."))
        if repair and x.cost > 0.5:
            if x.worst:
                what = x.worst[0] or (_("den Kick an jedem Generator") if scen.kicks == 1 else
                                      _("die {n} Kicks an jedem Generator", n=scen.kicks))
                says.append(_("Der Killer kostet {t}, das meiste durch {what}.", t=gencalc.fmt(x.cost), what=what))
            else:
                says.append(_("Der Killer kostet {t}.", t=gencalc.fmt(x.cost)))
        elif not repair and x.worst:
            says.append(_("{name} bremst am meisten: {t}.", name=x.worst[0], t=size(x.worst[1])))
        groups = self._calc_groups() if repair and metric != "split" else []
        if len(groups) > 1:
            says.append(_("An getrennten Generatoren: {groups}.", groups=" · ".join(
                (f"{GENERATORS[k]} = " + " + ".join(f"S{i + 1}" for i in g)).replace(" ", "\u00a0") for k, g in enumerate(groups))))
        if x.free:
            says.append(_("Freie Perk-Plätze beim Killer: {n}.", n=x.free) if d.areas[area]["side"] == "K" else
                        _("Freie Perk-Plätze bei den Survivorn: {n}.", n=x.free))
        return " ".join(says)

    @staticmethod
    def _calc_area_name(area: str, group: bool = False) -> str:
        """The short name of an area; ``group``: below the heading "Killer"."""
        return _("Bewegung") if group and area == "k_move" else _(SHORT_AREAS[area])

    def _calc_shelf_areas(self, d, area, team, killer, acts_in, shelf) -> dict:
        """The areas above the shelf, each with how many of the chosen perks act there, and where the perks act that do
        nothing here."""
        many = calcadvice.counts(d, team, killer)
        groups = [(title, [(a, self._calc_area_name(a, True), many[a], a == area,
                            _(AREAS[a]) + "\n" + _("So viele der gewählten Perks wirken hier: {n}", n=many[a]))
                           for a in self.calc_area_ids if d.areas[a]["side"] == side])
                  for title, side in ((_("Survivor"), "S"), (_("Killer"), "K"))]
        tiles = shelf["tiles"]
        if shelf["tab"] == "perk":
            tiles = [(*t[:7], ", ".join(self._calc_area_name(a) for a in acts_in(t[0])) or t[7]) if t[3] == "area" else t for t in tiles]
        return {"areas": groups, "tiles": tiles,
                "hint": _("Wähle, wobei es helfen soll. Die Zahl sagt, wie viele der gewählten Perks dort wirken."),
                "heads": {"area": (_("Ohne Wirkung auf „{area}“", area=self._calc_area_name(area)), _("Sie wirken anderswo.")),
                          "none": (_("Nicht berechnet"), _("Kein Einfluss auf ein Tempo oder eine Zeit, oder ohne belegte Zahl."))}
                if shelf["tab"] == "perk" else {}}

    # ---- the assumptions that change the result most
    def _calc_levers_show(self, d, area, metric, team, killer, scen):
        """Which assumptions stand beside the shelf. One that is still among the most important keeps its place, and so does the
        one just changed – a choice never becomes another one under the mouse."""
        repair = area == gencalc.REPAIR
        self.calc_levers.configure(text=_("Annahmen, die dieses Ergebnis am meisten ändern") if repair else _("Annahmen"))
        found = {}
        if repair:
            asked = {}
            for key, (v, choices, labels) in self.calc_opts.items():
                unit = 0.01 if key in PERCENT_OPTS else 1
                asked[key] = ([c * unit for c in choices], labels.index(v.get()) if v.get() in labels else 0)
            order = calcadvice.levers(d, metric, team, killer, scen, asked)
            found = {x.key: x for x in order}
            keys = [x.key for x in order][:LEVERS]
            if self._calc_lever_last in found and self._calc_lever_last not in keys:
                keys[-1] = self._calc_lever_last
            old = [k if k in keys else None for k in self._calc_lever_keys] or [None] * LEVERS
            new = iter(k for k in self.calc_opts if k in keys and k not in old)
            self._calc_lever_keys = [k or next(new) for k in (old + [None] * LEVERS)[:LEVERS]]
        else:
            self._calc_lever_keys = []
        for i, (r, name, box, value, hint) in enumerate(self.calc_lever_rows):
            key = self._calc_lever_keys[i] if repair else "n" if i == 0 else ""
            if bool(key) != bool(r.winfo_manager()):
                r.pack(side="left") if key else r.pack_forget()
            if not key:
                continue
            var, labels = (self.calc_n_var, ["1", "2", "3", "4"]) if key == "n" else self.calc_opts[key][::2]
            name.set(_(OPT_NAMES[key]))
            box._dbdms_name = name.get()
            if list(box.cget("values") or ()) != labels:
                box.configure(values=labels)
            value.set(var.get())
            x = found.get(key)
            if x is None:
                hint.set(_("So viele Builds zählen mit."))
            elif abs(x.delta) < 0.05:
                hint.set(_("ändert hier nichts"))
            else:
                t = unsigned("gen", x.delta)
                hint.set(_("Mit {v}: {t} schneller", v=labels[x.index], t=t) if x.delta < 0 else
                         _("Mit {v}: {t} langsamer", v=labels[x.index], t=t))

    def _calc_lever_set(self, k: int):
        key = self._calc_lever_keys[k] if self._calc_lever_keys else "n"
        self._calc_lever_last = key
        (self.calc_n_var if key == "n" else self.calc_opts[key][0]).set(self.calc_lever_rows[k][3].get())
        self._calc_changed()

    # ---- the proposals: counted in a thread, taken only while they fit what is chosen
    def _calc_advice_ask(self, area, metric, team, killer, scen, subject):
        who = self._calc_place[0]
        if area == gencalc.REPAIR and who != gencalc.KILLER:
            who = 0                                          # one number for the whole team: whoever is picked
        key = repr((area, metric, who, subject, team, killer, scen))
        if key == self._calc_advice_key:
            return
        self._calc_advice_key = key
        self._calc_advice_job = job = self._calc_advice_job + 1          # whatever is still being counted: stop
        if key in self._calc_advices:
            self._calc_advice = (area, self._calc_advices[key])
            return
        if self._calc_advice is not None and self._calc_advice[0] != area:
            self._calc_advice = None
        events = getattr(self, "events", None)
        if events is None:
            return
        d = self._calc_data()

        def run():
            time.sleep(ADVICE_WAIT_S)
            try:
                got = None if job != self._calc_advice_job else calcadvice.advise(
                    d, area, metric, team, killer, scen, who, subject, stop=lambda: job != self._calc_advice_job)
            except Exception:                                # no proposals, never a dead page
                log.exception("Rechner: Vorschläge")
                got = calcadvice.Advice()
            if got is not None:
                events.put(("calc", key, area, got))
        threading.Thread(target=run, daemon=True, name="calc-advice").start()

    def _calc_advised(self, key: str, area: str, got):
        """The thread's answer; one for what was chosen before is dropped."""
        if key != self._calc_advice_key:
            return
        while len(self._calc_advices) >= ADVICE_KEPT:
            del self._calc_advices[next(iter(self._calc_advices))]
        self._calc_advices[key] = got
        self._calc_advice = (area, got)
        if self._calc_seen is not None:
            self._calc_seen[1]["advice"] = self._calc_advice_rows()

    def _calc_when(self, name: str, area: str, row: str = "") -> str:
        return condition_text(self._calc_data(), name, area, row, self._calc_count_default(name)
                              if self._calc_known(name, "K") else 0)

    def _calc_advice_rows(self) -> dict:
        """What the card "Vorschläge" shows: [{"kind", "title", "says": (before, number, after), "when", "button", "tip"}]."""
        rows, busy = [], self._calc_advice_key not in self._calc_advices
        if self._calc_undo and self._calc_undo["after"] == self._calc_snapshot():
            rows.append({"kind": "undo", "title": self._calc_undo["title"], "says": (self._calc_undo["says"], "", ""), "when": "",
                         "button": _("Rückgängig"), "tip": _("Setzt die Builds zurück auf den Stand davor.")})
        area, got = self._calc_advice or ("", None)
        if got is not None:
            fmt = self._calc_number_text
            metric = self._calc_metric(area, self._calc_now[3])
            if got.fill:
                x, n = got.fill, len(got.fill.puts)
                who = x.who[0]
                title = _("Freie Plätze des Killers füllen ({n})", n=n) if x.side == "K" else \
                    _("Freie Survivor-Plätze füllen ({n})", n=n) if len(x.who) > 1 or len(self._calc_now[2]) == 1 else \
                    _("Freie Plätze von Survivor {i} füllen ({n})", i=who + 1, n=n)
                whens = {name: self._calc_when(name, area, "" if area == gencalc.REPAIR else metric) for _w, name in x.puts}
                short = list(dict.fromkeys(w for w in whens.values() if w))
                rows.append({"kind": "fill", "title": title, "says": self._calc_becomes(
                    _("Gute Perks für „{area}“: {a} wird {b}.", area=self._calc_area_name(area), a=fmt(area, metric, x.before), b="\0"),
                    fmt(area, metric, x.after)), "when": self._calc_when_line(short), "button": _("Füllen"),
                    "tip": "\n".join([_("Setzt diese Perks ein:")] + [
                        (_("Killer") if w == gencalc.KILLER else _("Survivor {n}", n=w + 1)) + f": {name}" + (
                            f" ({whens[name]})" if whens[name] else "") for w, name in x.puts])})
            if got.swap:
                x = got.swap
                title = _("{name} bringt hier wenig", name=x.old) if x.weight >= 1 else _("{name} zählt nur halb", name=x.old) \
                    if x.weight == 0.5 else _("{name} zählt nur zu {p} %", name=x.old, p=f"{x.weight * 100:g}")
                why = _("{name} ist der grössere Bonus.", name=x.bigger) + " " if x.bigger and x.who != gencalc.KILLER else ""
                rows.append({"kind": "swap", "title": title, "says": self._calc_becomes(
                    why + _("{name} stattdessen: {a} wird {b}.", name=x.new, a=fmt(area, metric, x.before), b="\0"),
                    fmt(area, metric, x.after)),
                    "when": self._calc_when_line([self._calc_when(x.new, area, "" if area == gencalc.REPAIR else metric)]),
                    "button": _("Tauschen"), "tip": _("Setzt {new} an die Stelle von {old} bei {who}.", new=x.new, old=x.old, who=_(
                        "Killer") if x.who == gencalc.KILLER else _("Survivor {n}", n=x.who + 1))})
            if got.elsewhere:
                x = got.elsewhere
                row = self._calc_metric_name(x.row) if x.area == gencalc.REPAIR else self._calc_row(x.row)
                rows.append({"kind": "show", "title": _("{name} wirkt hier nicht", name=x.name), "says": self._calc_becomes(
                    _("Es wirkt bei „{area}“: {row} {b} statt {a}.", area=self._calc_area_name(x.area), row=row, b="\0",
                      a=fmt(x.area, x.row, x.without)), fmt(x.area, x.row, x.now)),
                    "when": self._calc_when_line([self._calc_when(x.name, x.area, "" if x.area == gencalc.REPAIR else x.row)]),
                    "button": _("Anzeigen"), "tip": _("Öffnet den Bereich „{area}“.", area=_(AREAS[x.area]))})
        if not rows:
            rows.append({"kind": "", "title": "", "says": (
                _("Rechnet …") if busy else self._calc_no_advice(), "", ""), "when": "", "button": "", "tip": ""})
        return {"title": _("Vorschläge"), "rows": rows[:3], "busy": busy,
                "buttons": [_("Rückgängig"), _("Füllen"), _("Tauschen"), _("Anzeigen")]}

    def _calc_no_advice(self) -> str:
        """Why there is no proposal; beside a sentence that counts free places it says why none of them is filled."""
        _st, area, team, killer = self._calc_now[:4]
        who = gencalc.KILLER if self._calc_data().areas[area]["side"] == "K" else self._calc_subject
        mine, others = calcadvice.room(area, team, killer, who)
        if mine:
            return _("Für die freien Plätze gibt es hier keinen Perk, der hilft.")
        if others:
            return _("{who} hat keinen freien Platz mehr. Wähle einen freien Platz bei einem anderen Survivor.",
                     who=_("Survivor {n}", n=who + 1))
        return _("Für diese Builds gibt es hier nichts vorzuschlagen.")

    @staticmethod
    def _calc_becomes(text: str, number: str) -> tuple:
        before, _mark, after = text.partition("\0")
        return before, number, after

    @staticmethod
    def _calc_when_line(whens: list) -> str:
        """The conditions of a proposal in one line; more than three: the rest as a number (its tooltip names them all)."""
        whens = [w for w in whens if w]
        if not whens:
            return _("Gilt immer.")
        more = len(whens) - 3 if len(whens) > 3 else 0
        return _("Bedingung: {what}", what=" · ".join(sorted(whens, key=len)[:3] + ([_("+ {n} weitere", n=more).replace(" ", "\u00a0")] if more else [])))

    def _calc_snapshot(self) -> tuple:
        """Everything that stands in the builds, place by place."""
        places = [self._calc_places(who) for who in (*range(len(self.calc_surv)), gencalc.KILLER)]
        return tuple(v.get() for perks, item, addons in places for v in (*perks, item, *addons)) + \
            tuple(nv.get() for _v, nv, _mv in self.calc_kill)

    def _calc_restore(self, values: tuple):
        places = [self._calc_places(who) for who in (*range(len(self.calc_surv)), gencalc.KILLER)]
        vars_ = [v for perks, item, addons in places for v in (*perks, item, *addons)] + [nv for _v, nv, _mv in self.calc_kill]
        for v, value in zip(vars_, values):
            v.set(value)

    def _calc_advice_act(self, value):
        """A button of the card "Vorschläge": "fill", "swap", "show" or "undo". Nothing while newer ones are being counted."""
        kind = value[0]
        if kind == "undo":
            if self._calc_undo and self._calc_undo["after"] == self._calc_snapshot():
                undo, self._calc_undo = self._calc_undo, None
                self._calc_restore(undo["before"])
                for v, value in undo.get("rest", ()):
                    v.set(value)
                if undo.get("compare"):
                    self.settings.set("calc", {**self._calc_read(), "compare": undo["compare"]})
                self._calc_pick = ""
                self._calc_changed()
            return
        self._calc_view()                                    # (what was chosen since the click was drawn counts)
        got = self._calc_advices.get(self._calc_advice_key)
        x = getattr(got, {"fill": "fill", "swap": "swap", "show": "elsewhere"}.get(kind, ""), None) if got is not None else None
        if x is None:
            return
        if kind == "show":
            self._calc_metrics[x.area] = x.row
            self._calc_place, self._calc_subject = (x.who, "perk", self._calc_slot_of(x.who, x.slot)), max(0, x.subject)
            self._calc_area_pick(x.area)
            return
        before = self._calc_snapshot()
        if kind == "fill":
            for who, name in x.puts:
                self._calc_set_perk(who, next(i for i, v in enumerate(self._calc_places(who)[0]) if v.get() == NONE), name)
            title, says = _("Eingesetzt ({n})", n=len(x.puts)), ", ".join(dict.fromkeys(name for _w, name in x.puts))
        else:
            self._calc_set_perk(x.who, self._calc_slot_of(x.who, x.slot), x.new)
            title, says = _("Getauscht"), _("{new} statt {old}", new=x.new, old=x.old)
        self._calc_undo = {"before": before, "after": self._calc_snapshot(), "title": title, "says": says}
        self._calc_pick = ""
        self._calc_changed()

    def _calc_slot_of(self, who: int, nth: int) -> int:
        """The place of the ``nth`` perk of a build: empty places are none of the arithmetic's."""
        full = [i for i, v in enumerate(self._calc_places(who)[0]) if v.get() != NONE]
        return full[nth] if nth < len(full) else 0

    def _calc_set_perk(self, who: int, slot: int, name: str):
        self._calc_places(who)[0][slot].set(name)
        if who == gencalc.KILLER:                            # with its usual count, as everywhere
            self.calc_kill[slot][1].set(str(self._calc_count_default(name)))
