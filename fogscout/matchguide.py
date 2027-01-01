"""FSC-0095: the guide that sets up the official match data – its steps, texts and what counts as done (no window here:
qt_matchguide shows it, app_stats connects it).

The program sees neither the browser nor Tampermonkey, the switch in the browser or the login: the steps before the last
one are the user's word („Weiter“) and never look checked. Only a file the program has read makes the last
step green. It never goes online itself; its links open in the user's browser, and none of them while DBD runs."""
from __future__ import annotations

import os
from dataclasses import dataclass

from . import official
from .i18n import N_, _

STEPS = ("why", "browser", "switch", "script", "login", "wait")
JOINED = {"tampermonkey": "browser"}      # a step of 1.64 that is part of another one now
BROWSERS = (("chrome", "Chrome"), ("edge", "Edge"), ("firefox", "Firefox"), ("other", N_("Anderer")))
SITE = "https://www.tampermonkey.net/"
# what the guide's buttons open (app_stats._match_guide_link: one way for all of them, shut while DBD runs)
LINKS = {"tampermonkey": SITE, "help": SITE + "faq.php?q=Q209", "stats": official.URL,
         "resave": official.URL + official.RESAVE_HASH, "script": official.SCRIPT_URL}
HELP_AFTER_S = 120.0              # nothing came for this long: „Es kommt nichts an?“
TICK_MAX_S = 5.0                  # a longer pause between two looks (the PC slept) is not waiting
UNREADABLE_LOOKS = 2              # a file still being written is unreadable once, not twice in a row

TITLES = {
    "why": N_("Genaue Kills, Escapes und Bloodpoints"),
    "browser": N_("Welchen Browser benutzt du?"),
    "switch": N_("Schalter im Browser umlegen"),
    "script": N_("Skript installieren"),
    "login": N_("Auf der Stats-Seite anmelden"),
    "wait": N_("Warten auf deine Matches"),
}
LEADS = {
    "why": N_("Serien zählt Fog Scout auch ohne diese Daten. Die genauen Zahlen stehen auf der Stats-Seite von Dead by "
              "Daylight. Dein Browser speichert sie in eine Datei, und Fog Scout liest sie."),
    "browser": N_("Nimm den, mit dem du dich auf der Stats-Seite anmeldest. Die nächsten Schritte passen dann dazu."),
    "switch": N_("Ohne diesen Schalter passiert nichts."),
    "script": N_("Das Skript liest nur mit, was die Stats-Seite selbst lädt. Es fragt nichts zusätzlich ab und speichert "
                 "keine Namen anderer Spieler."),
    "login": N_("Nimm das Konto, mit dem du spielst."),
    "wait": "",
}
CHOOSE = N_("Wähle zuerst einen Browser. Danach steht hier, wie es weitergeht.")
# below the browsers, as soon as one is chosen (test round 1.65: not on a page of its own)
ADD = (N_("Tampermonkey hinzufügen"), N_("Tampermonkey ist eine Erweiterung für den Browser. Sie führt das kleine Skript aus, das deine "
                                        "Matches speichert."))
OTHER_BROWSER = N_("Öffnet sich ein anderer Browser als deiner, kopiere die Adresse dorthin.")
POINTS = {
    "why": (N_("Das Einrichten dauert ein paar Minuten und ist nur einmal nötig."),
            N_("Dein Login bleibt im Browser, Fog Scout sieht ihn nie."),
            N_("Lass Fog Scout neben dem Browser offen. Schliesst du die Anleitung, geht es später beim selben Schritt "
               "weiter.")),
    "browser": (N_("„Tampermonkey öffnen“ klicken."), OTHER_BROWSER,
                N_("Auf der Seite deinen Browser wählen und die Erweiterung hinzufügen.")),
    "script": (N_("„Skript installieren“ klicken."),
               N_("Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken."),
               N_("Zeigt der Browser nur Text? Dann fehlt Tampermonkey oder der Schalter ist aus. Geh zurück zu Schritt 2 "
                  "oder 3.")),
    "login": (N_("„Stats-Seite öffnen“ klicken und dich dort anmelden."), OTHER_BROWSER,
              N_("Warten, bis deine Matches zu sehen sind. Das Skript speichert sie dann von selbst.")),
    "wait": (),
}
# The switch, per browser: (address of the page with the extensions or "", what to do there). Looked up on 29.12.2026
# (Chrome's and Mozilla's own pages, Tampermonkey's help); the names differ between versions, so both switches are named.
_CHROMIUM = (N_("Die Adresse kopieren und oben im Browser einfügen: {address}"),
             N_("Bei Tampermonkey auf „Details“ klicken."),
             N_("„Nutzerscripts zulassen“ einschalten, auf Englisch „Allow User Scripts“."),
             N_("Gibt es diesen Schalter nicht: auf der Seite der Erweiterungen den „Entwicklermodus“ einschalten, auf "
                "Englisch „Developer mode“."))
SWITCH = {
    "chrome": ("chrome://extensions", _CHROMIUM),
    "edge": ("edge://extensions", _CHROMIUM),
    "firefox": ("about:addons", (_CHROMIUM[0], N_("Auf Tampermonkey klicken und „Berechtigungen“ öffnen."),
                                 N_("Nutzerskripte erlauben. Fragt Firefox schon beim Hinzufügen danach: zustimmen."))),
    "other": ("", (N_("Die Seite der Erweiterungen öffnen und Tampermonkey suchen."),
                   N_("Den Schalter für Nutzerskripte einschalten („Allow User Scripts“) oder den Entwicklermodus "
                      "(„Developer mode“)."),
                   N_("Nichts davon zu finden? Die Hilfe von Tampermonkey zeigt den Weg."))),
}
# the other way to the script: said until the button for it was clicked, then what to do with it
COPY_NOTE = N_("Klappt das nicht, oder öffnet sich ein anderer Browser als deiner? Dann nimm „Skript kopieren“.")
COPIED = N_("Kopiert. In Tampermonkey „Neues Skript erstellen“ wählen, alles ersetzen (Strg+A, Strg+V) und mit Strg+S speichern.")
OLD_NAME = N_("Lösch danach in Tampermonkey das alte Skript „DbD Map Scout – match export“, sonst speichern beide.")
NOT_OPENED = N_("Die Seite liess sich nicht öffnen. Nimm „Skript kopieren“.")
SWITCH_NOTE = N_("Je nach Version des Browsers heissen die Schalter etwas anders.")
# „Es kommt nichts an?“, the likeliest cause first; the last one names the folder
HELP = (N_("Ist der Schalter aus Schritt 3 an? Danach die Stats-Seite neu laden."),
        N_("Ist das Skript in Tampermonkey vorhanden, eingeschaltet und ganz eingefügt?"),
        N_("Bist du auf der Stats-Seite angemeldet, und zeigt sie Matches?"),
        N_("Schon früher einmal eingerichtet? Dann speichert das Skript nur neue Matches. „Alle Matches neu speichern“ holt "
           "alle noch einmal."),
        N_("Speichert dein Browser woanders? Fog Scout schaut in diesen Ordner: {folder}"))
AFTER_GAME = N_("Weiter nach dem Spiel: Solange Dead by Daylight läuft, öffnet Fog Scout keine Seite.")


@dataclass(frozen=True)
class Result:
    """What the first file that was read brought."""
    matches: int
    new: int
    undeleted: bool = False
    old_script: bool = False
    old_name: bool = False                # … so old that a new one is a second script for Tampermonkey


def folder_problem(folder: str) -> str:
    """"" – the folder can be looked into; "gone" / "closed" when not (a pulled-out drive, no rights)."""
    try:
        with os.scandir(folder):
            return ""
    except (FileNotFoundError, NotADirectoryError):
        return "gone"
    except (OSError, ValueError):
        return "closed"


class Guide:
    """Where the user is in the guide. ``saved`` = the setting ``official_guide``, ``stored`` = matches known already,
    ``script`` = version of the bundled userscript. The clock (``tick``) and what was read (``took``) come from outside."""

    def __init__(self, saved=None, stored: int = 0, script: int = 0):
        saved = saved if isinstance(saved, dict) else {}
        browser, step = saved.get("browser"), saved.get("step")
        step = JOINED.get(step, step) if isinstance(step, str) else step
        self.browser = browser if isinstance(browser, str) and browser in SWITCH else ""
        self.step = step if isinstance(step, str) and step in STEPS else STEPS[0]
        if not self.browser and self.index > 1:              # the steps after the choice need it
            self.step = STEPS[0]
        self.stored, self.script = stored, script
        self.copied = None                    # the script went into the clipboard: True, False = it could not
        self.no_script_page = False           # the page of the script could not be opened
        self.address = False                  # „Adresse kopieren“ was clicked in this step
        self.opened = None                    # the stats page was opened: True, False = it could not
        self.result = None                    # Result once a file was read: the only thing that is green
        self.foreign = ""                     # name of a file that is not ours
        self._unread, self._unread_n = "", 0
        self._waited, self._last = 0.0, None

    @property
    def index(self) -> int:
        return STEPS.index(self.step)

    def state(self) -> dict:
        """For the settings; done = the next time starts at the front."""
        return {"browser": self.browser, "step": STEPS[0] if self.result else self.step}

    def can_go_on(self) -> bool:
        return self.index < len(STEPS) - 1 and (self.step != "browser" or bool(self.browser))

    def go_on(self):
        if self.can_go_on():
            self.go_to(STEPS[self.index + 1])

    def go_back(self):
        self.go_to(STEPS[max(0, self.index - 1)])

    def go_to(self, step: str):
        if step in STEPS and (self.browser or STEPS.index(step) < 2):
            self.step, self.address = step, False

    def choose(self, browser: str):
        if browser in SWITCH:
            self.browser = browser

    # ---- waiting
    def page_opened(self, ok: bool):
        self.opened = bool(ok)
        self._waited = 0.0

    def waits(self) -> bool:
        return self.step == "wait" and self.result is None

    def tick(self, now: float, playing: bool):
        """``now`` = a clock that never jumps (time.monotonic). Time in the game does not count."""
        last, self._last = self._last, now
        if last is not None and not playing and self.result is None and (self.opened or self.step == "wait"):
            self._waited += min(max(0.0, now - last), TICK_MAX_S)

    def help_due(self) -> bool:
        return self.waits() and (self._waited >= HELP_AFTER_S or self.opened is False)

    @property
    def unreadable(self) -> str:
        return self._unread if self._unread_n >= UNREADABLE_LOOKS else ""

    def took(self, res) -> bool:
        """A look into the folder (official.Taken). True = a file was read, the guide is at its end now."""
        self.foreign = os.path.basename(res.foreign[0]) if res.foreign else ""
        self._unread = os.path.basename(res.unreadable[0]) if res.unreadable else ""
        self._unread_n = self._unread_n + 1 if res.unreadable else 0
        if not res.files:
            return False
        if self.result is not None and res.files == len(res.undeleted) and not res.new:
            return False                      # the one that cannot be deleted, read again: no second news
        self.result = Result(res.matches, res.new, bool(res.undeleted), 0 < res.script < self.script,
                             0 < res.script < official.NAME_SCRIPT)
        self.copied, self.no_script_page = None, False       # said of an earlier step
        self.step = "wait"
        return True


# ---------------------------------------------------------------------------- texts of a step, in the user's language
def title(g: Guide) -> str:
    return _(N_("Geschafft")) if g.result and g.step == "wait" else _(TITLES[g.step])


def lead(g: Guide) -> str:
    if g.step != "wait":
        return _(LEADS[g.step])
    if g.result is None:
        return _("Sobald die Datei da ist, geht es hier von selbst weiter. Fog Scout schaut alle paar Sekunden nach.")
    return _("Ab jetzt reicht es, nach dem Spielen die Stats-Seite zu öffnen. Unter Einstellungen → Match-Daten kann Fog "
             "Scout das übernehmen.")


def points(g: Guide) -> list:
    if g.step == "switch":
        address, lines = SWITCH[g.browser]
        return [_(t, address=address) if "{address}" in t else _(t) for t in lines]
    if g.step == "browser" and not g.browser:
        return []
    return [_(t) for t in POINTS[g.step]]


def _script_news(g: Guide) -> list:
    """What became of the click on „Skript installieren“ or „Skript kopieren“."""
    if g.copied is not None:
        return [("", _(COPIED)) if g.copied else ("err", _("Das Skript liess sich nicht kopieren. Mehr dazu steht im Log."))]
    return [("err", _(NOT_OPENED))] if g.no_script_page else []


def news(g: Guide, playing: bool = False) -> list:
    """[(level, text)] under the points: "ok" only for a file that was read."""
    out = []
    if g.step == "why" and g.stored:
        out.append(("", _("Es sind schon {n} Matches gespeichert. Die Schritte kannst du trotzdem durchgehen.", n=g.stored)))
    if g.step == "browser" and not g.browser:                 # why „Weiter“ cannot be pressed
        out.append(("", _(CHOOSE)))
    if g.step == "switch":
        out.append(("", _(SWITCH_NOTE)))
    if g.step == "script":
        out += _script_news(g) or ([] if playing else [("", _(COPY_NOTE))])       # (in the game AFTER_GAME stands there)
    if g.address:
        out.append(("", _("Adresse kopiert.")))
    if g.opened is False and g.step in ("login", "wait"):
        out.append(("err", _("Die Seite liess sich nicht öffnen. Kopiere die Adresse in deinen Browser.")))
    r = g.result
    if g.step == "wait" and r is not None:
        if not r.matches:
            text = _("Die Verbindung klappt. Auf der Stats-Seite stehen aber noch keine Matches.")
        elif r.new:
            text = _("{n} Matches gelesen, davon {new} neu.", n=r.matches, new=r.new)
        else:
            text = _("{n} Matches gelesen. Alle waren schon bekannt.", n=r.matches)
        out.append(("ok", text))
        if r.undeleted:
            out.append(("warn", _("Die Datei liess sich nicht löschen. Du kannst sie selbst entfernen.")))
        if r.old_script:
            out.append(("warn", _("Dein Skript ist veraltet. Klick auf „Skript installieren“ und bestätige es in Tampermonkey.")))
            if r.old_name:
                out.append(("warn", _(OLD_NAME)))
            out += _script_news(g)
    if g.waits():
        if g.unreadable:
            out.append(("warn", _("{name} ist da, lässt sich aber noch nicht lesen.", name=g.unreadable)))
        if g.foreign:
            out.append(("warn", _("{name} ist keine Match-Datei von Fog Scout – bleibt liegen.", name=g.foreign)))
    if playing and (g.step != "browser" or g.browser) and g.step in ("browser", "switch", "script", "login", "wait") and (g.result is None or g.result.old_script):
        out.append(("warn", _(AFTER_GAME)))
    return out


def help_points(folder: str, problem: str = "") -> list:
    """[(level, text)] of „Es kommt nichts an?“; a folder that is not there comes first."""
    first = {"gone": N_("Diesen Ordner gibt es gerade nicht: {folder}"),
             "closed": N_("Dieser Ordner lässt sich nicht lesen: {folder}")}.get(problem)
    return ([("err", _(first, folder=folder))] if first else []) + \
        [("", _(t, folder=folder) if "{folder}" in t else _(t)) for t in HELP]
