"""1.57.64 (user: "den Kreis mit den Symbolen wie im Spiel … gefällt mir alles, nur die Logos näher ans Spiel"): the
counted points as rings, bars or a line, with own icons."""
import numpy as np

from fogscout import scoreview as sv
from fogscout.overlay_render import info_card
from fogscout.scoreevents import CATEGORIES

KILLER = {"brutality": 4300, "deviousness": 1450, "hunter": 8260, "sacrifice": 10000}


def _has(im, colour, tol=40):
    a = np.asarray(im.convert("RGBA")).astype(int)
    near = (np.abs(a[:, :, :3] - np.array(colour[:3])).sum(axis=2) < tol) & (a[:, :, 3] > 200)
    return int(near.sum())


def test_every_category_has_its_own_icon():
    pics = {c: np.asarray(sv.icon(c, 48))[:, :, 3] for c in CATEGORIES}
    assert all(p.max() > 200 and (p > 128).mean() > 0.1 for p in pics.values())
    shapes = [p.tobytes() for p in pics.values()]
    assert len(set(shapes)) == len(CATEGORIES)


def test_a_new_value_never_resizes_any_look():
    for style in sv.STYLES:
        sizes = {sv.picture(sv.items(t), style, 1.0).size
                 for t in ({c: 0 for c in KILLER}, {c: 9999 for c in KILLER}, KILLER, {c: 10000 for c in KILLER})}
        assert len(sizes) == 1, (style, sizes)


def test_the_arc_shows_how_full_a_category_is_and_a_full_one_is_gold():
    empty = sv.picture(sv.items({"hunter": 100}), "rings", 1.0)
    half = sv.picture(sv.items({"hunter": 5000}), "rings", 1.0)
    full = sv.picture(sv.items({"hunter": 10000}), "rings", 1.0)
    assert _has(half, sv.RED) > 3 * _has(empty, sv.RED)
    assert _has(full, sv.GOLD) > 50 and _has(full, sv.RED) == 0


def test_the_overlay_value_keeps_the_text_and_falls_back_to_rings():
    v = sv.for_overlay(KILLER, (), "nonsense")
    assert v[0].startswith("BRU 4.3k") and v[3] == "rings" and v[2][3] == ("sacrifice", 10000, True)
    assert sv.for_overlay({}, (), "bars") == ()
    assert sv.of(v[:2]) is None and sv.of(v).size == sv.picture(v[2], "rings").size


def test_the_info_card_shows_the_picture_in_every_style():
    for skin in ("classic", "glass"):
        text = info_card("3:27", "", None, "", "", 200, skin, score=sv.for_overlay(KILLER, (), "line")[:2])
        for style in sv.STYLES:
            card = info_card("3:27", "", None, "", "", 200, skin, score=sv.for_overlay(KILLER, (), style))
            assert _has(card, sv.GOLD) > 5, (skin, style)                  # the full category, gold
            if style != "line":
                assert card.height > text.height, (skin, style)


def test_rings_and_bars_are_drawn_across_or_down_and_auto_is_the_look_each_had():
    """FSC-0082 (user: "Darstellung auch hoch und quer"): ``overlay.score_dir`` – rings and bars side by side or one
    under the other; "auto" (the default) is what each looked like before, so nobody's card changes by itself."""
    from fogscout.config import DEFAULTS
    assert DEFAULTS["overlay"]["score_dir"] == "auto" and sv.DIRS == ("across", "down")
    assert [sv.direction(s) for s in sv.STYLES] == ["across", "down", None]
    assert sv.direction("bars", "across") == "across" and sv.direction("rings", "nonsense") == "across"
    assert sv.direction("line", "down") is None                     # one line has no other direction
    old = {s: sv.picture(sv.items(KILLER), s, 1.0) for s in sv.STYLES}
    for style in sv.STYLES:                                         # auto, and the direction it always had: as before
        v = sv.for_overlay(KILLER, (), style)
        assert v[3] == style and sv.for_overlay(KILLER, (), style, sv.direction(style) or "down")[3] == style
        assert sv.of(v).tobytes() == old[style].tobytes()
    assert sv.for_overlay(KILLER, (), "rings", "down")[3] == "rings:down"
    assert sv.for_overlay(KILLER, (), "bars", "across")[3] == "bars:across"
    assert sv.for_overlay(KILLER, (), "line", "down")[3] == "line"
    rings_down, bars_across = sv.of(sv.for_overlay(KILLER, (), "rings", "down")), sv.of(sv.for_overlay(KILLER, (), "bars", "across"))
    assert rings_down.height > rings_down.width and rings_down.height > 2 * old["rings"].height   # one under the other
    assert rings_down.width < old["rings"].width / 2
    assert bars_across.width > bars_across.height and bars_across.height > 2 * old["bars"].height / len(KILLER)
    assert bars_across.height < old["bars"].height and bars_across.width > old["bars"].width / 2
    for im in (rings_down, bars_across):
        assert _has(im, sv.GOLD) > 50 and _has(im, sv.RED) > 20     # the full category gold, the others red
    assert sv.picture(sv.items(KILLER), "nonsense:down", 1.0).size == rings_down.size     # falls back to rings


def test_a_new_value_never_resizes_either_direction():
    for look in ("rings:down", "bars:across", "rings:across", "bars:down"):
        sizes = {sv.picture(sv.items(t), look, 1.0).size
                 for t in ({c: 0 for c in KILLER}, {c: 9999 for c in KILLER}, KILLER, {c: 10000 for c in KILLER})}
        assert len(sizes) == 1, (look, sizes)
        assert sv.picture(sv.items(KILLER), look, 2.0).width > sv.picture(sv.items(KILLER), look, 1.0).width


def test_the_bars_across_fill_from_the_bottom_as_far_as_the_category_is_full():
    empty = sv.picture(sv.items({"hunter": 0}), "bars:across", 2.0)
    half = sv.picture(sv.items({"hunter": 5000}), "bars:across", 2.0)
    full = sv.picture(sv.items({"hunter": 10000}), "bars:across", 2.0)
    assert _has(half, sv.RED) > _has(empty, sv.RED) + 100 and _has(full, sv.GOLD) > _has(half, sv.RED)
    a = np.asarray(half.convert("RGBA")).astype(int)
    red = (np.abs(a[:, :, :3] - np.array(sv.RED[:3])).sum(axis=2) < 40) & (a[:, :, 3] > 200)
    bar = red[:, half.width // 2 - 3:half.width // 2 + 4].any(axis=1)[:half.height - int(26 * 2.0)]   # above the icon
    rows = np.flatnonzero(bar)
    assert rows.size and rows[-1] - rows[0] + 1 == rows.size        # one piece …
    th = half.height - int(26 * 2.0) - int(4 * 2.0) - int(44 * 2.0)
    assert abs((rows[0] - th) - int(44 * 2.0) / 2) <= 3             # … that starts half way up the bar


def test_the_card_takes_the_direction_and_measures_it_in_every_style():
    """The card is as big as the picture in the direction picked – measured, never guessed: classic and modern."""
    for skin in ("classic", "glass"):
        for style, way in (("rings", "down"), ("bars", "across")):
            usual = info_card("3:27", "", None, "", "", 200, skin, score=sv.for_overlay(KILLER, (), style))
            other = info_card("3:27", "", None, "", "", 200, skin, score=sv.for_overlay(KILLER, (), style, way))
            assert other.size != usual.size and _has(other, sv.GOLD) > 5, (skin, style)
            assert (other.height > usual.height) == (way == "down"), (skin, style)
            again = info_card("9:59", "", None, "", "", 200, skin,
                              score=sv.for_overlay({c: 9999 for c in KILLER}, (), style, way))
            assert again.size == other.size, (skin, style)          # other values: the same size


def test_the_preview_draws_the_direction_like_the_game():
    """preview.layers with the lines joined to the map: the card grows with the points one under the other."""
    from PIL import Image
    from fogscout import preview
    from fogscout.config import DEFAULTS
    pic = Image.new("RGBA", (400, 500), (120, 120, 200, 255))
    sizes = {}
    for way in ("auto", "across", "down"):
        o = dict(DEFAULTS["overlay"], info_pos="inside", score_style="rings", score_dir=way)
        info = {"timer": "3:27", "score": sv.for_overlay(KILLER, (), o["score_style"], o["score_dir"])}
        layers, _r = preview.layers(3440, 1440, o, "", None, None, pic, "", info, o["height"], None)
        sizes[way] = layers[0][1].size
    assert sizes["auto"] == sizes["across"] and sizes["down"][1] > sizes["across"][1]


def test_the_choice_of_the_direction_follows_the_look_and_is_grey_for_the_one_line():
    """The page's side (App.OverlayTab on a stand-in): the choice shows what is drawn, writes only a real change and
    is grey – value kept – while the look is the one line."""
    from fogscout import uimodel as ui
    from fogscout.app_overlay import OverlayTab
    from fogscout.config import DEFAULTS
    s = object.__new__(OverlayTab)
    s.settings = {"overlay": dict(DEFAULTS["overlay"])}
    o, done = s.settings["overlay"], []
    s.score_dir_var = ui.StringVar(value="")
    s.score_dir_cb = ui.Combobox(ui.Frame(None), textvariable=s.score_dir_var, state="readonly")
    s._update_score = s._save_soon = lambda: done.append(1)
    s._tick_overlay = lambda reschedule=True: None
    s._score_dir_sync()
    assert s.score_dir_var.get() == "Quer (nebeneinander)" and s.score_dir_cb.cget("state") == "readonly"
    s._score_dir_changed()                                          # the same again: nothing written
    assert o["score_dir"] == "auto" and not done
    s.score_dir_var.set("Hoch (untereinander)")
    s._score_dir_changed()
    assert o["score_dir"] == "down" and len(done) == 2              # the overlay's points anew, saved
    o["score_style"] = "bars"
    s._score_dir_sync()
    assert s.score_dir_var.get() == "Hoch (untereinander)"
    o["score_style"] = "line"
    s._score_dir_sync()
    assert s.score_dir_cb.cget("state") == "disabled" and o["score_dir"] == "down"
    s.score_dir_var.set("Quer (nebeneinander)")                     # (the page lets no click through while grey)
    s._score_dir_changed()
    assert o["score_dir"] == "down"
    o["score_style"], o["score_dir"] = "bars", "auto"
    s._score_dir_sync()
    assert s.score_dir_var.get() == "Hoch (untereinander)" and s.score_dir_cb.cget("state") == "readonly"
