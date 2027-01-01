"""FSC-0115: the page "Rechner" – built from the program's own methods on a stand-in for the App, with its real model, page
and controls: the shelf shows every perk and finds both its names, a click fills the place picked, nothing moves while one
looks around, builds are kept by name, and everything fits at every width in German and Russian."""
import json
import queue
import threading
import time

import pytest

from fogscout import gencalc, i18n, official, perkinfo, qt_theme, tooltip
from fogscout import uimodel as ui
from fogscout.gencalc import KILLER

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QRect, Qt  # noqa: E402
from PySide6.QtGui import QFontMetrics  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractScrollArea, QWidget  # noqa: E402

from fogscout import calcadvice, qt_boards, qt_calc, qt_pages  # noqa: E402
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

    def advised(self) -> list:
        """The proposals, once the thread has them (as App._dispatch hands them over)."""
        if getattr(self, "events", None) is None:
            self.events = queue.Queue()
            self._calc_advice_key, self._calc_seen = "", None
        self._calc_view()
        end = time.monotonic() + 60
        while self._calc_advice_key not in self._calc_advices and time.monotonic() < end:
            kind, *what = self.events.get(timeout=60)
            assert kind == "calc"
            self._calc_advised(*what)
        return self._calc_view()["advice"]["rows"]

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
        page.view = lambda what: page.findChild({**qt_boards.VIEWS, **qt_calc.VIEWS}[what])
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
    assert desk.calc_surv[3][0][1].get() == "Déjà Vu" and desk.saved and desk._calc_place == (3, "perk", 2)       # (0 was free: the next first)
    assert desk.settings.get("calc")["survivors"][3][0] == ["Déjà Vu"]
    desk._calc_place_act(("place", 3, "perk", 1))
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


def test_what_is_put_in_next_goes_into_the_next_free_place(tmp_path, show):
    """The user: „wenn ich im calculator zb ein Feld setze soll es direkt auf das nächste springen. Aktuell bleibt es noch auf
    demselben und man überschreibt es beim auswählen der PErks“."""
    desk = Desk(tmp_path, {"area": "repair", "n": 4, "survivors": [[["Resilience"], "", [], 100], *[[[], "", [], 100]] * 3]})
    page = show(desk)
    shelf = page.view("shelf")
    desk._calc_place_act(("place", 0, "perk", 2))
    for name, then in (("Déjà Vu", ("perk", 3)), ("Prove Thyself", ("perk", 1)), ("Leader", ("item", 0))):
        shelf.search.setText(name)
        assert shelf.shown()[0] == name
        _key(shelf.search, Qt.Key_Return)
        page.refresh()
        assert desk._calc_place == (0, *then) and shelf.search.text() == "" and len(shelf.shown()) > 5, name
    assert [v.get() for v in desk.calc_surv[0][0]] == ["Resilience", "Leader", "Déjà Vu", "Prove Thyself"]
    tool = next(n for n in shelf.shown() if gencalc.item_kind(desk._calc_data(), n) == "toolbox")
    for then in (("addon", 0), ("addon", 1), ("addon", 1)):                             # the build is full: it stays
        desk._calc_shelf_act(("pick", tool))
        desk._calc_put_shown()
        assert desk._calc_place == (0, *then)
        page.refresh()
        tool = shelf.shown()[0]
    desk._calc_place_act(("clear", 0, "perk", 1))                                       # emptied: that one is picked
    assert desk._calc_place == (0, "perk", 1)
    desk._calc_shelf_act(("pick", "Kindred"))
    desk._calc_put_all()
    assert desk._calc_place == (0, "perk", 1) and desk.calc_surv[3][0][0].get() == "Kindred"
    desk._calc_place_act(("place", KILLER, "perk", 3))
    desk._calc_shelf_act(("put", "Thanatophobia"))
    assert desk._calc_place == (KILLER, "perk", 0)


def test_pointing_at_a_perk_shows_the_order_in_which_the_build_counts(tmp_path):
    """The user: „warum wird hier bei resilience 1/4 angezeigt und bei deja vu 1/8?“ – a teammate's Prove Thyself was before them;
    „evtl wenn man drüber hoverd zeigt es die reihenfolge an“."""
    desk = Desk(tmp_path)
    tool = next(n for n in gencalc.item_names(desk._calc_data()) if gencalc.item_kind(desk._calc_data(), n) == "toolbox")
    team = [[["Prove Thyself", "Resilience"], tool, [], 100], [["Resilience", "Déjà Vu"], tool, [], 100],
            [["Resilience"], "", [], 100], [["Kindred"], "", [], 100]]
    builds = Desk(tmp_path, {"area": "repair", "n": 4, "survivors": team})._calc_view()["builds"]
    marks, tips = [c["marks"] for c in builds["cards"][1:]], builds["tips"]             # (card 0: the Killer)
    assert [marks[i][("perk", k)][1] for i, k in ((0, 1), (1, 0), (1, 1), (2, 0))] == ["¼", "¼", "⅛", "½"]      # each its own build

    def order(*place):
        return tips[place].split("Reihenfolge – das Stärkste zählt ganz:\n")[1:]
    assert order(1, "perk", 0) == [f"1. {tool}: 100 %\n2. Prove Thyself (Survivor 1): 50 %\n3. Resilience: 25 % ◂\n4. Déjà Vu: 12.5 %"]
    assert order(0, "perk", 0) == [f"1. {tool}: 100 %\n2. Prove Thyself: 50 % ◂\n3. Resilience: 25 %"]
    assert order(1, "item", 0)[0].startswith(f"1. {tool}: 100 % ◂") and order(3, "perk", 0) == []                # nothing to repairing


def test_a_perk_and_a_whole_build_are_copied_and_pasted(tmp_path, show):
    """The user: „eine copy paste funktion für die Builds damit man bei mehreren Survivor die das gleiche zb spielen nicht einzel machen
    muss oder ich zb ein Perk copy machen kann und in die jeweiligen felder pasten kann“."""
    desk = Desk(tmp_path, TEAM)
    page = show(desk)
    _killer, one, two, three, _four = page.view("builds").cards

    def perks(i):
        return [v.get() for v in desk.calc_surv[i][0]]
    before = [desk._calc_build_values(i) for i in range(4)]
    assert one.paste.isHidden() and not one.copy.isHidden()                             # nothing copied yet
    first = perks(0)[0]
    QTest.mouseClick(one.places[0], Qt.LeftButton)
    QTest.keyClick(one.places[0], Qt.Key_C, Qt.ControlModifier)
    page.refresh()
    free = perks(2).index(NONE)
    QTest.keyClick(three.places[3], Qt.Key_V, Qt.ControlModifier)
    assert perks(2)[3] == first and desk._calc_place == (2, "perk", 3)
    page.refresh()
    QTest.keyClick(three.places[free], Qt.Key_V, Qt.ControlModifier)                              # a build has a perk once
    assert perks(2).count(first) == 1 and three.paste.isHidden()
    menu = [a.text() for a in three.menu(three.places[3]).actions() if a.text()]
    assert menu[0] == f"{first} kopieren" and "Ganzen Build kopieren" in menu and menu[-1] == "Herausnehmen"
    desk._calc_place_act(("clear", 2, "perk", 3))
    page.refresh()
    QTest.mouseClick(one.copy, Qt.LeftButton)
    page.refresh()
    assert one.paste.isHidden() and not two.paste.isHidden() and "Survivor 1" in two.paste.text()
    QTest.mouseClick(two.paste, Qt.LeftButton)
    page.refresh()
    assert desk._calc_build_values(1) == before[0] and desk._calc_build_values(2) == before[2] and two.paste.isHidden()
    desk._calc_advice_act(("undo",))
    assert [desk._calc_build_values(i) for i in range(4)] == before
    desk._calc_place_act(("paste", KILLER, "perk", 0))                                  # nothing of a Survivor goes to the Killer
    desk._calc_place_act(("copy", KILLER, "perk", 0))
    kill = [v.get() for v in desk._calc_places(KILLER)[0]]
    desk._calc_place_act(("paste", 0, "perk", 3))
    assert [desk._calc_build_values(i) for i in range(4)] == before and kill == [v.get() for v in desk._calc_places(KILLER)[0]]


def test_who_repairs_alone_is_out_of_the_others_prove_thyself(tmp_path, show):
    """The user: „evtl per rechtsklick makieren das man den gen solo macht damit man vom prove nicht heruntergezogen wird“."""
    team = [[["Prove Thyself"], "", [], 100], [["Resilience", "Déjà Vu"], "", [], 100], [[], "", [], 100], [[], "", [], 100]]
    desk = Desk(tmp_path, {"area": "repair", "n": 4, "survivors": team})
    page = show(desk)
    card = page.view("builds").cards[2]
    assert desk._calc_view()["builds"]["cards"][2]["marks"][("perk", 0)][1] == "½" and card.share["groups"] == [[0, 1, 2, 3]]
    before = desk._calc_view()["result"]["big"]
    line = next(a for a in card.menu(None).actions() if a.text() == "Repariert allein")
    assert line.isCheckable() and not line.isChecked()
    line.trigger()
    page.refresh()
    view = desk._calc_view()
    alone = gencalc.one_generator(desk._calc_data(), [gencalc.Survivor(("Resilience", "Déjà Vu"))], None, gencalc.Scenario(great=0.5)).rates[0]
    assert card.share["groups"] == [[0, 2, 3], [1]] and card.share["at"] == 1 and card.title == "Survivor 2 · allein" and card.right == f"{alone:.2f} c/s"
    marks = [c["marks"] for c in view["builds"]["cards"]]
    assert ("perk", 0) not in marks[2] and marks[2][("perk", 1)][1] == "½" and ("perk", 0) not in marks[1]
    assert view["result"]["big"] != before and "An getrennten Generatoren: A = S1 + S3 + S4 · B = S2." in view["says"]["text"].replace("\u00a0", " ")
    assert desk.settings.get("calc")["gens"] == [0, 1, 0, 0]
    again = Desk(tmp_path, desk.settings.get("calc"))                                   # kept for the next start
    assert again._calc_view()["result"]["big"] == view["result"]["big"]
    desk._calc_clear()
    assert desk.settings.get("calc")["gens"] == [0] * 4
    desk._calc_advice_act(("undo",))
    assert desk._calc_view()["result"]["big"] == view["result"]["big"]
    desk.calc_n_var.set("1")
    desk._calc_changed()
    page.refresh()
    one = page.view("builds").cards[1]
    assert one.share is None and one.gen.isHidden()                                     # nobody else there: nothing to ask


def test_pairs_and_groups_are_made_with_a_click(tmp_path, show):
    """The user: „paare angeben wer zusammen arbeitet … Das muss schlau umgesetzt werden damit man auch 3er gruppen etc machen kann“."""
    team = [[["Prove Thyself"], "", [], 100], [["Resilience"], "", [], 100], [["Prove Thyself"], "", [], 100], [[], "", [], 100]]
    desk = Desk(tmp_path, {"area": "repair", "n": 4, "survivors": team})
    page = show(desk)
    cards = page.view("builds").cards[1:]

    def choose(i, text):
        menu = cards[i].menu(None)
        action = next(a for a in menu.actions() if a.text() == text)
        action.trigger()
        page.refresh()
        return [int(v.get()) for v in desk.calc_gens]

    def ticked(i):
        return [a.text() for a in cards[i].menu(None).actions() if a.isChecked()]
    assert ticked(0) == ["Repariert mit Survivor 2, Survivor 3, Survivor 4", "Alle zusammen"]
    together = desk._calc_view()["result"]["big"]
    assert choose(0, "Team aufteilen: 2 + 2") == [0, 0, 1, 1]
    assert ticked(3) == ["Repariert mit Survivor 3", "Team aufteilen: 2 + 2"]
    view = desk._calc_view()
    assert view["result"]["big"] != together and "A = S1 + S2 · B = S3 + S4" in view["says"]["text"].replace("\u00a0", " ")
    assert desk.calc_metric_var.get() == "Fünf Generatoren, wie aufgeteilt"
    assert desk.calc_tree.item("all")["text"] == "Fünf Generatoren, wie aufgeteilt" and desk.calc_tree.item("all", "values")[1] == view["result"]["big"]
    assert "ein Generator, zu 2." in [f[0] for f in view["result"]["figures"]]
    order = view["builds"]["tips"][(1, "perk", 0)]
    assert "Prove Thyself (Survivor 1)" in order                                        # from the one beside it, never from Survivor 3
    assert choose(1, "Repariert mit Survivor 3, Survivor 4") == [0, 1, 1, 1]            # one against three
    assert "Prove Thyself (Survivor 3)" in desk._calc_view()["builds"]["tips"][(1, "perk", 0)]
    assert choose(2, "Repariert mit Survivor 1") == [0, 1, 0, 1]                        # the other pairs
    assert choose(3, "Jeder allein") == [0, 1, 2, 3] and ticked(3) == ["Repariert allein", "Jeder allein"]
    assert desk.calc_metric_var.get() == "Fünf Generatoren, wie aufgeteilt" and cards[3].title == "Survivor 4 · allein"
    assert choose(0, "Alle zusammen") == [0, 0, 0, 0] and desk._calc_view()["result"]["big"] == together
    chip = cards[2].gen
    assert chip.accessibleName().startswith("Survivor 3: Generator A.") and not chip.isHidden() and "Klick" in chip.toolTip()
    desk._calc_place_act(("split", 0, "", (3, 2)))                                      # no such team
    desk._calc_place_act(("gen", 0, "", 7))
    assert [v.get() for v in desk.calc_gens] == ["0"] * 4
    desk._calc_area_pick("heal")
    page.refresh()
    assert cards[2].gen.isHidden() and cards[2].share is None                           # it is about Generators


@pytest.mark.parametrize("gens", [None, "x", [True, 9, -1, "2"], [0], {}])
def test_a_state_that_makes_no_sense_means_all_together(gens):
    assert CalcTab._calc_gens_of({"gens": gens}) == [0, 0, 0, 0]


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
    killer, *cards = page.view("builds").cards
    place = cards[1].places[1]
    assert "leer" in place.accessibleName() and "Built to Last" in cards[1].places[0].accessibleName()
    QTest.mouseClick(place, Qt.LeftButton)
    assert desk._calc_place == (1, "perk", 1) and place.picked
    _key(cards[1].places[0], Qt.Key_Return)
    assert desk._calc_place == (1, "perk", 0)
    _key(cards[1].places[0], Qt.Key_Delete)
    assert desk.calc_surv[1][0][0].get() == NONE and not cards[1].places[0].name
    QTest.mouseClick(killer.killer, Qt.LeftButton)
    assert desk._calc_place == (KILLER, "item", 0) and "The Trapper" in page.view("shelf").shown()
    lst = page.view("shelf").list
    lst.setCurrentIndex(lst.model().index(3, 0))
    wanted = page.view("shelf").shown()[3]
    _key(lst, Qt.Key_Return)
    assert desk.calc_killer_var.get() == wanted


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
        qt_calc.TipCard.put_away()
        QApplication.sendEvent(w, QHelpEvent(QEvent.ToolTip, at, w.mapToGlobal(at)))
        card = qt_calc.TipCard._one.card if qt_calc.TipCard._one is not None else None
        if card is None:
            return QToolTip.text()
        assert qt_calc.TipCard._one.isVisible()
        return "\n".join(x for x in (card["name"] + (f" – {card['local']}" if card["local"] else ""), card["what"], card["does"],
                                     "".join(card["says"])) if x)

    def detail():
        return desk._calc_view()["detail"]
    shelf, (killer, *cards) = page.view("shelf"), page.view("builds").cards
    cards.append(killer)
    for i in (0, 1):
        text = said(shelf.list.viewport(), shelf.list.visualRect(shelf.list.model().index(i, 0)).center())
        name = shelf.shown()[i]
        desk._calc_shelf_act(("pick", name))
        d = detail()
        flat = text.replace("\n", " ")
        assert text.split("\n")[0] == (f"{name} – {d['local']}" if d["local"] else name) and d["does"] and d["does"] in flat and "".join(d["says"]) in flat
    for card, place, kind in ((0, 0, "perk"), (0, 4, "item"), (0, 5, "addon"), (4, 0, "perk")):
        w = cards[card].places[place]
        assert w.kind == kind and w.name
        text = said(w)
        QTest.mouseClick(w, Qt.LeftButton)
        d, flat = detail(), text.replace("\n", " ")
        assert d["name"] == w.name and text.startswith(w.name) and d["does"] in flat, text
        assert "„Fünf Generatoren, alle zusammen“" in flat and d["does"] in w.accessibleDescription(), text
        if kind != "item":                                                              # (the shelf has it without its add-ons)
            assert "".join(d["says"]) in flat, text
    assert "Grundgeschwindigkeit" in said(killer.killer) and said(cards[3].places[0]) == "Perk 1"
    QTest.mouseClick(cards[0].places[4], Qt.LeftButton)                                  # items on the shelf
    text = said(shelf.list.viewport(), shelf.list.visualRect(shelf.list.model().index(0, 0)).center())
    assert text.startswith(shelf.shown()[0]) and len(text.split("\n")) >= 2
    gains = page.view("gains").list
    text = said(gains.viewport(), gains.visualRect(gains.model().index(0, 0)).center())
    assert text.startswith("Dead Man's Switch") and "\nPerk · Killer\n" in text and "Kostet " in text
    QToolTip.hideText()
    qt_calc.TipCard.put_away()


def _the_users_team(desk, metric="one"):
    tool = next(n for n in gencalc.item_names(desk._calc_data()) if "Banquet" in n)
    return {"area": "repair", "n": 4, "metric": {"repair": metric}, "survivors": [
        [["Prove Thyself"], tool, [], 100], [["Resilience", "Déjà Vu"], tool, [], 100], [["Déjà Vu", "Resilience"], tool, [], 100],
        [["Built to Last"], tool, [], 100]]}


def test_what_saves_next_to_nothing_says_why(tmp_path):
    """The user's picture: "Saves 0.0 s" on a Resilience that counts to a quarter – Déjà Vu takes its place when it is gone."""
    desk = Desk(tmp_path, _the_users_team(Desk(tmp_path)))
    tip = desk._calc_view()["builds"]["tips"][(1, "perk", 0)]
    assert "0.0 s" not in tip and "Spart < 0.1 s bei" in tip and "Ohne Resilience zählt Déjà Vu mehr: 25 % statt 12.5 %." in tip
    assert [(r["name"], r["whose"], r["share"], r["this"], r["kind"]) for r in tip.card["order"]][1:] == [
        ("Prove Thyself", "Survivor 1", 0.5, False, "perk"), ("Resilience", "", 0.25, True, "perk"), ("Déjà Vu", "", 0.125, False, "perk")]
    assert tip.card["order"][0]["kind"] == "item" and tip.card["level"] == "ok" and tip.card["what"] == "Perk · Survivor 2"
    last = desk._calc_view()["builds"]["tips"][(1, "perk", 1)]
    assert not last.card["note"]                                                        # nobody takes its place


@pytest.mark.parametrize("kind, delta, text", [("gen", -0.04, "< 0.1 s"), ("gen", -0.06, "−0.1 s"), ("gen", 0.0, "+0.0 s"),
                                               ("time", 0.004, "< 0.01 s"), ("speed", -0.2, "−0.20 m/s")])
def test_a_small_change_is_never_written_as_nothing(kind, delta, text):
    from fogscout.app_calc import effect_value, unsigned
    assert effect_value(kind, delta) == text and unsigned(kind, delta) == text.lstrip("+−")


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_card_of_a_thing_stands_on_the_screen_and_goes_with_the_mouse(tmp_path, show, zoom):
    from PySide6.QtCore import QEvent, QPoint
    from PySide6.QtWidgets import QApplication
    desk = Desk(tmp_path, _the_users_team(Desk(tmp_path)))
    page = show(desk, zoom)
    place = page.view("builds").cards[2].places[0]
    tip, screen = qt_calc.TipCard, page.screen().availableGeometry()
    for at in (screen.topLeft(), screen.bottomRight(), screen.center()):
        tip.show_at(QPoint(at), place.tip.card, place)
        one = tip._one
        assert one.isVisible() and screen.contains(one.geometry()), at
        if at != screen.center() or 2 * one.height() + 40 < screen.height():             # (the test's screen is 800 px high)
            assert not one.geometry().contains(at), at
        assert one.height() >= one._draw(None, qt_boards._c()) and not one.grab().isNull()
        QApplication.sendEvent(place, QEvent(QEvent.Leave))
        assert not one.isVisible() and one.card is None
    for kind in (QEvent.WindowDeactivate, QEvent.Hide):
        tip.show_at(screen.center(), place.tip.card, place)
        QApplication.sendEvent(place.window(), QEvent(kind))
        assert not one.isVisible()
    flags = one.windowFlags()
    assert flags & Qt.WindowTransparentForInput and flags & Qt.WindowDoesNotAcceptFocus and one.testAttribute(Qt.WA_ShowWithoutActivating)


def test_a_tooltip_is_plain_text_and_nothing_is_reckoned_for_it(tmp_path, show, monkeypatch):
    desk = Desk(tmp_path, TEAM)
    page = show(desk)
    assert qt_boards.tip_lines("a <b>c</b>\nd", page) == "<qt>a &lt;b&gt;c&lt;/b&gt;<br>d</qt>"
    assert qt_boards.tip_lines("wort " * 60, page).count("\n") >= 2 and "\n" in qt_boards.tip_lines("字" * 80, page)
    monkeypatch.setattr(desk, "_calc_views", lambda: pytest.fail("reckoned again"))
    model = page.view("shelf").list.model()
    for i, row in enumerate(model.rows):                                           # a heading (FSC-0125) needs none
        assert bool(model.data(model.index(i, 0), Qt.ToolTipRole)) is not isinstance(row, qt_boards.Heading)
    assert any(isinstance(row, qt_boards.Heading) for row in model.rows)
    place = next(b for w in page.view("builds").cards for b in w.places if b.mark[2] and b.tip)
    assert place.accessibleDescription() == " ".join([place.mark[2], *place.tip.split("\n")[1:]])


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
    assert at(desk.calc_store_btn) < at(desk.calc_store_load) < at(desk.calc_metric_box)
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
    builds = page.view("builds").cards[1:]
    fm = builds[0].fontMetrics()
    full = [c.heading(fm, 1000) for c in builds[:4]]
    assert len(set(full)) == 4 and [c.heading(fm, fm.horizontalAdvance(full[0]) - 1) for c in builds[:4]] == ["S1", "S2", "S3", "S4"]
    shelf = page.view("shelf")
    assert shelf.note.full_text()
    desk._calc_place_act(("place", KILLER, "item", 0))
    page.refresh()
    assert not shelf.note.full_text()                                                   # in the order of their names


FIRST = ("builds", "shelf", "advice", "detail", "levers", "gains", "more")


def _screen(page) -> dict:
    """Where everything of the first screen stands."""
    desk = page.findChild(qt_boards.Desk)
    out = {k: desk.cards[k].geometry().getRect() for k in FIRST}
    detail = desk.cards["detail"]
    for w in [page.view("result"), page.view("says"), page.view("figures"), desk, *page.view("advice").findChildren(QWidget), *detail.findChildren(QWidget)]:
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
    cards = FIRST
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
        for width in (3190, 1454, 488, 560, 700, 860, 900, 1040, 1166, 1454, 1900, 1962, 2300, 3190):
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
            for part in (page.view("says"), page.view("figures"), page.view("shelf").areas):
                assert part.height() >= part.heightForWidth(part.width()), (area, width)
            assert page.view("shelf").list.height() >= 200 * zoom, (area, width)         # tiles to see below the areas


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


# ------------------------------------------------------------------ FSC-0125: what the page says by itself
GAPS = {"area": "repair", "n": 4, "killer": ["Pop Goes the Weasel"], "killer_name": "The Trapper", "counts": {},
        "survivors": [[["Prove Thyself", "Resilience", "We'll Make It"], "", [], 100], [["Fast Track", "Hyperfocus"], "", [], 100],
                      [["Deadline"], "", [], 100], [[], "", [], 100]]}


def kinds(rows) -> list:
    return [r["kind"] for r in rows]


@pytest.mark.parametrize("kind", ["fill", "swap"])
def test_a_proposal_goes_in_with_a_click_and_out_again_with_another(tmp_path, kind):
    desk = Desk(tmp_path, GAPS)
    rows = desk.advised()
    assert kinds(rows) == ["fill", "swap", "show"] and all(r["when"] and r["button"] and r["tip"] for r in rows)
    said, before, big = rows[kinds(rows).index(kind)], desk._calc_snapshot(), desk._calc_view()["result"]["big"]
    desk._calc_advice_act((kind,))
    assert desk._calc_snapshot() != before and desk._calc_view()["result"]["big"] == said["says"][1] != big       # what was said
    saved = json.dumps(desk.settings.get("calc"))
    rows = desk.advised()
    assert rows[0]["kind"] == "undo" and len(rows) <= 3
    desk.calc_opts["kicks"][0].set("0")                                                  # an assumption changes no build
    desk._calc_changed()
    assert desk.advised()[0]["kind"] == "undo"
    desk._calc_advice_act(("undo",))
    assert desk._calc_snapshot() == before and json.dumps(desk.settings.get("calc")) != saved
    assert desk.calc_opts["kicks"][0].get() == "0" and "undo" not in kinds(desk.advised())
    desk._calc_advice_act(("undo",))                                                     # nothing left to take back
    assert desk._calc_snapshot() == before


def test_the_reset_beside_the_title_can_be_taken_back(tmp_path):
    """The user: „beim calculator noch einen reset button einbauen“ – it was at the page's lower end; now one click away, it must
    not cost four builds."""
    desk = Desk(tmp_path, GAPS)
    desk._calc_keep()
    desk.calc_opts["kicks"][0].set("0")
    desk.calc_n_var.set("3")
    desk._calc_changed()
    before = desk.settings.get("calc")
    assert before["compare"]
    desk._calc_clear()
    now = desk.settings.get("calc")
    assert now["killer"] == [] and not any(s[0] for s in now["survivors"]) and now["kicks"] == 1 and now["n"] == 4 and now["compare"] is None
    assert desk.advised()[0]["title"] == "Rechner zurückgesetzt"
    desk._calc_advice_act(("undo",))
    assert desk.settings.get("calc") == before and "undo" not in kinds(desk.advised())
    desk._calc_clear()
    desk._calc_advice_act(("undo",))
    desk._calc_reset()
    desk._calc_clear()                                        # nothing there to take back
    assert "undo" not in kinds(desk.advised())


def test_undo_is_gone_once_something_else_was_chosen(tmp_path):
    desk = Desk(tmp_path, GAPS)
    desk.advised()
    desk._calc_advice_act(("fill",))
    after = desk._calc_snapshot()
    desk._calc_put((0, "item", 0), "Toolbox")
    assert "undo" not in kinds(desk.advised()) and desk._calc_snapshot() != after
    now = desk._calc_snapshot()
    desk._calc_advice_act(("undo",))
    assert desk._calc_snapshot() == now


def test_show_opens_the_area_where_the_perk_acts(tmp_path):
    desk = Desk(tmp_path, GAPS)
    assert "We'll Make It" in desk.advised()[2]["title"]
    desk._calc_advice_act(("show",))
    assert desk._calc_area() == "heal" and desk._calc_place == (0, "perk", 2) and desk._calc_view()["detail"]["name"] == "We'll Make It"


def test_an_answer_for_what_was_chosen_before_is_dropped_and_its_count_stops(tmp_path, monkeypatch):
    """The window waits for nothing: the count runs in a thread, and one that is not wanted any more ends."""
    began, go, ended = threading.Event(), threading.Event(), []

    def slow(*_a, stop):
        assert threading.current_thread() is not threading.main_thread()
        began.set()
        go.wait(30)
        ended.append(stop())
        return calcadvice.Advice()
    desk = Desk(tmp_path, GAPS)
    for t in threading.enumerate():                                                      # what a test before this one still counts
        if t.name == "calc-advice":
            t.join(60)
    monkeypatch.setattr(calcadvice, "advise", slow)
    desk.events, desk._calc_advice_key, desk._calc_seen = queue.Queue(), "", None
    first = desk._calc_view()["advice"]
    assert first["busy"] and kinds(first["rows"]) == [""] and began.wait(30)
    old = desk._calc_advice_key
    monkeypatch.undo()
    desk._calc_put((3, "perk", 0), "Prove Thyself")
    desk._calc_view()
    assert desk._calc_advice_key != old
    go.set()
    got = [desk.events.get(timeout=60)]                                                  # the slow one or the new one
    while got[-1][1] == old:
        got.append(desk.events.get(timeout=60))
    assert ended == [True]
    desk._calc_advised(old, "repair", calcadvice.Advice())
    assert old not in desk._calc_advices and desk._calc_view()["advice"]["busy"]
    desk._calc_advised(*got[-1][1:])
    assert not desk._calc_view()["advice"]["busy"] and kinds(desk._calc_view()["advice"]["rows"])[0] == "fill"
    desk._calc_advice_act(("fill",))                                                     # while new ones are being counted: nothing
    after = desk._calc_snapshot()
    desk._calc_advice_act(("swap",))
    assert desk._calc_snapshot() == after


def test_a_broken_count_leaves_the_page_alive(tmp_path, monkeypatch, caplog):
    desk = Desk(tmp_path, GAPS)

    def broken(*_a, **_k):
        raise RuntimeError("no")
    monkeypatch.setattr(calcadvice, "advise", broken)
    assert kinds(desk.advised()) == [""] and "Vorschläge" in caplog.text


@pytest.mark.parametrize("lang", ["en", "it", "ru", "zh", "ja", "ko"])
def test_the_page_speaks_every_language(tmp_path, lang):
    before = i18n.current()
    try:
        i18n.set_language(lang)
        desk = Desk(tmp_path, GAPS)
        texts = [t for r in desk.advised() for t in (r["title"], "".join(r["says"]), r["when"], r["button"], r["tip"])]
        view = desk._calc_view()
        texts += [view["says"]["text"], view["shelf"]["hint"], *(h for hs in view["shelf"]["heads"].values() for h in hs)]
        german = ("Plätze", "zählt", "wirkt", "Bedingung", "Setzt", "Perks für", "spart", "kostet", "Wähle", "Ohne", "füllen")
        assert all(texts) and not [t for t in texts if any(w in t for w in german) or "{" in t or "\0" in t]
    finally:
        i18n.set_language(before)


def test_the_sentence_and_the_marks_say_what_the_number_does(tmp_path):
    desk = Desk(tmp_path, GAPS)
    view = desk._calc_view()
    text = view["says"]["text"]
    assert text.startswith("Prove Thyself spart am meisten: ") and "das meiste durch den Kick" in text and text.endswith("Survivorn: 10.")
    assert view["builds"]["cards"][1]["marks"] == {("perk", 1): ("part", "½", "zählt hier nur zu 50 %"),
                                                   ("perk", 2): ("off", "", "wirkt hier nicht")}
    shares = [r[6] for r in view["gains"]["rows"]]
    assert shares[0] == 1.0 and shares == sorted(shares, reverse=True) and view["gains"]["rows"][-1][4] == "wirkt hier nicht"
    empty = Desk(tmp_path, {"area": "repair", "n": 4})
    assert empty._calc_view()["says"]["text"].startswith("Noch kein Perk gewählt.")
    desk._calc_shelf_act(("area", "k_attack"))
    assert desk._calc_view()["says"]["text"] == "Keiner der gewählten Perks hilft hier. Freie Perk-Plätze beim Killer: 3."


def test_the_areas_at_the_shelf_count_the_perks_that_act_there(tmp_path, show):
    desk = Desk(tmp_path, GAPS)
    page = show(desk)
    bar = page.view("shelf").areas
    assert list(bar.buttons) == desk.calc_area_ids and bar.buttons["repair"].isChecked()
    assert (bar.buttons["repair"].many, bar.buttons["heal"].many, bar.buttons["k_attack"].many) == (6, 2, 0)
    QTest.mouseClick(bar.buttons["heal"], Qt.LeftButton)
    assert desk._calc_area() == "heal" and [a for a, b in bar.buttons.items() if b.isChecked()] == ["heal"]
    QTest.mouseClick(bar.buttons["heal"], Qt.LeftButton)                                 # once more: it stays lit
    assert bar.buttons["heal"].isChecked()
    desk._calc_shelf_act(("area", "nonsense"))
    assert desk._calc_area() == "heal"


def test_what_does_nothing_here_stands_below_a_heading_nobody_can_pick(tmp_path, show):
    desk = Desk(tmp_path, GAPS)
    page = show(desk)
    shelf = page.view("shelf")
    rows = shelf.list.model().rows
    heads = [i for i, r in enumerate(rows) if isinstance(r, qt_boards.Heading)]
    assert len(heads) == 2 and "Reparieren" in rows[heads[0]][0] and len(shelf.shown()) == len(rows) - 2
    assert all(r[3] in ("acts", "row", "zero") for r in rows[:heads[0]]) and all(r[3] == "area" for r in rows[heads[0] + 1:heads[1]])
    heal = next(r for r in rows[heads[0] + 1:] if r[0] == "Botany Knowledge")
    assert "Heilen" in heal[7]                                                           # it says where it acts
    index = shelf.list.model().index(heads[0], 0)
    assert not index.flags() & Qt.ItemIsSelectable and index.data(Qt.ToolTipRole) is None and "anderswo" in index.data()
    box = shelf.list.visualRect(index)
    assert box.width() > shelf.list.viewport().width() * 0.9 and box.height() < shelf.list.visualRect(shelf.list.model().index(0, 0)).height()
    shelf.search.setText("botany")                                                       # the first one found is a tile, not the heading
    _key(shelf.search, Qt.Key_Return)
    assert "Botany Knowledge" in [v.get() for v in desk.calc_surv[0][0]]


def test_the_assumptions_beside_the_shelf_are_the_same_choices(tmp_path, show):
    desk = Desk(tmp_path, GAPS)
    page = show(desk)
    keys = list(desk._calc_lever_keys)
    assert "kicks" in keys and len(set(keys)) == 3
    k = keys.index("kicks")
    names = [page.controls[str(r[2])][1].accessibleName() for r in desk.calc_lever_rows]
    assert names == [r[1].get() for r in desk.calc_lever_rows] and all(names)         # a screen reader says which assumption it is
    assert "Mit 0: " in desk.calc_lever_rows[k][4].get() and "schneller" in desk.calc_lever_rows[k][4].get()
    box = page.controls[str(desk.calc_lever_rows[k][2])][1]
    assert box.currentText() == "1"
    page._post("act", (str(desk.calc_lever_rows[k][2]), "0"))
    assert desk.calc_opts["kicks"][0].get() == "0" and box.currentText() == "0"
    assert desk._calc_lever_keys[k] == "kicks"                                           # without kicks it still stands where it was
    desk._calc_shelf_act(("area", "heal"))
    page.refresh()
    page.settle()
    assert [ui_shown(r[0]) for r in desk.calc_lever_rows] == [True, False, False] and desk.calc_lever_rows[0][1].get() == "Survivor im Team"
    page._post("act", (str(desk.calc_lever_rows[0][2]), "2"))
    assert len([c for c in page.view("builds").cards if not c.isHidden()]) == 3


@pytest.mark.parametrize("width", [560, 1454, 3190])
def test_the_cards_below_open_one_at_a_time_and_come_into_view(tmp_path, show, width):
    desk = Desk(tmp_path, GAPS)
    page = show(desk, 1.0, width, 900)
    cards = page.findChild(qt_boards.Desk)
    area = next(a for a in page.findChildren(QAbstractScrollArea) if a.isAncestorOf(cards) and a.inherits("QScrollArea"))
    first = _screen(page)
    for name in ("times", "assume", "parts", "effects", "tips", "shuffle", "sources"):
        desk._calc_open_card(name)
        page.refresh()
        page.settle(12)
        assert [k for k in cards._folds if not cards.cards[k].isHidden()] == [name]
        card = cards.cards[name]
        top = card.mapTo(area.viewport(), card.rect().topLeft()).y()
        assert 0 <= top < area.viewport().height() - 60, name                            # its head is on the screen
        assert cut_on(page) == [] and {k: _screen(page)[k] for k in FIRST} == {k: first[k] for k in FIRST}, name
    desk._calc_open_card("sources")
    page.refresh()
    page.settle()
    assert all(cards.cards[k].isHidden() for k in cards._folds)


def test_a_double_click_on_fill_does_not_take_it_back_at_once(tmp_path, show):
    desk = Desk(tmp_path, GAPS)
    page = show(desk)
    desk.advised()
    page.refresh()
    row = page.view("advice").rows[0]
    row._since = 0.0
    before = desk._calc_snapshot()
    assert row.button.isEnabled() and row.kind == "fill"
    QTest.mouseClick(row.button, Qt.LeftButton)
    after = desk._calc_snapshot()
    assert after != before and row.kind == "undo" and row.button.isEnabled()
    row._since = time.monotonic() + 60                       # just now, however long the click itself takes on a busy machine
    QTest.mouseClick(row.button, Qt.LeftButton)
    assert desk._calc_snapshot() == after
    row._since = 0.0
    QTest.mouseClick(row.button, Qt.LeftButton)
    assert desk._calc_snapshot() == before


def test_the_proposals_keep_their_room_whatever_they_say(tmp_path, show):
    desk = Desk(tmp_path, GAPS)
    page = show(desk)
    view = page.view("advice")
    before = view.geometry()
    desk.advised()
    page.refresh()
    page.settle()
    assert view.geometry() == before and [r.kind for r in view.rows] == ["fill", "swap", "show"]
    desk._calc_reset()
    desk.advised()
    page.refresh()
    page.settle()
    assert view.geometry() == before


def test_the_search_leads_to_what_is_in_a_closed_card(tmp_path, show):
    from fogscout import qt_window
    desk = Desk(tmp_path, GAPS)
    page = show(desk)
    for w, name in ((desk.calc_dr_box, "assume"), (desk.calc_tree, "times")):
        q = page.controls[str(w)][1]
        assert not q.isVisibleTo(page) and qt_window._reachable(q, page)
        qt_window._open_folds(q)
        page.settle()
        assert desk._calc_open == name and q.isVisibleTo(page)


@pytest.mark.parametrize("dark", [True, False])
def test_the_share_on_a_place_can_be_read_in_both_modes(dark):
    assert qt_theme.contrast(qt_boards.BADGE_INK[dark], qt_theme.colours(dark)["warn"]) >= 4.5


# ------------------------------------------------------------------ FSC-0125: what the check at the laptop found
@pytest.mark.parametrize("lang, zoom", [("de", 1.0), ("ru", 1.0), ("de", 1.5), ("ru", 1.5)])
def test_another_area_moves_nothing_below_the_result(tmp_path, show, lang, zoom):
    """„Bewegung“ had five numbers beside the large one, the others four or two: its card grew by a line, and the button just
    clicked was not under the mouse any more."""
    i18n.set_language(lang)
    desk = Desk(tmp_path, GAPS)
    page = show(desk, zoom, 1240, 860)
    cards = page.findChild(qt_boards.Desk)
    for steps in (False, True):
        if steps:
            desk._calc_steps_flip()
            desk._calc_keep()                                                            # … and with the two numbers of Build A
        for width in (506, 820, 1100, 1240, 1508, 3240):
            if width < 500 * zoom:
                continue
            page.resize(width, 860)
            seen = {}
            for area in desk.calc_area_ids:
                desk._calc_area_pick(area)
                page.refresh()
                page.settle()
                seen[area] = [cards.mapTo(page, cards.rect().topLeft()).y(), *(cards.cards[k].geometry().getRect() for k in FIRST)]
                row = page.view("figures")
                assert row.height() >= row.heightForWidth(row.width()) and cut_on(page) == [], (area, width)
            assert not {a: v for a, v in seen.items() if v != seen["repair"]}, (width, steps)


def test_no_number_stands_twice_on_the_page(tmp_path):
    """What the others of the team take or run stands on their cards."""
    desk = Desk(tmp_path, GAPS)
    for area in desk.calc_area_ids:
        desk._calc_area_pick(area)
        view = desk._calc_view()
        assert len(view["figures"]["figures"]) <= view["figures"]["most"] == 4, area
        assert set(f[0] for f in view["figures"]["figures"]) <= set(view["figures"]["names"]), area
        if desk._calc_data().areas[area]["side"] == "S":
            assert all(c["right"] for c in view["builds"]["cards"][1:]), area


@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("lang", ["de", "en", "it", "ru", "zh", "ja", "ko"])
def test_every_title_of_a_proposal_is_read_to_its_end(tmp_path, show, lang, zoom):
    """„Freie Survivor-Plätze füllen (…“ had lost its number, „Freie Plätze von Survivor 1 fü…“ its verb."""
    i18n.set_language(lang)
    _ = i18n._
    desk = Desk(tmp_path, GAPS)
    page = show(desk, zoom, 1240, 900)
    desk.advised()
    page.refresh()
    names = [*perkinfo.names("S"), *perkinfo.names("K")]
    titles = [t for n in names for t in (_("{name} bringt hier wenig", name=n), _("{name} zählt nur halb", name=n),
                                         _("{name} zählt nur zu {p} %", name=n, p="12.5"), _("{name} wirkt hier nicht", name=n))]
    titles += [_("Freie Plätze des Killers füllen ({n})", n=4), _("Freie Survivor-Plätze füllen ({n})", n=16),
               _("Freie Plätze von Survivor {i} füllen ({n})", i=4, n=4), _("Eingesetzt ({n})", n=16), _("Getauscht")]
    view, cards = page.view("advice"), page.findChild(qt_boards.Desk)
    edge = page.width() - cards.width()
    for width in (qt_boards.px(cards.MID_FROM) + edge, qt_boards.px(cards.WIDE_FROM) + edge, round(506 * zoom)):
        page.resize(width, 900)
        page.settle()
        row, high = view.rows[0], view.height()
        assert row.kind and row.title.width() + row.button.width() < row.width()
        for t in titles:
            row.show_row({**view._data["rows"][0], "title": t}, False, row._wide)
            assert row.words.height() >= row.words.heightForWidth(row.words.width()), (width, t)
            wraps = Qt.TextWordWrap if getattr(row.title, "wordWrap", bool)() else 0
            needs = QFontMetrics(row.title.font()).boundingRect(QRect(0, 0, row.title.width(), 999), wraps, t)
            assert row.title.rect().contains(QRect(0, 0, needs.width(), needs.height())), (width, t)
        assert view.height() == high and row.title.geometry().bottom() < row.words.geometry().top()


def test_an_area_takes_the_place_of_its_side_along(tmp_path):
    """„Aktionen“ said four free places at the Killer and proposed nothing: the place picked was a Survivor's."""
    desk = Desk(tmp_path, GAPS)
    desk._calc_place_act(("place", 2, "addon", 1))
    desk._calc_shelf_act(("area", "k_action"))
    assert desk._calc_place == (KILLER, "perk", 1)                                       # his first free one
    rows = desk.advised()
    assert kinds(rows)[0] == "fill" and desk._calc_view()["shelf"]["red"]
    desk._calc_place_act(("place", KILLER, "perk", 3))
    desk._calc_shelf_act(("area", "k_attack"))
    assert desk._calc_place == (KILLER, "perk", 3)                                       # the Killer's already: it stays
    desk._calc_shelf_act(("area", "heal"))
    assert desk._calc_place == (2, "addon", 1) and desk._calc_subject == 2               # the Survivor's picked last
    for slot, name in enumerate(("Pop Goes the Weasel", "Undone", "Bitter Murmur", "Whispers")):
        desk.calc_kill[slot][0].set(name)
    desk._calc_shelf_act(("area", "k_action"))
    assert desk._calc_place == (KILLER, "perk", 0)                                       # none is free: his first
    desk.calc_n_var.set("2")
    desk._calc_shelf_act(("area", "repair"))
    assert desk._calc_place == (0, "perk", 0)                                            # that Survivor is not in the team any more


def test_the_proposals_never_contradict_the_free_places(tmp_path):
    """The sentence beside the number and the card „Vorschläge“ speak of the same places."""
    nothing = "Für diese Builds gibt es hier nichts vorzuschlagen."
    desk = Desk(tmp_path, {"area": "repair", "n": 4})
    for area in desk.calc_area_ids:
        for place in ((0, "perk", 0), (KILLER, "perk", 0)):
            desk._calc_area_pick(area)
            desk._calc_place_act(("place", *place))
            for metric in calcadvice.g.metrics(desk._calc_data(), area, desk._calc_now[3]):
                desk._calc_metrics[area] = metric
                desk._calc_render()
                assert "Freie Perk-Plätze" in desk._calc_view()["says"]["text"]
                assert kinds(desk.advised())[0] == "fill", (area, place, metric)
    desk = Desk(tmp_path, {"area": "vault", "n": 2, "metric": {"vault": "pallet_slow"}, "survivors": [
        [["Kindred", "Bond", "Alert", "Empathy"], "", [], 100], [[], "", [], 100]]})
    assert "Survivor 1" in "".join(desk.advised()[0]["says"]) and nothing not in desk.advised()[0]["says"]
    best = [n for n in calcadvice.g.perk_names(desk._calc_data(), "S", "vault")]
    desk = Desk(tmp_path, {"area": "vault", "n": 1, "metric": {"vault": "pallet_slow"}, "survivors": [[best[:3], "", [], 100]]})
    if kinds(desk.advised()) == [""]:
        assert "freien Plätze" in desk.advised()[0]["says"][0]
