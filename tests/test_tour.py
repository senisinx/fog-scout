"""FSC-0094: the introduction over the window – its data and rules (tour), the layer (qt_tour) in a real window without the
App, and all of it in the program."""
import ast
import importlib
import os
import random
import string
import sys
import types

import pytest

from fogscout import app_tour, config, tour

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = ((560, 480), (700, 1000), (959, 600), (960, 600), (1100, 760), (1366, 768), (1708, 1389), (1920, 1080), (3440, 1440))


# the technique is tried out with this one, whatever the introduction shows by now
TRIAL = tour.Chapter("trial", "Probe", (
    tour.Station("trial.nav", "Das meiste passiert von selbst",
                 "Beim Start der Runde liest Fog Scout den Namen der Map vom Bildschirm und blendet die passende Karte ein. Die "
                 "Übersicht zeigt, was es gerade tut.", "overview", (("nav", "overview"),), "detect"),
    tour.Station("trial.elements", "Du bestimmst, was im Spiel erscheint",
                 "Jedes Element hat seinen eigenen Schalter: Karte, Infos, Systemwerte, Musik und mehr. Ein Klick auf den Namen "
                 "öffnet seine Einstellungen.", "overlay", (("key", "ov.elements"),), "elements"),
    tour.Station("trial.stats", "Sieh, wie es läuft",
                 "Fog Scout zählt deine Runden selbst: Maps, Killer, Zeiten und Serien.", "stats",
                 (("model", "stats_dash"), ("model", "stats_empty")), "streak"),
))
INTRO = tour.CHAPTERS[0]
OTHERS = ("en", "it", "ru", "zh", "ja", "ko")


def _own(code):
    """A language's own table, not the English below it."""
    from fogscout import i18n
    return i18n.table("en") if code == "en" else importlib.import_module(f"fogscout.i18n_{code}").T


def _apart(a, b):
    return a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0] or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1]


# ------------------------------------------------------------------ data and rules (pure)
def test_the_stations_have_ids_of_their_own_and_point_at_something():
    chapters = tour.CHAPTERS + (tour.EDITOR, TRIAL)
    ids = [s.id for c in chapters for s in c.stations]
    assert len(ids) == len(set(ids)) and len({c.id for c in chapters}) == len(chapters)
    for c in chapters:
        for s in c.stations:
            assert s.title and s.text and all(kind in tour.TARGET_KINDS and name for kind, name in s.targets), s.id
    assert tour.chapter("trial") is None and tour.chapter(tour.INTRO) is INTRO


def test_the_introduction_is_the_welcome_seven_stations_and_the_end():
    for key in ("F8", ""):
        fact = {"key": key, "recording": "x"}.get
        w = tour.Walk(INTRO, fact=fact)
        way = [s.id for s in w.stations if s.counted]
        assert way == ["intro.overview", "intro.overlay", "intro.maps", "intro.mark" if key else "intro.mark_no_key",
                       "intro.share", "intro.stats", "intro.search"]
        assert w.total == 9 and w.station.id == "intro.welcome" and w.step is None and w.station.go_on
        steps = []
        while w.go(1):
            steps.append(w.step)
        assert steps == [(i, 7) for i in range(7)] + [None] and w.station.id == "intro.end"
        assert all(s.picture for s in w.stations if s.counted)
    pings = {c.id for c in tour.CHAPTERS for s in c.stations if s.page == "server" or ("nav", "server") in s.targets}
    assert pings == {"server"}                               # opening that page pings: only who asks for its chapter goes there


def test_a_station_that_is_not_shown_now_is_passed_over():
    none, some = (lambda _n: ""), (lambda n: "F8" if n == "key" else "")
    assert tour.Walk(INTRO, "intro.mark", some).station.id == "intro.mark" and tour.Walk(INTRO, "intro.mark", some).index == 4
    assert tour.Walk(INTRO, "intro.mark", none).station.id == "intro.mark_no_key"          # the key was taken away meanwhile
    assert tour.Walk(INTRO, "intro.mark_no_key", some).station.id == "intro.share"
    assert tour.Walk(INTRO, "gone.with.another.version", none).index == 0
    assert tour.holds("", none) and tour.holds("!key", none) and tour.holds("key", some)
    assert not tour.holds("key", none) and not tour.holds("!key", some)
    assert tour.holds("!minimal key", some) and not tour.holds("!minimal key", none) and not tour.holds("minimal key", some)


def test_the_stations_name_the_key_that_is_set_and_how_it_records():
    class Fake(app_tour.TourMixin):
        def __init__(self, **s):
            self.settings, self.rounds, self.matches = s, [], []

        def _joined(self):
            return self
    off = Fake(hotkeys={"mark_clip": "f8"})._tour_facts()
    assert off["key"] == "F8" and "noch aus" in off["recording"]
    assert Fake(hotkeys={"mark_clip": "ctrl+alt+numpadplus"})._tour_keys()["mark"] == ("Strg", "Alt", "Num +")
    for none in ({"mark_clip": ""}, {}, None):
        assert Fake(hotkeys=none)._tour_facts()["key"] == "" and Fake(hotkeys=none)._tour_keys()["mark"] == ()
    obs = Fake(rec_on=True, rec_source="obs")._tour_facts()["recording"]
    own = Fake(rec_on=True, rec_source="own", rec_own_told=True)._tour_facts()["recording"]
    asked = Fake(rec_on=True, rec_source="own", rec_own_told=False)._tour_facts()["recording"]        # not confirmed: still OBS
    assert "OBS" in obs and "OBS" not in own and "selbst" in own and asked == obs
    assert Fake()._tour_keys()["search"] == ("Strg", "F")
    # the end says what will happen: who has rounds, or wants no question, finds the chapters under "Hilfe"
    new, asks_no, plays = Fake(), Fake(tour_ask=False), Fake()
    plays.rounds, plays.matches = [1], [2]
    assert "das erste Mal" in new._tour_facts()["pages"] and not new._tour_facts()["rounds"] and not new._tour_facts()["matches"]
    assert "das erste Mal" not in asks_no._tour_facts()["pages"] and "das erste Mal" not in plays._tour_facts()["pages"]
    assert plays._tour_facts()["rounds"] and plays._tour_facts()["matches"]


def test_the_chapters_of_the_pages_are_short():
    """Three to five stations in whatever state the data are, each with a picture of its own, all on the chapter's page; every
    page of the window has one, in the order of the navigation."""
    qt_window = pytest.importorskip("fogscout.qt_window", exc_type=ImportError)
    pages = {c.id: c for c in tour.CHAPTERS if c.id != tour.INTRO}
    assert list(pages) == [key for key, *_rest in qt_window.PAGES] and [c.id for c in pages.values() if not c.asks] == ["overview", "log"]
    assert all(c.page == c.id for c in pages.values()) and INTRO.page == ""
    for c in pages.values():
        for facts in ({}, {"roomy": "1"}, {"rounds": "1"}, {"rounds": "1", "matches": "1"}, {"matches": "1"}):
            way = tour.Walk(c, fact=lambda n, facts=facts: facts.get(n, "")).stations
            assert (2 if facts == {"matches": "1"} else 3) <= len(way) <= 5, (c.id, facts)
            assert len({s.picture for s in way}) == len(way) and all(s.picture and s.counted for s in way), c.id
        assert {s.page for s in c.stations} <= {c.page, ""}
    assert ("nav", "help") in pages["stats"].stations[-1].targets and "Hilfe" in pages["stats"].stations[-1].text


def test_the_clip_editors_chapter_is_a_short_one_of_its_own():
    """Five stations, each with a picture, on the parts of that window; the main window does not know it, the question does."""
    c = tour.EDITOR
    assert c not in tour.CHAPTERS and tour.chapter(c.id) is None and c.page == "editor" and not any(o.page == c.page for o in tour.CHAPTERS)
    way = tour.Walk(c).stations
    assert len(way) == 5 and len({s.picture for s in way}) == 5 and all(s.picture and s.counted and not s.when for s in way)
    assert [s.targets for s in way] == [(("part", s.id.split(".")[1]),) for s in way]
    asks = {"tour_state": "done", "tour_ask": True, "tour_seen": []}
    assert tour.offer("editor", asks, False, False) is c and tour.seen(["editor", "maps"]) == ["editor", "maps"]
    for other, busy, asked in (({}, True, False), ({}, False, True), ({"tour_seen": ["editor"]}, False, False), ({"tour_ask": False}, False, False),
                               ({"tour_state": "new"}, False, False)):
        assert tour.offer("editor", dict(asks, **other), busy, asked) is None


def test_every_word_of_the_chapters_is_there_in_every_language():
    fields = lambda text: {f for _l, f, _s, _c in string.Formatter().parse(text) if f}                 # noqa: E731
    for c in tour.CHAPTERS + (tour.EDITOR,):
        for s in c.stations:
            assert fields(s.title) | fields(s.text) == set(s.facts), s.id
        words = [c.title] + [w for s in c.stations for w in (s.title, s.text, s.go_on) if w]
        for code in OTHERS:
            own = _own(code)
            assert [w for w in words if w not in own] == [], code
            assert [w for w in words if fields(own[w]) != fields(w)] == [], code


def test_the_way_through_a_chapter():
    w = tour.Walk(TRIAL)
    assert w.first and not w.last and w.total == 3 and not w.go(-1)
    assert w.go(1) and w.go(1) and w.last and not w.go(1) and w.station.id == "trial.stats"
    assert tour.Walk(TRIAL, "trial.elements").index == 1
    assert tour.Walk(TRIAL, "gone.with.another.version").index == 0


def test_what_is_remembered_and_what_is_not_known_is_passed_over():
    at = tour.changes(tour.INTRO, "at", "intro.maps")
    assert at == {"tour_state": "running", "tour_at": "intro.maps"}
    assert tour.changes(tour.INTRO, "done") == {"tour_state": "done", "tour_at": ""}
    assert tour.changes(tour.INTRO, "skipped") == {"tour_state": "skipped", "tour_at": ""}
    assert tour.changes(tour.INTRO, "broken") == {} == tour.changes("maps", "at", "maps.search") == tour.changes("maps", "broken")
    assert tour.changes("maps", "skipped", old_seen=["later"]) == {"tour_seen": ["later", "maps"]}
    assert tour.changes("maps", "done", old_seen=["maps"]) == {}
    assert tour.state("half") == "new" == tour.state(None) and tour.state("offer") == "offer"
    assert tour.seen(["trial", 3, "later"], (TRIAL,)) == ["trial"] and tour.seen("trial", (TRIAL,)) == []


def test_a_chapter_is_offered_once_and_never_beside_the_game():
    maps = tour.Chapter("maps", "Maps", TRIAL.stations[:1], page="maps")
    s = {"tour_state": "done", "tour_seen": [], "tour_ask": True}
    ask = lambda page="maps", busy=False, asked=False, **kw: tour.offer(page, dict(s, **kw), busy, asked, (maps,))      # noqa: E731
    assert ask() is maps and ask(tour_state="skipped") is maps
    assert ask("stats") is None and ask(busy=True) is None and ask(asked=True) is None
    assert ask(tour_ask=False) is None and ask(tour_seen=["maps"]) is None
    quiet = tour.Chapter("maps", "Maps", TRIAL.stations[:1], page="maps", asks=False)
    assert tour.offer("maps", s, False, False, (quiet,)) is None                       # only "Hilfe" and the search start it
    assert ask(tour_state="new") is None and ask(tour_state="running") is None and ask(tour_state="offer") is None


def _need(least, wanted, pic=140):
    """A card whose words need less height the wider it is."""
    return lambda w, with_pic, _docked: (least, round(wanted * 380 / w) + 60 + (pic if with_pic else 0))


def _hidden(card, hole):
    """How much of the cut-out the card lies on, in px²."""
    return max(0, min(card[0] + card[2], hole[0] + hole[2]) - max(card[0], hole[0])) * \
        max(0, min(card[1] + card[3], hole[1] + hole[3]) - max(card[1], hole[1]))


def test_the_card_covers_its_target_only_where_nothing_else_fits_and_stays_in_the_window():
    rnd = random.Random(94)
    for _i in range(6000):
        zoom = rnd.choice((.9, 1.0, 1.25, 1.5))
        w, h = rnd.randint(560, 3440), rnd.randint(480, 1440)
        if zoom > 1:
            w, h = max(w, round(560 * zoom)), max(h, round(480 * zoom))
        x, y = rnd.randint(-4, w - 10), rnd.randint(-4, h - 10)
        t = (x, y, rnd.randint(8, w), rnd.randint(8, h))
        p = tour.arrange((w, h), t, _need(round(150 * zoom), round(rnd.randint(90, 420) * zoom)), zoom, w < 960)
        what = (w, h, zoom, t, p)
        cx, cy, cw, ch = p.card
        assert cx >= 0 and cy >= 0 and cx + cw <= w and cy + ch <= h and ch >= min(150 * zoom, h - 40) - 1, what
        assert p.hole is not None and p.hole[2] > 0 and p.hole[3] > 0, what
        pad = round(tour.PAD * zoom)
        if w < 960:
            assert _apart(p.card, p.hole), what
        else:                                                                               # FSC-0123: all of it, always
            whole = (max(2, t[0] - pad), max(2, t[1] - pad), min(w - 2, t[0] + t[2] + pad), min(h - 2, t[1] + t[3] + pad))
            assert (p.hole[0], p.hole[1], p.hole[0] + p.hole[2], p.hole[1] + p.hole[3]) == whole, what
        if not _apart(p.card, p.hole):                                                      # no side of it has the room
            m, gap = min(round(tour.MARGIN * zoom), w // 20, h // 20), round(tour.GAP * zoom)
            assert max(whole[0], w - whole[2]) < cw + gap + m and max(whole[1], h - whole[3]) < ch + gap + m, what
            assert not p.picture or _hidden(p.card, p.hole) <= tour.HIDES * p.hole[2] * p.hole[3], what
        assert p.hole[0] >= t[0] - pad and p.hole[1] >= t[1] - pad, what                    # only ever a part of the target
        assert p.hole[0] + p.hole[2] <= t[0] + t[2] + pad and p.hole[1] + p.hole[3] <= t[1] + t[3] + pad, what


def test_a_target_as_large_as_the_page_has_the_frame_around_all_of_it():
    """FSC-0123 (user: "der rote Rahmen bedeckt nicht alles"): the frame began right of the card, in the middle of the tiles."""
    page = (230, 122, 1450, 1240)
    p = tour.arrange((1718, 1391), page, _need(150, 150), 1.0)
    assert p.hole == (224, 116, 1462, 1252) and p.picture
    x, y, w, h = p.card
    assert x == tour.MARGIN and y + h == 1391 - tour.MARGIN                                 # beside the navigation, at the foot
    others = [(a, b, w, h) for a in (x, 1718 - tour.MARGIN - w) for b in (y, tour.MARGIN)]
    assert _hidden(p.card, p.hole) < min(_hidden(c, p.hole) for c in others if c[1] == y and c[0] != x)
    small = tour.arrange((960, 480), (20, 20, 920, 200), lambda w, pic, _d: (150, 440 if pic else 260), 1.0)              # the picture would hide too much
    assert small.hole == (14, 14, 932, 212) and not small.picture


def test_without_a_target_the_card_stands_in_the_middle_and_the_picture_goes_first():
    for size in SIZES:
        p = tour.arrange(size, None, _need(150, 200), 1.0, size[0] < 960)
        assert p.hole is None and abs(2 * p.card[0] + p.card[2] - size[0]) <= 1 and abs(2 * p.card[1] + p.card[3] - size[1]) <= 1
        assert p.picture
    low = tour.arrange((1000, 420), None, _need(150, 300), 1.0)
    assert not low.picture and low.card[3] == 360                                           # all of its words
    lower = tour.arrange((1000, 300), None, _need(150, 300), 1.0)
    assert not lower.picture and lower.card[3] == 270                                       # … which scroll here


def test_the_whole_target_goes_before_the_picture():
    wide_and_low = (300, 330, 640, 200)
    p = tour.arrange((960, 600), wide_and_low, _need(150, 150), 1.0)
    assert p.hole[3] == 200 + 2 * tour.PAD and not p.picture                                # above it, without the picture


# ------------------------------------------------------------------ settings
def test_the_settings_of_the_introduction_and_what_a_reset_and_a_backup_do(tmp_path):
    import json
    assert [config.DEFAULTS[k] for k in ("tour_state", "tour_at", "tour_seen", "tour_ask", "ui_motion")] == ["new", "", [], True, "auto"]
    now = dict(config.DEFAULTS, tour_state="done", tour_seen=["maps"], tour_ask=False, tour_at="x", ui_motion="off", welcome_seen=True)
    out = tmp_path / "backup.json"
    config.export_settings(now, str(out))
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved["tour_state"] == "done" and saved["ui_motion"] == "off" and "tour_at" not in saved
    kept = config.reset_data(now)
    assert (kept["tour_state"], kept["tour_seen"], kept["tour_ask"]) == ("done", ["maps"], False)
    assert kept["ui_motion"] == "auto"                       # an ordinary choice: back to the default
    for k in ("tour_state", "tour_at", "tour_seen", "tour_ask", "ui_motion"):
        saved.pop(k, None)                                   # a backup from before the introduction
    out.write_text(json.dumps(saved), encoding="utf-8")
    back = config.read_backup(str(out), now)
    assert (back["tour_state"], back["tour_seen"], back["tour_ask"], back["tour_at"]) == ("done", ["maps"], False, "x")
    assert config.read_backup(str(out), dict(config.DEFAULTS))["tour_state"] == "new"


def test_odd_stored_values_read_as_the_defaults(tmp_path):
    import json
    f = tmp_path / "settings.json"
    f.write_text(json.dumps({"tour_state": 3, "tour_at": [], "tour_seen": "x", "tour_ask": "no", "ui_motion": None}), encoding="utf-8")
    s = config.Settings(str(f))
    assert [s.get(k) for k in ("tour_state", "tour_at", "tour_seen", "tour_ask", "ui_motion")] == ["new", "", [], True, "auto"]
    many = [f"c{i}" for i in range(20)]
    f.write_text(json.dumps({"tour_seen": many}), encoding="utf-8")
    assert config.Settings(str(f)).get("tour_seen") == many
    assert config.TOUR_KEPT == tour.SEEN_KEPT


def test_less_movement_is_the_users_word_and_else_what_windows_says(monkeypatch):
    for windows in (True, False):
        monkeypatch.setattr(app_tour, "windows_animates", lambda windows=windows: windows)
        assert app_tour.motion_on("on") and not app_tour.motion_on("off")
        assert app_tour.motion_on("auto") is windows and app_tour.motion_on("nonsense") is windows
    monkeypatch.undo()
    assert app_tour.windows_animates() in (True, False)      # Windows' own value is read without an error


# ------------------------------------------------------------------ the layer in a window, without the App
@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


def _recordings():
    """The recordings: the card of the recorder, the button that sets it up, the tabs."""
    label = lambda k: {"kind": "label", "key": k}                                          # noqa: E731
    return {"kind": "box", "key": "rec", "children": [label("top"),
        {"kind": "box", "key": "card", "children": [label("said")]}, {"kind": "button", "key": "setup", "text": "Aufnahmen einrichten …"}, label("none"),
        {"kind": "tabs", "key": "recnb", "children": [{"kind": "box", "key": "rounds", "children": [{"kind": "host", "key": "tiles"}, label("table")]},
                                                      {"kind": "box", "key": "clips", "children": [label("c")]}]}]}


PARTS_OF = {"duel": ("board", "keys", "place"), "timers": ("card", "keys", "auto", "place"), "calc": ("builds", "shelf", "answer", "head"),
            "server": ("cards", "apply_btn", "release_btn"), "log": ("text", "top", "diagnose_btn")}        # what their chapters point at


def _simple(page):
    """A page with a line for each thing its chapter points at."""
    return {"kind": "box", "key": page, "children": [{"kind": "button" if name.endswith("_btn") else "label", "key": f"{page}_{name}", "text": name}
                                                     for name in PARTS_OF[page]]}


def _node():
    """The statistics as the model describes them: a notebook, the tiles on its second page."""
    label = lambda k: {"kind": "label", "key": k}                                          # noqa: E731
    return {"kind": "box", "key": "stats", "children": [{"kind": "tabs", "key": "nb", "children": [
        label("first"), {"kind": "box", "key": "second", "children": [
            label("bar"), label("dash"), label("empty"), {"kind": "button", "key": "records", "text": "Rekorde"}]}]}]}


@pytest.fixture
def win(qapp, monkeypatch):
    """The window, never on the screen (it may be larger than that); ``win.seen`` = what the layer hears about it."""
    import shiboken6
    from PySide6.QtCore import Qt
    from fogscout import qt_theme, qt_window
    while (left := qapp.activeModalWidget()) is not None:    # a question another test left open
        left.hide()
    monkeypatch.setattr(qt_theme, "_zoom", qt_theme.current_zoom())
    monkeypatch.setattr(qt_theme, "_dark", qt_theme.current_dark())
    monkeypatch.setattr(qt_theme, "_oled", False)
    palette = qapp.palette()
    posted = []
    w = qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg)), layouts=dict({p: _simple(p) for p in PARTS_OF}, stats=_node(), recordings=_recordings()))
    w.setAttribute(Qt.WA_DontShowOnScreen)
    w.posted, w.seen = posted, types.SimpleNamespace(active=True, minimised=False, exposed=True, motion=False)
    w.tour._window_now = lambda: (w.seen.active, w.seen.minimised, w.seen.exposed)
    w.tour.motion = lambda: w.seen.motion                    # still, unless a test is about the movement
    w.tour.model_key = {"stats_dash": "dash", "stats_empty": "empty", "stats_bar": "bar", "stats_records_btn": "records", "rec_card": "card", "rec_setup_btn": "setup",
                        "rec_rounds_tab": "rounds", "rec_clips_tab": "clips", "rec_top_label": "top", "rec_tiles_host": "tiles", "rec_empty_label": "none",
                        **{f"{'srv' if p == 'server' else p}_{name}": f"{p}_{name}" for p, names in PARTS_OF.items() for name in names}}.get
    w.facts = {"roomy": "1", "key": "F8", "recording": "Deine Runden nimmt OBS auf, Fog Scout sagt ihm wann."}
    w.tour.fact = lambda name: w.facts.get(name, "")
    w.tour.keys = {"mark": ("F8",), "search": ("Strg", "F")}.get
    w.apply_theme(True, 1.0)
    w.resize(1708, 1389)
    w.show()
    _settle(qapp)
    _state(w)
    yield w
    w.tour.end()
    w.hide()
    shiboken6.delete(w)
    qapp.processEvents()
    qapp.setPalette(palette)


def _state(w, dash=True, recording="on"):
    """What the App pushes: the elements of the overlay, words in the labels of the statistics, what the recordings show:
    "on" (as tiles), "list", "filtered" (no tile is left), "off" with recordings of before, "first" (on, none yet), "none"."""
    import time
    from fogscout import overview
    from fogscout.qt_gallery import ShotGallery
    from test_qt import fake_app
    w.overview.update_page(overview.overview_model(fake_app(), time.time(), is_win=True), None, lambda _k, _label: "")
    controls = w._form("recordings").controls
    there, on = recording in ("on", "list", "filtered", "off"), recording in ("on", "list", "filtered", "first")
    for key, shown in (("card", on), ("setup", recording == "none"), ("none", recording == "first"), ("recnb", there),
                       ("tiles", recording != "list"), ("table", recording == "list")):
        controls[key][1].setVisible(shown)
    for key, words in (("said", "Warte auf OBS …"), ("top", "12 Aufnahmen · 30 GB"), ("none", "Noch keine Aufnahmen"), ("table", "Runde " * 60)):
        controls[key][1].setText(words)
    if controls["tiles"][1].content is None:
        controls["tiles"][1].set_content(ShotGallery(None))
    controls["tiles"][1].content.set_items([(f"r{i}.mkv", "Coal Tower", "", "") for i in range(0 if recording == "filtered" else 30)])
    order = ["map", "info", "hud", "today", "media", "inputs", "loadouts", "charts"]
    w._form("overlay").show_states({"ov.elements": {"visible": True, "data": {"order": order, "rows": {}, "sel": "map"}}})
    form = w._form("stats")
    form.controls["dash"][1].setText("Runden " * 30)
    form.controls["bar"][1].setText("Zeitraum")
    for key in ("bar", "dash", "records"):
        form.controls[key][1].setVisible(dash)
    w.facts["rounds"] = "1" if dash else ""
    form.controls["empty"][1].setVisible(not dash)


def _settle(qapp, n=6):
    for _i in range(n):
        qapp.processEvents()


def _until(qapp, what, ms=8000):
    from PySide6.QtTest import QTest
    for _i in range(ms // 10):
        if what():
            return True
        QTest.qWait(10)
    return False


def _reported(w):
    return [arg for a, arg in w.posted if a == "tour"]


def _fits(w, station):
    t = w.tour
    card = t.card.geometry()
    assert t.place is not None and (card.x(), card.y(), card.width(), card.height()) == t.place.card, station
    assert t.rect().contains(card), (station, card)
    assert t.place.hole is not None, (station, t.place)
    if not _apart(t.place.card, t.place.hole):                                              # only on a target as large as the page
        spot = t._spot(t.walk.station)
        seen = t._shown(spot[0], spot[1]())
        assert not t._narrow() and t.place.hole[2] >= seen[2] and t.place.hole[3] >= seen[3], (station, t.place, seen)
        assert _hidden(t.place.card, t.place.hole) <= t.place.hole[2] * t.place.hole[3] / 2, (station, t.place)
    parts = [p for p in (t.picture, t.title, t.scroll, t.dots, t.back, t.next, t.skip) if not p.isHidden()]
    for i, p in enumerate(parts):
        assert t.card.rect().contains(p.geometry()), (station, p.objectName(), p.geometry(), card)
        assert not any(p.geometry().intersects(o.geometry()) for o in parts[i + 1:]), (station, p, t.place)
    for b in (t.back, t.next, t.skip):
        assert b.isHidden() or (b.width() >= b.minimumSizeHint().width() and b.height() >= b.minimumSizeHint().height()), station
    assert not t.next.isHidden() and t.title.height() >= t.title.heightForWidth(t.title.width())
    whole = t.scroll.viewport().height() >= t.text.heightForWidth(t.scroll.viewport().width())
    assert whole or not t.place.picture, (station, "the picture stays although the words scroll")


@pytest.mark.parametrize("rounds", (True, False))
@pytest.mark.parametrize("zoom", (1.0, 1.5))
def test_every_station_finds_its_target_and_fits_in_every_size(win, qapp, zoom, rounds):
    win.apply_theme(True, zoom)
    _state(win, dash=rounds)
    for w, h in SIZES:
        if w < 560 * zoom or h < 480 * zoom:
            continue
        win.resize(w, h)
        _settle(qapp)
        for chapter in tour.CHAPTERS + (TRIAL,):
            assert win.tour.begin(chapter)
            for s in win.tour.walk.stations:
                _settle(qapp)
                assert win.tour.walk.station is s and (not s.page or win.current_key() == s.page)
                assert not s.targets or win.tour._spot(s) is not None, (s.id, w, h)
                if s.targets:
                    _fits(win, (s.id, w, h, zoom))
                win.tour.go(1)
            assert not win.tour.running() and win.tour.isHidden()


def test_the_recordings_are_pointed_at_in_whatever_state_they_are(win, qapp):
    """Recording on (also with "OBS nicht gefunden" in its card), off with recordings of before, nothing at all."""
    t, controls = win.tour, win._form("recordings").controls
    for state, mark, share in (("on", "card", "clips"), ("off", "rounds", "clips"), ("none", "setup", "setup")):
        _state(win, recording=state)
        _settle(qapp)
        for size in ((1708, 1389), (700, 620)):
            win.resize(*size)
            assert t.begin(INTRO, "intro.mark")
            for wanted in (mark, share):
                _settle(qapp)
                w, rect = t._spot(t.walk.station)
                if wanted in ("rounds", "clips"):             # the title of the tab, and it is the open one
                    tabs = controls["recnb"][1]
                    at = ("rounds", "clips").index(wanted)
                    assert w is tabs.tabBar() and rect() == tabs.tabBar().tabRect(at) and tabs.currentIndex() == at
                else:
                    assert w is controls[wanted][1], (state, wanted)
                _fits(win, (state, wanted, size))
                t.go(1)
            t.end()


@pytest.mark.parametrize("zoom", (1.0, 1.5))
def test_the_chapter_of_the_recordings_has_a_target_in_every_state(win, qapp, zoom):
    """With OBS or by itself the page is the same one; on or off, with recordings and without, as tiles or as the list."""
    t, controls = win.tour, win._form("recordings").controls
    win.apply_theme(True, zoom)
    want = {"on": ("card", "tiles", "clips", "top"), "list": ("card", "rounds", "clips", "top"), "filtered": ("card", "rounds", "clips", "top"),
            "off": ("settings", "tiles", "clips", "top"), "first": ("card", "none", "none", "top"), "none": ("setup", "setup", "setup", "setup")}
    for size in ((560, 480), (1366, 768), (1920, 1080), (3440, 1440)):
        if size[0] < 560 * zoom or size[1] < 480 * zoom:
            continue
        win.resize(*size)
        for state, spots in want.items():
            _state(win, recording=state)
            for key in ("F8", ""):
                win.facts["key"] = key
                _settle(qapp)
                assert t.begin(tour.chapter("recordings"))
                assert [s.id for s in t.walk.stations] == ["recordings.source", "recordings.rounds", "recordings.clips" if key else "recordings.clips_no_key",
                                                           "recordings.keep"]
                for wanted in spots:
                    _settle(qapp)
                    w, rect = t._spot(t.walk.station)
                    where = (state, wanted, size, key)
                    if wanted == "settings":                  # where the choice is made, while the page says nothing about it
                        assert w is win.nav.viewport() and rect() == win.nav.visualItemRect(win.nav.item(win._nav_row("settings"))), where
                    elif wanted in ("rounds", "clips"):
                        at = ("rounds", "clips").index(wanted)
                        assert w is controls["recnb"][1].tabBar() and rect() == w.tabRect(at) and controls["recnb"][1].currentIndex() == at, where
                    elif wanted == "tiles":                   # one tile, not the whole list: there is room for the picture
                        view = controls["tiles"][1].content
                        assert w is view.viewport() and rect() == view.visualItemRect(view.item(0)), where
                        assert t.place.picture or size[0] < 960 * zoom, where
                    else:
                        assert w is controls[wanted][1] and (state in ("first", "none") or controls["recnb"][1].currentIndex() == 0), where
                    _fits(win, where)
                    t.go(1)
                assert not t.running()


def test_a_list_that_is_scrolled_down_stays_there(win, qapp):
    win.resize(1100, 760)
    _state(win)
    win.show_page("recordings")
    _settle(qapp)
    view = win._form("recordings").controls["tiles"][1].content
    bar = view.verticalScrollBar()
    if not bar.maximum():
        view.setFixedHeight(300)
        _settle(qapp)
    bar.setValue(bar.maximum())
    at = bar.value()
    assert at > 0 and win.tour.begin(tour.chapter("recordings"), "recordings.rounds")
    _settle(qapp)
    w, rect = win.tour._spot(win.tour.walk.station)
    assert w is view.viewport() and w.rect().contains(rect().center()) and rect() != view.visualItemRect(view.item(0))
    win.tour.end()
    assert bar.value() == at


def test_going_back_shows_the_room_of_the_rounds_again(win, qapp):
    """The line on top is about the open tab: the last station is about the one of the rounds, from wherever it is come to."""
    t, tabs = win.tour, win._form("recordings").controls["recnb"][1]
    win.show_page("recordings")
    tabs.setCurrentIndex(1)
    assert t.begin(tour.chapter("recordings"), "recordings.keep")
    _settle(qapp)
    assert tabs.currentIndex() == 0
    t.go(-1)
    _settle(qapp)
    assert t.walk.station.id == "recordings.clips" and tabs.currentIndex() == 1
    t.go(1)
    _settle(qapp)
    assert tabs.currentIndex() == 0
    t.end()
    _settle(qapp)
    assert tabs.currentIndex() == 1 and win.current_key() == "recordings"      # as it was before


def test_the_chapter_names_the_key_that_is_set(win, qapp):
    c = tour.chapter("recordings")
    for key in ("F8", "Strg+F9"):
        win.facts["key"] = key
        win.tour.keys = {"mark": tuple(key.split("+"))}.get
        assert win.tour.begin(c, "recordings.clips") and f"mit {key} " in win.tour.text.text() and win.tour.picture.pressed == tuple(key.split("+"))
        win.tour.end()
    win.facts["key"] = ""
    assert win.tour.begin(c, "recordings.clips")
    assert win.tour.walk.station.id == "recordings.clips_no_key" and "Hotkeys" in win.tour.text.text() and "F8" not in win.tour.text.text()
    win.tour.end()


def test_the_chapter_of_the_recordings_names_both_ways_and_the_others_in_the_talk():
    """OBS and Fog Scout on the same footing; a voice only together with everybody's consent."""
    c = tour.chapter("recordings")
    first = c.stations[0]
    assert "OBS oder Fog Scout" in first.title and "OBS" in first.text and "Fog Scout" in first.text
    for s in c.stations + tour.chapter(tour.INTRO).stations:
        assert ("Discord" in s.text or "Mikrofon" in s.text) == (s is first)
    assert "müssen alle im Gespräch einverstanden sein" in first.text


def test_without_a_key_it_says_where_to_choose_one(win, qapp):
    assert win.tour.begin(INTRO, "intro.mark") and "F8" in win.tour.title.text() and win.tour.text.text().startswith("F8 ")
    assert win.tour.picture.pressed == ("F8",)
    win.tour.end()
    win.facts["key"], win.tour.keys = "", (lambda _n: ())
    assert win.tour.begin(INTRO, "intro.mark")
    _settle(qapp)
    assert win.tour.walk.station.id == "intro.mark_no_key" and "Hotkeys" in win.tour.text.text()
    assert "F8" not in win.tour.title.text() + win.tour.text.text() and win.tour.picture.pressed == () and win.tour.picture.name == "mark"
    _fits(win, "no key")


def test_the_welcome_and_the_end_are_no_steps(win, qapp):
    t = win.tour
    assert t.begin(INTRO) and t.next.text() == "Los geht’s" and t.dots.isHidden() and t.back.isHidden()
    _settle(qapp)
    assert t.place.hole is None and not t.skip.isHidden()
    t.go(1)
    _settle(qapp)
    assert not t.dots.isHidden() and t.dots.accessibleName() == "Schritt 1 von 7" and t.next.text() == "Weiter"
    t.end()
    assert t.begin(INTRO, "intro.end") and t.next.text() == "Fertig" and t.dots.isHidden() and t.place.hole is None


def test_it_can_be_started_again_after_the_end_and_after_skipping(win, qapp):
    t = win.tour
    for how in ("done", "skipped", "done"):
        assert t.begin(INTRO) and t.walk.index == 0
        if how == "skipped":
            t.end()
        else:
            while t.running():
                t.go(1)
        _settle(qapp)
        assert _reported(win)[-1][0] == how


def test_the_layer_follows_size_text_size_theme_and_scrolling(win, qapp):
    t = win.tour
    assert t.begin(TRIAL, "trial.elements")
    _settle(qapp)
    for change in (lambda: win.resize(1100, 760), lambda: win.resize(700, 600), lambda: win.apply_theme(False, 1.0),
                   lambda: win.apply_theme(True, 1.5), lambda: win.resize(1708, 1389), lambda: win.apply_theme(True, 1.0)):
        change()
        _settle(qapp)
        _fits(win, "after a change")
        spot, rect = t._spot(t.walk.station)
        shown = t._shown(spot, rect())
        hole = t.place.hole                                   # around the target as it stands now
        assert hole[0] >= shown[0] - 12 and hole[1] >= shown[1] - 12 and _apart(t.place.card, hole)
    before = t.place
    bar = next(b for b in (p.verticalScrollBar() for p in t._watched if hasattr(p, "verticalScrollBar")))
    win.resize(1100, 520)
    _settle(qapp)
    t._scrolls = 99                                           # not scrolled back by the tour
    was = t._shown(*[f() if callable(f) else f for f in t._spot(t.walk.station)])
    bar.setValue(max(0, bar.value() - 60) if bar.value() else 60)
    _settle(qapp)
    now = t._shown(*[f() if callable(f) else f for f in t._spot(t.walk.station)])
    assert now != was and t.place != before and _apart(t.place.card, t.place.hole)


def test_another_text_size_measures_the_card_at_once(win, qapp):
    assert win.tour.begin(TRIAL)
    _settle(qapp)
    for zoom in (1.5, 1.0):
        win.apply_theme(True, zoom)                           # nothing processed yet
        assert win.tour.card.width() == round(tour.CARD_W * zoom) == win.tour.place.card[2]


def test_the_colours_are_the_themes_own(win, qapp):
    from fogscout import qt_theme
    t = win.tour
    assert t.begin(TRIAL)
    looks = set()
    for dark, oled in ((True, False), (False, False), (True, True)):
        qt_theme._oled = oled
        win.apply_theme(dark, 1.0)
        _settle(qapp)
        t.picture.play(False)
        c = qt_theme.colours(dark)
        img = t.card.grab().toImage()
        z = img.devicePixelRatio()
        assert img.pixelColor(round(10 * z), round(t.card.height() / 2 * z)).name() == c["card"].lower()
        pic = t.picture.grab().toImage()
        assert pic.pixelColor(round(14 * z), round(t.picture.height() / 2 * z)).name() in (c["field"].lower(), c["bg"].lower())
        looks.add(pic.pixelColor(round(14 * z), round(t.picture.height() / 2 * z)).name())
    assert len(looks) == 3


def test_every_picture_can_be_drawn_and_every_station_has_one_of_them(win):
    from fogscout import qt_tour
    pic = win.tour.picture
    pic.resize(340, 136)
    for s in (s for c in tour.CHAPTERS + (tour.EDITOR, TRIAL) for s in c.stations if s.picture):
        assert s.picture in qt_tour.SCENES, s.id
    for name in qt_tour.SCENES:
        pic.show_scene(name)
        frames = []
        for frame in (0.0, .3, .5, .7, 1.0):
            pic.frame = frame
            frames.append(bytes(pic.grab().toImage().constBits()))
        assert pic.name == name and len(set(frames)) >= 3, name      # drawn without an error, and it moves
    pic.show_scene("no such picture")
    assert pic.name == "" and not pic.playing()


def test_the_pictures_are_drawn_in_every_theme_and_with_any_keys(monkeypatch, qapp):
    from PySide6.QtGui import QImage, QPainter
    from fogscout import qt_theme, qt_tour
    for name in ("_theme", "_oled", "_dark", "_custom"):
        if hasattr(qt_theme, name):
            monkeypatch.setattr(qt_theme, name, getattr(qt_theme, name))
    last = {}
    for theme, dark, oled in (("gold", True, False), ("gold", False, False), ("gold", True, True), ("table", True, False), ("table", False, False)):
        qt_theme.set_theme(theme, oled)
        for name, (seconds, draw) in qt_tour.SCENES.items():
            assert 2 <= seconds <= 5
            for pressed in ((), ("F8",), ("Strg", "Alt", "Num +"), ("Ctrl", "Shift", "Alt", "PageDown")):
                img = QImage(qt_tour.PIC_W, qt_tour.PIC_H, QImage.Format_ARGB32_Premultiplied)
                for i in range(21):
                    img.fill(0)
                    p = QPainter(img)
                    draw(qt_tour.Ink(p, dark, 1.0, pressed), i / 20)          # an error comes out here
                    p.end()
                edge = [img.pixelColor(x, y).alpha() for x in range(qt_tour.PIC_W) for y in (0, 1, qt_tour.PIC_H - 1)]
                assert not any(edge), (name, pressed)                         # at the end nothing is cut
                last[theme, dark, oled, name, pressed] = bytes(img.constBits())
    for name in ("mark", "search"):
        assert len({v for k, v in last.items() if k[3] == name}) == 20        # its keys are in it


# ---- "Hilfe" at the foot of the navigation
def test_help_stands_beside_log_and_opens_each_way(win, qapp):
    from PySide6.QtTest import QTest
    from PySide6.QtCore import Qt
    from fogscout import qt_tour
    foot = win.nav_foot
    for size, narrow in (((1708, 1389), False), ((700, 620), True)):
        win.resize(*size)
        _settle(qapp)
        b = foot.help_btn
        assert b.isVisibleTo(win) and b.accessibleName() == "Hilfe" and b.toolTip() and (b.text() == "Hilfe") is not narrow
        assert foot.log_btn.isHidden() is narrow and (b.property("glyph") == "help") is narrow
        assert b.geometry().bottom() < foot.fold_btn.geometry().top() if narrow else b.geometry().right() < foot.log_btn.geometry().left()
        for key, _sign, name, what in qt_tour.HELP:
            b.click()
            _settle(qapp)
            panel = win._help
            row = panel.rows[key]
            assert panel.isVisible() and row.accessibleName() == name and row.accessibleDescription() == what
            wanted = {k: r.layout().sizeHint() if r.layout() else r.sizeHint() for k, r in panel.rows.items()}
            assert all(r.width() >= wanted[k].width() and r.height() >= wanted[k].height() for k, r in panel.rows.items())
            assert panel.screen().availableGeometry().contains(panel.geometry())
            win.posted.clear()
            QTest.mouseClick(row, Qt.LeftButton)
            assert not panel.isVisible() and [a for a in win.posted if a[0] == "help"] == [("help", key)]
            _settle(qapp)


def test_help_offers_the_chapters_below_the_introduction(win, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    pages = [c for c in tour.CHAPTERS if c.page]
    for zoom in (1.0, 1.5):
        win.apply_theme(True, zoom)
        for c in pages:
            win._help_clicked()
            _settle(qapp)
            panel = win._help
            b = panel.rows["tour." + c.id]
            assert list(panel.rows)[:1 + len(pages)] == ["tour"] + ["tour." + p.id for p in pages]
            assert b.text() == c.title and b.toolTip() and c.title in b.accessibleName()
            assert panel.rows["tour"].geometry().bottom() < b.mapTo(panel, b.rect().topLeft()).y() < panel.rows["match"].mapTo(panel, b.rect().topLeft()).y()
            win.posted.clear()
            QTest.mouseClick(b, Qt.LeftButton)
            assert not panel.isVisible() and [a for a in win.posted if a[0] == "help"] == [("help", "tour." + c.id)]
            _settle(qapp)


def test_help_by_keys(win, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_tour
    win._help_clicked()
    panel = win._help
    rows = list(panel.rows.values())
    at = lambda: next((i for i, r in enumerate(rows) if panel.focusWidget() is r), None)                # noqa: E731
    QTest.keyClick(panel, Qt.Key_Down)
    assert at() == 0
    QTest.keyClick(rows[0], Qt.Key_Down)
    assert at() == 1
    QTest.keyClick(rows[1], Qt.Key_Up)
    QTest.keyClick(rows[0], Qt.Key_Up)
    assert at() == len(rows) - 1
    win.posted.clear()
    QTest.keyClick(rows[-1], Qt.Key_Return)
    assert ("help", qt_tour.HELP[-1][0]) in win.posted and not panel.isVisible()
    win._help_clicked()
    panel = win._help
    QTest.keyClick(panel, Qt.Key_Escape)
    assert not panel.isVisible()


def test_help_and_log_fit_side_by_side_in_every_language(win, qapp):
    """Nothing there wraps: the words of every language at both text sizes, on Linux with its wider font too."""
    from fogscout import qt_tour, qt_window
    foot = win.nav_foot
    for zoom in (1.0, 1.5):
        win.apply_theme(True, zoom)
        win.resize(1708, 1389)
        _settle(qapp)
        for code in ("de",) + OTHERS:
            table = dict.get if code == "de" else _own(code).get
            foot.help_btn.setText("Hilfe" if code == "de" else table("Hilfe"))
            foot.log_btn.setText("Log" if code == "de" else table("Log", "Log"))
            m = foot._foot.contentsMargins()
            need = sum(b.sizeHint().width() for b in (foot.help_btn, foot.log_btn, foot.fold_btn)) + 2 * foot._foot.spacing() + m.left() + m.right()
            assert need <= qt_window.nav_w(), (code, zoom, need)
    for code in OTHERS:
        own = _own(code)
        assert [w for _k, _s, *words in qt_tour.HELP for w in words if w not in own] == [], code


# ---- a target that is not there, an error
def test_a_missing_target_puts_the_card_in_the_middle_and_says_so_once(win, qapp, caplog):
    _state(win, dash=False)
    win.forms["stats"].controls["empty"][1].setVisible(False)
    t = win.tour
    t._miss_timer.setInterval(0)
    assert t.begin(TRIAL, "trial.stats")
    lines = lambda: [r for r in caplog.records if "trial.stats" in r.getMessage()]           # noqa: E731
    assert _until(qapp, lines)
    for _i in range(3):
        win.resize(win.width() - 40, win.height())
        _settle(qapp)
    p = t.place
    assert p.hole is None and abs(2 * p.card[0] + p.card[2] - t.width()) <= 1 and len(lines()) == 1
    t.go(-1)
    _settle(qapp)
    assert t.place.hole is not None
    t.go(1)
    _settle(qapp)
    assert len(lines()) == 1
    win.forms["stats"].controls["dash"][1].setVisible(True)                                 # it comes after all
    t.set_state(False, False)                                 # the App's next look
    _settle(qapp)
    assert t.place.hole is not None
    t.go(1)
    assert not t.running() and _reported(win)[-1][:2] == ("done", "trial")


def test_an_unknown_target_or_page_never_keeps_the_user(win, qapp):
    odd = tour.Chapter("odd", "x", tuple(tour.Station(f"odd.{i}", "x", "y", page, targets) for i, (page, targets) in enumerate((
        ("stats", (("model", "gone"),)), ("settings", (("key", "st.gone"),)), ("overview", (("part", "gone"),)),
        ("timers", (("part", "x"),)), ("", (("nav", "gone"),)), ("", ()), ("gone", (("key", "x"),))))))
    assert win.tour.begin(odd)
    for s in odd.stations:
        _settle(qapp)
        if not win.tour.running():
            break
        assert win.tour.walk.station is s and win.tour.place.hole is None, s.id
        win.tour.go(1)
    assert not win.tour.running() and win.current_key() == "overview" and win._hist_hold == 0


def test_a_row_of_the_navigation_is_shown_without_the_line_above_it(win, qapp):
    """FSC-0120: "Server" is the first of its group – the light is on the row, as large as on any other."""
    rows = tour.Chapter("rows", "x", tuple(tour.Station(f"rows.{k}", "x", "y", "", (("nav", k),)) for k in ("overview", "server")))
    assert win.tour.begin(rows)
    holes = []
    for _s in rows.stations:
        _settle(qapp)
        holes.append(win.tour.place.hole)
        win.tour.go(1)
    assert None not in holes and holes[0][2:] == holes[1][2:] and holes[0][1] < holes[1][1]


def test_an_error_closes_the_layer_and_nothing_else(win, qapp, caplog, monkeypatch):
    t = win.tour
    assert t.begin(TRIAL)
    monkeypatch.setattr(t, "_shown", lambda *_a: 1 / 0)
    t.go(1)
    assert not t.running() and t.isHidden() and win.current_key() == "overview" and win._hist_hold == 0
    assert _reported(win)[-1] == ("broken", "trial", "trial.elements")
    assert any(r.exc_info for r in caplog.records)
    monkeypatch.undo()
    t._window_now = lambda: (True, False, True)
    assert t.begin(TRIAL)                                # and it can be started again


# ---- history, tabs, focus, clicks
def test_afterwards_everything_is_as_it_was(win, qapp):
    win.show_page("maps")
    win.show_page("overview")
    win.show_page("stats")
    nb = win.forms["stats"].controls["nb"][1]
    assert nb.currentIndex() == 0
    win.show_page("maps")
    _settle(qapp)
    win.maps.search.setFocus()
    history, at = list(win.history.places), win.history.top
    for leave in (lambda: win.tour.end("skipped"), lambda: [win.tour.go(1) for _i in range(2)]):
        assert win.tour.begin(TRIAL)
        _settle(qapp)
        for _i in range(2):
            win.tour.go(1)
            _settle(qapp)
        assert nb.currentIndex() == 1 and win.current_key() == "stats"      # its tab was opened for the target
        assert win.history.places == history
        win.tour.go(-1)
        _settle(qapp)
        win._go_by_hand(-1)                                   # Alt+Left, the mouse's side button: not now
        assert win.current_key() == "overlay" and win.tour.running()
        leave()
        _settle(qapp)
        assert win.current_key() == "maps" and nb.currentIndex() == 0 and win.tour.isHidden()
        assert win.history.places == history and win.history.top == at
        assert win.focusWidget() is win.maps.search
    win.go(-1)
    assert win.current_key() == "stats"


def test_nothing_below_can_be_clicked_or_turned(win, qapp):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    assert win.tour.begin(TRIAL, "trial.elements")
    _settle(qapp)
    win.posted.clear()
    hole = win.tour.place.hole
    middle = QPoint(hole[0] + hole[2] // 2, hole[1] + hole[3] // 2)
    assert win.centralWidget().childAt(middle) is win.tour                 # the layer lies over the target, too
    for button in (Qt.LeftButton, Qt.RightButton):
        for spot in (middle, QPoint(40, 200), QPoint(win.tour.width() - 5, 5)):
            QTest.mouseClick(win.tour, button, Qt.NoModifier, spot)
            QTest.mouseDClick(win.tour, button, Qt.NoModifier, spot)
    _settle(qapp)
    assert win.posted == [] and win.tour.running() and win.current_key() == "overlay"


def test_keys_and_what_a_screen_reader_is_told(win, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    t = win.tour
    assert t.begin(TRIAL)
    _settle(qapp)
    key = lambda k, w=None: (QTest.keyClick(w or win.focusWidget(), k), _settle(qapp))        # noqa: E731
    assert win.focusWidget() is t.next and t.back.isHidden()
    key(Qt.Key_Right)
    assert t.walk.index == 1 and win.focusWidget() is t.next
    assert t.card.accessibleName() == TRIAL.stations[1].title and TRIAL.stations[1].text in t.next.accessibleDescription()
    assert t.dots.accessibleName() == "Schritt 2 von 3" and all(b.text() and b.toolTip() for b in (t.back, t.next, t.skip))
    round_ = []
    for _i in range(3):
        key(Qt.Key_Tab)
        round_.append(win.focusWidget())
    assert round_ == [t.skip, t.back, t.next]
    key(Qt.Key_Backtab)
    assert win.focusWidget() is t.back
    key(Qt.Key_Return)                                        # the button that has the focus
    assert t.walk.index == 0 and win.focusWidget() is t.next
    key(Qt.Key_Left)
    assert t.walk.index == 0
    key(Qt.Key_Return)
    key(Qt.Key_Left)
    assert t.walk.index == 0
    key(Qt.Key_Escape)
    assert not t.running() and _reported(win)[-1][0] == "skipped"
    assert t.begin(TRIAL, "trial.stats") and t.next.text() == "Fertig" and t.skip.isHidden()
    key(Qt.Key_Return)
    assert not t.running() and _reported(win)[-1][0] == "done"


def test_search_page_keys_and_the_setup_end_it(win, qapp):
    t = win.tour
    win.show_page("maps")
    history = list(win.history.places)
    assert t.begin(TRIAL, "trial.stats")
    win.focus_search()                                        # Ctrl+F
    assert not t.running() and win.palette.isVisible() and win.current_key() == "maps" and _reported(win)[-1][0] == "skipped"
    assert not t.begin(TRIAL)                            # and not behind the open search
    win.palette.close_palette()
    assert win.history.places == history
    assert t.begin(TRIAL, "trial.stats")
    win.nav_jump(0)                                           # Ctrl+1
    assert not t.running() and win.current_key() == win.nav_shown()[0] and win.history.places == history + [(win.current_key(), ())]
    assert t.begin(TRIAL, "trial.nav") and t.walk.station.page in ("", win.current_key())
    win.nav_jump(0)                                           # to the page that is there already
    assert not t.running() and win.current_key() == win.nav_shown()[0]
    assert t.begin(TRIAL, "trial.elements")
    win.show_page("maps")                                     # somebody else opens a page: it stays
    assert not t.running() and win.current_key() == "maps" and win._hist_hold == 0 and win.history.top[0] == "maps"
    assert t.begin(TRIAL, "trial.elements")
    win.show_setup(True)
    assert not t.running() and win.current_key() == "setup" and not t.begin(TRIAL)
    win.show_setup(False)


# ---- movement
def _still(t):
    return not t.picture.playing() and t.picture.frame == 1.0 and t._anim.state() != t._anim.State.Running


def test_no_timer_runs_when_nobody_can_see_it(win, qapp):
    t = win.tour
    win.seen.motion = True
    assert t.begin(TRIAL)
    _settle(qapp)
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QApplication
    tell = lambda kind: QApplication.sendEvent(win, QEvent(kind))                           # noqa: E731
    assert t.picture.playing()
    for name, off, on in (
            ("inactive", lambda: (setattr(win.seen, "active", False), tell(QEvent.WindowDeactivate)),
             lambda: (setattr(win.seen, "active", True), tell(QEvent.WindowActivate))),
            ("minimised", lambda: (setattr(win.seen, "minimised", True), tell(QEvent.WindowStateChange)),
             lambda: (setattr(win.seen, "minimised", False), tell(QEvent.WindowStateChange))),
            ("covered", lambda: (setattr(win.seen, "exposed", False), tell(QEvent.Hide)),
             lambda: (setattr(win.seen, "exposed", True), tell(QEvent.Show))),
            ("DBD in front", lambda: t.set_state(True, False), lambda: t.set_state(False, False)),
            ("a question", lambda: t.set_state(False, True), lambda: t.set_state(False, False))):
        off()
        assert _still(t), name
        t.go(1)                                               # the next station does not move either
        _settle(qapp)
        assert _still(t), name
        t.go(-1)
        on()
        _settle(qapp)
        assert t.picture.playing(), name
    win.seen.motion = False                                     # "Weniger Bewegung"
    t.go(1)
    assert _still(t) and t._shade == 1.0 and (t.card.x(), t.card.y()) == t.place.card[:2]
    t.end()
    assert _still(t) and not t._soon_timer.isActive() and not t._miss_timer.isActive()


def test_a_picture_plays_twice_and_then_no_timer_is_left(win, qapp, monkeypatch):
    from fogscout import qt_tour
    now = [100.0]
    monkeypatch.setattr(qt_tour, "time", types.SimpleNamespace(perf_counter=lambda: now[0]))
    t = win.tour
    win.seen.motion = True
    assert t.begin(TRIAL)
    assert _until(qapp, lambda: t._anim.state() != t._anim.State.Running)
    pic, whole = t.picture, qt_tour.SCENES["detect"][0]
    pic.play(False)
    pic.play(True)
    now[0] += whole / 2
    pic._next()
    assert pic.playing() and 0 < pic.frame < 1
    now[0] += whole / 2 + qt_tour.REST_S + whole / 2          # in the second run
    pic._next()
    assert pic.playing() and 0 < pic.frame < 1
    now[0] += whole / 2
    pic._next()
    assert pic.finished and _still(t)
    t._motion_check()
    assert _still(t)                                          # not a third time
    t.go(1)
    _settle(qapp)
    assert pic.playing()                                      # another picture


def test_only_the_picture_is_drawn_while_it_plays(win, qapp):
    """The page behind the see-through layer costs most: a new frame must not reach it."""
    t = win.tour
    win.seen.motion = True
    assert t.begin(TRIAL)
    assert _until(qapp, lambda: t._anim.state() != t._anim.State.Running and not t._soon_timer.isActive())
    _settle(qapp)
    drawn, real = [], type(t).paintEvent
    try:
        type(t).paintEvent = lambda self, e: (drawn.append(e.region().boundingRect()), real(self, e))[1]
        first = t.picture.frame
        assert _until(qapp, lambda: t.picture.frame > first + .05)
        _settle(qapp)
    finally:
        type(t).paintEvent = real
    assert drawn == []


# ------------------------------------------------------------------ the question in the corner of a page
def _asked(w):
    return [arg for a, arg in w.posted if a == "chapter"]


def test_the_question_stands_in_the_corner_and_takes_nothing(win, qapp):
    """In every size and text size: inside the page, lower right, its buttons whole, the focus where it was."""
    card = win.chapter_card
    for zoom in (1.0, 1.5):
        win.apply_theme(zoom == 1.0, zoom)
        for w, h in SIZES:
            if w < 560 * zoom or h < 480 * zoom:
                continue
            win.resize(w, h)
            for page in (c.page for c in tour.CHAPTERS if c.page and c.asks):
                win.show_page(page)
                _settle(qapp)
                assert card.isHidden()                                    # the page before ended it
                win.nav.setFocus()
                card.ask(tour.chapter(page))
                _settle(qapp)
                spot, area = card.geometry(), win.stack.geometry()
                assert card.isVisible() and win.focusWidget() is win.nav and area.contains(spot), (page, w, h, zoom)
                right, low = area.right() - spot.right(), area.bottom() - spot.bottom()
                assert right == low == round(tour.MARGIN * zoom) and spot.height() <= .4 * h, (page, w, h, zoom, spot)
                assert tour.chapter(page).title in card.title.text() and card.accessibleName() == card.title.text()
                for b in (card.yes, card.later, card.never):
                    at = b.mapTo(card, b.rect().topLeft())
                    assert b.toolTip() and b.width() >= b.minimumSizeHint().width() and b.height() >= b.minimumSizeHint().height()
                    assert at.y() + b.height() <= card.height() and at.x() + b.width() <= card.width(), (page, w, h, zoom)
                for label in (card.title, card.text):
                    assert label.isHidden() or label.height() >= label.heightForWidth(label.width()), (page, w, h, zoom)
    assert _asked(win) == []


def test_the_question_fits_in_every_language(win, qapp, monkeypatch):
    from fogscout import i18n, qt_tour
    win.resize(560, 480)
    for code in i18n.CODES:
        own = i18n.table("en") if code == "en" else {} if code == "de" else _own(code)
        monkeypatch.setattr(qt_tour, "_", lambda text, own=own, **kw: own.get(text, text).format(**kw) if kw else own.get(text, text))
        card = qt_tour.ChapterCard(win, win.centralWidget(), win._post)
        card.setStyleSheet(win._qss)
        for c in (c for c in tour.CHAPTERS if c.page):
            card.ask(c)
            _settle(qapp)
            assert win.stack.geometry().contains(card.geometry()), (code, c.id)
            for b in (card.yes, card.later, card.never):
                assert b.mapTo(card, b.rect().bottomRight()).x() < card.width() and b.width() >= b.minimumSizeHint().width(), (code, c.id)
        card.close_card()
        card.deleteLater()


def test_each_answer_is_told_once_and_not_by_a_click_meant_for_the_page(win, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    card = win.chapter_card
    win.show_page("maps")
    for b, what in ((card.yes, "show"), (card.later, "later"), (card.never, "never")):
        win.posted.clear()
        win.nav.setFocus()
        card.ask(tour.chapter("maps"))
        _settle(qapp)
        QTest.mouseClick(b, Qt.LeftButton)
        assert card.isVisible() and _asked(win) == []                     # it has only just come
        card._since -= 1
        QTest.mouseClick(b, Qt.LeftButton)
        assert card.isHidden() and _asked(win) == [("maps", what)] and win.focusWidget() is win.nav
        card.later.click()
        assert len(_asked(win)) == 1
    card.ask(tour.chapter("maps"))
    card._since -= 1
    win.posted.clear()
    card.later.setFocus(Qt.TabFocusReason)                                # by keys: Tab leads there, Esc is "Nicht jetzt"
    QTest.keyClick(card.later, Qt.Key_Escape)
    assert _asked(win) == [("maps", "later")] and not card.isAncestorOf(win.focusWidget() or win)


def test_the_question_goes_with_its_page_and_follows_the_window(win, qapp):
    card = win.chapter_card
    win.show_page("maps")
    card.ask(tour.chapter("maps"))
    before = card.geometry()
    win.resize(1300, 900)
    _settle(qapp)
    assert card.isVisible() and card.geometry() != before and win.stack.geometry().contains(card.geometry())
    small = card.width()
    win.apply_theme(False, 1.5)
    _settle(qapp)
    assert card.width() > small and win.stack.geometry().contains(card.geometry())
    win.show_page("overlay")
    assert card.isHidden() and card.chapter is None
    card.ask(tour.chapter("overlay"))
    win.show_setup(True)
    assert card.isHidden() and _asked(win) == []
    win.show_setup(False, done=True)


# ------------------------------------------------------------------ named parts, buttons
def test_the_named_parts_exist(win):
    for page in (win.overview, win.maps, win._form("overlay").editor, win._form("settings").areas):
        assert {name: page.part(name) is not None for name in page.PARTS} == dict.fromkeys(page.PARTS, True)
        assert page.part("gone") is None


def test_every_kind_of_target_is_found(win, qapp):
    """Also those no station uses yet: around the navigation, a card and a row of the settings behind another area."""
    form = win._form("settings")
    st = [k for k, c in form.controls.items() if c[0] == "check" and form.areas.leads_to(k)]
    spots = [("nav", "search", ""), ("nav", "status", ""), ("nav", "log", ""), ("nav", "settings", ""), ("part", "map", "overview"),
             ("part", "tiles", "maps"), ("part", "search", "maps"), ("tab", "rec_clips_tab", "recordings"), ("key", st[0], "settings"), ("key", st[-1], "settings")]
    ch = tour.Chapter("all", "x", tuple(tour.Station(f"all.{i}", "x", "y " * 30, p, ((k, n),)) for i, (k, n, p) in enumerate(spots)))
    for size in ((1708, 1389), (700, 620)):
        win.resize(*size)
        _settle(qapp)
        assert win.tour.begin(ch)
        for s in ch.stations:
            _settle(qapp)
            assert win.tour.place.hole is not None, (s.targets, size)
            _fits(win, (s.targets, size))
            win.tour.go(1)
        assert not win.tour.running()


def test_the_fixed_words_are_in_every_language(win):
    """The buttons and hints."""
    from fogscout import i18n
    t = win.tour
    fixed = [t.back.text(), "Weiter", "Fertig", t.skip.text(), t.back.toolTip(), t.next.toolTip(), t.skip.toolTip(), "Schritt {n} von {total}"]
    with open(os.path.join(ROOT, "fogscout", "qt_tour.py"), encoding="utf-8") as fh:
        for node in ast.walk(ast.parse(fh.read())):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") in ("_", "N_") and isinstance(node.args[0], ast.Constant):
                fixed.append(node.args[0].value)
    for code in i18n.CODES:
        if code != "de":
            own = i18n.table("en") if code == "en" else importlib.import_module(f"fogscout.i18n_{code}").T      # not the English below it
            assert [w for w in fixed if w not in own] == [], code


# ------------------------------------------------------------------ the program
@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


def _app(root, **settings):
    import json
    from fogscout.app import App
    (root / "settings.json").write_text(json.dumps(dict({"welcome_seen": True}, **settings)), encoding="utf-8")
    app = App(str(root), simulate=str(root / "sim"))
    app.qt.tour._window_now = lambda: (True, False, True)
    app.qt.show()
    _turn(app)
    return app


def _turn(app, n=4):
    for _i in range(n):
        app._drain_events()
        app.qapp.processEvents()
        app._qt_refresh()
        app.qapp.processEvents()


def test_the_program_walks_through_and_no_setting_changes(app_root):
    import copy
    app = _app(app_root, ui_motion="off")
    try:
        assert not app.qt.tour.running() and not app._tour_start("trial")                 # nothing starts by itself
        told = []
        app._report_once = lambda key, text: told.append((key, text))
        for size in ((1200, 800), (700, 620)):
            app.qt.resize(*size)
            _turn(app)
            before = copy.deepcopy({k: v for k, v in app.settings.data.items() if k != "qt_geometry"})
            assert app._tour_start(TRIAL)
            for s in TRIAL.stations:
                _turn(app)
                assert app.qt.tour.walk.station is s and app.qt.tour.place.hole is not None, (s.id, size)
                _fits(app.qt, (s.id, size))
                app.qt.tour.go(1)
            _turn(app)
            after = {k: v for k, v in app.settings.data.items() if k != "qt_geometry"}
            assert after.pop("tour_seen") == ["trial"]
            before.pop("tour_seen")
            assert after == before and app.qt.current_key() == "overview" and told == []
    finally:
        app.quit()


def test_the_introduction_remembers_its_station(app_root):
    intro = tour.Chapter(tour.INTRO, "x", TRIAL.stations)
    app = _app(app_root)
    try:
        assert app._tour_start(intro)
        app.qt.tour.go(1)
        _turn(app)
        assert (app.settings.get("tour_state"), app.settings.get("tour_at")) == ("running", "trial.elements")
        app.qt.tour.end()
        _turn(app)
        assert (app.settings.get("tour_state"), app.settings.get("tour_at"), app.settings.get("tour_seen")) == ("skipped", "", [])
        assert app._tour_start(intro, at="trial.stats") and app.qt.tour.walk.last
        app.qt.tour.go(1)
        _turn(app)
        assert app.settings.get("tour_state") == "done"
    finally:
        app.quit()


def test_it_waits_for_the_game_and_below_a_question(app_root, monkeypatch):
    app = _app(app_root, ui_motion="on")
    t = app.qt.tour
    front = {"on": False}
    monkeypatch.setattr(app_tour, "foreground_root", lambda: 1)
    monkeypatch.setattr(app_tour, "is_game_window", lambda _h: front["on"])
    try:
        # the program looks for the game's window itself once a second – here it stays with this one, wherever the test runs
        app._game_checked = float("inf")
        app.simulate, app.game = None, types.SimpleNamespace(minimized=True)
        assert not app._tour_start(TRIAL, by_itself=True)             # nobody asked for it: not while DBD runs
        assert app._tour_start(TRIAL)
        _turn(app)
        assert t.picture.playing()
        front["on"] = True
        app._tour_tick()
        assert _still(t) and t.walk.index == 0
        front["on"] = False
        app._tour_tick()
        assert t.picture.playing()
        app.simulate, app.game = str(app_root / "sim"), None
        app._ask("Frage", "Wirklich?", lambda: None)
        _turn(app)
        assert app.qt.message.isVisible() and _still(t) and t.running()
        t.go(1)
        assert t.walk.index == 0                                          # it waits
        app._qt_event("answer", False)
        app.qt.message.hide()
        _turn(app)
        assert t.picture.playing() and app.qt.focusWidget() is t.next
        app.qt.focus_search()
        assert not t.running() and app.qt.palette.isVisible()
    finally:
        app.quit()


def test_leaving_the_program_in_the_middle_keeps_the_station(app_root):
    import json
    app = _app(app_root)
    try:
        assert app._tour_start(tour.Chapter(tour.INTRO, "x", TRIAL.stations), at="trial.elements")
        _turn(app)
    finally:
        app.quit()
    stored = json.loads((app_root / "settings.json").read_text(encoding="utf-8"))
    assert (stored["tour_state"], stored["tour_at"]) == ("running", "trial.elements")


def _walk_intro(app, size, targets=None):
    """The whole introduction in one size: the page of each station and what it points at."""
    app.qt.resize(*size)
    _turn(app)
    assert app._tour_start(tour.INTRO)
    got = {}
    while app.qt.tour.running():
        _turn(app)
        t = app.qt.tour
        s = t.walk.station
        assert not app.qt.message.isVisible(), s.id                          # nothing the program has to say lies over it
        assert not s.page or app.qt.current_key() == s.page
        if s.targets:
            assert t.place.hole is not None, (s.id, size)
            _fits(app.qt, (s.id, size))
            spot = t._spot(s)[0]
            got[s.id] = next((n for k, n in s.targets if t._find(k, n, s.page) and t._find(k, n, s.page)[0] is spot), None)
            if s.targets[0][0] == "tab" and got[s.id] == s.targets[0][1]:
                assert spot.tabText(spot.tabAt(t._find(*s.targets[0], s.page)[1]().center())) == "Clips"
        t.go(1)
    _turn(app)
    return got


@pytest.mark.parametrize("settings", (
    {}, {"rec_on": False, "shots": 1}, {"nav_order": ["settings", "stats", "recordings", "maps", "overlay", "overview"], "nav_collapsed": True, "hotkeys": {"mark_clip": ""}},
    {"rec_on": True, "rec_port": 1}, {"rec_on": True, "rec_source": "own", "rec_own_told": True, "ui_zoom": 1.5}))
def test_the_introduction_points_at_the_real_pages(app_root, monkeypatch, settings):
    """Empty data, another order of the pages, no key, recording off / with an OBS that is not there / by Fog Scout itself."""
    from fogscout import launch
    opened = []
    monkeypatch.setattr(launch, "open_url", lambda *a, **k: opened.append(a) or True)
    (app_root / "none").mkdir(exist_ok=True)
    settings = dict(settings)
    shots = settings.pop("shots", 0)                                          # recording off, but the page is not empty
    if shots:
        from PIL import Image
        Image.new("RGB", (320, 180)).save(app_root / "none" / "20260102030405_1.png")
    app = _app(app_root, ui_motion="off", shots_folder=str(app_root / "none"), **settings)
    pages = []
    event = app._qt_event
    monkeypatch.setattr(app, "_qt_event", lambda a, arg=None: (pages.append(arg) if a == "page" else None, event(a, arg))[1])
    try:
        zoom = settings.get("ui_zoom", 1)
        for size in ((1708, 1389), (round(560 * zoom), round(480 * zoom))):
            got = _walk_intro(app, size)
            mark = "intro.mark_no_key" if "hotkeys" in settings else "intro.mark"
            rec = "rec_card" if settings.get("rec_on") else "rec_setup_btn"
            rec, clips = ("rec_rounds_tab", "rec_clips_tab") if shots else (rec, rec)
            assert got == {"intro.overview": "map", "intro.overlay": "ov.elements", "intro.maps": "tile", mark: rec, "intro.share": clips,
                           "intro.stats": "stats_empty", "intro.search": "search"}, size
            assert app.settings.get("tour_state") == "done"
        assert opened == [] and "server" not in pages
    finally:
        app.quit()


def test_help_and_the_search_open_what_is_there(app_root, monkeypatch):
    from fogscout import app_settings, app_stats, launch, matchguide
    opened = []
    monkeypatch.setattr(launch, "open_url", lambda *a, **k: opened.append(a[0]) or True)
    app = _app(app_root, ui_motion="off", tour_state="done")
    q = app.qt
    try:
        for state in ("done", "skipped"):                                    # again, whatever became of it before
            app.settings.set("tour_state", state)
            app._qt_event("help", "tour")
            assert q.tour.running() and q.tour.walk.station.id == "intro.welcome"
            q.tour.end()
        app._qt_event("help", "setup")
        _turn(app)
        assert q.current_key() == "setup"
        app._qt_event("help", "tour")                                         # over the setup: that is put aside
        _turn(app)
        assert q.tour.running() and q.current_key() != "setup"
        q.tour.end()
        app._qt_event("help", "contact")
        _turn(app)
        card = q.forms["settings"].controls["st.contact.copy"][1]
        assert q.current_key() == "settings" and card.isVisibleTo(q)
        app._qt_event("help", "match")
        _turn(app)
        assert q.match_guide.isVisible()
        app._qt_event("help", "match")                                        # once more: the same one
        assert q.match_guide.isVisible() and app._mguide is not None
        q.match_guide.leave()
        _turn(app)
        assert q.match_guide is None and app._mguide is None
        app._qt_event("help", "manual")
        assert opened == [app_settings.MANUAL.format(file="HANDBUCH.de.md")] and not q.message.isVisible()
        said = []
        monkeypatch.setattr(app, "_inform", lambda *a: said.append(a[1]))
        app._game_checked = float("inf")                                      # the pretended game is not looked for again
        app.simulate, app.game = None, types.SimpleNamespace(minimized=True)
        monkeypatch.setattr(app_stats, "find_game_window", lambda *a: None)
        app._qt_event("help", "manual")
        assert len(opened) == 1 and said == [matchguide.AFTER_GAME]           # no page while DBD runs
        app.simulate, app.game = str(app_root / "sim"), None
        monkeypatch.setattr(launch, "open_url", lambda *a, **k: False)
        app._qt_event("help", "manual")
        assert "docs/HANDBUCH.de.md" in said[-1]
        entry = next(e for e in app._palette_actions() if e.action == "tour")
        assert entry.title == "Einführung starten"
        app._palette_run(entry, False)
        assert q.tour.running()
        q.tour.end()
    finally:
        app.quit()


def test_the_choice_about_movement_is_the_introductions(app_root, monkeypatch):
    monkeypatch.setattr(app_tour, "windows_animates", lambda: True)
    app = _app(app_root, ui_motion="odd")
    try:
        assert app.motion_var.get() == "Wie Windows" and app.qt.tour.motion()
        for words, value, moves in (("Aus", "off", False), ("An", "on", True), ("Wie Windows", "auto", True)):
            app.motion_var.set(words)
            app._motion_changed()
            assert app.settings.get("ui_motion") == value and app.qt.tour.motion() is moves
    finally:
        app.quit()


def test_the_manual_is_in_the_repository():
    from fogscout import app_settings
    assert app_settings.MANUAL.startswith("https://github.com/senisinx/fog-scout/blob/main/docs/")
    assert all(os.path.exists(os.path.join(ROOT, "docs", f)) for f in ("HANDBUCH.de.md", "MANUAL.md"))
