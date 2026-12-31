"""FSC-0115: the page "Rechner" – built from the program's own methods on a stand-in for the App, with its real model, page
and controls: the shelf shows every perk and finds both its names, a click fills the place picked, nothing moves while one
looks around, builds are kept by name, and everything fits at every width in German and Russian."""
import json
import time

import pytest

from fogscout import i18n, official, perkinfo, qt_theme, tooltip
from fogscout import uimodel as ui
from fogscout.gencalc import KILLER

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractScrollArea, QWidget  # noqa: E402

from fogscout import qt_boards, qt_pages  # noqa: E402
from fogscout.app import App  # noqa: E402
from fogscout.app_calc import NONE, CalcTab  # noqa: E402
from fogscout.app_qt import ui_act, ui_layout, ui_shown, ui_state  # noqa: E402
from fogscout.config import Settings  # noqa: E402
from layoutfit import cut_on, misfits  # noqa: E402

TEAM = {"area": "repair", "n": 4, "killer": ["Dead Man's Switch"], "killer_name": "The Nurse", "counts": {},
        "survivors": [[["Prove Thyself", "Resilience"], "Toolbox", ["Wire Spool"], 100], [["Built to Last"], "", [], 100],
                      [[], "Flashlight", [], 100], [[], "", [], 100]]}


class Desk(CalcTab):
    """What the page needs of the App."""
    _scroll_tab = App._scroll_tab

    def __init__(self, folder, calc=None, **settings):
        self.data_dir = str(folder)
        self.settings = Settings(str(folder / "settings.json"))
        if calc:
            self.settings.set("calc", json.loads(json.dumps(calc)))
        for k, v in settings.items():
            self.settings.set(k, v)
        self.nb, self.saved, self.asked = ui.Notebook(ui.Root()), 0, []
        self.tab = self._tab_calc()
        self.nb.add(self.tab)

    def _save_soon(self):
        self.saved += 1

    def _official_path(self):
        return str(self.data_dir) + "/" + official.FILE

    def _ask(self, title, text, go, **kw):
        self.asked.append(text)
        go()

    def tiles(self) -> dict:
        return {t[0]: t for t in self._calc_view()["shelf"]["tiles"]}


@pytest.fixture
def show():
    """show(desk, zoom, width, height) → the page in a parent of its own, never on the screen."""
    import shiboken6
    from fogscout import qt_common, qt_window
    qapp, before, made = qt_window.application(), i18n.current(), []
    old = qt_theme.current_dark(), qt_theme.current_zoom()

    def settle(turns=6):
        for _i in range(turns):
            qapp.processEvents()

    def build(desk, zoom=1.0, width=1454, height=1389):
        qt_theme.set_dark(True, zoom)
        reg = {}
        node = ui_layout(desk.tab, reg)

        def refresh():
            page.show_states({k: ui_state(reg[k]) for k in page.controls if k in reg})

        def post(action, arg=None):
            if action == "act" and ui_shown(reg[arg[0]]):
                ui_act(reg[arg[0]], arg[1])
            refresh()
        page = qt_pages.AutoPage(post, "Rechner", node)
        holder = QWidget()
        holder.setAttribute(Qt.WA_DontShowOnScreen)
        page.setParent(holder)
        made.append(holder)
        page.setStyleSheet(qt_theme.stylesheet(True, zoom))
        qt_common.rezoom(page, zoom)
        refresh()
        page.resize(width, height)
        holder.show()
        page.show()
        settle()
        page.refresh, page.settle = refresh, settle
        page.view = lambda what: page.findChild(qt_boards.VIEWS[what])
        return page
    build.settle = settle
    yield build
    for holder in made:
        if shiboken6.isValid(holder):
            holder.hide()
            shiboken6.delete(holder)
    i18n.set_language(before)
    qt_theme.set_dark(*old)
    settle()


# ------------------------------------------------------------------ what the page says
def test_the_shelf_has_every_perk_and_says_what_each_does_here(tmp_path):
    desk = Desk(tmp_path, TEAM)
    for who, side in ((3, "S"), (KILLER, "K")):
        desk._calc_place_act(("place", who, "perk", 3))
        tiles = desk.tiles()
        mine = {desk._calc_same(v.get()) for v in desk._calc_places(who)[0]}
        missing = {n for n in perkinfo.names(side) if n not in tiles and desk._calc_same(n) not in mine
                   and not any(t.startswith(n + " (") for t in tiles)}
        assert not missing
        for name, _local, _path, state, share, value, _level, word in tiles.values():
            assert (state == "acts") == bool(value and share) and (value or word), name       # a number or a word
        helps = "ok" if side == "S" else "err"                  # for the one whose build it is
        order = [t[4] if t[6] == helps else -t[4] for t in tiles.values() if t[3] == "acts"]
        acts = [t[3] == "acts" for t in tiles.values()]         # what helps most first, what does nothing last
        assert order == sorted(order, reverse=True) and order[0] == 1.0 and acts == sorted(acts, reverse=True)


def test_the_card_beside_the_shelf_explains_what_is_picked(tmp_path):
    desk = Desk(tmp_path, TEAM)
    desk._calc_place_act(("place", 3, "perk", 0))
    best = desk._calc_view()["shelf"]["tiles"][0]
    detail = desk._calc_view()["detail"]
    assert detail["name"] == best[0] and detail["says"][0].startswith("Spart ")         # an empty place: the best one, and
    assert detail["says"][1] == best[5].lstrip("−") != best[5]                          # the number of its tile
    desk._calc_shelf_act(("pick", "Kindred"))
    detail = desk._calc_view()["detail"]
    assert detail["name"] == "Kindred" and detail["local"] and detail["says"][0] == perkinfo.reason("Kindred", "de") != ""
    assert detail["does"] == perkinfo.effect("Kindred", "de")
    desk._calc_shelf_act(("pick", "Botany Knowledge"))
    assert "anderen Bereich" in desk._calc_view()["detail"]["says"][0]
    desk._calc_place_act(("place", KILLER, "perk", 0))
    detail = desk._calc_view()["detail"]
    assert detail["name"] == "Dead Man's Switch" and detail["says"][0].startswith("Kostet ") and detail["level"] == "err"
    assert detail["basis"].startswith("Anzahl = ") and ui_shown(desk.calc_count_boxes[0])
    desk._calc_shelf_act(("pick", "Undone"))                                            # not in the place: no count to set
    assert not any(ui_shown(b) for b in desk.calc_count_boxes)


def test_a_name_without_a_picture_of_its_own_shows_its_twins(tmp_path):
    desk = Desk(tmp_path)
    for name, twin in (("Gaining Steam", "Batteries Included"), ("Hex: Eye for an Eye", "Hex: Two Can Play"),
                       ("One-Track Mind", "Friends 'til the End")):
        assert perkinfo.twins(name) == [twin] and perkinfo.twins(twin) == [name]
        assert desk._calc_pic(name, "perk") == desk._calc_pic(twin, "perk") is not None


def test_a_click_fills_the_place_and_an_item_or_all_builds(tmp_path):
    desk = Desk(tmp_path, TEAM)
    desk._calc_place_act(("place", 3, "perk", 1))
    desk._calc_shelf_act(("put", "Déjà Vu"))
    assert desk.calc_surv[3][0][1].get() == "Déjà Vu" and desk.saved and desk._calc_place == (3, "perk", 1)
    assert desk.settings.get("calc")["survivors"][3][0] == ["Déjà Vu"]
    desk._calc_shelf_act(("put", "Prove Thyself"))                                      # another one in the same place
    assert desk.calc_surv[3][0][1].get() == "Prove Thyself"
    desk._calc_shelf_act(("put", "No Such Perk"))                                       # nothing the shelf offers
    assert desk.calc_surv[3][0][1].get() == "Prove Thyself"
    desk._calc_shelf_act(("pick", "Déjà Vu"))
    desk._calc_put_all()
    assert all("Déjà Vu" in [v.get() for v in perks] for perks, _tool in desk.calc_surv)
    assert desk.calc_surv[0][0][0].get() == "Prove Thyself"                             # nobody lost a perk
    desk._calc_place_act(("clear", 0, "item", 0))                                       # the item goes, its add-on too
    assert desk.calc_surv[0][1].get() == NONE and desk.calc_item_addons[0][0].get() == NONE
    desk._calc_place_act(("place", KILLER, "item", 0))
    assert set(desk.tiles()) == set(desk._calc_data().killers)
    desk._calc_shelf_act(("put", "The Trapper"))
    assert desk.calc_killer_var.get() == "The Trapper"
    desk._calc_put((KILLER, "perk", 1), "Thanatophobia")
    assert desk.calc_kill[1][1].get() == "2"                                            # its usual count


def test_the_large_number_is_what_was_chosen_and_stays_so(tmp_path):
    desk = Desk(tmp_path, TEAM)
    big = desk._calc_view()["result"]["big"]
    assert big == desk.calc_tree.item("all", "values")[1]
    desk.calc_metric_var.set("Ein Generator, alle zusammen")
    desk._calc_metric_picked()
    assert desk._calc_view()["result"]["big"] == desk.calc_tree.item("k4", "values")[1] != big
    desk._calc_area_pick("heal")
    desk._calc_area_pick("repair")
    assert desk.calc_metric_var.get() == "Ein Generator, alle zusammen"
    again = Desk(tmp_path, desk.settings.get("calc"))
    assert again.calc_metric_var.get() == "Ein Generator, alle zusammen"
    Desk(tmp_path, {**TEAM, "metric": {"repair": 7, "heal": "nonsense"}})._calc_view()   # a foreign value: the first one


def test_the_steps_end_at_the_result_and_the_fold_is_remembered(tmp_path):
    desk = Desk(tmp_path, TEAM)
    assert not ui_shown(desk.calc_steps) and desk._calc_view()["steps"]["rows"] == []
    desk._calc_steps_flip()
    rows = desk._calc_view()["steps"]["rows"]
    assert ui_shown(desk.calc_steps) and rows[-1][3] == desk._calc_view()["result"]["big"] and rows[0][4] == "base"
    assert all(abs(a[2] - b[1]) < 1e-6 for a, b in zip(rows[:-2], rows[1:-1]))           # each begins where the last ended
    before = len(rows)
    desk._calc_reset()
    assert len(desk._calc_view()["steps"]["rows"]) == before                            # the card keeps its height
    assert ui_shown(Desk(tmp_path, TEAM, calc_steps=True).calc_steps)


def test_builds_are_kept_by_name_and_loaded_into_the_right_card(tmp_path):
    desk = Desk(tmp_path, TEAM)
    assert not ui_shown(desk.calc_store) and desk.calc_store_load.instate(["disabled"])
    desk._calc_place_act(("place", 3, "perk", 0))
    desk._calc_store_save()
    assert desk.settings.get("calc_builds") == [] and "noch nichts" in desk.calc_store_msg.get()
    desk._calc_place_act(("place", 0, "perk", 0))
    desk.calc_name_var.set("  Gen   Rush ")
    desk._calc_store_save()
    assert desk.settings.get("calc_builds") == [{"name": "Gen Rush", "side": "S", "perks": ["Prove Thyself", "Resilience"],
                                                 "item": "Toolbox", "addons": ["Wire Spool"]}]
    desk._calc_place_act(("place", KILLER, "perk", 0))
    desk._calc_store_save()                                                             # no name: made of what is in it
    assert [b["name"] for b in desk.settings.get("calc_builds")] == ["The Nurse", "Gen Rush"]
    desk._calc_store_save()
    assert len(desk.settings.get("calc_builds")) == 2                                   # the same name: replaced
    desk.calc_store_var.set("Survivor: Gen Rush")
    desk._calc_store_use()                                                              # the Killer's card is picked
    assert [v.get() for v in desk.calc_surv[0][0]][:2] == ["Prove Thyself", "Resilience"]
    assert [v.get() for v, _n, _m in desk.calc_kill][0] == "Dead Man's Switch"
    desk._calc_place_act(("place", 2, "perk", 0))
    desk._calc_store_use()
    assert desk.calc_surv[2][1].get() == "Toolbox" and desk.calc_item_addons[2][0].get() == "Wire Spool"
    desk._calc_store_drop()
    assert desk.asked and [b["name"] for b in desk.settings.get("calc_builds")] == ["The Nurse"]


def test_the_last_loadout_is_offered_only_with_match_data(tmp_path):
    desk = Desk(tmp_path, TEAM)
    desk._calc_view()
    assert not ui_shown(desk.calc_loadout_btn)
    now = time.time()
    m = official.Match(t=now, map="Coal Tower", role="survivor", character="Meg Thomas", seconds=600,
                       perks=[["1", perkinfo.title("Prove Thyself", "de")], ["2", "kindred"], ["3", "Not a perk"]],
                       power=["4", "Toolbox"], addons=[["5", "Wire Spool"]])
    old = official.Match(t=now - 9000, map="Coal Tower", role="killer", character="The Nurse", seconds=600, perks=[["1", "Undone"]])
    official.merge(desk._official_path(), [old, m])
    desk._calc_view()
    assert ui_shown(desk.calc_loadout_btn)
    desk._calc_place_act(("place", 1, "perk", 0))
    desk._calc_loadout_use()
    assert [v.get() for v in desk.calc_surv[1][0]] == ["Prove Thyself", "Kindred", NONE, NONE]
    assert desk.calc_surv[1][1].get() == "Toolbox" and desk.calc_item_addons[1][0].get() == "Wire Spool"
    late = Desk(tmp_path, TEAM, matches_since=now + 60)                                 # deleted matches stay deleted
    late._calc_view()
    assert not ui_shown(late.calc_loadout_btn)


def test_every_button_explains_itself(tmp_path):
    desk = Desk(tmp_path, TEAM)
    tooltip.attach_all(desk.tab)
    assert tooltip.missing(desk.tab) == []


# ------------------------------------------------------------------ the page itself
def _key(w, key, text=""):
    QTest.keyClick(w, key) if not text else QTest.keyClicks(w, text)


def test_the_search_finds_both_names_and_enter_puts_the_first_in(tmp_path, show):
    desk = Desk(tmp_path, TEAM)
    desk._calc_place_act(("place", 3, "perk", 0))
    page = show(desk)
    shelf = page.view("shelf")
    everything = len(shelf.shown())
    assert everything == len(desk.tiles()) > 80
    for words in ("kindred", perkinfo.title("Kindred", "de")[:6].upper(), "KIND red"):
        shelf.search.setText(words)
        assert "Kindred" in shelf.shown() and len(shelf.shown()) < 10, words
    shelf.search.setText("xyzzy")
    assert shelf.shown() == []
    shelf.search.setText("kindred")
    _key(shelf.search, Qt.Key_Return)
    assert desk.calc_surv[3][0][0].get() == "Kindred"
    shelf.search.clear()
    shelf.only.click()                                                                  # only what acts here
    page.refresh()
    assert 0 < len(shelf.shown()) < everything and all(desk.tiles()[n][3] == "acts" for n in shelf.shown())


def test_a_place_is_picked_with_the_mouse_and_the_keyboard_and_emptied(tmp_path, show):
    desk = Desk(tmp_path, TEAM)
    page = show(desk)
    cards = page.view("builds").cards
    place = cards[1].places[1]
    assert "leer" in place.accessibleName() and "Built to Last" in cards[1].places[0].accessibleName()
    QTest.mouseClick(place, Qt.LeftButton)
    assert desk._calc_place == (1, "perk", 1) and place.picked
    _key(cards[1].places[0], Qt.Key_Return)
    assert desk._calc_place == (1, "perk", 0)
    _key(cards[1].places[0], Qt.Key_Delete)
    assert desk.calc_surv[1][0][0].get() == NONE and not cards[1].places[0].name
    QTest.mouseClick(cards[4].killer, Qt.LeftButton)
    assert desk._calc_place == (KILLER, "item", 0) and "The Trapper" in page.view("shelf").shown()
    lst = page.view("shelf").list
    lst.setCurrentIndex(lst.model().index(3, 0))
    _key(lst, Qt.Key_Return)
    assert desk.calc_killer_var.get() == page.view("shelf").shown()[3]


def test_pointing_at_a_thing_says_what_it_is_and_does(tmp_path, show):
    """FSC-0123: on the shelf and in the builds – the names, the sentence of the card beside the shelf, the effect."""
    from PySide6.QtCore import QEvent, QPoint
    from PySide6.QtGui import QHelpEvent
    from PySide6.QtWidgets import QApplication, QToolTip
    desk = Desk(tmp_path, TEAM)
    page = show(desk)

    def said(w, at=None):
        at = at or QPoint(w.width() // 2, w.height() // 2)
        QToolTip.hideText()
        QApplication.sendEvent(w, QHelpEvent(QEvent.ToolTip, at, w.mapToGlobal(at)))
        return QToolTip.text()

    def detail():
        return desk._calc_view()["detail"]
    shelf, cards = page.view("shelf"), page.view("builds").cards
    for i in (0, 1):
        text = said(shelf.list.viewport(), shelf.list.visualRect(shelf.list.model().index(i, 0)).center())
        name = shelf.shown()[i]
        desk._calc_shelf_act(("pick", name))
        d = detail()
        flat = text.replace("\n", " ")
        assert text.split("\n")[0] == (f"{name} – {d['local']}" if d["local"] else name) and d["does"] and d["does"] in flat and "".join(d["says"]) in flat
    assert max(map(len, text.split("\n"))) < 90                                         # lines one can read
    for card, place, kind in ((0, 0, "perk"), (0, 4, "item"), (0, 5, "addon"), (4, 0, "perk")):
        w = cards[card].places[place]
        assert w.kind == kind and w.name
        text = said(w)
        QTest.mouseClick(w, Qt.LeftButton)
        d, flat = detail(), text.replace("\n", " ")
        assert d["name"] == w.name and text.startswith(w.name) and d["does"] in flat, text
        assert "„Fünf Generatoren, alle zusammen“" in flat and w.accessibleDescription() in flat, text
        if kind != "item":                                                              # (the shelf has it without its add-ons)
            assert "".join(d["says"]) in flat, text
    assert "Grundgeschwindigkeit" in said(cards[4].killer) and said(cards[3].places[0]) == "Perk 1"
    QTest.mouseClick(cards[0].places[4], Qt.LeftButton)                                  # items on the shelf
    text = said(shelf.list.viewport(), shelf.list.visualRect(shelf.list.model().index(0, 0)).center())
    assert text.startswith(shelf.shown()[0]) and len(text.split("\n")) >= 2
    gains = page.view("gains").list
    text = said(gains.viewport(), gains.visualRect(gains.model().index(0, 0)).center())
    assert text.startswith("Dead Man's Switch · Killer\n") and "Kostet " in text
    QToolTip.hideText()


def test_a_tooltip_is_plain_text_and_nothing_is_reckoned_for_it(tmp_path, show, monkeypatch):
    desk = Desk(tmp_path, TEAM)
    page = show(desk)
    assert qt_boards.tip_lines("a <b>c</b>\nd", page) == "<qt>a &lt;b&gt;c&lt;/b&gt;<br>d</qt>"
    assert qt_boards.tip_lines("wort " * 60, page).count("\n") >= 2 and "\n" in qt_boards.tip_lines("字" * 80, page)
    monkeypatch.setattr(desk, "_calc_views", lambda: pytest.fail("reckoned again"))
    model = page.view("shelf").list.model()
    assert all(model.data(model.index(i, 0), Qt.ToolTipRole) for i in range(model.rowCount()))


def test_what_opens_later_is_on_the_page_in_its_place(tmp_path, show):
    """Folded, closed or not offered when the page was built: the saved builds, the steps, the last loadout."""
    desk = Desk(tmp_path, TEAM)
    page = show(desk)

    def at(w):
        page.refresh()
        page.settle()
        q = page.controls[str(w)][1] if str(w) in page.controls else None
        return q.mapTo(page, q.rect().topLeft()).y() if q is not None and q.isVisibleTo(page) else None
    result = page.view("result")
    before = result.mapTo(page, result.rect().topLeft()).y()
    assert at(desk.calc_store_load) is None and at(desk.calc_steps) is None and at(desk.calc_loadout_btn) is None
    desk._calc_store_flip()
    assert at(desk.calc_area_btns["repair"]) < at(desk.calc_store_load) < at(desk.calc_metric_box)
    desk._calc_store_flip()
    desk._calc_steps_flip()
    assert at(desk.calc_store_load) is None and at(desk.calc_steps) > before == result.mapTo(page, result.rect().topLeft()).y()
    official.merge(desk._official_path(), [official.Match(t=time.time(), map="Coal Tower", role="killer", character="The Nurse",
                                                          seconds=600, perks=[["1", "Undone"]])])
    page.refresh()
    assert at(desk.calc_loadout_btn) == at(desk.calc_store_btn)
    desk._calc_loadout_use()
    assert [v.get() for v, _n, _m in desk.calc_kill][0] == "Undone" and desk.calc_killer_var.get() == "The Nurse"


@pytest.mark.parametrize("data", [False, True])
def test_the_button_for_the_last_loadout_is_there_or_not_from_the_first_look_on(tmp_path, show, data):
    """It went after the first look, and all below it moved up by a line."""
    desk = Desk(tmp_path, TEAM)
    path = desk._official_path()
    if data:
        official.merge(path, [official.Match(t=time.time(), map="Coal Tower", role="killer", character="The Nurse", seconds=600, perks=[["1", "Undone"]])])
        desk = Desk(tmp_path, TEAM)
    first = bool(desk.calc_loadout_btn.winfo_manager())
    page = show(desk)
    page.refresh()
    assert first is data is bool(desk.calc_loadout_btn.winfo_manager())


def test_a_builds_name_is_never_cut_to_the_same_word_and_the_killers_are_not_sorted_by_effect(tmp_path, show):
    i18n.set_language("ru")
    desk = Desk(tmp_path, TEAM)
    page = show(desk, 1.5, 1423)
    builds = page.view("builds").cards
    fm = builds[0].fontMetrics()
    full = [c.heading(fm, 1000) for c in builds[:4]]
    assert len(set(full)) == 4 and [c.heading(fm, fm.horizontalAdvance(full[0]) - 1) for c in builds[:4]] == ["S1", "S2", "S3", "S4"]
    shelf = page.view("shelf")
    assert shelf.note.full_text()
    desk._calc_place_act(("place", KILLER, "item", 0))
    page.refresh()
    assert not shelf.note.full_text()                                                   # in the order of their names


def _screen(page) -> dict:
    """Where everything of the first screen stands."""
    desk = page.findChild(qt_boards.Desk)
    out = {k: desk.cards[k].geometry().getRect() for k in ("builds", "shelf", "detail", "assume", "gains")}
    detail = desk.cards["detail"]
    for w in [page.view("result"), desk, *detail.findChildren(QWidget)]:
        if w.isVisibleTo(page) and not w.parentWidget().inherits("QComboBox"):
            out[id(w)] = w.geometry().getRect()[:3 if w is desk else 4]                  # (what is below may grow)
    return out


@pytest.mark.parametrize("width", [1454, 3190])
def test_nothing_moves_while_one_looks_around_and_changes_a_value(tmp_path, show, width):
    """The user: nothing may jump. A pick, a perk put in or taken out, another place – the cards stay where they are."""
    desk = Desk(tmp_path, TEAM)
    desk._calc_place_act(("place", 3, "perk", 0))
    page = show(desk, 1.0, width)
    options = {id(w) for row, _v, _n in desk.calc_tokens for w in [page.controls.get(str(row), (0, None))[1]]}

    def now():
        page.refresh()
        page.settle()
        return {k: v for k, v in _screen(page).items() if k not in options}
    before = now()
    for name in ("Kindred", "Bardic Inspiration", "Deadline", "Technician"):
        desk._calc_shelf_act(("pick", name))
        assert now() == before, name
    desk._calc_put_shown()
    assert now() == before
    desk.calc_opts["kicks"][0].set("4")
    desk._calc_changed()
    assert now() == before
    desk._calc_place_act(("clear", 3, "perk", 0))
    desk._calc_place_act(("place", 1, "addon", 0))
    cards = ("builds", "shelf", "detail", "assume", "gains")
    for slot in (0, 2):                                                                 # its count is asked, an empty one's not
        desk._calc_place_act(("place", KILLER, "perk", slot))
        after = now()
        assert ui_shown(desk.calc_count_boxes[0]) == (slot == 0) and {k: after[k] for k in cards} == {k: before[k] for k in cards}


def test_the_shelf_keeps_its_place_and_scrolls_inside_itself(tmp_path, show):
    desk = Desk(tmp_path, TEAM)
    desk._calc_place_act(("place", 3, "perk", 0))
    page = show(desk)
    shelf = page.view("shelf")
    bar = shelf.list.verticalScrollBar()
    assert bar.maximum() > 0
    bar.setValue(400)
    desk._calc_shelf_act(("pick", shelf.shown()[12]))
    page.refresh()
    assert bar.value() == 400                                                           # a pick does not scroll it back
    desk._calc_place_act(("place", 2, "perk", 0))
    page.refresh()
    assert bar.value() == 0                                                             # another place: from the top
    area = next(a for a in [page, *page.findChildren(QAbstractScrollArea)] if a.isAncestorOf(shelf) and a.inherits("QScrollArea"))
    low = shelf.mapTo(area.viewport(), shelf.rect().bottomLeft()).y()
    assert low < area.viewport().height()                                               # it ends with the window


def test_the_pictures_come_from_a_thread(tmp_path, show, monkeypatch):
    """Painting never reads a file: what is not there yet is drawn without, and once more when it came."""
    fresh = qt_boards.Pictures()
    monkeypatch.setattr(qt_boards, "_PICTURES", [fresh])
    desk = Desk(tmp_path, TEAM)
    page = show(desk, 1.0, 1454, 900)
    page.grab()
    assert fresh._have or fresh._want
    end = time.monotonic() + 20
    while fresh._want and time.monotonic() < end:
        page.settle()
        time.sleep(0.01)
    assert not fresh._want and not fresh._timer.isActive() and all(fresh._have.values())
    assert fresh.get(next(iter(fresh._have)), 40, 1.0, page) is not None


@pytest.mark.parametrize("lang", ["de", "ru"])
@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_everything_fits_at_every_width(tmp_path, show, lang, zoom):
    i18n.set_language(lang)
    for area in ("repair", "k_attack"):
        desk = Desk(tmp_path, {**TEAM, "area": area}, calc_steps=area != "repair")
        desk._calc_store_open = True
        desk._calc_store_place()
        desk._calc_keep()
        page = show(desk, zoom, 500, 900)
        for width in (3190, 1454, 488, 560, 700, 860, 900, 1166, 1454, 1900, 1962, 2300, 3190):
            if width < 500 * zoom:
                continue
            page.resize(width, 900)
            page.settle()
            assert cut_on(page) == [], (area, width)
            builds = page.view("builds")
            assert misfits(builds) == [], (area, width)
            cards = [w for w in page.findChild(qt_boards.Desk).cards.values() if not w.isHidden()]
            rects = [w.geometry() for w in cards]
            assert not any(a.intersects(b) for i, a in enumerate(rects) for b in rects[i + 1:]), (area, width)
            result = page.view("result")
            assert result.height() >= result.heightForWidth(result.width()), (area, width)


def test_a_change_of_the_columns_happens_once_at_each_width(tmp_path, show):
    desk = Desk(tmp_path, TEAM)
    page = show(desk)
    cards = page.findChild(qt_boards.Desk)
    margin = page.width() - cards.width()
    for edge in (cards.MID_FROM, cards.WIDE_FROM):
        seen = []
        for width in (*range(edge - 3, edge + 4), *reversed(range(edge - 3, edge + 4))):
            page.resize(width + margin, 900)
            page.settle()
            first = {k: w.geometry().getRect() for k, w in cards.cards.items()}
            page.settle()
            assert first == {k: w.geometry().getRect() for k, w in cards.cards.items()}, width
            seen.append(len(cards.plan(cards.width())[1]))
        assert sum(a != b for a, b in zip(seen, seen[1:])) == 2
