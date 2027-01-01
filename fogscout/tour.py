"""FSC-0094: the introduction as data and rules, without Qt: chapters and their stations, the way through one, what of it
is remembered, when a chapter is offered – and where its card stands beside what it explains (``arrange``). The layer
over the window is qt_tour, start and settings are app_tour.

A new chapter is a new entry in ``CHAPTERS``: per station the page, where to point, a title, a text and the name of a
picture (qt_tour.SCENES). Titles and texts are marked with ``N_`` and may hold fields (``{key}``) the App fills in
(``Station.facts`` names them)."""
from __future__ import annotations

from dataclasses import dataclass

from .i18n import N_

# Where a station points: (kind, name). Several are alternatives, the first one on display is taken.
#   nav    a row of the navigation by its page key; NAV_SPOTS = the field and the foot around it
#   key    a control of a hand-made page by its key (qt_window.SPECS, settingspec) – a "tab" means its page
#   model  a widget of a page made from the model: the App's attribute that holds it ("stats_dash")
#   tab    the title of a tab of such a page: the App's attribute that holds what is in it ("rec_clips_tab")
#   tile   the first tile on display in a gallery of such a page: the App's attribute of its host ("rec_tiles_host")
#   part   a named part of the overview, the maps page, the settings or the overlay's editor (``PARTS`` there); in the clip editor of
#          EditorWindow.tour_part
TARGET_KINDS = ("nav", "key", "model", "tab", "tile", "part")
NAV_SPOTS = ("search", "status", "help", "log")


@dataclass(frozen=True)
class Station:
    id: str                       # kept in the settings (tour_at): never a number, never used for another station
    title: str
    text: str
    page: str = ""                # "" = the page on display stays; in the clip editor a page of its column
    targets: tuple = ()           # none: the card stands in the middle (welcome, the end)
    picture: str = ""             # qt_tour.SCENES
    facts: tuple = ()             # the fields of ``title`` and ``text``
    when: str = ""                # a fact: only while it says something; "!fact": only while it does not; several: all of them
    keys: str = ""                # the keys its picture shows (App._tour_keys)
    go_on: str = ""               # the words of the button instead of "Weiter"
    tab: str = ""                 # what it is about shows only with this tab open (as the kind "tab")

    @property
    def counted(self) -> bool:
        """The welcome and the end point at nothing: they are no step of the way."""
        return bool(self.targets)


@dataclass(frozen=True)
class Chapter:
    id: str                       # kept in the settings (tour_seen)
    title: str
    stations: tuple = ()
    page: str = ""                # the page it is about; "" = none
    asks: bool = True             # asked when that page is opened for the first time; else "Hilfe" and the search alone start it


INTRO = "intro"                   # the short introduction after the setup: its state is tour_state, not tour_seen
# the page of the recordings: its card; while recording is off the rounds there are, or the button that sets it up
_RECORDINGS = (("model", "rec_card"), ("tab", "rec_rounds_tab"), ("model", "rec_setup_btn"), ("nav", "recordings"))
# … where there is no list of them: what the page says or offers then
_NO_ROUNDS = (("tab", "rec_rounds_tab"), ("model", "rec_empty_label"), ("model", "rec_setup_btn"), ("nav", "recordings"))

# What the program offers. Opening the page "server" pings: only the chapter about it goes there, never the introduction
CHAPTERS = (Chapter(INTRO, N_("Kurze Einführung"), (
    Station("intro.welcome", N_("Willkommen bei Fog Scout"),
            N_("In rund zwei Minuten siehst du, was das Programm für dich macht. An deinen Einstellungen ändert sich dabei nichts."),
            go_on=N_("Los geht’s")),
    Station("intro.overview", N_("Das meiste passiert von selbst"),
            N_("Starte einfach DBD. Fog Scout erkennt die Map, zeigt dir die Karte im Spiel und blendet sie nach der Runde wieder "
               "aus. Hier siehst du, was gerade läuft."), "overview", (("part", "map"),), "detect"),
    Station("intro.overlay", N_("Du bestimmst, was im Spiel erscheint"),
            N_("In dieser Reihe schaltest du die Elemente ein und aus. Mit „Anordnen“ schiebst du sie dorthin, wo du sie haben "
               "willst."), "overlay", (("key", "ov.elements"),), "elements", when="!minimal"),      # FSC-0081: what "Minimal" has
    Station("intro.maps", N_("Alle Karten zum Nachschauen"),
            N_("Ein Klick auf eine Map öffnet die grosse Ansicht. Du kannst Favoriten setzen, Notizen schreiben und eigene "
               "Kartenbilder hinzufügen."), "maps", (("part", "tile"), ("part", "tiles")), "maps"),
    # one of the two: with a key for the mark, without one
    Station("intro.mark", N_("Starke Szene? Drück {key}"),
            N_("{key} merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. "
               "{recording}"), "recordings", _RECORDINGS, "mark", ("key", "recording"), when="!minimal key",
            keys="mark"),
    Station("intro.mark_no_key", N_("Starke Szene? Merk sie dir"),
            N_("Eine Taste merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. "
               "Gewählt ist noch keine, das geht unter Einstellungen → Hotkeys. {recording}"), "recordings", _RECORDINGS, "mark",
            ("recording",), when="!minimal !key"),
    Station("intro.share", N_("Clips schnell teilen"),
            N_("Mit „Schnell teilen“ kürzt du einen Clip, verdeckst die Namen und speicherst ihn. Den grossen Editor brauchst du "
               "dafür nicht."), "recordings", (("tab", "rec_clips_tab"),) + _RECORDINGS, "share", when="!minimal"),
    Station("intro.stats", N_("Sieh, wie es läuft"),
            N_("Runden, Maps, Wartezeiten und Serien zählt Fog Scout selbst. Für genaue Kills und Escapes kannst du deine "
               "Match-Daten dazunehmen. Das richtest du später unter „Hilfe“ ein."), "stats",
            (("model", "stats_dash"), ("model", "stats_empty")), "streak", when="!minimal"),
    Station("intro.search", N_("Nicht gefunden? Such danach"),
            N_("Strg+F findet jede Einstellung, jede Seite und jede Map."), "", (("nav", "search"),), "search", keys="search"),
    Station("intro.end", N_("Das war’s schon"),
            N_("Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch die Anleitung für die "
               "Match-Daten und das Handbuch. {pages}"), facts=("pages",), when="!minimal"),
    Station("intro.end_minimal", N_("Das war’s schon"),
            N_("Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch das Handbuch. {pages}"),
            facts=("pages",), when="minimal"),
)),
    # The pages in the order of the navigation: asked about when one is opened for the first time (``offer``), else "Hilfe" and
    # the search start them. FSC-0135 (user: "Jede seite soll ein tutorial erhalten"): every page has one. The overview does not
    # ask (the introduction begins there, and it is the page of every start), nor does the log (one looks for a fault there)
    Chapter("overview", N_("Übersicht"), (
        Station("overview.map", N_("Welche Map läuft gerade?"),
                N_("Das steht immer ganz oben. Hat die Erkennung einmal nicht geklappt, hilft „Scannen“. Mit „Map wählen …“ nimmst "
                   "du sie selbst."), "overview", (("part", "map"),), "detect"),
        Station("overview.state", N_("Ist alles bereit?"),
                N_("Erkennung, Aufnahme, PC und Server findest du hier zusammen. Klappt etwas nicht, siehst du es hier zuerst."),
                "overview", (("part", "ops"),), "state", when="!minimal"),
        Station("overview.switches", N_("Schnell ein und aus"),
                N_("Hier schaltest du das Wichtigste direkt um, ohne in den Einstellungen zu suchen."), "overview",
                (("part", "switches"),), "elements"),
        Station("overview.today", N_("Dein Tag auf einen Blick"),
                N_("Hier zählt Fog Scout deine Runden von heute. Darunter stehen die letzten Runden und die Werte deines PCs."),
                "overview", (("part", "today"),), "streak", when="!minimal"),
    ), "overview", asks=False),
    Chapter("maps", N_("Maps"), (
        Station("maps.find", N_("Schnell zur richtigen Karte"),
                N_("Ein paar Buchstaben genügen, Enter zeigt den ersten Treffer im Spiel. Daneben siehst du nur deine Favoriten, die "
                   "zuletzt gespielten Maps oder einen Realm."), "maps", (("part", "find"),), "find"),
        Station("maps.note", N_("Deine Notiz spielt mit"),
                N_("Öffne eine Map und schreib auf, was du dir merken willst. In der nächsten Runde dort steht es im Spiel unter der "
                   "Karte."), "maps", (("part", "note"), ("part", "tile"), ("part", "tiles")), "note", when="!minimal"),
        Station("maps.style", N_("Karten nach deinem Geschmack"),
                N_("Hier wählst du den Stil aller Karten. Mit „Kartenbild hinzufügen …“ unten auf der Seite nimmst du dein eigenes "
                   "Bild."), "maps", (("part", "styles"),), "style"),
    ), "maps"),
    Chapter("overlay", N_("Overlay"), (
        Station("overlay.arrange", N_("Zieh es, wohin du willst"),
                N_("Klick auf „Anordnen“, dann ziehst du die Elemente hier in der Vorschau oder direkt im Spiel. Die Pfeiltasten "
                   "rücken das gewählte Element genau zurecht."), "overlay", (("key", "ov.preview"),), "arrange"),
        Station("overlay.size", N_("Schneller Platz, passende Grösse"),
                N_("Unter „Schnellposition“ setzt ein Klick das gewählte Element an seinen Platz. Grösse und Deckkraft stellst du "
                   "gleich dort ein."), "overlay", (("part", "place"), ("key", "ov.elements")), "size"),
        Station("overlay.own", N_("Jedes Element, wie du es magst"),
                N_("Wähl oben ein Element, dann stehen seine eigenen Einstellungen hier. Bei den Systemwerten zum Beispiel, "
                   "welche Zeilen du siehst."), "overlay", (("part", "own"),), "own"),
        Station("overlay.presets", N_("Alles auf einmal, ohne Risiko"),
                N_("Eine Vorlage ordnet alle Elemente neu an. Gefällt es dir nicht, holt „Rückgängig“ den alten Stand zurück."),
                "overlay", (("part", "bar"),), "presets"),
    ), "overlay"),
    Chapter("duel", N_("1v1"), (
        Station("duel.race", N_("Wer hält länger durch?"),
                N_("Schalte zuerst ganz oben „Im Spiel“ ein. „Chase starten“ startet die Uhr, nach dem Down drückst du "
                   "„Seite wechseln“. Die längere Chase bekommt den Punkt."), "duel", (("model", "duel_board"),), "race"),
        Station("duel.keys", N_("Im Spiel mit Tasten"),
                N_("Klick auf das kleine Feld im Knopf und drück deine Taste. So bedienst du die Uhr, ohne DBD zu verlassen."),
                "duel", (("model", "duel_keys"),), "press"),
        Station("duel.place", N_("Die Tafel im Spiel"),
                N_("Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Grösse und Deckkraft wählst du hier."), "duel",
                (("model", "duel_place"),), "size"),
    ), "duel"),
    Chapter("timers", N_("Timer"), (
        Station("timers.slots", N_("Vier Timer, deine Wahl"),
                N_("Klick auf einen Namen und wähl, was er zählt: den Unhook-Schutz, einen Perk oder deine eigene Zeit."), "timers",
                (("model", "timers_card"),), "countdowns"),
        Station("timers.keys", N_("Ein Tastendruck genügt"),
                N_("Klick auf das kleine Feld rechts und drück deine Taste. Ist ganz oben „Im Spiel“ an, startet sie den Timer."), "timers",
                (("model", "timers_keys"),), "press"),
        Station("timers.auto", N_("Manches geht von selbst"),
                N_("Auf Wunsch startet der Unhook-Timer, sobald jemand vom Haken kommt. Als Killer kannst du auch die "
                   "Hook-Stufen zeigen lassen."),
                "timers", (("model", "timers_auto"),), "by_itself"),
        Station("timers.place", N_("Die Timer im Spiel"),
                N_("Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Aussehen und Grösse wählst du hier."), "timers",
                (("model", "timers_place"),), "size"),
    ), "timers"),
    Chapter("stats", N_("Statistik"), (
        # one of the two: before the first round, and with rounds
        Station("stats.start", N_("Nach der ersten Runde geht es los"),
                N_("Dann siehst du hier auf einen Blick, wie es läuft. „Details“ öffnet jeweils mehr dazu."), "stats",
                (("model", "stats_empty"),), "details", when="!rounds"),
        Station("stats.details", N_("Vom Überblick ins Detail"),
                N_("„Details“ öffnet mehr zu einem Diagramm, „Übersicht“ bringt dich zurück. Ein Klick auf eine Map oder "
                   "einen Killer zeigt nur diese Runden."), "stats", (("model", "stats_dash"),), "details", when="rounds"),
        Station("stats.filter", N_("Nur die Runden, die du meinst"),
                N_("Zeitraum und Rolle wählst du direkt. „Filter“ hat noch mehr, zum Beispiel Killer, Map und Region."), "stats",
                (("model", "stats_bar"),), "filter", when="rounds"),
        Station("stats.records", N_("Deine Rekorde"),
                N_("Unter „Rekorde“ stehen deine längsten Serien, deine beste Woche und deine längste Runde."), "stats",
                (("model", "stats_records_btn"), ("model", "stats_empty")), "streak"),
        Station("stats.match", N_("Noch mehr mit Match-Daten"),
                N_("Damit siehst du auch Perks und Bloodpoints. „Hilfe“ → „Match-Daten einrichten“ führt dich Schritt für Schritt "
                   "durch."), "", (("nav", "help"),), "match", when="!matches"),
    ), "stats"),
    # builds on intro.mark and intro.share; each station is there with recording on or off, with recordings and without any
    Chapter("recordings", N_("Aufnahmen"), (
        Station("recordings.source", N_("OBS oder Fog Scout nimmt auf"),
                N_("OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm. Wählen kannst du unter Einstellungen → "
                   "Aufnahmen. Nimmst du Stimmen auf, etwa über Discord oder dein Mikrofon, müssen alle im Gespräch einverstanden "
                   "sein."), "recordings", (("model", "rec_card"), ("model", "rec_setup_btn"), ("nav", "settings")), "source"),
        Station("recordings.rounds", N_("Jede Runde zum Nachschauen"),
                N_("Ein Klick auf eine Runde öffnet sie gleich hier im Player. Filter und Sortierung helfen dir beim Suchen, und du "
                   "wechselst zwischen Kacheln und Liste."), "recordings",
                (("tile", "rec_tiles_host"),) + _NO_ROUNDS, "rounds", tab="rec_rounds_tab"),
        # one of the two: with a key for the clip, without one
        Station("recordings.clips", N_("Hier landen deine Clips"),
                N_("Was du mit {key} speicherst, kommt in den Reiter „Clips“, genau wie die Clips aus dem Editor. Wie viele Sekunden "
                   "es sind, stellst du unter Einstellungen → Aufnahmen ein."), "recordings",
                (("tab", "rec_clips_tab"),) + _NO_ROUNDS, "clips", ("key",), when="key", keys="mark"),
        Station("recordings.clips_no_key", N_("Hier landen deine Clips"),
                N_("Alle deine Clips kommen in den Reiter „Clips“, auch die aus dem Editor. Eine Taste, die gleich die letzten "
                   "Sekunden speichert, wählst du unter Einstellungen → Hotkeys."), "recordings",
                (("tab", "rec_clips_tab"),) + _NO_ROUNDS, "clips", when="!key"),
        Station("recordings.keep", N_("Behalten, was dir wichtig ist"),
                N_("Wird der Platz knapp, löscht Fog Scout alte Runden. Mit dem Stern im Player („Behalten“) bleibt eine Runde "
                   "trotzdem da. Wie viel Platz es sein darf, stellst du unter Einstellungen → Aufnahmen ein."), "recordings",
                (("model", "rec_setup_btn"), ("model", "rec_top_label"), ("nav", "recordings")), "keep", tab="rec_rounds_tab"),
    ), "recordings"),
    Chapter("calc", N_("Rechner"), (
        Station("calc.builds", N_("Stell ein Team zusammen"),
                N_("Klick auf einen Platz und wähl darunter einen Perk, ein Doppelklick setzt ihn ein. Mit einem Rechtsklick kopierst "
                   "du ihn oder nimmst ihn heraus."), "calc", (("model", "calc_builds"),), "build"),
        Station("calc.groups", N_("Wer repariert mit wem?"),
                N_("Ein Klick auf den Buchstaben neben „Survivor“ teilt das Team auf. Gleicher Buchstabe heisst gleicher Generator."),
                "calc", (("model", "calc_builds"),), "groups"),
        Station("calc.shelf", N_("Was bringt am meisten?"),
                N_("Die Perks sind danach sortiert, wie viel sie an deinem Ergebnis ändern. Darüber wählst du, worum es geht, zum "
                   "Beispiel Heilen."), "calc", (("model", "calc_shelf"),), "details"),
        Station("calc.result", N_("Das Ergebnis"),
                N_("Die grosse Zahl rechnet bei jeder Änderung mit. „Vergleich merken“ hält den Stand fest, und du siehst den "
                   "Unterschied."), "calc", (("model", "calc_answer"),), "sum"),
        Station("calc.store", N_("Gute Builds behalten"),
                N_("„Build speichern“ hebt alles auf, „Meine Builds“ holt es zurück."), "calc", (("model", "calc_head"),), "store"),
    ), "calc"),
    Chapter("server", N_("Server"), (
        Station("server.pick", N_("Wo soll DBD suchen?"),
                N_("Auf jeder Kachel steht dein Ping. Klick die Regionen an, in denen du spielen willst. Je weniger es sind, desto "
                   "länger kann die Suche dauern."), "server", (("model", "srv_cards"),), "regions"),
        Station("server.apply", N_("Erst anwenden, dann gilt es"),
                N_("Windows fragt dabei nach deiner Zustimmung. Starte DBD danach neu, damit es die Auswahl übernimmt."), "server",
                (("model", "srv_apply_btn"),), "apply"),
        Station("server.free", N_("Alles wieder wie vorher"),
                N_("„Alles freigeben“ nimmt die Auswahl zurück. Dann sucht DBD wieder in allen Regionen."), "server",
                (("model", "srv_release_btn"),), "free"),
    ), "server"),
    Chapter("settings", N_("Einstellungen"), (
        Station("settings.areas", N_("Nach Themen geordnet"),
                N_("Wähl hier einen Bereich. Ist genug Platz, steht gleich daneben, was eingestellt ist."), "settings",
                (("part", "areas"), ("part", "find")), "areas"),
        Station("settings.find", N_("Ein Wort genügt"),
                N_("Tipp ein, was du suchst, und nur die passenden Zeilen bleiben stehen. Der Knopf daneben zeigt, was du geändert "
                   "hast."), "settings", (("part", "find"), ("part", "changed")), "find", when="roomy"),
        Station("settings.changed", N_("Was hast du geändert?"),                 # a narrow page has no room for the search field
                N_("Dieser Knopf zeigt nur die Zeilen, die du anders eingestellt hast als beim ersten Start."), "settings",
                (("part", "changed"),), "find", when="!roomy"),
        Station("settings.backup", N_("Damit nichts verloren geht"),
                N_("„Sichern …“ legt Runden, Match-Daten, Einstellungen und eigene Karten in eine Datei, etwa für einen "
                   "neuen PC. Aufnahmen und Clips sind nicht dabei."), "settings", (("key", "st.more.archive"),), "backup"),
    ), "settings"),
    Chapter("log", N_("Log"), (
        Station("log.lines", N_("Was Fog Scout gemacht hat"),
                N_("Jede Erkennung und jede Meldung steht hier mit ihrer Uhrzeit, das Neuste unten."), "log", (("model", "log_text"),),
                "entries"),
        Station("log.sort", N_("Nur das, was du suchst"),
                N_("Die Knöpfe zeigen nur eine Art von Zeilen, zum Beispiel Fehler. Daneben kannst du nach einem Wort suchen."),
                "log", (("model", "log_top"),), "sieve"),
        Station("log.report", N_("Etwas klappt nicht?"),
                N_("„Diagnose kopieren“ sammelt, was bei der Fehlersuche hilft. Füg es in deine Nachricht ein, den Weg zu uns findest "
                   "du unter „Hilfe“ → „Kontakt“."), "log", (("model", "log_diagnose_btn"),), "report"),
    ), "log", asks=False),
)
# The big clip editor is a window of its own: only that shows this one (qt_tour.EditorTour) – asked about when an editor is
# opened for the first time, repeated from its key help
EDITOR = Chapter("editor", N_("Editor"), (
    Station("editor.timeline", N_("Schneiden auf der Zeitleiste"),
            N_("Zieh am Anfang oder Ende eines Clips, um ihn zu kürzen. „Teilen“ trennt ihn am Abspielkopf, „Löschen“ entfernt den "
               "markierten Clip."), "", (("part", "timeline"),), "cut"),
    Station("editor.picture", N_("Klick ins Bild"),
            N_("Ein Klick auf eine freie Stelle öffnet ein Menü. Zensurkasten, Text, Pfeil oder Rahmen landen genau dort."), "",
            (("part", "picture"),), "insert"),
    Station("editor.buttons", N_("Abspielen, Anfang und Ende"),
            N_("Die Leertaste spielt ab und hält an. Rechts daneben legst du fest, wo der Clip beginnt und wo er endet, und siehst dir "
               "den ganzen Schnitt an."), "", (("part", "buttons"),), "watch"),
    Station("editor.more", N_("Alles Weitere unter „Mehr“"),
            N_("In der Spalte rechts hast du „Zensieren“, „Text & Zoom“ und „Ton“. Alles Übrige findest du unter „Mehr“, am "
               "schnellsten mit der Suche (Strg+F)."), "more", (("part", "more"),), "more"),
    Station("editor.export", N_("Fertig? Dann exportieren"),
            N_("Wähl, wofür der Clip ist, zum Beispiel Discord oder YouTube. Fog Scout macht daraus das passende Video. „Speichern“ "
               "sichert nur das Projekt zum Weiterarbeiten."), "", (("part", "export"),), "export"),
), "editor")


def chapter(chapter_id: str, chapters=None) -> Chapter | None:
    """The chapter with this id – of those the main window shows."""
    return next((c for c in (CHAPTERS if chapters is None else chapters) if c.id == chapter_id), None)


# ------------------------------------------------------------------ the way through a chapter
def holds(when: str, fact) -> bool:
    """Whether a station with this condition (Station.when) is shown; ``fact(name)`` = what the App says."""
    return all(bool(fact(w.lstrip("!"))) != w.startswith("!") for w in when.split())


class Walk:
    """Where in ``chapter`` one is; ``at``: the station to begin with (an unknown one: the first; one that is not shown now:
    what stands in its place). Which stations are shown is settled here, for the whole way (``fact``)."""

    def __init__(self, chapter: Chapter, at: str = "", fact=lambda _name: ""):
        self.chapter = chapter
        self.stations = tuple(s for s in chapter.stations if holds(s.when, fact))
        ids = [s.id for s in chapter.stations]
        before = chapter.stations[:ids.index(at)] if at in ids else ()
        self.index = min(sum(s in self.stations for s in before), len(self.stations) - 1)

    @property
    def station(self) -> Station:
        return self.stations[self.index]

    @property
    def total(self) -> int:
        return len(self.stations)

    @property
    def step(self) -> tuple | None:
        """(which, of how many) counted from 0; None at the welcome and at the end."""
        way = [s for s in self.stations if s.counted]
        return (way.index(self.station), len(way)) if self.station.counted else None

    @property
    def first(self) -> bool:
        return self.index == 0

    @property
    def last(self) -> bool:
        return self.index >= self.total - 1

    def go(self, step: int) -> bool:
        """One station on or back; False at either end."""
        i = self.index + step
        if not 0 <= i < self.total:
            return False
        self.index = i
        return True


# ------------------------------------------------------------------ what is remembered (settings)
STATES = ("new", "offer", "running", "skipped", "done")              # config.TOUR_WAY: the same, in this order
ENDS = ("skipped", "done")
SEEN_KEPT = 60                    # ids kept in tour_seen


def state(value) -> str:
    """``tour_state`` as stored; anything unknown: "new"."""
    return value if value in STATES else "new"


def seen(value, chapters=None) -> list:
    """The chapters of ``tour_seen`` this version knows (an id of another version is passed over)."""
    known = {c.id for c in (CHAPTERS + (EDITOR,) if chapters is None else chapters)}
    return [v for v in value if isinstance(v, str) and v in known] if isinstance(value, list) else []


def changes(chapter_id: str, what: str, station: str = "", old_seen=()) -> dict:
    """The settings to write when ``what`` happened to a chapter: "at" (a station came on display), "skipped", "done". An
    id of another version stays in tour_seen."""
    if chapter_id == INTRO:
        if what == "at":
            return {"tour_state": "running", "tour_at": station}
        return {"tour_state": what, "tour_at": ""} if what in ENDS else {}
    if what not in ENDS:
        return {}
    old = [v for v in old_seen if isinstance(v, str)] if isinstance(old_seen, (list, tuple)) else []
    return {} if chapter_id in old else {"tour_seen": (old + [chapter_id])[-SEEN_KEPT:]}


def offer(page: str, settings, busy: bool, asked: bool, chapters=None) -> Chapter | None:
    """The chapter to ask about now that ``page`` was opened: once per chapter, one question per start of the program
    (``asked``; also after the introduction ran in this session), not before the introduction is over or put aside, never
    while DBD runs (``busy``) and not after "Nie mehr fragen" (tour_ask)."""
    if busy or asked or not settings.get("tour_ask", True) or state(settings.get("tour_state")) not in ENDS:
        return None
    done = seen(settings.get("tour_seen"), chapters)
    return next((c for c in (CHAPTERS + (EDITOR,) if chapters is None else chapters)
                 if c.asks and c.page and c.page == page and c.id != INTRO and c.stations and c.id not in done), None)


# ------------------------------------------------------------------ where the card stands
# px at 100 % text; rectangles are (x, y, width, height) in the layer
CARD_W, DOCK_W, BESIDE_W = 380, 620, 300       # the card; docked in a narrow window at most; beside a target at least
MARGIN, GAP, PAD = 16, 14, 6                   # to the window's edge; card to cut-out; cut-out around its target
KEEP = 0.5                                     # docked: the picture may cost the cut-out this share of it, not more
HIDES = 0.3                                    # on a target as large as the page: with its picture the card hides this share


@dataclass(frozen=True)
class Place:
    card: tuple
    hole: tuple | None            # the cut-out; None: nothing to point at
    picture: bool
    docked: bool                  # at an edge of a narrow window (its buttons in one line)


def _cut(rect, area):
    """``rect`` as far as it is inside ``area``; None when nothing is left."""
    x0, y0 = max(rect[0], area[0]), max(rect[1], area[1])
    x1, y1 = min(rect[0] + rect[2], area[0] + area[2]), min(rect[1] + rect[3], area[1] + area[3])
    return (x0, y0, x1 - x0, y1 - y0) if x1 > x0 and y1 > y0 else None


def _size(rect) -> int:
    return rect[2] * rect[3] if rect else 0


def _within(v, low, high):
    return max(low, min(v, high))


def arrange(area, target, need, zoom: float = 1.0, narrow: bool = False, picture: bool = True) -> Place:
    """Card and cut-out in a window of ``area`` = (width, height). ``need(width, picture, docked)`` -> (least, wanted)
    height of the card. The cut-out is all of the target that is in the window. The card stands beside, below or above it;
    where none of that fits (a target as large as the page) it lies on the cut-out, in the corner of the window where it
    hides the least; what is on top counts twice, a page is read from there (FSC-0123 – before, the frame began next to the
    card, in the middle of the page). A narrow window has
    the card docked (``_docked``), there the cut-out is what is left beside it. The picture goes before the text has to
    scroll."""
    width, height = area
    m, gap, pad = (max(1, round(v * zoom)) for v in (MARGIN, GAP, PAD))
    m = min(m, width // 20, height // 20)
    room = height - 2 * m
    hole = _cut((target[0] - pad, target[1] - pad, target[2] + 2 * pad, target[3] + 2 * pad),
                (2, 2, width - 4, height - 4)) if target else None
    ways = (True, False) if picture else (False,)

    def tall(w, pic, docked, most=room):
        least, wanted = need(w, pic, docked)
        return max(min(least, room), min(wanted, most)), wanted <= most

    w = min(round((DOCK_W if narrow else CARD_W) * zoom), width - 2 * m)
    if hole is None:                                             # nothing to point at: the middle
        for pic in ways:
            h, whole = tall(w, pic, narrow)
            if whole or not pic:
                return Place(((width - w) // 2, (height - h) // 2, w, h), None, pic, narrow)
    if narrow:
        return _docked(width, height, hole, w, tall, ways, zoom, m, gap)
    hx, hy, hw, hh = hole
    sizes = [(pic, h) for pic, (h, whole) in ((pic, tall(w, pic, False)) for pic in ways) if whole or not pic]
    for pic, h in sizes:                                         # the whole target in sight – rather without the picture
        beside = _within(hy if hh > h else hy + (hh - h) // 2, m, height - m - h)
        across = _within(hx, m, width - m - w)
        for x, y in ((hx + hw + gap, beside), (hx - gap - w, beside), (across, hy + hh + gap), (across, hy - gap - h)):
            if m <= x <= width - m - w and m <= y <= height - m - h:
                return Place((x, y, w, h), hole, pic, False)
    for pic, h in sizes:                                         # on the target's own ground
        corners = [(x, y, w, h) for y in (height - m - h, m) for x in (width - m - w, m)]
        card = min(corners, key=lambda c: _size(_cut(hole, c)) * (2 if c[1] == m else 1))
        if not pic or _size(_cut(hole, card)) <= HIDES * _size(hole):
            break
    return Place(card, hole, pic, False)


def _docked(width, height, hole, w, tall, ways, zoom, m, gap) -> Place:
    """A narrow window: the card at the lower edge, as wide as the window lets it. The program scrolls the target into the
    upper half; a row of the navigation low on the left has the card beside it, not on it."""
    x, half = (width - w) // 2, (height - 2 * m) // 2
    hx, hy, hw, hh = hole
    for pic in ways:
        h, whole = tall(w, pic, True, half if hh > half else height - 2 * m)
        if pic and not whole:
            continue
        if hy + hh + gap <= height - m - h:
            return Place((x, height - m - h, w, h), hole, pic, True)
        side = hx + hw + gap                                     # right of it: the navigation, a narrow list
        wide = min(w, width - m - side)
        if wide >= round(BESIDE_W * zoom):
            h2, whole2 = tall(wide, pic, True)
            if whole2 or not pic:
                return Place((side, height - m - h2, wide, h2), hole, pic, True)
        if hy - gap - h >= m:                                    # it is low and could not be scrolled up
            return Place((x, m, w, h), hole, pic, True)
        part = _cut(hole, (0, 0, width, height - m - h - gap))
        if part and (not pic or part[3] >= min(hh, half) * KEEP):
            return Place((x, height - m - h, w, h), part, pic, True)
    h, _whole = tall(w, False, True, half)
    part = _cut(hole, (0, m + h + gap, width, height))
    return Place((x, m, w, h), part, False, True)
