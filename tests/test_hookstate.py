"""1.57.121: the survivors' state and hook stage read from DBD's survivor list (hookstate.py), the worker's look at
it and what the App does with it (the row of hook stages, the unhook timers, the chase stop).

``tests/data/hud``: the list's part of pictures out of the user's own recordings of normal rounds (3440×1440, the
picture from x 536, y 545; names made unreadable) – ``killer_*`` as the killer sees the list, ``survivor_*`` as a
survivor (row 0 is the own one, the hook strokes stand further right)."""
import glob
import json
import os
import sys
import time
import types

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import charts, hookstate, loadouts, timers  # noqa: E402
from fogscout.app_timers import look_of  # noqa: E402
from fogscout.config import DEFAULTS  # noqa: E402
from fogscout.hookstate import (CARRIED, DEAD, DOWNED, ESCAPED, HEALTHY, HOOKED, INJURED, Tracker)  # noqa: E402

WHOLE_APP = pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tests", "data")
HUD = os.path.join(DATA, "hud")
SIZE = (3440, 1440)
ORIGIN = (536, 545)
GRID = loadouts.list_grid(*SIZE)

# what each picture shows, row by row: (state, hook stage) – looked at by eye; None = this look is not clear
REAL = {
    "killer_r1_0030.jpg": [(HEALTHY, 0), (HEALTHY, 0), (HEALTHY, None), (HEALTHY, 0)],
    "killer_r1_0100.jpg": [(HEALTHY, 0), (HEALTHY, 0), (DOWNED, 0), (HEALTHY, 0)],
    "killer_r1_0110.jpg": [(HEALTHY, 0), (HEALTHY, 0), (CARRIED, 0), (HEALTHY, 0)],
    "killer_r1_0128.jpg": [(HEALTHY, 0), (HEALTHY, 0), (HOOKED, 1), (HEALTHY, 0)],          # 2.5 s on the hook
    "killer_r1_0175.jpg": [(DOWNED, 0), (HEALTHY, 0), (HOOKED, 1), (HEALTHY, 0)],           # 26 s on the hook
    "killer_r1_0225.jpg": [(HOOKED, 1), (HEALTHY, 0), (INJURED, 1), (HEALTHY, 0)],          # 1 s after the unhook
    "killer_r1_0234.jpg": [(HOOKED, 1), (HEALTHY, 0), (INJURED, 1), (HEALTHY, 0)],          # 5 s after it
    "killer_r1_0300.jpg": [(INJURED, 1), (HEALTHY, 0), (DOWNED, 1), (INJURED, None)],
    "killer_r1_0730.jpg": [(HOOKED, 2), (HEALTHY, None), (HEALTHY, 2), (HEALTHY, 1)],       # the second hook
    "killer_r1_0790.jpg": [(INJURED, 2), (INJURED, 1), (HEALTHY, 2), (HEALTHY, 1)],         # after the second unhook
    "killer_r1_1130.jpg": [(DEAD, 2), (INJURED, 2), (HEALTHY, 2), (DOWNED, 2)],             # deep wound in row 1
    "killer_r1_1470.jpg": [(DEAD, 2), (DEAD, 2), (DEAD, 2), (ESCAPED, 2)],
    "killer_r2_0900.jpg": [(CARRIED, None), (None, None), (HEALTHY, 1), (HEALTHY, 1)],      # a bright map
    "killer_r5_1050.jpg": [(ESCAPED, 0), (INJURED, 0), (DOWNED, 1), (DOWNED, None)],
    "survivor_r3_0600.jpg": [(INJURED, 0), (INJURED, 0), (HEALTHY, 0), (INJURED, 2)],       # the own row being healed
    "survivor_r3_1000.jpg": [(DOWNED, 0), (HEALTHY, 0), (INJURED, 0), (DEAD, 2)],           # oneself on the ground
    "survivor_r3_1070.jpg": [(HOOKED, 1), (HEALTHY, 0), (INJURED, 0), (DEAD, 2)],           # … on the hook
    "survivor_r3_1095.jpg": [(INJURED, 1), (HEALTHY, 0), (DOWNED, 0), (DEAD, 2)],           # … just unhooked
    "survivor_r3_1200.jpg": [(HOOKED, 2), (HEALTHY, 0), (INJURED, 1), (DEAD, 2)],           # … second hook
    "survivor_r3_2231.jpg": [(INJURED, 2), (DEAD, 2), (ESCAPED, 2), (DEAD, 2)],
    "survivor_r4_1120.jpg": [(INJURED, 2), (None, 1), (HEALTHY, 2), (HOOKED, 1)],
    "survivor_r4_0250.jpg": [(INJURED, 1), (INJURED, 0), (INJURED, 0), (INJURED, 0)],
    # a killer's frame around the symbol (barbed wire): on the ground inside it, then the cage (= on the hook) and
    # after it; a status symbol before the strokes shifts them right; another frame whose symbol is not known
    "survivor_cage_0762.jpg": [(INJURED, 2), (INJURED, 1), (DOWNED, 1), (DEAD, 2)],
    "survivor_cage_0820.jpg": [(DOWNED, 2), (INJURED, 1), (HOOKED, 2), (DEAD, 2)],
    "survivor_cage_0888.jpg": [(HEALTHY, 2), (INJURED, 1), (INJURED, 2), (DEAD, 2)],
    "survivor_frame_0282.jpg": [(INJURED, 0), (HEALTHY, 0), (HOOKED, 1), (HEALTHY, 0)],      # The Judgement's exile
    # a bright red wall: the empty stroke places show dark – the wall between them is no stroke
    "survivor_r3_0120.jpg": [(None, 0), (None, 0), (HEALTHY, 0), (None, None)],
}
EXTRA = {"killer_r1_0464.jpg"}                     # only for the tracker test below (a dim picture)
ROW_CUTS = {"survivor_needle_downed.png"}          # 1.57.141: one row cut (read_row), lossless


def _read(name):
    img = cv2.imread(os.path.join(HUD, name))
    assert img is not None, name
    return hookstate.read(img, GRID, name.startswith("killer"), size=SIZE, origin=ORIGIN)


def _frame(name):
    """The picture's part back in a whole 3440×1440 picture."""
    part = cv2.imread(os.path.join(HUD, name))
    frame = np.zeros((SIZE[1], SIZE[0], 3), np.uint8)
    frame[ORIGIN[1]:ORIGIN[1] + part.shape[0], ORIGIN[0]:ORIGIN[0] + part.shape[1]] = part
    return frame


# ------------------------------------------------------------------ reading real pictures
@pytest.mark.parametrize("name", sorted(REAL))
def test_every_row_of_a_real_picture_is_read_as_it_shows(name):
    assert _read(name) == REAL[name]


def test_the_real_pictures_show_every_state_and_stage_as_killer_and_as_survivor():
    assert sorted(os.path.basename(f) for f in glob.glob(os.path.join(HUD, "*.jpg"))) == sorted(set(REAL) | EXTRA)
    assert sorted(os.path.basename(f) for f in glob.glob(os.path.join(HUD, "*.png"))) == sorted(set(ENDGAME) | ROW_CUTS)
    for role in ("killer", "survivor"):
        rows = [r for n, v in REAL.items() if n.startswith(role) for r in v]
        assert {s for s, _n in rows if s} == set(hookstate.STATES) - ({CARRIED} if role == "survivor" else set())
        assert {n for _s, n in rows if n is not None} == {0, 1, 2}
    assert CARRIED in {s for s, _n in REAL["killer_r1_0110.jpg"]}


def test_the_role_need_not_be_known_for_the_strokes():
    """Role not known: both places of the strokes are tried – the same stages come out."""
    for name, want in REAL.items():
        img = cv2.imread(os.path.join(HUD, name))
        got = hookstate.read(img, GRID, None, size=SIZE, origin=ORIGIN)
        for (state, stage), (w_state, w_stage) in zip(got, want):
            assert state == w_state
            assert stage in (w_stage, None), name                 # never another stage, at most "not clear"


def test_the_box_holds_the_four_rows_and_rows_above_the_first_are_left_out():
    x, y, w, h = hookstate.box(GRID, *SIZE)
    assert 440 <= x < 612 - 72 + 2 and x + w >= 612 + 6 * 72 and y < 608 - 59 + 2 and y + h >= 962 + 59
    whole = _frame("killer_r1_0300.jpg")
    part = whole[y:y + h, x:x + w]
    assert hookstate.read(part, GRID, True, size=SIZE, origin=(x, y)) == REAL["killer_r1_0300.jpg"]
    assert hookstate.read(whole, GRID, True, first_row=1)[0] == (None, None)
    assert hookstate.row_cut(part, -5.0, 40.0, 72.0) is None           # not in the picture: no row
    assert hookstate.read_row(None) == (None, None)


def test_another_resolution_reads_the_same():
    """The list scales with the picture's height: 2560×1080 (the same 21:9 picture, smaller)."""
    whole = _frame("killer_r1_0300.jpg")
    small = cv2.resize(whole, (2560, 1072), interpolation=cv2.INTER_AREA)
    got = hookstate.read(small, loadouts.list_grid(2560, 1072), True)
    assert [s for s, _n in got] == [s for s, _n in REAL["killer_r1_0300.jpg"]]


def test_normal_pictures_show_no_symbol_and_no_stroke():
    """No false alarm: the HUD pictures of the loadouts' tests at their sizes, menus, lobbies, result screens – no
    hook, no down, nothing dead, no hook stage."""
    seen = 0
    for path in glob.glob(os.path.join(DATA, "**", "*"), recursive=True):
        if os.sep + "hud" + os.sep in path or not path.lower().endswith((".jpg", ".png", ".webp")):
            continue
        img = cv2.imread(path)
        if img is None or img.shape[0] < 600 or img.shape[1] < 1000:
            continue
        seen += 1
        h, w = img.shape[:2]
        for state, stage in hookstate.read(img, loadouts.list_grid(w, h), None):
            assert state in (None, HEALTHY) and stage in (None, 0), os.path.basename(path)
    assert seen >= 30
    names = [n for n in os.listdir(os.path.join(DATA, "loadouts")) if n.startswith(("hud_3440", "real_hud_killer"))]
    assert len(names) >= 7


def test_the_real_huds_of_the_loadouts_tests_are_read_too():
    """Full-size HUD pictures of a survivor's match (the left of a 3440×1440 picture from x 440): the own hook, a
    hurt and a carried teammate – and never a down or an unhook out of them."""
    def read(name):
        crop = cv2.imread(os.path.join(DATA, "loadouts", name))
        return hookstate.read(crop, GRID, False, size=SIZE, origin=(440, 0))
    first = read("real_hud_crop_1.jpg")
    assert first[0] == (HOOKED, 1) and first[1] == (INJURED, 1) and first[2][0] == CARRIED and first[3][0] == HEALTHY
    twins = read("real_hud_twins_1.jpg")
    assert twins[0] == (INJURED, 2) and twins[3] == (HOOKED, 1)
    t = Tracker()
    events = []
    for name in ("real_hud_claudettes.jpg", "real_hud_thalitas.jpg", "real_hud_twins_1.jpg", "real_hud_twins_2.jpg"):
        for _ in range(2):
            events += t.feed(0.0, read(name))
    assert not [e for e in events if e[0] in ("unhook", "down")]


def test_black_and_noise_are_never_a_symbol():
    rng = np.random.default_rng(7)
    for frame in (np.zeros((SIZE[1], SIZE[0], 3), np.uint8), np.full((SIZE[1], SIZE[0], 3), 255, np.uint8),
                  rng.integers(0, 256, (SIZE[1], SIZE[0], 3), dtype=np.uint8)):
        for state, stage in hookstate.read(frame, GRID, None):
            assert state in (None, HEALTHY) and stage in (None, 0)


# ------------------------------------------------------------------ 1.57.123: the Endgame Collapse bar
# the bar's part of the user's pictures (hookstate.endgame_box at 3440×1440): orange while it runs, grey while
# somebody is on the hook (user: "dann halb so schnell"), and three pictures of a round without it
ENDGAME = {"endgame_orange.png": "orange", "endgame_grey_dark.png": "grey", "endgame_grey_bright.png": "grey",
           "endgame_none_a.png": None, "endgame_none_b.png": None, "endgame_none_c.png": None}


@pytest.mark.parametrize("name", sorted(ENDGAME))
def test_the_endgame_bar_is_seen_orange_or_grey_and_never_without_it(name):
    box = hookstate.endgame_box(*SIZE)
    img = cv2.imread(os.path.join(HUD, name))
    assert img.shape[:2] == (box[3], box[2])
    assert hookstate.endgame(img, *SIZE, origin=box[:2]) == ENDGAME[name]


def test_the_endgame_needs_two_looks_and_stays():
    t = Tracker()
    assert not t.feed_endgame("orange") and t.endgame is None
    assert t.feed_endgame("orange") and t.endgame == "orange"
    assert not t.feed_endgame(None) and t.endgame == "orange"                         # no bar: nothing changes
    assert not t.feed_endgame("grey") and t.feed_endgame("grey") and t.endgame == "grey"
    black = np.zeros((SIZE[1], SIZE[0], 3), np.uint8)
    assert hookstate.endgame(black) is None and hookstate.endgame(black[:10, :10]) is None


# ------------------------------------------------------------------ the tracker
def _rows(row0, others=(HEALTHY, 0)):
    return [row0, others, others, others]


def test_a_change_counts_after_two_equal_looks_in_a_row():
    t = Tracker()
    assert t.feed(0.0, _rows((HEALTHY, 0))) == []
    assert ("state", 0) in t.feed(0.5, _rows((HEALTHY, 0))) and t.states[0] == HEALTHY
    assert t.feed(1.0, _rows((DOWNED, 0))) == [] and t.states[0] == HEALTHY          # one look: nothing yet
    assert t.feed(1.5, _rows((HEALTHY, 0))) == []                                     # … and it was a slip
    assert t.feed(2.0, _rows((DOWNED, 0))) == []                                      # counted anew
    assert t.feed(2.5, _rows((DOWNED, 0))) == [("state", 0), ("down", 0)]
    assert t.downs == 1 and t.feed(3.0, _rows((DOWNED, 0))) == []                     # told once


def test_healthy_to_injured_is_a_hit_and_injured_to_the_ground_a_down():
    """1.57.139 (user: "Gern" – hits as marks): healthy → injured is a "hit"; a hit on an injured survivor puts them on
    the ground – a "down", no second hit. Two equal looks as always; the first reading of a round is no hit."""
    t = Tracker()
    for i in range(2):
        t.feed(i, _rows((INJURED, 0)))
    assert t.states[0] == INJURED and t.hits == 0                                     # injured from the start
    t = Tracker()
    for i in range(2):
        t.feed(i, _rows((HEALTHY, 0)))
    assert t.feed(2, _rows((INJURED, 0))) == []                                       # one look: nothing yet
    assert t.feed(3, _rows((INJURED, 0))) == [("state", 0), ("hit", 0)]
    t.feed(4, _rows((DOWNED, 0)))
    assert t.feed(5, _rows((DOWNED, 0))) == [("state", 0), ("down", 0)]
    assert (t.hits, t.downs) == (1, 1)


def test_a_hidden_list_is_no_hit():
    """1.57.139: the list hidden reads as four healthy survivors – an injured one seen "healed" in such looks and
    injured again when the list is back is no hit. Healed while the list shows somebody else hurt: the next hit counts."""
    t = Tracker()
    for i in range(2):
        t.feed(i, _rows((INJURED, 0)))
    for i in range(2):
        t.feed(2 + i, [(HEALTHY, 0)] * 4)                                             # hidden
    assert t.states[0] == HEALTHY
    t.feed(4, _rows((INJURED, 0)))
    assert t.feed(5, _rows((INJURED, 0))) == [("state", 0)] and t.hits == 0
    t = Tracker()
    for i in range(2):
        t.feed(i, [(INJURED, 0), (INJURED, 0), (HEALTHY, 0), (HEALTHY, 0)])
    for i in range(2):
        t.feed(2 + i, [(HEALTHY, 0), (INJURED, 0), (HEALTHY, 0), (HEALTHY, 0)])     # row 0 healed, list visible
    t.feed(4, [(INJURED, 0), (INJURED, 0), (HEALTHY, 0), (HEALTHY, 0)])
    assert ("hit", 0) in t.feed(5, [(INJURED, 0), (INJURED, 0), (HEALTHY, 0), (HEALTHY, 0)]) and t.hits == 1


def test_off_the_hook_injured_is_no_hit():
    t = Tracker()
    for i in range(2):
        t.feed(i, _rows((HOOKED, 1)))
    t.feed(2, _rows((INJURED, 1)))
    assert t.feed(3, _rows((INJURED, 1))) == [("state", 0), ("unhook", 0)] and t.hits == 0


def test_an_unclear_look_neither_confirms_nor_clears():
    t = Tracker()
    for i in range(2):
        t.feed(i, _rows((INJURED, 0)))
    assert t.feed(2, _rows((DOWNED, 0))) == []
    assert t.feed(3, _rows((None, None))) == []                                       # does not confirm …
    assert t.feed(4, _rows((DOWNED, 0))) == [("state", 0), ("down", 0)]               # … and does not clear
    for i in range(10):
        assert t.feed(5 + i, [(None, None)] * 4) == []
    assert t.states[0] == DOWNED and t.stages()[0] == 0


def test_the_real_pictures_in_order_give_one_down_and_one_unhook():
    """Row 2 of the user's killer round: on the ground, carried, hooked, unhooked – each picture seen twice."""
    t = Tracker()
    events = []
    for name in ("killer_r1_0030.jpg", "killer_r1_0100.jpg", "killer_r1_0110.jpg", "killer_r1_0128.jpg",
                 "killer_r1_0175.jpg", "killer_r1_0225.jpg", "killer_r1_0234.jpg"):
        for _ in range(2):
            events += [(e, k, name) for e, k in t.feed(0.0, _read(name))]
    assert [(e, k) for e, k, _n in events if e in ("unhook", "down")] == [("down", 2), ("down", 0), ("unhook", 2)]
    assert [n for e, k, n in events if e == "unhook"] == ["killer_r1_0225.jpg"]       # a second after it happened
    assert t.stages() == (1, 0, 1, 0) and t.states == [HOOKED, HEALTHY, INJURED, HEALTHY]
    assert (t.unhooks, t.downs) == (1, 2)


def test_a_hidden_list_is_no_unhook():
    """DBD hides the whole list at times (the user's recording: twice within a second) – such a picture reads as
    four healthy survivors without a stroke. A portrait after the hook counts only with the hook's stroke."""
    t = Tracker()
    for i in range(2):
        t.feed(i, _rows((HOOKED, 1)))
    for i in range(6):
        assert t.feed(2 + i, _rows((HEALTHY, 0))) == []
        assert t.feed(2 + i, _rows((INJURED, None))) == []
    assert t.states[0] == HOOKED and t.unhooks == 0
    t.feed(9, _rows((INJURED, 1)))
    assert t.feed(10, _rows((INJURED, 1))) == [("state", 0), ("unhook", 0)]
    # the same for a survivor off the hook: the list hidden does not make an injured one healthy
    for i in range(4):
        assert t.feed(11 + i, _rows((HEALTHY, 0))) == []
    assert t.states[0] == INJURED


def test_off_the_hook_is_never_healthy():
    """DBD unhooks a survivor injured. A dim hook drawn small (the user's round, row 1: still on the hook) or a cage
    in the dark reads as a healthy portrait – never an unhook."""
    assert _read("killer_r1_0464.jpg")[1] == (HEALTHY, 1)                             # the misread
    t = Tracker()
    for i in range(2):
        t.feed(i, [(HEALTHY, 0), (HOOKED, 1), (HEALTHY, 0), (HEALTHY, 0)])
    for i in range(4):
        assert t.feed(2 + i, _read("killer_r1_0464.jpg")) == [] or t.states[1] == HOOKED
    assert t.states[1] == HOOKED and t.unhooks == 0


def test_a_cage_counts_as_the_hook_and_its_end_as_an_unhook():
    t = Tracker()
    events = []
    for name in ("survivor_cage_0762.jpg", "survivor_cage_0820.jpg", "survivor_cage_0888.jpg"):
        for _ in range(2):
            events += t.feed(0.0, _read(name))
    assert ("unhook", 2) in events and t.states[2] == INJURED and t.stages()[2] == 2


def test_dead_is_no_unhook_and_stays_and_a_stage_only_rises():
    t = Tracker()
    for i in range(2):
        t.feed(i, _rows((HOOKED, 2)))
    assert t.stages()[0] == 2
    assert t.feed(2, _rows((DEAD, 2))) == []
    assert t.feed(3, _rows((DEAD, 2))) == [("state", 0)] and t.unhooks == 0
    for i in range(4):
        assert t.feed(4 + i, _rows((HEALTHY, 2))) == []                               # gone is gone
    assert t.states[0] == DEAD
    for i in range(4):
        t.feed(8 + i, [(HEALTHY, 0), (HEALTHY, 1), (HEALTHY, 0), (HEALTHY, 0)])
    assert t.stages() == (2, 1, 0, 0)
    for i in range(4):
        t.feed(12 + i, [(HEALTHY, 0), (HEALTHY, 0), (HEALTHY, 0), (HEALTHY, 0)])
    assert t.stages() == (2, 1, 0, 0)                                                 # never back down


def test_a_down_is_told_only_from_a_survivor_on_the_feet():
    t = Tracker()
    for state in (CARRIED, DOWNED, CARRIED, HOOKED):                                  # dropped: no new down
        for i in range(2):
            ev = t.feed(i, _rows((state, 1 if state == HOOKED else 0)))
    assert t.downs == 0 and ev == [("state", 0), ("stage", 0)]
    fresh = Tracker()                                                                 # the first look of a round
    for i in range(3):
        fresh.feed(i, _rows((DOWNED, 0)))
    assert fresh.downs == 0 and fresh.states[0] == DOWNED


# ------------------------------------------------------------------ the worker's look
def _worker_stub(posts, **settings):
    import tempfile
    from fogscout import worker
    from fogscout.ticktime import LookTimes
    w = types.SimpleNamespace(settings=dict(settings), times=LookTimes(), post=lambda k, **d: posts.append((k, d)),
                              _report=lambda what, text: posts.append(("report", {"what": what, "text": text})),
                              _mask_screen=lambda img, *a: None, _hooks=None, hook_killer=True, hook_info="–",
                              _hook_stats={"looks": 0, "covered": 0, "ms": 0.0},
                              data_dir=tempfile.mkdtemp(prefix="fogscout-test-"))
    for name in ("_hook_round", "_hook_look", "_hook_final", "_hook_describe", "_save_hook_look", "_endgame_look"):
        setattr(w, name, types.MethodType(getattr(worker.DetectionWorker, name), w))
    return w


def _look(w, frame, t):
    grabbed = []

    def grab(box):
        grabbed.append(box)
        return None if frame is None else frame[box[1]:box[1] + box[3], box[0]:box[0] + box[2]].copy()
    w._hook_look(grab, SIZE[0], SIZE[1], (0, 0), lambda: False, t)
    return grabbed


def test_the_worker_looks_at_the_list_only_and_posts_a_confirmed_change():
    posts = []
    w = _worker_stub(posts)
    _look(w, _frame("killer_r1_0128.jpg"), 0.0)
    assert posts == []                                             # no round on display: no look
    w._hook_round((7, "auto"), same_round=False)
    boxes = []
    for i, name in enumerate(["killer_r1_0128.jpg"] * 2 + ["killer_r1_0225.jpg"] * 2):
        boxes += _look(w, _frame(name), i * 0.5)
    assert set(boxes) == {hookstate.box(GRID, *SIZE), hookstate.endgame_box(*SIZE)}   # the list and the bar
    x, y, bw, bh = boxes[0]
    assert bw * bh < 0.06 * SIZE[0] * SIZE[1]
    _look(w, None, 2.0)                                            # covered: no look, nothing changes
    hooks = [d for k, d in posts if k == "hooks"]
    assert [k for k, _d in posts if k == "report"] == []
    assert all(d["gen"] == 7 for d in hooks)
    assert hooks[0]["events"] == [] and hooks[0]["states"][2] == HOOKED and hooks[0]["stages"][2] == 1
    assert hooks[-1]["events"] == [("unhook", 2)] and hooks[-1]["states"][2] == INJURED
    assert len(hooks) == 2                                         # only when something was confirmed
    assert "5 Blicke (1 verdeckt)" in w.hook_info and "1× abgehängt" in w.hook_info
    kept = w._hooks[1]
    w._hook_round((8, "auto"), same_round=True)                    # the same round shown again keeps its tracker
    assert w._hooks == ((8, "auto"), kept)
    w._hook_final()
    assert w._hooks is None and "Runde vorbei" in w.hook_info
    # 1.57.134: the last confirmed states go to the app before the tracker does – counts and states only
    final = [d for k, d in posts if k == "hook_final"]
    assert final == [{"gen": 8, "states": kept.states, "stages": list(kept.stages()), "looks": 4,
                      "role": kept.role()}]                                # 1.57.143
    w._hook_final()                                                # nothing open: nothing posted again
    assert len([k for k, _d in posts if k == "hook_final"]) == 1
    w._hook_round((9, "auto"), same_round=False)
    w._hook_final()                                                # a round without a single seen look: nothing
    assert len([k for k, _d in posts if k == "hook_final"]) == 1
    w._hook_round((9, "auto"), same_round=False)
    assert w._hooks[1] is not kept and w._hooks[1].states == [None] * 4


def test_the_diagnosis_line_has_counters_only_and_debug_pictures_only_when_asked(tmp_path):
    from fogscout import ticktime
    assert ("hooks", "Survivor-Liste") in ticktime.LOOK_STEPS
    for save in (False, True):
        posts = []
        w = _worker_stub(posts, save_debug_images=save)
        w.data_dir = str(tmp_path / str(save))
        os.makedirs(w.data_dir)
        w._hook_round((1, "auto"), same_round=False)
        for i in range(2):
            _look(w, _frame("killer_r1_0128.jpg"), i * 0.5)
        folder = os.path.join(w.data_dir, "debug", "hud")
        assert (os.path.isdir(folder) and len(os.listdir(folder)) == 1) if save else not os.path.exists(folder)
        assert set(w.hook_info) <= set("0123456789 ()×,.·–?ØBlickeverdecktmsZuständeStufenabgehängtamBodenEndgamenoragryihealthyinjureddownedcarriedhookeddeadescaped"
                                     "RolleKS/→killersurvivor")                     # 1.57.143: the role votes


def test_a_broken_look_is_reported_and_does_not_end_the_detection():
    posts = []
    w = _worker_stub(posts)
    w._hook_round((1, "auto"), same_round=False)
    w._hook_look(lambda box: 1 / 0, SIZE[0], SIZE[1], (0, 0), lambda: False, 0.0)
    assert [d["what"] for k, d in posts if k == "report"] == ["Survivor-Liste"]


# ------------------------------------------------------------------ the row of hook stages
def test_the_hook_row_has_one_form_and_never_breathes():
    empty = timers.hook_row()
    assert empty.title == "HAKEN" and empty.value == "–" and empty.data == () and empty.kind == "hbars"
    assert timers.hook_row((None,) * 4).value == "–"
    row = timers.hook_row((1, 2, 0, None), (INJURED, HOOKED, HEALTHY, None))
    assert row.value == "1 2 0 –" and row.data == (1.0, 2.0, 0.0, 0.0) and row.hi == 2
    assert timers.hook_row((2, 2, 1, 5), (DEAD, ESCAPED, HEALTHY, HOOKED)).value == "x 2 1 2"
    assert timers.hook_sample().value == "1 2 0 x"
    o = dict(DEFAULTS["overlay"], hook_row=True)
    look = look_of(o, (201, 162, 39, 255))
    width = timers.card_width(o, 1440, 400)
    sizes = {charts.draw(timers.rows(o, None, 0.0) + [r], width, look).size
             for r in (empty, row, timers.hook_sample(), timers.hook_row((0, 0, 0, 0), (HEALTHY,) * 4))}
    assert len(sizes) == 1
    assert charts.draw(timers.rows(o, None, 0.0) + [row], width, look).size[1] > \
        charts.draw(timers.rows(o, None, 0.0), width, look).size[1]


def test_the_three_check_marks_are_off_by_default():
    o = DEFAULTS["overlay"]
    assert (o["hook_row"], o["timers_auto_unhook"], o["chase_stop_on_down"]) == (False, False, False)


# ------------------------------------------------------------------ the App
def test_the_mixin_alone_starts_stops_and_shows_what_the_check_marks_ask_for():
    """The same on every platform, without the whole App: TimersCard's methods on a stand-in."""
    import copy
    from fogscout.app_timers import TimersCard
    o = copy.deepcopy(DEFAULTS["overlay"])
    o.update(show_timers=True, show_duel=True, timer_slots=["unhook", "ds", "unhook", ""])
    ticks = []
    # 1.57.134: "hud_result" off – the result alone has its own test
    a = types.SimpleNamespace(settings={"overlay": o, "hud_result": False}, _timer_board=timers.TimerBoard(),
                              _chase=timers.Chase(),
                              _hook_seen=None, _hist={"role": "killer"}, _watch_gen=3,
                              worker=types.SimpleNamespace(), _tick_overlay=lambda reschedule=True: ticks.append(1),
                              _duel_page_tick=lambda: None)
    for name in ("_timers_on", "_chase_on", "_hooks_event", "_hooks_want", "_hook_role", "_hook_row", "_timers_rows",
                 "_chase_keep", "chase_toggle", "_game_note", "_game_changes"):                     # 1.57.135
        setattr(a, name, types.MethodType(getattr(TimersCard, name), a))
    event = {"gen": 3, "stages": [1, 2, 0, 2], "states": [INJURED, HOOKED, HEALTHY, DEAD],
             "events": [("unhook", 0), ("down", 2)]}
    a._hooks_want()
    assert a.worker.hook_wanted is False and a.worker.hook_killer is True       # no check mark: no look
    a.chase_toggle()
    a._hooks_event(event)
    now = time.time()
    assert a._timer_board.left(0, now) is None and a._chase.running() and ticks  # … and nothing happens
    assert [r.title for r in a._timers_rows(now, False)] == ["UNHOOK 1", "DS", "UNHOOK 2"]     # 1v1: own element
    o.update(timers_auto_unhook=True, chase_stop_on_down=True, hook_row=True)
    a._hooks_want()
    assert a.worker.hook_wanted is True
    a._chase.started -= 20.0
    a._hooks_event(event)
    now = time.time()
    assert [a._timer_board.left(i, now) is not None for i in range(4)] == [True, False, True, False]
    assert not a._chase.running() and a._hist["chases"] == [[0, pytest.approx(20.0, abs=0.5)]]
    rows = a._timers_rows(now, False)
    assert (rows[-1].title, rows[-1].value) == ("HAKEN", "1 2 0 x")
    a._watch_gen = 4                                                            # another map on display
    assert a._timers_rows(now, False)[-1].value == "–"
    a._watch_gen, a._hist = 3, None                                             # no round open
    assert "HAKEN" not in [r.title for r in a._timers_rows(now, False)]
    assert a._timers_rows(now, True)[-1].value == "1 2 0 x"                     # the preview's sample
    a._hist = {"role": "survivor"}
    a._hooks_want()
    assert a.worker.hook_killer is False and "HAKEN" not in [r.title for r in a._timers_rows(now, False)]
    a._hist = {}
    a._hooks_want()
    assert a.worker.hook_killer is None                                         # role not known
    o["show_timers"] = False
    a._hooks_want()
    assert a.worker.hook_wanted is True                                         # the 1v1 stops on a down still
    o["show_duel"] = False
    a._hooks_want()
    assert a.worker.hook_wanted is False


def _app(tmp_path, **overlay):
    from fogscout.app import App
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "sysinfo": "right", "overlay": dict(
        {"show_timers": True, "fade": False}, **overlay)}), encoding="utf-8")
    return App(str(tmp_path), simulate=str(tmp_path / "sim"))


def _hooks(app, events, gen=None, stages=(1, 0, 0, 0), states=(INJURED, HEALTHY, HEALTHY, HEALTHY)):
    from fogscout.worker import Event
    app._event(Event("hooks", {"gen": app._watch_gen if gen is None else gen, "stages": list(stages),
                               "states": list(states), "events": list(events)}))


@WHOLE_APP
def test_an_unhook_starts_the_unhook_timers_only_with_the_check_mark(tmp_path):
    app = _app(tmp_path, timers_auto_unhook=True, timer_slots=["unhook", "ds", "unhook", ""])
    try:
        app._hist = {"t": time.time() - 30, "map_id": "shattered-square", "role": "killer"}
        now = time.time()
        _hooks(app, [("unhook", 0)], gen=app._watch_gen + 5)                 # about another map: ignored
        assert app._timer_board.left(0, now) is None and app._hook_seen is None
        _hooks(app, [("down", 1)])                                           # a down starts no timer
        assert app._timer_board.left(0, now) is None
        _hooks(app, [("unhook", 0)])
        assert app._timer_board.left(0, time.time()) == pytest.approx(10, abs=1)
        assert app._timer_board.left(2, time.time()) == pytest.approx(10, abs=1)     # every slot set to it
        assert app._timer_board.left(1, time.time()) is None                 # Decisive Strike is the user's key
        app._timer_board.clear()
        app.settings["overlay"]["timers_auto_unhook"] = False
        _hooks(app, [("unhook", 0)])
        assert app._timer_board.left(0, time.time()) is None                 # no check mark: nothing starts
        app.settings["overlay"].update(timers_auto_unhook=True, show_timers=False)
        _hooks(app, [("unhook", 0)])
        assert app._timer_board.left(0, time.time()) is None                 # the element off: nothing either
    finally:
        app.quit()


@WHOLE_APP
def test_a_down_stops_the_running_chase_only_with_the_check_mark(tmp_path):
    app = _app(tmp_path, chase_on=True, chase_stop_on_down=True)
    try:
        app._hist = {"t": time.time() - 120, "map_id": "shattered-square", "role": "survivor"}
        _hooks(app, [("down", 0)])
        assert not app._chase.running() and "chases" not in app._hist       # none runs: a down starts none
        app._hotkey("chase_toggle")
        app._chase.started -= 21.0
        _hooks(app, [("unhook", 1)])
        assert app._chase.running()                                         # an unhook does not stop it
        _hooks(app, [("down", 0)], gen=app._watch_gen + 1)
        assert app._chase.running()                                         # about another map
        _hooks(app, [("down", 0)])
        assert not app._chase.running()
        assert app._hist["chases"] == [[0, pytest.approx(21.0, abs=0.5)]]   # counted like the hotkey's stop
        app.settings["overlay"]["chase_stop_on_down"] = False
        app._hotkey("chase_toggle")
        _hooks(app, [("down", 0)])
        assert app._chase.running()                                         # no check mark: it runs on
    finally:
        app.quit()


@WHOLE_APP
def test_the_app_asks_for_the_looks_only_while_a_check_mark_needs_them_and_shows_the_row_as_the_killer(tmp_path):
    from test_info_apart import _DrawWin
    app = _app(tmp_path)
    try:
        app.info_win, app.hud = _DrawWin("INFOS"), _DrawWin("SYSTEM")
        app.today_win, app.media_win, app.timers_win = _DrawWin("HEUTE"), _DrawWin("MUSIK"), _DrawWin("TIMER")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app._forced = True
        app.show_map("shattered-square", 1, "auto")
        app._hist = {"t": time.time() - 30, "map_id": "shattered-square", "role": "killer"}
        o = app.settings["overlay"]
        app.settings.set("hud_result", False)                              # 1.57.134: on by default (slow looks)
        app._place_overlay()
        assert app.worker.hook_wanted is False                             # nothing asked for: no look at the list
        before = app.timers_win.size
        o["chase_stop_on_down"] = True
        app._place_overlay()
        assert app.worker.hook_wanted is False                             # … the chase clock is off
        o["hook_row"] = True
        app._place_overlay()
        assert app.worker.hook_wanted is True and app.worker.hook_killer is True
        titles = [r.title for r in app._timers_rows(time.time(), False)]
        assert titles[-1] == "HAKEN" and app._timers_rows(time.time(), False)[-1].value == "–"
        grown = app.timers_win.size
        assert grown[0] == before[0] and grown[1] > before[1]
        _hooks(app, [], stages=(1, 2, 0, 2), states=(INJURED, HOOKED, HEALTHY, DEAD))
        app._place_overlay()
        assert app._timers_rows(time.time(), False)[-1].value == "1 2 0 x"
        assert app.timers_win.size == grown                                # the card never breathes
        app.show_map("shattered-square", 1, "manual")                      # 1.57.174: corrected in the round: they stay
        assert app._timers_rows(time.time(), False)[-1].value == "1 2 0 x"
        app._hist_open("shattered-square", 1, "auto")                      # a new round (as "detected" does it): …
        app.show_map("shattered-square", 1, "auto", keep_timer=True)       # … the old stages are gone
        assert app._timers_rows(time.time(), False)[-1].value == "–"
        app._hist["role"] = "survivor"
        app._place_overlay()
        assert "HAKEN" not in [r.title for r in app._timers_rows(time.time(), False)]
        assert app.worker.hook_killer is False and app.timers_win.size == before
        app._el_show_switch("timers", False)
        app._place_overlay()
        assert app.worker.hook_wanted is False                             # the element off: no look
    finally:
        app.quit()


def test_the_result_alone_asks_for_a_slow_look_and_the_round_keeps_the_end_of_the_list():
    """1.57.134: with only "hud_result" the worker looks every HOOK_RESULT_INTERVAL; with a timer's check mark at
    full rate; the app keeps the last states of "hook_final" with the open round (counts, row 0's state)."""
    from fogscout import app_stats, app_timers, history, worker
    assert worker.HOOK_RESULT_INTERVAL > worker.HOOK_INTERVAL
    assert history.HUD_STATES == hookstate.STATES
    w = types.SimpleNamespace(hook_wanted=False, hook_slow=False, hook_killer=None)
    for settings, timing, wanted, slow, hist in (({"overlay": {}}, False, True, True, None),
                                                 ({"overlay": {}, "hud_result": False}, False, False, False, None),
                                                 ({"overlay": {"hook_row": True}}, True, True, False, None),
                                                 # 1.57.138: a round being recorded reads at full rate
                                                 ({"overlay": {}, "rec_on": True}, False, True, False, {"t": 1.0}),
                                                 ({"overlay": {}, "rec_on": True}, False, True, True, None)):
        app = types.SimpleNamespace(settings=settings, worker=w, _timers_on=lambda t=timing: t, _hist=hist,
                                    _chase_on=lambda: False, _hook_role=lambda: "killer")
        app_timers.TimersCard._hooks_want(app)
        assert (w.hook_wanted, w.hook_slow, w.hook_killer) == (wanted, slow, True), settings
    app = types.SimpleNamespace(_hist={"t": 1.0}, settings={})
    app_stats.StatsTab._hud_event(app, {"states": ["escaped", DEAD, "bogus", HOOKED], "looks": 40})
    assert app._hist["hud"] == {"dead": 1, "escaped": 1, "own": "escaped", "looks": 40,
                                "rows": ["escaped", DEAD, None, HOOKED]}                  # 1.57.147: every row's end
    closed = types.SimpleNamespace(_hist=None)
    app_stats.StatsTab._hud_event(closed, {"states": [DEAD] * 4, "looks": 3})     # no round open: nothing kept
    assert closed._hist is None
    off = types.SimpleNamespace(_hist={"t": 1.0}, settings={"hud_result": False})          # FSC-0097: read for the hooks
    app_stats.StatsTab._hud_event(off, {"states": [DEAD] * 4, "looks": 40})                # only: no result is kept
    assert "hud" not in off._hist


def test_oneself_on_the_ground_with_the_timers_needle_above_reads_downed():
    """1.57.141 (video test of own recordings, Eyrie of Crows as a survivor, t 224–233 s – the name blacked out):
    oneself on the ground with a white needle at 12 o'clock above the figure, a piece of its own – the box reached
    up to it and the row read "not clear" for 11 s, so no down was counted in the whole round. The needle is left
    out for "on the ground" only."""
    from fogscout import hookstate
    cut = cv2.imread(os.path.join(HUD, "survivor_needle_downed.png"))
    assert hookstate.read_row(cut) == (DOWNED, 0)
    t = Tracker()
    t.feed(0.0, [(INJURED, 0)] * 4)
    t.feed(0.5, [(INJURED, 0)] * 4)
    t.feed(1.0, [hookstate.read_row(cut)] + [(INJURED, 0)] * 3)
    assert t.feed(1.5, [hookstate.read_row(cut)] + [(INJURED, 0)] * 3) == [("state", 0), ("down", 0)] and t.downs == 1


# ------------------------------------------------------------------ 1.57.143: whose list it is
def test_where_the_strokes_sit_tells_the_role_and_never_the_wrong_one():
    """1.57.143 (user: Dead Dawg played as survivor was filed as killer): the first stroke 80 px right of the portrait
    as the killer sees the list, 132 px as a survivor. On every real picture a row tells its role or nothing."""
    told = {"killer": 0, "survivor": 0}
    for name in sorted(REAL):
        img = cv2.imread(os.path.join(HUD, name))
        hints = []
        rows = hookstate.read(img, GRID, None, size=SIZE, origin=ORIGIN, hints=hints)
        assert len(hints) == len(rows) == hookstate.ROWS
        want = "killer" if name.startswith("killer") else "survivor"
        for (_state, stage), hint in zip(rows, hints):
            assert hint in (want, None), name
            assert hint is None or stage                            # only a row with strokes tells
            told[want] += hint == want
    assert told["killer"] >= 3 and told["survivor"] >= 3
    assert hookstate.role_of(80.0) == "killer" and hookstate.role_of(132.0) == "survivor"
    assert hookstate.role_of(112.0) is None and hookstate.role_of(None) is None
    assert hookstate.role_of(float("nan")) is None and hookstate.role_of(200.0) is None


def test_the_round_takes_a_role_only_with_enough_reads_and_a_clear_majority():
    t = Tracker()
    assert t.role() is None
    t.feed_role(["survivor", None, "survivor", None])
    assert t.role() is None                                         # too few reads
    for _n in range(2):
        t.feed_role(["survivor", "survivor", None, None])
    assert t.role() == "survivor" and t.role_votes == {"killer": 0, "survivor": 6}
    t.feed_role(["killer", "x", None])                              # one stray read: still survivor (6 of 7 < 0.9)
    assert t.role_votes["killer"] == 1 and t.role() is None
    for _n in range(6):
        t.feed_role(["survivor"] * 4)
    assert t.role() == "survivor"


# ------------------------------------------------------------------ FSC-0097: a screen without the list
HIDDEN = [(HEALTHY, 0)] * 4                         # what a picture without the list reads as


def _downed(t=None):
    t = t or Tracker()
    for i in range(2):
        t.feed(i, [(DOWNED, 0), (INJURED, 0), (HEALTHY, 0), (DEAD, 2)])
    t.list_shown(True)
    assert t.states == [DOWNED, INJURED, HEALTHY, DEAD]
    return t


def test_a_screen_without_the_list_changes_no_state():
    """The result screen stands seconds before the round's end is told: two looks at it turned "on the ground" without
    a hook stroke into healthy – also when both fell before the round-end look that saw the screen."""
    t = _downed()
    since = list(t.state_at)
    for i in range(2):                              # the screen changed right after the look at the trial
        t.feed(2 + i, HIDDEN)
    assert t.states[:2] == [HEALTHY, HEALTHY]
    t.list_shown(False)
    assert t.states == [DOWNED, INJURED, HEALTHY, DEAD] and t.state_at == since
    for i in range(6):
        assert t.feed(4 + i, HIDDEN) == []
        assert t.feed(4 + i, _rows((INJURED, 0))) == []              # red smoke of that screen is no scratch
        t.list_shown(False)
    assert t.states == [DOWNED, INJURED, HEALTHY, DEAD]
    # a menu shut again: one look before it and one after it are no two in a row, and still on the ground is no new down
    t = _downed()
    t.feed(2, HIDDEN)
    t.list_shown(False)
    t.list_shown(True)
    assert t.feed(3, HIDDEN) == [] and t.states[0] == DOWNED
    downs = t.downs
    for i in range(3):
        t.feed(4 + i, _rows((DOWNED, 0)))
    assert t.states[0] == DOWNED and t.downs == downs


def test_healing_in_the_trial_still_counts_before_and_after_such_a_screen():
    t = _downed()
    for i in range(2):
        t.feed(2 + i, HIDDEN[:3] + [(DEAD, 2)])
    assert t.states == [HEALTHY, HEALTHY, HEALTHY, DEAD]              # at once, as before
    t.list_shown(True)                                                # the trial was still seen after it: it stays
    t.list_shown(False)
    assert t.states == [HEALTHY, HEALTHY, HEALTHY, DEAD]
    t = _downed()
    t.list_shown(False)                                               # a menu, shut again
    t.list_shown(True)
    for i in range(2):
        t.feed(4 + i, _rows((INJURED, 0)))
    assert t.states[0] == INJURED
    for i in range(2):
        t.feed(6 + i, _rows((HEALTHY, 0)))
    assert t.states[0] == HEALTHY


@pytest.mark.parametrize("last", [ESCAPED, DEAD])
def test_a_late_escape_or_death_is_not_lost(last):
    """The symbols count as ever: only a portrait says nothing on such a screen."""
    t = _downed()
    t.feed(2, _rows((last, 0)))
    t.list_shown(False)
    t.feed(3, _rows((last, 0)))
    assert t.states[0] == last


@pytest.mark.parametrize("wide", [True, False])
def test_the_result_screen_leaves_the_last_states_in_the_real_loop(tmp_path, monkeypatch, wide):
    """The real worker loop with a fake screen, 21:9 (the result screen fills the side bars) and 16:9 (no bars: only
    its heading tells): oneself on the ground, then the result screen, then CONTINUE."""
    pytest.importorskip("onnxruntime")
    import queue
    from fogscout import config, detector, worker
    from fogscout.catalog import Catalog
    trial = _frame("survivor_r3_1000.jpg")
    heading = cv2.imread(os.path.join(DATA, "end", "result_heading_escaped.webp"))
    result = np.full_like(trial, 14)                                  # dark, but no black bars
    left = 0 if wide else 440
    result[60:60 + heading.shape[0], left:left + heading.shape[1]] = heading
    if not wide:
        trial, result = trial[:, 440:3000].copy(), result[:, 440:3000].copy()
    h, w = trial.shape[:2]
    assert bool(detector.fills_bars(result)) is wide and not detector.fills_bars(trial)
    assert detector.result_heading(result) and not detector.result_heading(trial)
    assert [s for s, _n in hookstate.read(result, loadouts.list_grid(w, h))] == [HEALTHY] * 4
    screen = {"frame": trial, "over": False}

    class Grabber:
        def grab(self, x, y, width, height):
            return screen["frame"][y:y + height, x:x + width].copy()

        def primary_monitor(self):
            return 0, 0, w, h

        def close(self):
            pass

    observe = detector.OutOfMatchWatcher.observe

    def observed(self, frame, ignore=None):
        ob = observe(self, frame, ignore)
        if screen["over"]:
            ob.reason, ob.sure, ob.alone = "Ergebnisbildschirm", True, False
        return ob
    game = types.SimpleNamespace(hwnd=1, left=0, top=0, width=w, height=h, minimized=False)
    monkeypatch.setattr(worker, "ScreenGrabber", Grabber)
    monkeypatch.setattr(worker, "find_game_window", lambda *a, **k: game)
    monkeypatch.setattr(worker, "foreground_root", lambda: 1)
    monkeypatch.setattr(worker, "cursor_state", lambda: (False, 0, 0))
    monkeypatch.setattr(detector.OutOfMatchWatcher, "observe", observed)
    settings = config.Settings(str(tmp_path / "settings.json"))
    settings.data["score_track"] = False
    events = queue.Queue()
    wk = worker.DetectionWorker(ROOT, settings, Catalog(ROOT, ["en"]), events, data_dir=str(tmp_path))
    wk.watch_gen, wk.map_on_screen, wk.hook_wanted = (1, "auto"), True, True

    def wait(kind, test=lambda d: True, seconds=60):
        deadline = time.time() + seconds                              # generous: shared CI runners
        while time.time() < deadline:
            try:
                ev = events.get(timeout=0.1)
            except queue.Empty:
                continue
            if ev.kind == kind and test(ev.data):
                return ev.data
        raise AssertionError(kind)

    wk.start()
    try:
        before = wait("hooks", lambda d: d["states"] == [DOWNED, HEALTHY, INJURED, DEAD])
        screen["frame"] = result
        time.sleep(4.0)                                               # it stands 4-5 s before CONTINUE
        screen["over"] = True
        final = wait("hook_final")
        assert wait("match_end")["end"] == "escaped"                  # FSC-0097: the word below the heading
    finally:
        wk.stop()
        wk.join(timeout=10)
    assert final["states"] == before["states"]
