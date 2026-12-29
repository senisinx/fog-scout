"""The loadouts with DBD's HUD set below 100 % (1.63.14; a user's video: every perk read, nobody placed – their HUD at
70 %). DBD shrinks the survivor list towards the picture's bottom left corner. The pictures are those of
test_loadouts.py, the HUD shrunk the same way."""
import dataclasses
import os

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from fogscout import loadouts  # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "data", "loadouts")
MATCHES = {"menu_3440_survivor.jpg": "hud_3440.jpg", "menu_3440_dejavu.webp": "hud_3440_dejavu.jpg",
           "menu_3440_twins.jpg": "hud_3440_twins.jpg"}
ROWS = [0, 2, 3, 1]                # where the menu's four survivors stand in the HUD's list, in all of these matches


def _load(name):
    return cv2.resize(cv2.imread(os.path.join(DATA, name)), (3440, 1440), interpolation=cv2.INTER_LANCZOS4)


@pytest.fixture(scope="module")
def boards():
    return {name: loadouts.Reader().read(_load(name)) for name in MATCHES}


def _shrunk(hud, size):
    if size == 1.0:
        return hud
    h, x0 = hud.shape[0], 440
    small = cv2.resize(hud[:, x0:], None, fx=size, fy=size, interpolation=cv2.INTER_AREA)
    out = np.full_like(hud, 30)
    out[h - small.shape[0]:, x0:x0 + small.shape[1]] = small
    return out


def _look(votes, hud):
    """One look as the worker takes it (without the names below the portraits)."""
    h, w = hud.shape[:2]
    grid, on_list = votes.find_list(hud)
    box = loadouts.list_box(grid, w, h) if votes.list_seen else None
    found = loadouts.HudFinder().find(hud, votes.faces(), votes.side, votes.scales(h), box=box)
    votes.place(votes.agreed(found, on_list, grid), grid)
    return [None if r.hud is None else round((r.hud[1] - grid[1]) / grid[2]) for r in votes.board().rows]


def _plain(board):
    """The board with the own row's gold lost – a colour filter (ReShade) over the game."""
    return dataclasses.replace(board, rows=tuple(dataclasses.replace(r, own=False) for r in board.rows))


@pytest.mark.parametrize("size", [1.0, 0.95, 0.85, 0.7])
@pytest.mark.parametrize("menu", list(MATCHES))
def test_everyone_is_placed_at_every_hud_size(boards, menu, size):
    votes = loadouts.Votes()
    votes.note(boards[menu])
    hud = _shrunk(_load(MATCHES[menu]), size)
    for _ in range(3):
        rows = _look(votes, hud)
    assert votes.size == size and rows == ROWS


@pytest.mark.parametrize("size", [1.0, 0.7])
def test_the_top_row_is_the_own_one_without_the_gold(boards, size):
    votes = loadouts.Votes()
    votes.note(_plain(boards["menu_3440_survivor.jpg"]))
    hud = _shrunk(_load("hud_3440.jpg"), size)
    for _ in range(3):
        rows = _look(votes, hud)
    assert rows == ROWS and [r.own for r in votes.board().rows] == [True, False, False, False]
    votes.reset()                                     # the next round: the size stays, who is on top does not
    assert votes.size == size and votes._own() == -1


def test_what_was_placed_on_the_wrong_list_is_placed_again(boards):
    votes = loadouts.Votes()
    votes.note(boards["menu_3440_survivor.jpg"])
    votes._people[1]["hud"] = loadouts.list_grid(3440, 1440)[:2] + (0.05,)
    votes._list_seen = True
    hud = _shrunk(_load("hud_3440.jpg"), 0.7)
    for _ in range(3):
        rows = _look(votes, hud)
    assert votes.size == 0.7 and rows == ROWS


def test_one_look_and_the_portraits_of_another_match_change_no_size(boards):
    votes = loadouts.Votes()
    votes.note(boards["menu_3440_survivor.jpg"])
    votes.find_list(_shrunk(_load("hud_3440.jpg"), 0.7))
    assert votes.size == 1.0
    for hud in ("hud_3440_dejavu.jpg", "hud_3440_twins.jpg"):
        for size in (1.0, 0.7):
            votes = loadouts.Votes()
            votes.note(boards["menu_3440_survivor.jpg"])
            for _ in range(2):
                votes.find_list(_shrunk(_load(hud), size))
            assert votes.size == 1.0 and votes._top == -1


# ---- 1.63.18 (second review): what could put a loadout beside the wrong survivor
def _true_rows(votes, size):
    """Which row of the picture each place is on, whatever size the program believes in."""
    _x, y, step, _side = loadouts.list_grid(3440, 1440, size)
    return [None if r.hud is None else round((r.hud[1] - y) / step, 1) for r in votes.board().rows]


@pytest.mark.parametrize("looks", [2, 3, 4, 5])
@pytest.mark.parametrize("first, second", [(0.85, 0.7), (0.7, 1.0), (1.0, 0.85)])
def test_the_next_round_with_another_hud_size_ends_on_the_right_rows(boards, first, second, looks):
    """As the worker does it: no look once everyone has a place – a wrong one would stay for the round."""
    votes = loadouts.Votes()
    votes.note(boards["menu_3440_survivor.jpg"])
    for _ in range(looks):
        _look(votes, _shrunk(_load("hud_3440.jpg"), first))
    votes.reset()
    votes.note(boards["menu_3440_dejavu.webp"])
    hud = _shrunk(_load("hud_3440_dejavu.jpg"), second)
    for _ in range(12):
        if votes.placed:
            break
        _look(votes, hud)
    assert _true_rows(votes, second) == ROWS


def _on(monkeypatch, looks):
    """What the list shows look by look: {size: {row: (who, fit)}}."""
    left = list(looks)
    now = {}

    def rows(_frame, _faces, size):
        if size == rows.first:
            now.clear()
            now.update(left.pop(0))
        return dict(now.get(size, {}))
    rows.first = 1.0
    monkeypatch.setattr(loadouts, "list_rows", rows)
    return rows


FRAME = np.zeros((1440, 3440, 3), np.uint8)


def test_a_twin_on_the_top_row_does_not_become_the_own_survivor(boards, monkeypatch):
    votes = loadouts.Votes()
    votes.note(_plain(boards["menu_3440_survivor.jpg"]))
    votes._people[1]["face"] = votes._people[0]["face"]            # a teammate with the own portrait, hurt on row 1
    _on(monkeypatch, [{1.0: {0: (1, 0.96), 2: (2, 0.9), 3: (3, 0.9)}}] * 3)
    for _ in range(3):
        grid, on_list = votes.find_list(FRAME)
        votes.place({2: (grid[0], grid[1] + 2 * grid[2], grid[3]), 3: (grid[0], grid[1] + 3 * grid[2], grid[3])}, grid)
    assert votes._own(gold_only=True) == -1 and [p["hud"] is None for p in votes._people] == [True, True, False, False]


def test_one_look_makes_nobody_the_own_survivor(boards, monkeypatch):
    votes = loadouts.Votes()
    votes.note(_plain(boards["menu_3440_survivor.jpg"]))
    _on(monkeypatch, [{1.0: {0: (2, 0.9), 1: (3, 0.9)}}] + [{1.0: {0: (0, 0.9), 1: (3, 0.9)}}] * 2)
    own = []
    for _ in range(3):
        votes.find_list(FRAME)
        own.append(votes._own(gold_only=True))
    assert own == [-1, -1, 0]


def test_a_size_needs_the_same_survivors_on_the_same_rows_twice(boards, monkeypatch):
    votes = loadouts.Votes()
    votes.note(boards["menu_3440_survivor.jpg"])
    _on(monkeypatch, [{0.85: {0: (0, 0.9), 1: (1, 0.9)}}, {0.85: {0: (2, 0.9), 1: (3, 0.9)}}, {0.85: {0: (2, 0.9), 1: (3, 0.9)}}])
    sizes = []
    for _ in range(3):
        votes.find_list(FRAME)
        sizes.append(votes.size)
    assert sizes == [1.0, 1.0, 0.85]


def test_two_searches_that_disagree_place_nobody_on_that_row():
    grid = loadouts.list_grid(3440, 1440, 0.7)
    x, y, step, side = grid
    at = [(x, y + k * step, side) for k in range(4)]
    votes = loadouts.Votes()
    assert votes.agreed({1: at[1], 2: at[2]}, {2: at[1]}, grid) == {}             # one row, two survivors; one of them twice
    assert votes.agreed({1: at[1], 3: at[3]}, {2: at[2], 3: at[3]}, grid) == {1: at[1], 2: at[2], 3: at[3]}
    assert votes.agreed({1: (0.9, at[2][1], side)}, {2: at[2]}, grid)[2] == at[2]     # far from the list: no contradiction


def test_a_portrait_that_fits_two_rows_alike_counts_for_none(monkeypatch):
    monkeypatch.setattr(loadouts, "score_at", lambda _f, face, c: face[round((c[1] - Y) / STEP)])
    _x, Y, STEP, _side = loadouts.list_grid(3440, 1440)
    assert loadouts.list_rows(FRAME, {7: [0.91, 0.91, 0.1, 0.1]}, 1.0) == {}
    assert loadouts.list_rows(FRAME, {7: [0.91, 0.5, 0.1, 0.1]}, 1.0) == {0: (7, 0.91)}


def test_another_size_forgets_what_was_read_beside_the_wrong_list(boards, monkeypatch):
    votes = loadouts.Votes()
    votes.note(_plain(boards["menu_3440_survivor.jpg"]))
    votes._top, votes._names_at, votes._name_seen = 3, (0.4, 0.08, {1: "x"}), {1: 1}
    for p in votes._people:
        p["hud"] = (0.1, 0.4, 0.05)
    shown = votes.board().key()
    _on(monkeypatch, [{0.7: {1: (1, 0.9), 2: (2, 0.9)}}] * 2)
    votes.find_list(FRAME)
    votes.find_list(FRAME)
    assert votes.size == 0.7 and votes._top == -1 and votes._names_at is None and not votes._name_seen
    assert votes.board().key() != shown                            # the worker compares this and says so
