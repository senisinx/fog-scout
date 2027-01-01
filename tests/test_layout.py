"""Overlay stays inside the black bar on ultrawide (fogscout/layout.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import layout as L  # noqa: E402

GX, GW, GH, M = 0, 3440, 1440, 17
BAR = L.bar_width(GW, GH)


def test_bar_of_the_users_screen():
    assert BAR == 440 and L.max_width(BAR, M) == 406
    assert L.bar_width(2560, 1440) == 0 and L.bar_width(1920, 1200) == 0


def test_side_by_anchor():
    for a in ("auto", "top-left", "bottom-left"):
        assert L.bar_side(a, 17, 500, GX, GW, BAR) == "left"
    for a in ("top-right", "bottom-right"):
        assert L.bar_side(a, 2900, 500, GX, GW, BAR) == "right"
    assert L.bar_side("top-left", 17, 500, GX, 2560, L.bar_width(2560, 1440)) is None   # 16:9: no bar


def test_custom_follows_the_bar_it_starts_in():
    assert L.bar_side("custom", 100, 500, GX, GW, BAR) == "left"
    assert L.bar_side("custom", 2800, 500, GX, GW, BAR) == "right"          # right edge reaches the right bar
    assert L.bar_side("custom", 1200, 500, GX, GW, BAR) is None             # over the game on purpose


def test_a_big_map_near_the_bar_is_fitted_into_it():
    """1.46.3 (Saru's screenshot: the map 870 × 1342 px over the game): at 80 % height a map 1 % from the left edge
    had its unfitted middle outside the bar and was never fitted – a step of 1 % flipped it from 411 to 870 px."""
    assert L.bar_side("custom", 26, 870, GX, GW, BAR) == "left"
    assert L.bar_side("custom", GW - 26 - 870, 870, GX, GW, BAR) == "right"
    assert L.bar_side("custom", 600, 870, GX, GW, BAR) is None              # dragged into the game: stays free
    for px in (0.0, 0.01, 0.05):
        for hf in (0.36, 0.6, 0.8):
            x, _y, w, _h, _mh = L.preview_rect(GW, GH, "custom", px, 0.02, hf, 0.012, True, 0.755, info_rows=3)
            assert w <= L.max_width(BAR, M) and x + w <= BAR, (px, hf, x, w)


def test_clamp_inside_the_bar():
    assert L.clamp_x("left", 300, 406, GX, GW, BAR, M) == 17                # pushed back left
    assert L.clamp_x("left", 0, 200, GX, GW, BAR, M) == 17
    assert L.clamp_x("left", 100, 200, GX, GW, BAR, M) == 100               # already inside: unchanged
    x = L.clamp_x("right", 2800, 406, GX, GW, BAR, M)
    assert x == GW - BAR + M and x + 406 == GW - M
    assert L.clamp_x("left", 300, 406, 1000, GW, BAR, M) == 1017            # window not at 0,0


def test_fit_height_from_the_picture_size():
    # map pictures are 0.909 : 1 (e.g. 1455 x 1600); 36 % of 1440 = 518 px high would be 471 wide
    h = L.fit_height(518, 406, 1455, 1600)
    assert round(1455 * h / 1600) <= 406 < round(1455 * (h + 1) / 1600)
    assert L.fit_height(300, 406, 1455, 1600) == 300                        # fits: unchanged
    assert L.fit_height(518, 10, 1455, 1600) == 80                          # never below the minimum
    assert L.fit_height(518, 406, 0, 0) == 518                              # no picture


def test_window_mode_slot_beside_the_window():
    # the user's setup: DBD as a 1718 px window at the right of a 3440 px monitor starting at -3440
    assert L.outside_slot(-1727, 1734, -3440, 3440) == ("left", -3440, 1713)
    assert L.outside_slot(0, 1734, 0, 3440) == ("right", 1734, 1706)          # window at the left edge
    assert L.outside_slot(100, 3240, 0, 3440) is None                          # only 100 px free
    assert L.outside_slot(0, 3440, 0, 3440) is None                            # fullscreen
    slot = ("left", -3440, 1713)
    assert L.slot_x(slot, 400, 17) == -1727 - 17 - 400                         # right next to the window
    assert L.slot_x(slot, 1800, 17) == -3440 + 17                              # never past the monitor edge
    assert L.slot_x(("right", 1734, 1706), 400, 17) == 1734 + 17


def test_preview_puts_the_map_where_the_overlay_goes():
    """1.61: the overlay tab's preview – automatic = centred in the left bar (3440×1440: 440 px), corners with
    the margin, own position over the free space; kept inside the bar when asked."""
    x, y, w, h, mh = L.preview_rect(3440, 1440, "auto", 0, 0, 0.36, 0.012, True, 0.75, 3)
    assert x + w <= 440 and x == (440 - w) // 2 and y == 17 and mh == 518 and h > mh
    x, y, w, h, mh = L.preview_rect(3440, 1440, "bottom-right", 0, 0, 0.36, 0.012, True, 0.75, 0)
    assert x >= 3440 - 440 and x + w == 3440 - 17 and y + h == 1440 - 17
    x, y, w, h, mh = L.preview_rect(3440, 1440, "custom", 0.5, 0.5, 0.36, 0.012, False, 0.75, 0)
    assert abs(x + w / 2 - 1720) <= 1 and abs(y + h / 2 - 720) <= 1          # over the game picture when allowed
    x, y, w, h, mh = L.preview_rect(1920, 1080, "auto", 0, 0, 0.36, 0.012, True, 0.75, 0)
    assert (x, y) == (12, 12)                                                  # 16:9: no bar, top left
    assert L.pos_from_point(3440, 1440, 400, 600, 3440, 0) == (1.0, 0.0)
    fx, fy = L.pos_from_point(3440, 1440, 400, 600, 1720, 720)
    assert abs(fx - 0.5) < 1e-6 and abs(fy - 0.5) < 1e-6


def test_side_bars_tell_ultrawide_from_16_to_9():
    """1.46.8 (user: "erkennen, ob jemand Widescreen benutzt oder 1920×1080"): bars wide enough for the overlay."""
    assert L.side_bars(3440, 1440) and L.side_bars(2560, 1080) and L.side_bars(5120, 1440)
    assert not L.side_bars(1920, 1080) and not L.side_bars(2560, 1440) and not L.side_bars(3840, 2160)
    assert not L.side_bars(1920, 1200) and not L.side_bars(1280, 1024)         # 16:10, 5:4: no bar at the sides
    assert not L.side_bars(2000, 1080)                                         # 40 px each: too narrow to use
    assert not L.side_bars(0, 0)


def test_the_map_goes_to_another_screen_only_when_that_screen_is_there_and_not_the_games():
    """1.57.159 (user: "Kann ich die Map auf einem anderen Bildschirm anzeigen lassen?"): the setting names a screen
    counted from the left; the map stays with the game when it says so, when that screen is missing, or when DBD
    itself runs there."""
    screens = [(-3440, 0, 3440, 1440), (0, 0, 3440, 1440)]                    # the user's desk
    game = (0, 0, 3440, 1440)
    assert L.screen_pick(screens, "1", game) == (-3440, 0, 3440, 1440)
    assert L.screen_pick(screens, "2", game) is None                           # DBD's own screen
    assert L.screen_pick(screens, "game", game) is None
    assert L.screen_pick(screens, "3", game) is None and L.screen_pick([], "1", game) is None    # unplugged
    assert L.screen_pick(screens, None, game) is None and L.screen_pick(screens, "0", game) is None
    assert L.screen_pick(screens, "2", (-1727, 0, 1718, 1360)) == (0, 0, 3440, 1440)   # DBD as a window on the left
    # in the middle of the screen, below the room kept at its top; a map bigger than the screen starts at its corner
    assert L.screen_place((-3440, 0, 3440, 1440), 1000, 1200) == (-2220, 120)
    assert L.screen_place((-3440, 0, 3440, 1440), 1000, 1200, top=100) == (-2220, 170)
    assert L.screen_place((0, 0, 800, 600), 1000, 700) == (0, 0)


def test_the_empty_room_between_the_elements_is_taken_out_for_the_window_of_its_own():
    """1.57.160 (user: "Optimier das ganze" – a small map in the corner of a black window): columns and rows that
    no element touches are cut down to the gap; the elements keep their order and never come to overlap."""
    from fogscout import layout
    boxes = [(10, 10, 263, 324), (86, 339, 112, 81), (3000, 10, 300, 200), (3000, 1200, 300, 100)]
    places, size = layout.pack(boxes, 14)
    assert places == [(0, 0), (76, 329), (277, 0), (277, 424)] and size == (577, 524)
    packed = [(x, y, b[2], b[3]) for (x, y), b in zip(places, boxes)]
    for i, a in enumerate(packed):
        for b in packed[i + 1:]:
            assert (a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0] or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1]), (a, b)
    assert layout.pack([], 5) == ([], (0, 0))
    assert layout.pack([(-500, 70, 10, 20)], 5) == ([(0, 0)], (10, 20))
    assert layout.pack([(0, 0, 100, 50), (40, 10, 100, 50)], 5) == ([(0, 0), (40, 10)], (140, 60))   # overlapping: kept
    assert layout.pack([(0, 0, 10, 10), (13, 0, 10, 10)], 5)[0] == [(0, 0), (13, 0)]               # a small gap stays


def test_every_map_fits_the_same_square_where_no_bar_holds_it():
    """1.57.161 (user: "bei 1920 sind die Maps immer verschieden gross"): the size is a height – on 16:9 a wide map
    came out twice as big as a square one. With same_size the longer side is the same for every map."""
    assert L.same_height(378, 378, 1280, 640) == 189          # twice as wide as tall: half the height
    assert L.same_height(378, 378, 1280, 1280) == 378         # square: as asked
    assert L.same_height(378, 378, 800, 1280) == 378          # tall: as asked
    sides = set()
    for aspect in (0.7, 1.0, 1.6, 2.2):
        _x, _y, w, _h, map_h = L.preview_rect(1920, 1080, "top-left", 0, 0, 0.35, 0.012, True, aspect, same=True)
        assert max(w, map_h) <= 378
        sides.add(round(max(w, map_h) / 4))
    assert len(sides) == 1                                     # the same box, whatever the map's shape
    plain = L.preview_rect(1920, 1080, "top-left", 0, 0, 0.35, 0.012, True, 2.2)
    assert plain[2] > 800                                      # before: 2.2 times the height wide
    bar = L.preview_rect(3440, 1440, "auto", 0, 0, 0.35, 0.012, True, 2.2, same=True)
    assert bar == L.preview_rect(3440, 1440, "auto", 0, 0, 0.35, 0.012, True, 2.2)      # in a bar: the bar decides


def test_the_preview_gives_each_floor_the_size_of_one_map():
    """2.0.1: two floors one below the other are twice as tall, at most 90 % of the screen; a bar still sets the width."""
    one = L.preview_rect(1920, 1080, "top-left", 0, 0, 0.3, 0.012, True, 1.0)
    two = L.preview_rect(1920, 1080, "top-left", 0, 0, 0.3, 0.012, True, 0.5, stacked=2)
    assert abs(two[2] - one[2]) <= 1 and abs(two[4] - 2 * one[4]) <= 1
    assert L.preview_rect(1920, 1080, "top-left", 0, 0, 0.8, 0.012, True, 0.5, stacked=2)[4] <= 0.9 * 1080
    assert L.preview_rect(3440, 1440, "auto", 0, 0, 0.36, 0.012, True, 0.5, stacked=2)[2] <= 440 - 2 * 17
    # "every map the same size": a wide map is held to the square of one map, not of both floors
    assert L.preview_rect(1920, 1080, "top-left", 0, 0, 0.3, 0.012, True, 1.1, same=True, stacked=2)[2] <= 0.3 * 1080 + 1
