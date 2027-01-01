"""FSC-0094: the introduction in the App – starting one, remembering how far it got, waiting while DBD is in front or a
question of the program is open – and the end of the first setup, which it follows. The stations are in tour.py, the layer over
the window in qt_tour.

Mixin of App (app.py). By itself it starts only right after the setup; else "Hilfe", the search or the overview's card do. A
page opened for the first time offers its chapter in a corner (``_chapter_offer``), and so does the big clip editor, a window
of its own (``_tour_editor``)."""
from __future__ import annotations

import ctypes
import logging
import time

from . import __version__, hotkeys, i18n, obsrec, scope, tour, whatsnew
from .capture import IS_WIN, find_game_window, foreground_root, is_game_window
from .i18n import _

log = logging.getLogger("fogscout")
SPI_GETCLIENTAREAANIMATION = 0x1042
NEWS_SEEN_S = 3.0              # "Was ist neu" was in front for so long: seen, also when a page the program opens closes it


def windows_animates() -> bool:
    """Windows' own switch (Einstellungen › Barrierefreiheit › Visuelle Effekte › Animationseffekte), read only; True where
    it cannot be read. Qt says it from 6.12 on (QAccessibilityHints)."""
    if not IS_WIN:
        return True
    try:
        user32 = ctypes.WinDLL("user32")
        user32.SystemParametersInfoW.argtypes = (ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint)
        user32.SystemParametersInfoW.restype = ctypes.c_int
        on = ctypes.c_int(1)
        return not user32.SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION, 0, ctypes.byref(on), 0) or bool(on.value)
    except (OSError, AttributeError):
        return True


def motion_on(setting) -> bool:
    """Whether the window may move (setting ``ui_motion``): "on", "off", anything else = as Windows says."""
    return setting == "on" or (setting != "off" and windows_animates())


class TourMixin:
    def _tour_init(self):
        """What the layer asks the App (its window was just made)."""
        layer = self.qt.tour
        layer.motion = self.qt.palette.motion = lambda: motion_on(self.settings.get("ui_motion", "auto"))
        layer.model_key = lambda name: str(getattr(self, name, ""))
        layer.fact = lambda name: self._tour_facts().get(name, "")
        layer.keys = lambda name: self._tour_keys().get(name, ())
        self._chapter_page = ""                               # a page was just opened: ask about its chapter?
        self._chapter_asked = False                           # one question per start, none after the introduction

    def _tour_keys(self) -> dict:
        """The keys a station's picture may show (Station.keys), each by its name; () = none is set."""
        combos = {"mark": (self.settings.get("hotkeys") or {}).get("mark_clip") or "", "search": "ctrl+f"}
        return {name: tuple(hotkeys.pretty(p) for p in combo.split("+") if p) for name, combo in combos.items()}

    def _tour_facts(self) -> dict:
        """The fields a station's words may hold (Station.facts)."""
        if not self.settings.get("rec_on"):
            recording = _("Die Aufnahme ist noch aus, einschalten kannst du sie unter Einstellungen → Aufnahmen.")
        elif obsrec.own_wanted(self.settings):
            recording = _("Fog Scout nimmt deine Runden selbst auf.")
        else:
            recording = _("Deine Runden nimmt OBS auf, Fog Scout sagt ihm wann.")
        joined, qt = self._joined(), getattr(self, "qt", None)
        pages = (_("Die anderen Seiten stellen sich kurz vor, wenn du sie das erste Mal öffnest, eine je Start.")
                 if self.settings.get("tour_ask", True) and self._chapter_new() else
                 _("Jede Seite hat dort auch eine eigene kurze Einführung."))
        return {"key": "+".join(self._tour_keys()["mark"]), "recording": recording, "pages": pages,
                "roomy": "1" if qt is not None and qt.settings_roomy() else "",
                "rounds": "1" if joined.rounds else "", "matches": "1" if joined.matches else "",
                "minimal": "1" if scope.minimal(self.settings) else ""}

    def _help_open(self, what: str):
        """A line of "Hilfe" (qt_tour.HELP): each only opens what is there anyway."""
        self.qt.leave_layers(guide=what != "match")
        if what == "news":
            self._news_open()
        elif what == "scope":
            self._reveal_rec("st.scope")
        elif what.startswith("tour.") and not self.qt.page_there(what[5:]):
            self.qt.show_page(what[5:])                       # FSC-0081: says why not
        elif what == "tour" or what.startswith("tour."):    # "tour.maps": the chapter of a page
            if self.qt.current_key() == "setup":
                self.qt.show_setup(False)                 # put aside, as when leaving it by the navigation
            self._tour_start(what[5:] or tour.INTRO)
        elif what == "match":
            self._match_guide_open()
        elif what == "setup":
            self.qt.show_setup(True)
        elif what == "manual":
            self._manual_open()
        elif what == "contact":
            self._reveal_rec("st.contact")

    def _tour_front(self) -> bool:
        """DBD is in front (the window's title and class only, like the questions of the program)."""
        return self.game is not None and not self.simulate and is_game_window(foreground_root())

    def _tour_start(self, chapter, at: str = "", by_itself: bool = False) -> bool:
        """Show a chapter (its id, or a tour.Chapter in tests). ``by_itself``: nobody asked for it – never while DBD runs or a
        round is open."""
        if isinstance(chapter, str):
            chapter = tour.chapter(chapter)
        if chapter is None or self.qt is None or (by_itself and self._playing(now=True)):
            return False
        self.qt.leave_layers()
        self.qt.tour.set_state(self._tour_front(), self.qt.message.isVisible())
        started = self.qt.tour.begin(chapter, at)
        if started and chapter.id == tour.INTRO:
            self._chapter_asked = True
        return started

    def _playing(self, now: bool = False) -> bool:
        """``now``: look for the game's window again – ``game`` is up to a second old."""
        return self._hist is not None or (not self.simulate and (self.game is not None or (now and find_game_window() is not None)))

    # ---- the setup of the first start and what comes after it
    def _setup_waits(self, visible: bool, now: bool = False):
        """Started in the notification area: the setup waits behind the window for its first opening – not while DBD runs, then
        the overview is there and "Einrichtung fortsetzen" in the navigation, and the next opening shows it. ``now``: it is about to be opened."""
        shown = self.qt.current_key() == "setup"
        if visible:
            self._setup_wait = not shown
        elif self._playing(now) == shown:
            self.qt.show_setup(not shown, resume=True)

    def _setup_seen(self):
        """Finished, skipped, or a line of its last page was taken: it does not come by itself again."""
        self.settings.set("welcome_seen", True)
        self.settings.set("setup_open", False)
        self._setup_wait = False
        self._save_soon()

    def _setup_go(self, what: str):
        """A line of the setup's last page: to where that is set up. "Einrichtung fortsetzen" leads back."""
        self._setup_seen()
        if what == "match":
            self._match_guide_open()                          # over the setup, which stays
        elif what == "obs":
            self._guide_open("obs")                           # a window of its own (FSC-0100): it stays too
        elif what == "server":
            self.qt.show_page("server")
        else:
            self._reveal_rec({"rec": "st.more.rec", "links": "st.links"}[what])

    def _tour_after_setup(self):
        """The introduction follows the first setup. It cannot now (DBD runs, an error), or these are not the user's settings
        (the file could not be read): the overview offers it."""
        if tour.state(self.settings.get("tour_state")) != "new":
            return
        self.settings.set("tour_new", not self.settings.load_error)
        self._save_soon()
        try:
            started = not self.settings.load_error and self._tour_start(tour.INTRO, by_itself=True)
        except Exception:
            log.exception("Einführung: Start")
            started = False
        if not started:
            self.settings.set("tour_state", "offer")
            self._save_soon()

    def _hint_answer(self, key: str, yes: bool):
        """A click in the overview's line (overview.Hint)."""
        if key == "match":
            if yes:
                self._match_guide_open()
            else:
                self.settings.set("official_hint", False)
                self._save_soon()
        elif yes:
            self._tour_start(tour.INTRO, self.settings.get("tour_at") or "")
        else:
            self._tour_event("skipped", tour.INTRO, "")

    def _tour_event(self, what, chapter_id, station):
        """The layer reports: "at", "skipped", "done" ("broken": an error closed it – nothing is remembered of that)."""
        new = tour.changes(chapter_id, what, station, self.settings.get("tour_seen") or [])
        for key, value in new.items():
            if self.settings.get(key) != value:
                self.settings.set(key, value)
                self._save_soon()

    # ---- a page opened for the first time
    def _chapter_free(self) -> bool:
        """Nothing goes on that the question would disturb."""
        q = self.qt
        return not (self._playing() or self.settings.get("setup_open") or q._setup_open or self._qt_question is not None
                    or q.message.isVisible() or q.palette.isVisible() or q.tour.running() or q.news.release is not None
                    or q.match_guide is not None or self.overlay.editing or self._guide_shown())

    def _chapter_new(self) -> bool:
        """Not for somebody who had rounds before the introduction came: that user knows the pages."""
        return bool(self.settings.get("tour_new")) or not self._joined().rounds

    def _chapter_offer(self):
        """The card in the corner: when the page was just opened and nothing is against it (tour.offer). It goes when something
        comes up."""
        page, self._chapter_page = self._chapter_page, ""
        card, free = self.qt.chapter_card, self._chapter_free()
        if card.chapter is not None:
            if not free:
                card.close_card()
        elif page and page == self.qt.current_key():
            chapter = self._chapter_for(page, free)
            if chapter is not None:
                card.ask(chapter)

    def _chapter_for(self, page: str, free: bool):
        """The chapter to ask about now, None: no question. It is the one of this start then."""
        chapter = tour.offer(page, self.settings, not free, self._chapter_asked)
        if chapter is None or not self._chapter_new() or self._playing(now=True):
            return None
        self._chapter_asked = True
        return chapter

    def _tour_editor(self, win):
        """A big clip editor was made: it has the layer and the question itself (qt_editor), what they depend on is here."""
        if self.qt is not None:
            win.tour_offer = lambda: self._chapter_for(tour.EDITOR.page, self._chapter_free())
            win.tour_busy = self._playing
            win.tour_motion = self.qt.tour.motion
            win.tour_told = self._qt_post

    def _chapter_answer(self, chapter_id: str, what: str):
        """"show", "later", "never": whatever it is, this chapter is not asked about again. (The clip editor shows its own.)"""
        self._tour_event("skipped", chapter_id, "")
        if what == "never":
            self.settings.set("tour_ask", False)
            self._save_soon()
        elif what == "show" and chapter_id != tour.EDITOR.id:
            self._tour_start(chapter_id)

    # ---- "Was ist neu" (FSC-0122, qt_news)
    def _news_check(self):
        """1.8.79: is there a release the user has not been told of (setting ``seen_version``: the version last told of)? A
        first start only remembers the version."""
        seen = whatsnew.parse_version(self.settings.get("seen_version") or "")
        r = whatsnew.newest(self.root_dir, i18n.current(), __version__) if seen else None
        self._news_due = r is not None and whatsnew.parse_version(r.version) > seen
        if not self._news_due:
            self._news_seen()

    def _news_seen(self):
        self._news_due = False
        if self.settings.get("seen_version") != __version__:
            self.settings.set("seen_version", __version__)
            self._save_soon()

    _news_came = False                       # it opened by itself, not from "Hilfe"
    _news_looked = _news_at = 0.0            # how long it was in front then (s), up to when that is counted

    def _news_open(self, came: bool = False):
        lang = i18n.current()
        r = whatsnew.newest(self.root_dir, lang, __version__)
        if r is not None:
            self.qt.tour.end(stay=True)
            self.qt.chapter_card.close_card()
            self._news_came, self._news_looked, self._news_at = came, 0.0, time.monotonic()
            self.qt.news.open(r, lambda: whatsnew.earlier(self.root_dir, lang, r.version))

    def _news_tick(self):
        """By itself once after an update: when the window is on display and nothing else goes on. DBD starts: it goes, and comes
        again after the game when it was not answered – asked for under "Hilfe" it stays."""
        q = self.qt
        if q.news.release is not None:
            now = time.monotonic()
            if q.isActiveWindow():
                self._news_looked += min(now - self._news_at, 1.0)
            self._news_at = now
            if self._news_came and self._playing():
                q.news.close_news()
        elif self._news_due and q.isVisible() and not q.isMinimized() and self._chapter_free() and not self._playing(now=True):
            self._news_open(came=True)

    def _news_aside(self):
        """The program itself opens another page. Nobody had looked at it yet: it comes again at the next start – in this one it
        would lie over what was opened."""
        if self.qt.news.release is not None and self._news_came and self._news_looked < NEWS_SEEN_S:
            self._news_due = False                            # (``seen_version`` stays)
            self.qt.news.close_news(stay=True)

    def _news_go(self, place: str):
        """It was closed; ``place``: by the button of a tile (whatsnew.PLACES), "" = by the others."""
        self._news_seen()
        if place and not self.qt.place_there(place):          # FSC-0081: changed while it was open
            self._reveal_rec("st.scope")
        elif place == "rec":
            self._reveal_rec()
        elif place == "obs":
            self._guide_open("obs")
        elif place == "match":
            self._match_guide_open()
        elif place in whatsnew.PLACES:
            self.qt.show_page(place)

    def _tour_tick(self):
        self._news_tick()
        self._chapter_offer()
        layer = self.qt.tour
        if layer.running():
            layer.set_state(self._tour_front(), self.qt.message.isVisible())
