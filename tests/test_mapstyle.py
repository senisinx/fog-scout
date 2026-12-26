"""1.66 map style "Dunkel" (user: "Stil von Fallen Refuge oder Freddy Fazbear Pizza", only as an option)."""
import os
import shutil
import sys
import types

import numpy as np
import pytest
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from fogscout import mapimage, mapstyle  # noqa: E402

MAPS = os.path.join(ROOT, "maps")


def _pic(rel):
    with Image.open(os.path.join(MAPS, rel)) as im:
        return im.convert("RGBA")


def _near(a, colour, tol=30):
    return (np.abs(a[..., :3].astype(int) - np.array(colour)).sum(axis=2) < tol) & (a[..., 3] > 200)


def test_lilac_floor_goes_see_through_and_boxes_get_their_colours():
    src = _pic("McMillan/Coal Tower.webp")
    out = mapstyle.restyle(src)
    a, b = np.asarray(src), np.asarray(out)
    assert out.size == src.size
    assert _near(a, mapstyle.FILL).sum() > 100_000 and _near(b, mapstyle.FILL).sum() < 500   # no lilac floor left
    assert (b[..., 3] == 0).sum() > (a[..., 3] == 0).sum() + 100_000                         # it is see-through
    assert _near(b, mapstyle.M_COLOUR).sum() > 10_000          # the M box dark red
    assert _near(b, mapstyle.S_COLOUR).sum() > 5000    # the S box olive
    assert mapimage.title_split(out) == mapimage.title_split(src)   # name on top: rotating still keeps it upright


def test_other_labels_stay_and_rooms_are_not_tinted():
    """WT boxes are no M/S; the thin room frames of Hawkins are no boxes."""
    out = np.asarray(mapstyle.restyle(_pic("Other/Hawkins.webp")))
    assert _near(out, mapstyle.M_COLOUR).sum() == 0 and _near(out, mapstyle.S_COLOUR).sum() == 0


def test_pictures_of_another_style_and_animations_stay(tmp_path):
    for rel in ("Withered Isle/Fallen Refuge.webp",):
        src = _pic(rel)
        assert mapstyle.restyle(src) is src
        path = os.path.join(MAPS, rel)
        assert mapstyle.styled_path(path, str(tmp_path)) == path
    plain = tmp_path / "plain.gif"                       # an animation of another kind: as it is
    frames = [Image.new("RGB", (40, 40), (200, 30 * i, 0)) for i in range(3)]
    frames[0].save(plain, save_all=True, append_images=frames[1:], duration=100)
    assert mapstyle.styled_path(str(plain), str(tmp_path / "cache")) == str(plain)
    assert mapstyle.styled_path(str(tmp_path / "missing.png"), str(tmp_path)) == str(tmp_path / "missing.png")
    assert not any(tmp_path.rglob("*.webp"))


def test_the_dark_picture_is_made_once_and_then_taken_from_the_cache(tmp_path, map_cache, dark_maps):
    path = os.path.join(MAPS, "McMillan", "Coal Tower.webp")
    assert mapstyle.styled_path(path, str(tmp_path), make=False) == path       # tiles of the maps page: no waiting
    assert not any(tmp_path.rglob("*.webp"))
    first = mapstyle.styled_path(path, str(tmp_path))
    assert mapstyle.styled_path(path, str(tmp_path), make=False) == first
    assert first != path and first.startswith(str(tmp_path)) and f"-v{mapstyle.STYLE_VERSION}." in first
    stamp = os.stat(first).st_mtime_ns
    assert mapstyle.styled_path(path, str(tmp_path)) == first and os.stat(first).st_mtime_ns == stamp
    assert not list(tmp_path.rglob("*.tmp"))
    # (warm counts the pictures ready in the dark style – made or found; Midwich from the shared cache, 1.8.31)
    assert mapstyle.warm([path, os.path.join(MAPS, "Other", "Midwich.gif")], map_cache) == 2


def _fake_app(appmod, cat, tmp_path, style):
    import queue
    fake = types.SimpleNamespace(catalog=cat, root_dir=str(tmp_path), data_dir=str(tmp_path), settings={"overlay": {"map_style": style}},
                                 events=queue.Queue())
    fake._style_request = lambda path, st: appmod.App._style_request(fake, path, st)
    fake._style_ready = types.SimpleNamespace(__name__="_style_ready")            # only posted, never called here
    return fake


def _styled_in_the_background(appmod, fake):
    """1.8.21: the window thread never makes the picture – first the original, then the event, then the styled."""
    path = fake.catalog.image_path("coal", 1)[0]
    assert appmod.App._map_file(fake, "coal", 1) == (path, 1)                 # at once, no waiting
    kind, fn, (made,) = fake.events.get(timeout=60)
    assert kind == "call" and fn is fake._style_ready and made == path
    styled, _v = appmod.App._map_file(fake, "coal", 1)
    assert styled != path
    return styled


def test_app_takes_the_dark_picture_only_when_chosen_and_for_own_pictures_too(tmp_path):
    """1.22.1 (user: „wenn ich eine Map hinzufüge, direkt die verschiedenen Varianten“ → die Kartenstile): an own
    picture of the community maps' kind takes the style like a supplied one (until 1.22 never); a picture of
    another kind stays as it is."""
    from fogscout import app as appmod
    from fogscout import mapimage as mi
    from PIL import Image
    path = os.path.join(MAPS, "McMillan", "Coal Tower.webp")
    current = {"p": path}
    cat = types.SimpleNamespace(image_path=lambda mid, v=1: (current["p"], v), is_own=lambda mid, v=1: True)
    fake = _fake_app(appmod, cat, tmp_path, "classic")
    assert appmod.App._map_file(fake, "coal", 1) == (path, 1)
    fake.settings["overlay"]["map_style"] = "dark"
    own = str(tmp_path / "user_maps" / "Eigene Maps" / "Coal Copy.webp")      # added through the dialog
    os.makedirs(os.path.dirname(own))
    mi.save(path, own, True, None)
    current["p"] = own
    dark = _styled_in_the_background(appmod, fake)
    assert dark.startswith(os.path.join(str(tmp_path), appmod.STYLE_CACHE))
    appmod.App._style_all(fake, own)                                           # saved: every style at once
    made = [fake.events.get(timeout=120) for _s in mapstyle.STYLES]
    assert all(fn is fake._style_ready and args == (own,) for _k, fn, args in made)
    for style in mapstyle.STYLES:
        made_own = mapstyle.styled_path(own, os.path.join(str(tmp_path), appmod.STYLE_CACHE), False, style)
        assert made_own != own and os.sep + "own-Eigene Maps" + os.sep in made_own   # never a supplied one's name
    plain = str(tmp_path / "user_maps" / "Eigene Maps" / "Foto.png")          # not of the community maps' kind
    Image.new("RGBA", (200, 120), (30, 140, 60, 255)).save(plain)
    current["p"] = plain
    assert appmod.App._map_file(fake, "coal", 1, request=False) == (plain, 1)
    assert mapstyle.styled_path(plain, str(tmp_path / "c"), True, "grey") == plain


WORKERS = max(1, min(4, os.cpu_count() or 1))   # 1.8.31: numpy/OpenCV let threads run side by side (74 → 23 s)


@pytest.fixture(scope="module")
def map_cache(tmp_path_factory):
    return str(tmp_path_factory.mktemp("maps_dark"))


@pytest.fixture(scope="module")
def dark_maps(map_cache):
    """Every supplied map converted once (≈ 0.7 s each, in WORKERS threads) – the tests below share them."""
    from concurrent.futures import ThreadPoolExecutor
    paths = _supplied()
    with ThreadPoolExecutor(WORKERS) as ex:
        return dict(zip(paths, ex.map(lambda p: mapstyle.styled_path(p, map_cache), paths)))


def _supplied():
    return sorted(os.path.join(dp, f) for dp, _d, fs in os.walk(MAPS) for f in fs
                  if f.lower().endswith((".webp", ".png", ".jpg", ".gif")))


def test_every_map_stays_the_same_picture(dark_maps):
    """1.66.1 (user: "jede Map prüfen, ob sie korrekt angezeigt wird und identisch ist mit dem alten Bild"): for every
    supplied map – same size and name on top, nothing outside the map changed, no lilac left, clearly white text as
    white as before, and the dark picture laid over the lilac floor again = the original wherever no black backing
    was added (only the rounding of soft edges differs). Box colours never on what was floor."""
    other = {"Fallen Refuge.webp", "Freddy Fazbears Pizza.webp"}
    fill = mapstyle.FILL.astype(float)

    def check(item):                                   # one map; run in WORKERS threads (1.8.31: 38 → ~12 s)
        path, out = item
        name = os.path.basename(path)
        if name in other:
            assert out == path, name
            return 0
        assert out != path, name + ": not converted"
        if name == "Midwich.gif":
            return 0                                       # its own kind: test_midwich_keeps_its_floors
        oi, di = Image.open(path).convert("RGBA"), Image.open(out).convert("RGBA")
        assert oi.size == di.size, name
        split = mapimage.title_split(oi)
        assert split and mapimage.title_split(di) == split, name
        top = split[2]
        o, d = np.asarray(oi).astype(float), np.asarray(di).astype(float)
        assert np.array_equal(o[:top], d[:top]), name + ": the name on top changed"
        o, d = o[top:], d[top:]
        shape = mapstyle._outline(o[..., 3].astype(np.uint8))
        assert not (np.abs(o - d).max(axis=2) > 0)[~shape].any(), name + ": changed outside the map"
        assert not (_near(d, mapstyle.FILL) & shape).any(), name + ": lilac left"
        opaque = d[..., 3] == 255
        a = d[..., 3:4] / 255
        back = np.abs(d[..., :3] * a + fill * (1 - a) - o[..., :3]).max(axis=2)
        free = shape & ~opaque & (o[..., 3] == 255) & ~(d[..., :3] == mapstyle.WALL).all(axis=2)
        assert back[free].max() <= 20, f"{name}: over lilac it is not the original ({back[free].max():.0f})"
        white = shape & opaque & (o[..., 3] == 255) & (o[..., :3].min(axis=2) > 245)
        darker = (o[..., :3].mean(axis=2) - d[..., :3].mean(axis=2))[white]
        assert (darker > 15).sum() <= 0.002 * white.sum(), name + ": white text got darker"
        floor = _near(o, mapstyle.FILL) & (o[..., 3] == 255)
        box = _near(d, mapstyle.M_COLOUR) | _near(d, mapstyle.S_COLOUR) | _near(d, mapstyle.BOX_GREY)
        assert (box & floor).sum() <= 50, name + ": box colour on what was floor"
        return 1

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(WORKERS) as ex:
        styled = sum(ex.map(check, dark_maps.items()))
    assert styled == 54                          # 1.8.55: + Trickster's Delusion; 1.57.113: + Hartshorne Mall


def test_the_boxes_get_their_colours_on_every_map(dark_maps):
    """M dark red / S olive where the map has them; WT/H/P boxes grey, never red or olive (Hawkins, Léry's: none)."""
    no_m = {"Midwich.gif", "Wreckers.webp", "Rotten Fields.webp", "Dead Sands.webp", "Hawkins.webp", "Lerys.webp", "THE GAME.webp",
            "Rpd East Wing.webp", "Rpd West Wing.webp",
            "Hartshorne Mall.webp"}    # 1.57.113: stairs drawn inside the M box – letter match 0.13 < M_MIN: grey
    no_s = {"Midwich.gif", "Nostromo Wreckage.webp", "Haddonfield.webp", "Hawkins.webp", "Lerys.webp", "THE GAME.webp",
            "Rpd East Wing.webp", "Rpd West Wing.webp",
            "Trickster's Delusion.webp",     # 1.8.55: a curly S with the "8" in its box – 0.31 (0.72 without the 8) < S_MIN
            "Hartshorne Mall.webp"}          # 1.57.113: its S matches 0.71 < S_MIN – grey like the other boxes
    def check(item):
        path, out = item
        if out == path:
            return
        name = os.path.basename(path)
        d = np.asarray(Image.open(out).convert("RGBA"))
        assert (_near(d, mapstyle.M_COLOUR).sum() > 3000) == (name not in no_m), name + ": M box"
        assert (_near(d, mapstyle.S_COLOUR).sum() > 3000) == (name not in no_s), name + ": S box"

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(check, dark_maps.items()))


def test_midwich_keeps_its_floors(dark_maps):
    """1.66.2 (user: "Midwich kann ebenfalls geändert werden"): both floors converted, the same timing (floors
    7 s, fading frames between), the name on top like on every map (stays upright when turned), the holes of the
    top floor dark grey, nothing of the patterned background left, the digits as many and as white as before."""
    import cv2
    from fogscout.mapimage import floor_frames, title_split
    from fogscout.overlay import load_frames
    src = os.path.join(MAPS, "Other", "Midwich.gif")
    out = dark_maps[src]
    assert out != src and out.endswith(".webp")
    orig, dark = load_frames(src), load_frames(out)
    assert [d for _f, d in dark] == [d for _f, d in orig] and floor_frames(dark) == floor_frames(orig) == [0, 3]
    hole_px = []
    for i in (0, 3):
        pic = np.asarray(dark[i][0]).astype(int)
        split = title_split(dark[i][0])
        assert split, "the name on top"
        body = pic[split[2]:]
        for colour in ((45, 49, 84), (64, 68, 98), (102, 102, 153)):     # background, its "+", the floor
            assert _near(body, colour).sum() < 200, (i, colour)
        hole_px.append(int(_near(body, mapstyle.HOLE, 10).sum()))
        assert _near(body, mapstyle.BOX_GREY).sum() > (3000 if i == 0 else -1)          # CT box (bottom only)

        def digits(a):
            white = ((a[..., :3].min(axis=2) > 230) & (a[..., 3] > 200)).astype(np.uint8)
            n, _l, st, _c = cv2.connectedComponentsWithStats(white)
            return sum(1 for j in range(1, n)                # the white frame round the old map is no digit
                       if st[j, 4] > 0.001 * white.size and st[j, 2] < 0.5 * white.shape[1])
        o = np.asarray(orig[i][0].convert("RGBA")).astype(int)
        frame_top = int(np.flatnonzero((o[..., :3].min(axis=2) > 230).sum(axis=1) > 0.75 * o.shape[1])[0])
        assert digits(body) == digits(o[frame_top + 20:]), i       # every digit there (below the old name)
    assert hole_px[0] < 2000 and hole_px[1] > 100_000     # holes only on the top floor (bottom: a few soft edges)


def test_frame_durations_of_an_animated_webp_are_read_right(tmp_path):
    """An animated WebP knows a frame's duration only once the frame is loaded – read before, it was the one of
    the frame before (Midwich's floors would have been the fading frames)."""
    from fogscout.overlay import load_frames
    path = tmp_path / "anim.webp"
    frames = [Image.new("RGBA", (20, 20), (i * 60, 0, 0, 255)) for i in range(3)]
    frames[0].save(path, "WEBP", lossless=True, save_all=True, append_images=frames[1:], duration=[7000, 100, 200])
    assert [d for _f, d in load_frames(str(path))] == [7000, 100, 200]


@pytest.mark.parametrize("style", sorted(mapstyle.FLOORS))
def test_the_floor_styles_put_a_floor_under_the_dark_drawing(tmp_path, style):
    """1.8.16 (user picked them from sample pictures, "zusätzlich", plain names): the dark conversion with a
    floor under it – the drawing (digits, boxes) and the name stay as in "dark", the see-through floor of "dark"
    gets the style's colour, outside the map stays see-through; each style has its own cache file; Midwich keeps
    its floors."""
    from fogscout.mapimage import title_split
    path = os.path.join(MAPS, "McMillan", "Coal Tower.webp")
    dark_path = mapstyle.styled_path(path, str(tmp_path))
    out_path = mapstyle.styled_path(path, str(tmp_path), style=style)
    assert out_path not in (path, dark_path) and f"-{style}-v{mapstyle.STYLE_VERSION}." in out_path
    assert mapstyle.styled_path(path, str(tmp_path), make=False, style=style) == out_path
    assert mapstyle.styled_path(path, str(tmp_path), style="nonsense") == path
    dark = np.asarray(Image.open(dark_path).convert("RGBA")).astype(int)
    out = np.asarray(Image.open(out_path).convert("RGBA")).astype(int)
    assert out.shape == dark.shape
    top = title_split(Image.open(dark_path))[2]
    assert np.array_equal(out[:top], dark[:top])                              # the name untouched
    fill, edge, _ew, alpha = mapstyle.FLOORS[style]
    shape = mapstyle._outline(dark[top:, :, 3].astype(np.uint8))
    body_d, body_o = dark[top:], out[top:]
    vis = ~shape & (body_d[..., 3] > 0)                                       # outside: as in "dark" (the colour of
    assert np.array_equal(body_o[~shape][:, 3], body_d[~shape][:, 3])         # invisible pixels does not count)
    assert np.array_equal(body_o[vis], body_d[vis])
    floor = shape & (body_d[..., 3] == 0)                                    # where "dark" was see-through …
    floor &= ~(cv2_erode_edge(shape, 20))                                     # (away from the edge, 14 px)
    assert floor.sum() > 50000
    got = body_o[floor]
    assert (np.abs(got[:, :3] - np.array(fill)).max(axis=1) <= 2).mean() > 0.99   # … the floor's colour now
    assert (np.abs(got[:, 3] - alpha) <= 2).mean() > 0.99
    # the opaque drawing stays – away from the outline: there "dark" has its black ring, a floor style not (1.8.35)
    solid = shape & (body_d[..., 3] == 255) & ~cv2_erode_edge(shape, 40)
    assert (np.abs(body_o[solid] - body_d[solid]).max(axis=1) <= 2).mean() > 0.99
    if edge is not None:                                                      # a light edge on the outline
        rim = shape & ~mapstyle.cv2.erode(shape.astype(np.uint8), mapstyle._disk(2)).astype(bool)
        assert (np.abs(body_o[rim][:, :3] - np.array(edge)).max(axis=1) <= 2).mean() > 0.9
        wide = shape & ~mapstyle.cv2.erode(shape.astype(np.uint8), mapstyle._disk(8)).astype(bool)   # 1.8.29: ≥ 8 px
        assert (np.abs(body_o[wide][:, :3] - np.array(edge)).max(axis=1) <= 2).mean() > 0.9
    if style == "grey":                                                       # Midwich: floors kept, in this style
        from fogscout.overlay import load_frames
        gif = os.path.join(MAPS, "Other", "Midwich.gif")
        styled = mapstyle.styled_path(gif, str(tmp_path), style=style)
        assert styled != gif and [d for _f, d in load_frames(styled)] == [d for _f, d in load_frames(gif)]


def test_no_map_keeps_the_black_ring_in_a_floor_style(map_cache):
    """1.8.35 (user: "bei den Maps gibt es immer noch einen schwarzen Rand", "bitte bei jedem Map durchgehen"): the
    dark style lays the drawing over a black ring along the outline (24 px at 1280 px) – a floor style has its floor
    there. Every supplied map, the ones drawn dark already (Fallen Refuge, Freddy) too: in the band 16–24 px inside
    the outline hardly any black ("dark": 75–100 %, left now: the black edges of digits and walls, RPD ≤ 16 %);
    the light edge leaves light text on the outline readable (RPD West "BACK DOOR")."""
    import cv2
    from concurrent.futures import ThreadPoolExecutor
    from fogscout.mapimage import title_split

    def check(path):
        name = os.path.basename(path)
        out = mapstyle.styled_path(path, map_cache, style="grey")
        if name == "Midwich.gif":                                     # its own test
            return None
        assert out != path, name
        src = Image.open(path).convert("RGBA")
        top = title_split(src)[2]
        o = np.asarray(Image.open(out).convert("RGBA"))[top:]
        shape = mapstyle._outline(np.asarray(src)[top:, :, 3])
        k = o.shape[0] / 1280
        pad = cv2.copyMakeBorder(shape.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
        dist = cv2.distanceTransform(pad, cv2.DIST_L2, 3)[1:-1, 1:-1]
        band = shape & (dist >= 16 * k) & (dist <= 24 * k)
        black = (o[..., :3].max(axis=2) < 25) & (o[..., 3] > 200) & band
        share = black.sum() / band.sum()
        assert share < 0.25, f"{name}: {share:.0%} of the outline band black"
        return share

    with ThreadPoolExecutor(WORKERS) as ex:
        shares = [s for s in ex.map(check, _supplied()) if s is not None]
    assert len(shares) == 56 and sorted(shares)[len(shares) // 2] < 0.05   # 1.57.113: + Hartshorne Mall
    src = _pic("Raccoon City/Rpd West Wing.webp")                  # the text on the outline stays white
    top = title_split(src)[2]
    rim = cv2_erode_edge(mapstyle._outline(np.asarray(src)[top:, :, 3]), 14)
    white = [((a[top:, :, :3].min(axis=2) > 230) & (a[top:, :, 3] > 200) & rim).sum()
             for a in (np.asarray(mapstyle.restyle(src, style=st)) for st in ("dark", "grey_edge"))]
    assert white[0] > 300 and white[1] >= 0.95 * white[0], white


def cv2_erode_edge(shape, px):
    """The band of ``px`` along the outline (True there)."""
    inner = mapstyle.cv2.erode(shape.astype(np.uint8), mapstyle._disk(px), borderType=mapstyle.cv2.BORDER_CONSTANT,
                               borderValue=0).astype(bool)
    return shape & ~inner


def test_the_app_takes_the_picture_of_a_floor_style(tmp_path):
    from fogscout import app as appmod
    path = os.path.join(MAPS, "McMillan", "Coal Tower.webp")
    cat = types.SimpleNamespace(image_path=lambda mid, v=1: (path, v), is_own=lambda mid, v=1: False)
    fake = _fake_app(appmod, cat, tmp_path, "lilac")
    styled = _styled_in_the_background(appmod, fake)
    assert styled.startswith(os.path.join(str(tmp_path), appmod.STYLE_CACHE)) and "-lilac-" in styled
    from fogscout.app_overlay import MAP_STYLES
    from fogscout.qt_maps import STYLE_BUTTONS
    assert [k for k, _l in MAP_STYLES] == [k for k, _l, _t in STYLE_BUTTONS] == ["classic", mapstyle.OFFICIAL, *mapstyle.STYLES]


@pytest.mark.parametrize("style", sorted(mapstyle.FLOORS))
def test_maps_drawn_dark_already_get_the_floor_of_a_floor_style(tmp_path, style):
    """1.8.29 (user: "ich seh die Umrandung der Map nicht" – Fallen Refuge in "Grau mit Rand"): Fallen Refuge and
    Freddy Fazbear's Pizza come in the dark style (see-through floor, black ring), so the floor styles left them as
    they were – a black ring on the black bar. Now they get the style's floor and edge like every converted map;
    "dark" leaves them. (Trickster's Delusion was an opaque picture of its own kind until 1.8.55 – now a callout map
    like the others, see test_tricksters_delusion_is_a_callout_map_like_the_others.)"""
    from fogscout.mapimage import title_split
    for rel in ("Withered Isle/Fallen Refuge.webp", "Withered Isle/Freddy Fazbears Pizza.webp"):
        path = os.path.join(MAPS, rel)
        assert mapstyle.styled_path(path, str(tmp_path)) == path                  # "dark": as it is
        out_path = mapstyle.styled_path(path, str(tmp_path), style=style)
        assert out_path != path, rel
        src = np.asarray(Image.open(path).convert("RGBA")).astype(int)
        out = np.asarray(Image.open(out_path).convert("RGBA")).astype(int)
        top = title_split(Image.open(path))[2]
        assert np.array_equal(out[:top], src[:top])                               # the name untouched
        shape = mapstyle._outline(src[top:, :, 3].astype(np.uint8))
        fill, edge, _ew, alpha = mapstyle.FLOORS[style]
        floor = shape & (src[top:, :, 3] == 0) & ~cv2_erode_edge(shape, 40)
        assert floor.sum() > 20000
        got = out[top:][floor]
        assert (np.abs(got[:, :3] - np.array(fill)).max(axis=1) <= 2).mean() > 0.99, rel
        assert (np.abs(got[:, 3] - alpha) <= 2).mean() > 0.99
        solid = shape & (src[top:, :, 3] == 255) & ~cv2_erode_edge(shape, 40)    # the drawing stays
        assert (np.abs(out[top:][solid] - src[top:][solid]).max(axis=1) <= 2).mean() > 0.99
        assert np.array_equal(out[top:][~shape][:, 3], src[top:][~shape][:, 3])  # outside: as it was
        if edge is not None:                                                      # the light edge, wide enough
            rim = shape & ~mapstyle.cv2.erode(shape.astype(np.uint8), mapstyle._disk(8)).astype(bool)
            assert (np.abs(out[top:][rim][:, :3] - np.array(edge)).max(axis=1) <= 2).mean() > 0.9, rel


def test_tricksters_delusion_is_a_callout_map_like_the_others(tmp_path):
    """1.8.55 (user: "das ist die offizielle von Hens"): the grey grid layout became the lilac callout map – name on
    top, see-through background (no crosses left), and every map style converts it."""
    import cv2
    from fogscout.mapimage import title_split
    path = os.path.join(MAPS, "Sleepless District", "Trickster's Delusion.webp")
    src = Image.open(path).convert("RGBA")
    assert src.height == 1280 and title_split(src) is not None
    a = np.asarray(src).astype(int)
    assert a[0, 0, 3] == 0 and a[-1, -1, 3] == 0 and a[-1, 0, 3] == 0             # the background is gone
    navy = (np.abs(a[..., :3] - (39, 42, 66)).max(axis=2) <= 6) & (a[..., 3] > 200)
    cross = (np.abs(a[..., :3] - (84, 87, 129)).max(axis=2) <= 6) & (a[..., 3] > 200)
    # no background, no crosses left (the source: whole areas of them) – only thin edge pixels where the black outline
    # meets the floor or a room
    for colour in (navy, cross):
        _n, _lab, stats, _c = cv2.connectedComponentsWithStats(colour.astype(np.uint8), connectivity=8)
        assert not [s for s in stats[1:] if min(s[2], s[3]) >= 4 and s[4] >= 30], stats[1:][:5]
    for style in mapstyle.STYLES:
        assert mapstyle.styled_path(path, str(tmp_path), style=style) != path, style


def test_the_style_cache_keeps_only_the_current_version_and_newest_source(tmp_path):
    """1.25: prune removes our cached pictures of another STYLE_VERSION and older source states of the same picture
    and style – nothing else (other names, other files) is touched. 1.38.45: the source part is a content key (hex)
    or, in older names, an mtime (digits); "newest" is the cache file made last."""
    from fogscout import mapstyle
    v = mapstyle.STYLE_VERSION
    sub = tmp_path / "coal"
    sub.mkdir()
    keep = [f"coal-tower-9f2c04ab11de7a30-5-v{v}.webp", f"coal-tower-0be1d2c3a4f50617-5-grey-v{v}.webp",
            "notes.txt", "other.webp"]
    drop = [f"coal-tower-1730000000-5-v{v}.webp", f"coal-tower-9f2c04ab11de7a30-5-v{v - 1}.webp",
            f"coal-tower-1730000000-5-grey-v{v}.webp"]
    for i, name in enumerate(drop + keep):                  # the ones kept were made last
        (sub / name).write_bytes(b"x")
        os.utime(sub / name, ns=(1_000_000_000 * (i + 1),) * 2)
    assert mapstyle.prune(str(tmp_path)) == len(drop)
    assert sorted(p.name for p in sub.iterdir()) == sorted(keep)
    assert mapstyle.prune(str(tmp_path / "missing")) == 0


def test_warm_reports_each_picture_it_made(tmp_path):
    """1.38.8: the maps page drew the tiles only after the last of ~56 pictures – ``on_made`` comes per picture."""
    made = []
    pics = [os.path.join(MAPS, "McMillan", "Coal Tower.webp"), os.path.join(MAPS, "McMillan", "Groaning Storehouse.webp")]
    other = str(tmp_path / "plain.png")
    Image.new("RGBA", (64, 64), (200, 30, 30, 255)).save(other)       # not of the community maps' kind: stays
    n = mapstyle.warm(pics + [other], str(tmp_path / "cache"), style="dark", on_made=lambda: made.append(1))
    assert n == 2 and len(made) == 2


def test_the_tiles_are_drawn_again_at_most_once_a_second_while_styling(monkeypatch):
    import queue
    from fogscout import app as appmod
    clock = [100.0]
    monkeypatch.setattr(appmod.time, "monotonic", lambda: clock[0])
    fake = types.SimpleNamespace(events=queue.Queue(), STYLE_TILES_GAP_S=appmod.App.STYLE_TILES_GAP_S)
    fake._style_tiles_changed = "redraw"
    for _ in range(5):                                       # five pictures within the same second
        appmod.App._style_tiles_soon(fake)
    clock[0] += 1.0
    appmod.App._style_tiles_soon(fake)
    calls = [fake.events.get_nowait() for _ in range(fake.events.qsize())]
    assert calls == [("call", "redraw", ())] * 2


def test_right_click_makes_one_style_or_all_styles_of_the_map_clicked(tmp_path, monkeypatch):
    """1.38.8 (user: „Context Action … per Rechtsklick“), 1.38.10 (user: „Map Stile → … eine zu erstellen oder alle
    auf einmal (nur die ausgewählte Map)“): a submenu with each style of the style row but „Original“, then all."""
    from fogscout import app as appmod
    from fogscout import qt_maps
    assert ["styles", "note"] == [a for a, _l in qt_maps.MapsPage.MENU][-2:]
    entries = [a for a, _l in qt_maps.MapsPage.style_entries()]
    assert entries == ["style:" + k for k, _l, _t in qt_maps.STYLE_BUTTONS if k not in ("classic", "hens")] + ["style:all"]
    assert {e.split(":")[1] for e in entries[:-1]} == set(appmod.mapstyle.STYLES)      # every style can be made
    maps = {"coal": types.SimpleNamespace(id="coal", name="Coal Tower", title="Coal Tower", variants={1: "a", 2: "b"}),
            "bad": types.SimpleNamespace(id="bad", name="Badham", title="Badham", variants={1: "c"})}
    cat = types.SimpleNamespace(maps=maps, image_path=lambda mid, v=1: (f"/maps/{mid}-{v}.webp", v))
    fake = _fake_app(appmod, cat, tmp_path, "grey")
    logs, all_of, one_of = [], [], []
    fake._log = lambda text, kind: logs.append(text)
    fake._style_all = all_of.append
    fake._style_request = lambda path, style: one_of.append((path, style))
    fake._style_paths = lambda mid: appmod.App._style_paths(fake, mid)
    appmod.App._style_map_all(fake, "coal")
    assert all_of == ["/maps/coal-1.webp", "/maps/coal-2.webp"] and "Coal Tower" in logs[-1]
    appmod.App._style_map_one(fake, "coal", "lilac")
    assert one_of == [("/maps/coal-1.webp", "lilac"), ("/maps/coal-2.webp", "lilac")]   # only the map clicked
    assert logs[-1] == "Kartenstil Lila dunkel für Coal Tower wird im Hintergrund erstellt."
    appmod.App._style_map_one(fake, "coal", "classic")                                  # nothing to make
    assert len(one_of) == 2


def test_a_reinstalled_map_keeps_its_style_picture(tmp_path):
    """1.38.45 (user: Maps-Seite lädt immer noch langsam): an update writes every map file again with a new mtime.
    The style picture is keyed by the file's bytes, so the same picture is found again instead of made anew; a
    changed picture still gets a new one."""
    from PIL import Image
    src = tmp_path / "maps" / "Coal Tower.webp"
    src.parent.mkdir()
    shutil.copyfile(os.path.join(MAPS, "McMillan", "Coal Tower.webp"), src)
    cache = str(tmp_path / "cache")
    first = mapstyle.styled_path(str(src), cache, style="grey")
    assert first != str(src)
    os.utime(src, (2_000_000_000, 2_000_000_000))                     # the installer: same bytes, new date
    assert mapstyle.styled_path(str(src), cache, make=False, style="grey") == first
    Image.new("RGBA", (64, 48), (90, 60, 120, 255)).save(src, "WEBP")  # another picture: never the old one
    assert mapstyle.styled_path(str(src), cache, make=False, style="grey") == str(src)


def test_pruning_never_deletes_through_a_linked_style_folder(tmp_path):
    """1.38.57 (security review): a sub folder of the user-writable cache that is a link (junction on Windows) is
    never followed – before, old-version names in the folder it pointed to were deleted."""
    outside, cache = tmp_path / "outside", tmp_path / "cache"
    outside.mkdir()
    (cache / "dark").mkdir(parents=True)
    name = "Coal Tower-abc-1280-v1.webp"                   # a name of ours, another STYLE_VERSION
    (outside / name).write_bytes(b"x")
    (cache / "dark" / name).write_bytes(b"x")
    try:
        os.symlink(outside, cache / "lilac", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("no symlinks")
    assert mapstyle.prune(str(cache)) == 1
    assert (outside / name).exists() and not (cache / "dark" / name).exists()


def test_hens_dark_maps_are_shipped_under_the_names_of_the_supplied_ones(tmp_path):
    """1.57.79: maps_dark/ holds the dark callout pictures of hens333.com – each under the path of a picture in maps/
    (so official_path finds it), with the name on top like the supplied ones (retitle works in every language)."""
    from PIL import Image
    from fogscout import mapimage
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dark = [os.path.relpath(os.path.join(d, f), os.path.join(root, mapstyle.OFFICIAL_DIR))
            for d, _s, fs in os.walk(os.path.join(root, mapstyle.OFFICIAL_DIR)) for f in fs]
    assert len(dark) >= 55 and all(f.endswith(".webp") for f in dark)
    light = {os.path.splitext(os.path.relpath(os.path.join(d, f), os.path.join(root, "maps")))[0]
             for d, _s, fs in os.walk(os.path.join(root, "maps")) for f in fs}
    assert not [f for f in dark if os.path.splitext(f)[0] not in light]
    for rel in sorted(dark):                          # every one: the name on top, apart from the map
        with Image.open(os.path.join(root, mapstyle.OFFICIAL_DIR, rel)) as im:
            assert max(im.size) <= 1500 and mapimage.title_split(im) is not None, rel
    own = os.path.join(root, "maps", "Azarovs", "Blood Lodge.webp")
    assert mapstyle.official_path(own, root) == os.path.join(root, mapstyle.OFFICIAL_DIR, "Azarovs", "Blood Lodge.webp")
    assert mapstyle.official_path(os.path.join(root, "maps", "Other", "Haddonfield.webp"), root) is None   # none there
    assert mapstyle.official_path(str(tmp_path / "user_maps" / "x" / "own.webp"), root) is None
    assert mapstyle.official_path(os.path.join(root, "maps", "..", "LICENSE"), root) is None
    assert mapstyle.official_path("", root) is None


def test_the_style_hens_shows_the_shipped_picture_and_falls_back_to_dark(tmp_path):
    """1.57.79: with the style "hens" a supplied map shows Hens' picture at once (nothing is made); a picture without
    one is asked for in the style "dark"."""
    from fogscout import app as appmod
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "maps", "Azarovs", "Blood Lodge.webp")
    asked = []
    fake = types.SimpleNamespace(catalog=types.SimpleNamespace(image_path=lambda mid, v=1: (path, v)), root_dir=root,
                                 data_dir=str(tmp_path), settings={"overlay": {"map_style": "hens"}},
                                 _style_request=lambda p, s: asked.append((p, s)))
    got, shown = appmod.App._map_file(fake, "blood", 1)
    assert got == os.path.join(root, "maps_dark", "Azarovs", "Blood Lodge.webp") and shown == 1 and not asked
    path = os.path.join(root, "maps", "Other", "Haddonfield.webp")
    got, _v = appmod.App._map_file(fake, "haddonfield", 1)
    assert got == path and asked == [(path, "dark")]                # the original until the dark one is made


def _straight(shape):
    """Share of the outline that runs dead straight along x or y for at least 12 px."""
    import cv2
    cs, _h = cv2.findContours(shape.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    p = max(cs, key=cv2.contourArea)[:, 0].astype(int)
    d = np.abs(np.roll(p, -1, axis=0) - p)
    return d.max(axis=1)[(d.min(axis=1) == 0) & (d.max(axis=1) >= 12)].sum() / d.max(axis=1).sum()


def test_hartshorne_mall_has_straight_edges_and_no_holes():
    """1.57.213 (user: "sieht unsauber aus"): the shadows of the digits were see-through and the outline frayed."""
    a = np.asarray(_pic("The Subdivisions/Hartshorne Mall.webp"))
    top = mapimage.title_split(Image.fromarray(a))[2]
    shape = mapstyle._outline(a[top:, :, 3])
    assert _straight(shape) > 0.8
    assert (a[top:, :, 3][shape] < 128).sum() < 1000    # 1.57.113: 29 000 px of holes; left: background between the 10 and the corner


def test_an_angled_wall_is_no_box():
    """1.57.213: a thick wall with a corner was framed in black like a box (one even olive as "S")."""
    from PIL import ImageDraw
    im = Image.new("RGBA", (1000, 1280), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rectangle((40, 160, 960, 1240), fill=tuple(int(v) for v in mapstyle.FILL) + (255,))
    dr.rectangle((40, 0, 960, 80), fill=(255, 255, 255, 255))          # the name
    dr.line([(200, 500), (200, 320), (420, 320)], fill=(0, 0, 0, 255), width=20)
    dr.rectangle((600, 700, 640, 780), fill=(0, 0, 0, 255))            # the thinnest box: 40 px
    out = np.asarray(mapstyle.restyle(im))
    assert (out[320, 230:400, :3] == mapstyle.WALL).all() and (out[312, 230:400, :3] == mapstyle.WALL).all()
    assert (out[740, 620, :3] == mapstyle.BOX_GREY).all() and out[740, 601, :3].max() == 0
