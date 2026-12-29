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
    found.update(on_list)
    votes.place(found, grid)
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
    for _ in range(8):                                # on a known list the other sizes are tried in every fourth look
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
