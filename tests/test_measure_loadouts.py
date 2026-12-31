"""tools/measure_loadouts.py (FSC-0009): the element "Loadouts" measured on own recordings.

The pass runs the program's own loop in its live path with the recording in the place of the screen. Shown here on
the repository's loadout test pictures and on artificial ones (a drawn "QUIT", invented names): the pass places the
survivors as the program's loop does on a real screen, replaces nothing but what the loop reads from the system,
its wrapped classes only pass calls on, no name read from a picture reaches a result, the summary or the console,
and a run goes on where it stopped and never writes beside the recordings. Nothing in here comes from a recording."""
import ast
import json
import os
import subprocess
import sys

import cv2
import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import measure_logic as logic  # noqa: E402
import measure_loadouts as tool  # noqa: E402
import measure_recordings as base  # noqa: E402

DATA = os.path.join(ROOT, "tests", "data", "loadouts")
FONTS = os.path.join(ROOT, "fogscout", "fonts")
W, H, RATE = 3440, 1440, 5
# invented player names: the menu row they stand in → the row of DBD's list the program gives that survivor in
# tests/test_loadouts.py::test_the_whole_way_with_the_real_loop (rows 608, 726, 844, 962 px = list rows 0–3)
NAMES = {1: "Zorblax Quenby", 2: "Mirelda Voskuhn", 3: "Thaddeus Brombeck"}
LIST_ROW = {1: 2, 2: 3, 3: 1}


# ------------------------------------------------------------------ pictures: the repository's own, and drawn ones
def crop_frame(name, menu):
    """The worker's debug crops back in a 3440×1440 picture (as tests/test_loadouts.py does it)."""
    crop = cv2.imread(os.path.join(DATA, name))
    frame = np.zeros((H, W, 3), np.uint8)
    x = 440 + 512 if menu else 440
    frame[:, x:x + crop.shape[1]] = crop
    return frame


def drawn(frame, texts):
    """``frame`` with each of ``texts`` ((x, y, text, size, bold) – left end and baseline) drawn in light grey."""
    im = Image.fromarray(frame[..., ::-1].copy())
    d = ImageDraw.Draw(im)
    for x, y, text, size, bold in texts:
        font = ImageFont.truetype(os.path.join(FONTS, "Inter-Bold.otf" if bold else "Inter-Medium.otf"), int(size))
        d.text((int(x), int(y)), text, font=font, fill=(232, 232, 232), anchor="ls")
    return np.asarray(im)[..., ::-1].copy()


def quit_word():
    """The pause menu's "QUIT" where DBD draws it: bottom right of the 16:9 picture."""
    return 440 + int(0.90 * 2560), int(0.925 * H), "QUIT", 34, True


def menu_places(frame):
    """((x of the first perk, y) of each row, perk pitch) of a menu picture, as the program's reader lays them."""
    from fogscout import loadouts
    seen = []

    class Places(loadouts.Reader):
        @staticmethod
        def _lines(frame, rows, pitch, text, every=False):
            seen.append(([tuple(float(v) for v in r.line[1:].split(",")) for r in rows], pitch))
            return loadouts.Reader._lines(frame, rows, pitch, text, every)

    assert Places().read(frame) is not None
    return seen[-1]


def pictures(names=None):
    """(the menu with "QUIT", the two HUD pictures) of the user's real match in the repository – with ``names``
    ({menu row: name}) written into the rows' lines of the menu and below the portraits of their rows of the list."""
    from fogscout import loadouts
    menu = crop_frame("real_menu_crop.webp", True)
    huds = [crop_frame(n, False) for n in ("real_hud_crop_1.jpg", "real_hud_crop_2.jpg")]
    words = [quit_word()]
    if names:
        places, pitch = menu_places(menu)
        gx, gy, step, side = loadouts.list_grid(W, H)
        below = []
        for row, name in names.items():
            x0, y0, _x1, y1 = loadouts.menu_name_box(*places[row], pitch)
            words.append((x0 + 0.9 * pitch, y1 - 0.14 * pitch, f"DWIGHT FAIRFIELD   {name}   41 ms", 0.34 * pitch, True))
            bx0, _by0, _bx1, by1 = loadouts.hud_name_box((gx, gy + LIST_ROW[row] * step, side), W, H)
            below.append((bx0 + 4, by1 - 6, name, 0.30 * side * H, True))
        huds = [drawn(hud, below) for hud in huds]
    return drawn(menu, words), huds


def video_frames(menu, huds, before=3, menu_s=5, after=14):
    """The round as frames at RATE a second: the trial, the pause menu open, the trial again (the HUD changes a
    little from second to second, as in the real-loop test)."""
    return ([huds[0]] * (before * RATE) + [menu] * (menu_s * RATE)
            + [huds[(i // RATE) % len(huds)] for i in range(after * RATE)])


class Stream:
    """Raw frames as ffmpeg's pipe gives them."""

    def __init__(self, frames):
        self.frames, self.data = iter(frames), b""

    def readinto(self, view):
        if not self.data:
            frame = next(self.frames, None)
            if frame is None:
                return 0
            self.data = frame.tobytes()
        n = min(len(view), len(self.data))
        view[:n] = self.data[:n]
        self.data = self.data[n:]
        return n


def replayed(frames, folder, pictures_to=None):
    replay = tool.LoadoutReplay(ROOT, str(folder / "work"), assume_at=0.0, pictures=pictures_to)
    replay.run(lambda clock, on_end: base.VideoSource(Stream(frames), W, H, RATE, clock, on_end))
    return replay, replay.result()


def never(what):
    def refuse(*_a, **_k):
        raise AssertionError(f"a replay asked {what}")
    return refuse


class Refused:
    """In the place of a system library: whatever is asked of it fails."""

    def __init__(self, what):
        self._what = what

    def __getattr__(self, name):
        raise AssertionError(f"a replay asked {self._what}.{name}")


@pytest.fixture(scope="module")
def played(tmp_path_factory):
    """The real match's pictures through the pass – with everything that would ask Windows, the screen or the
    network made to fail."""
    pytest.importorskip("onnxruntime")
    import socket
    from fogscout import capture, wincapture, worker
    assert worker.find_game_window is capture.find_game_window       # the loop holds the real ones: loaded before
    folder = tmp_path_factory.mktemp("loadouts")                     # anything below is replaced
    menu, huds = pictures()
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("DBDMS_DATA_DIR", str(folder / "data"))
        for name in ("user32", "dwmapi"):            # what capture's functions ask Windows with (not there on Linux)
            if hasattr(capture, name):
                mp.setattr(capture, name, Refused(name))
        mp.setattr(capture.ScreenGrabber, "__init__", never("for the screen"))
        mp.setattr(wincapture.WindowCapture, "__init__", never("for a window capture"))
        for name in ("socket", "create_connection", "getaddrinfo"):
            mp.setattr(socket, name, never("for the network"))
        replay, result = replayed(video_frames(menu, huds), folder, str(folder / "pictures"))
    return replay, result, folder


# ------------------------------------------------------------------ the pass = the program's own loop, live path
def test_the_pass_places_the_survivors_as_the_programs_own_loop_does_on_a_real_screen(played):
    """The same pictures as tests/test_loadouts.py::test_the_whole_way_with_the_real_loop, which drives the loop
    with a fake screen and a visible pointer: the pass – the same loop, the recording as the screen, the menu known
    by its "QUIT" – ends with every survivor on the same row. The two are held together by this one expectation."""
    replay, result, _folder = played
    rows = {r.perks[0]: round(r.hud[1] * H) for r in replay.watch.votes.board().rows}
    assert rows == {"Fixated": 608, "Déjà Vu": 726, "Adrenaline": 844, "Prove Thyself": 962}
    assert not replay.worker.simulate and replay.worker.loadouts_wanted         # the live path, the element on
    assert not replay.settings.get("window_capture")
    assert result["tick_error_count"] == 0 and not [e for e in result["events"] if e["kind"] in ("warn", "error")]
    (round_,) = result["rounds"]
    assert round_["all_placed"] and round_["menu"]["looks"] >= 2 and round_["hud"]["looks"] >= 2
    people = round_["people"]
    assert [p["own"] for p in people] == [True, False, False, False]
    assert sorted(p["row"] for p in people) == [0, 1, 2, 3] and all(p["off"] == 0.0 for p in people)
    assert people[0]["step"] == "own" and {p["step"] for p in people[1:]} <= {"list", "elimination", "last"}
    # the menu was open only while the program read QUIT (and MENU_QUIT_HOLD_S after), the HUD looked at after it
    (span,) = result["menu"]["spans"]
    assert 3.0 <= span[0] <= 4.0 and 8.0 <= span[1] <= 10.0
    assert round_["hud"]["first"] >= span[1] and round_["placed_at"] >= round_["hud"]["first"]
    assert tool.judge(result)["state"] == "read" and tool.judge(result)["all_placed"]


def test_a_menu_nothing_is_read_from_is_told_with_the_workers_own_words_and_a_picture(tmp_path):
    """AC-04: the program reads "QUIT", takes the picture for the pause menu and reads no board from it (here: a
    black picture with the word) – the recording counts as "menu open, nothing read", with the worker's own count
    of what its looks found and one picture of the look for a person to see why."""
    pytest.importorskip("onnxruntime")
    hud = crop_frame("real_hud_crop_1.jpg", False)
    empty = drawn(np.zeros((H, W, 3), np.uint8), [quit_word()])
    _replay, result = replayed(video_frames(empty, [hud], before=3, menu_s=3, after=3), tmp_path, str(tmp_path / "pic"))
    assert result["rounds"] == [] and result["menu"]["looks"] >= 2 and result["menu"]["read"] == 0
    assert result["tally"] and "gelesen" not in result["tally"] and sum(result["tally"].values()) == result["menu"]["looks"]
    j = tool.judge(result)
    assert j["state"] == "menu_unread" and j["tally"] == result["tally"]
    assert [n.startswith("menu-unread-") for n in result["pictures"]] == [True]      # the first look of that time
    assert os.listdir(tmp_path / "pic") == result["pictures"]
    small = cv2.imread(str(tmp_path / "pic" / result["pictures"][0]))
    assert small.shape[:2] == (H // 2, W // 2)
    line = tool.row_line(dict(j, when="01.01.2026 00:00:00", size="3440×1440", own_twin=False))
    assert "Menü offen, aber kein Board gelesen (" in line and "1 Bilder" in line


def test_the_rules_find_nothing_in_a_round_that_went_right(played):
    j = tool.judge(played[1])
    assert (j["same_row"], j["changed"], j["twin_by_portrait"], j["menu_mixed"], j["shown_other"]) == (0, 0, 0, 0, 0)
    assert j["people"] == j["placed"] == 4 and j["open"] == 0
    # the real match has the own Dwight and another one: the program holds their portraits for alike, and the own
    # one is never one of two "twins" (its row is the top one)
    assert played[1]["rounds"][0]["alike"] == [[1, 3]] and played[1]["rounds"][0]["twins"] == []


def test_alike_survivors_get_their_rows_by_their_names_as_in_the_program(tmp_path):
    """The repository's custom game with two Claudette bots beside the own Claudette (tests/test_loadouts.py:
    test_alike_survivors_get_their_rows_by_their_names calls the reader, the votes and the OCR by hand): through
    the pass the loop reads the names itself and ends on the same rows – and the pass writes down that the two were
    held for alike and got their rows by their names. The bots' names (DBD's own) are in no line of the result."""
    pytest.importorskip("onnxruntime")
    from fogscout import loadouts
    menu = drawn(crop_frame("real_menu_claudettes.webp", True), [quit_word()])
    replay, result = replayed(video_frames(menu, [crop_frame("real_hud_claudettes.jpg", False)]), tmp_path)
    _gx, gy, step, _side = loadouts.list_grid(W, H)
    at = {r.perks[0]: round((r.hud[1] - gy) / step) if r.hud else None for r in replay.watch.votes.board().rows}
    assert at == {"Empathy": 0, "Déjà Vu": 2, "Kindred": 1}
    (round_,) = result["rounds"]
    people = round_["people"]
    assert [p["step"] for p in people] == ["own", "names", "names"] and [p["row"] for p in people] == [0, 2, 1]
    assert [p["twin"] for p in people] == [False, True, True] and round_["twins"] == [2, 3]
    assert [2, 3] in round_["alike"] and round_["hud"]["names_read"] >= 2
    j = tool.judge(result)
    assert (j["twin_by_portrait"], j["same_row"], j["changed"], j["menu_mixed"], j["shown_other"]) == (0, 0, 0, 0, 0)
    assert j["by_name"] == 2 and j["all_placed"]
    text = json.dumps(result, ensure_ascii=False).lower()
    assert "morel" not in text and "claudette" not in text and "bot" not in text


def test_the_same_frames_give_the_same_result_twice(played, tmp_path):
    menu, huds = pictures()
    _replay, again = replayed(video_frames(menu, huds), tmp_path)
    assert again == dict(played[1], pictures=[], rounds=[dict(r, pictures=[]) for r in played[1]["rounds"]])


def test_a_replay_asks_nothing_of_windows_the_screen_or_the_network(played):
    """The fixture let whatever ``capture`` asks Windows with, the screen grabber, the window capture and the
    network fail – the replay ran through without a look that raised."""
    assert played[1]["tick_error_count"] == 0 and played[1]["watched"]


def worker_takes_from_capture():
    with open(os.path.join(ROOT, "fogscout", "worker.py"), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    return {a.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module == "capture"
            for a in node.names}


def test_the_stand_ins_are_everything_the_loop_reads_from_the_system(tmp_path):
    """What ``fogscout.worker`` takes from ``capture`` is all it can ask Windows with. Each of those names is
    replaced for a replay or listed here as harmless; a new one fails this test until someone has decided."""
    harmless = {"IS_WIN",              # a constant
                "ImageSource",         # the path of --simulate: not taken (the worker is built without it)
                "overlaps"}            # geometry of two boxes
    replay = tool.LoadoutReplay(ROOT, str(tmp_path))
    source = base.VideoSource(Stream([]), W, H, RATE, replay.clock)
    stand_ins = replay.stand_ins(source)
    replaced = set(stand_ins) - {"time", "loadouts", "BannerReader", "OutOfMatchWatcher", "MatchEndTracker"}
    assert replaced == {"ScreenGrabber", "find_game_window", "foreground_root", "cursor_state", "windows_above"}
    assert worker_takes_from_capture() == replaced | harmless
    # … and they say what a recording can say: DBD's window is the video, in front; the pointer is not known
    window = stand_ins["find_game_window"](None)
    assert (window.left, window.top, window.width, window.height, window.minimized) == (0, 0, W, H, False)
    assert stand_ins["foreground_root"]() == window.hwnd and stand_ins["cursor_state"]() is None
    assert stand_ins["windows_above"](window.hwnd) == []
    assert stand_ins["ScreenGrabber"]().primary_monitor() == (0, 0, W, H)


def test_the_wrapped_classes_only_pass_calls_on(tmp_path):
    """Reader, votes and HUD finder of a replay are the program's classes: the methods they add call the program's
    and write the answer down – and fed the same pictures they answer what the program's own classes answer."""
    pytest.importorskip("onnxruntime")
    from fogscout import loadouts
    replay = tool.LoadoutReplay(ROOT, str(tmp_path))
    spies = replay.loadout_spies()
    own = {"Reader": (loadouts.Reader, {"read", "_lines"}),
           "Votes": (loadouts.Votes, {"__init__", "_who", "note", "place", "place_on_list", "_eliminate",
                                      "place_by_names", "place_last", "reset"}),
           "HudFinder": (loadouts.HudFinder, {"find"})}
    assert spies.keys() == own.keys()
    for name, cls in spies.items():
        parent, methods = own[name]
        assert cls.__bases__ == (parent,)
        assert {k for k in vars(cls) if k not in ("__module__", "__qualname__", "__doc__", "__firstlineno__",
                                                  "__static_attributes__", "__classcell__")} == methods
    menu = crop_frame("real_menu_twins.webp", True)
    huds = [crop_frame(n, False) for n in ("real_hud_twins_1.jpg", "real_hud_twins_2.jpg")]
    grid = loadouts.list_grid(W, H)

    def way(reader, votes, finder):
        votes.note(reader.read(menu))
        out = []
        for hud in huds * 2:
            found = finder().find(hud, votes.faces(), votes.side, votes.scales(H))
            out.append((found, votes.place(found, grid), votes.name_rows(grid), votes.missing()))
        return out, votes.board().key(), sorted(votes.twins())

    assert way(spies["Reader"](), spies["Votes"](), spies["HudFinder"]) \
        == way(loadouts.Reader(), loadouts.Votes(), loadouts.HudFinder)


def test_what_a_replay_replaces_is_put_back(played):
    import time
    from fogscout import capture, loadouts, worker
    assert worker.time is time and worker.loadouts is loadouts
    for name in ("ScreenGrabber", "find_game_window", "foreground_root", "cursor_state", "windows_above", "ImageSource"):
        assert getattr(worker, name) is getattr(capture, name)
    # the program's module itself was never touched: the worker saw a stand-in for it
    assert loadouts.Reader.__module__ == loadouts.Votes.__module__ == loadouts.HudFinder.__module__ == "fogscout.loadouts"
    assert type(played[0].watch.votes).__bases__ == (loadouts.Votes,)


PROGRAM = ("loadouts", "worker", "capture", "paths", "detector", "matchend", "matchstart", "lobby", "roundtimer")


def test_the_tool_takes_from_the_program_only_what_is_listed_here():
    """What the pass names of the program's modules: the loop, the three classes it wraps, the window it stands
    in for, and what it needs to say where a place lies and whether the program holds two portraits or a name and
    a line for the same – no building block it could read a menu or find a portrait with by itself."""
    with open(os.path.join(ROOT, "tools", "measure_loadouts.py"), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    used = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in PROGRAM:
            used.add((node.value.id, node.attr))
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[-1] in PROGRAM:
            used |= {((node.module or "").split(".")[-1], a.name) for a in node.names}
    assert used == {("worker", "DetectionWorker"), ("capture", "GameWindow"), ("paths", "ENV"),
                    ("loadouts", "Reader"), ("loadouts", "Votes"), ("loadouts", "HudFinder"),
                    ("loadouts", "HUD_SCALES"),                                  # a default argument passed on
                    ("loadouts", "Board"), ("loadouts", "Row"),                  # name_fits: a board of one survivor
                    ("loadouts", "list_grid"),                                   # where the list's rows lie
                    ("loadouts", "hud_alike"), ("loadouts", "HUD_TWIN"),         # which portraits the program holds for alike
                    ("loadouts", "same_face"),                                   # … and a menu row's for a survivor's
                    ("loadouts", "name_box"), ("loadouts", "hud_name_box")}      # the name below a portrait


def test_the_tool_has_no_constant_named_like_one_of_the_program():
    import importlib
    own = {n for n in vars(tool) if n.isupper()}
    theirs = set()
    for name in PROGRAM:
        mod = importlib.import_module("fogscout." + name)
        theirs |= {n for n in vars(mod) if n.isupper()}
        theirs |= {n for cls in vars(mod).values() if isinstance(cls, type) and cls.__module__ == mod.__name__
                   for n in vars(cls) if n.isupper()}
    assert own and theirs and not (own - {"ROOT"}) & theirs


# ------------------------------------------------------------------ the recording in the place of the screen
def test_a_grab_is_a_copy_of_that_part_of_the_frame_on_screen():
    frames = [np.full((40, 60, 3), 10 * (i + 1), np.uint8) for i in range(3)]
    frames[1][5:9, 7:12] = 200
    clock = base.Clock()
    ended = []
    source = base.VideoSource(Stream(frames), 60, 40, RATE, clock, lambda: ended.append(True))
    screen = tool.Screen(source)
    assert screen.primary_monitor() == (0, 0, 60, 40)
    clock.sleep(1 / RATE)
    part = screen.grab(7, 5, 5, 4)
    assert part.shape == (4, 5, 3) and (part == 200).all()
    part[:] = 0                                               # the worker blacks its own windows out in place …
    assert (screen.grab(7, 5, 5, 4) == 200).all()             # … in its copy, never in the recording's frame
    beside = screen.grab(50, 30, 20, 20)                      # partly beside the recording: black there
    assert beside.shape == (20, 20, 3) and (beside[:10, :10] == 20).all() and not beside[10:].any()
    clock.sleep(5.0)
    assert screen.grab(0, 0, 60, 40) is None and ended        # the video is over


# ------------------------------------------------------------------ AC-02: no name in any output
def lower_folded(text):
    return "".join(ch for ch in text.lower() if ch.isalnum())


def has_name(text):
    """Does ``text`` carry one of the invented names – whole, in parts, or as the program folds it?"""
    folded = lower_folded(text)
    parts = [p for name in NAMES.values() for p in name.split()]
    return [p for p in parts if p.lower() in text.lower() or lower_folded(p) in folded]


@pytest.fixture(scope="module")
def named(tmp_path_factory):
    """The same match with invented player names in the menu's lines and below the portraits."""
    pytest.importorskip("onnxruntime")
    folder = tmp_path_factory.mktemp("named")
    menu, huds = pictures(NAMES)
    frames = video_frames(menu, huds, before=2, menu_s=4, after=9)
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("DBDMS_DATA_DIR", str(folder / "data"))
        replay, result = replayed(frames, folder, str(folder / "pictures"))
    return replay, result, folder, frames


def test_a_name_is_read_and_used_but_written_nowhere(named):
    """An artificial picture that carries names: the program reads them (menu line and below the portrait – they
    are in its memory, and the cross-check says they fit), and the result line holds none of them."""
    from fogscout import loadouts
    replay, result, folder, _frames = named
    people = replay.watch.votes._people
    grid = loadouts.list_grid(W, H)
    for row, name in NAMES.items():                      # read: the menu line of that row holds the name – as the
        assert people[row]["line"] and tool.name_fits(name, people[row]["line"], grid)     # program compares them
        assert not tool.name_fits(name, people[row % 3 + 1]["line"], grid)                 # and no other row's
    (round_,) = result["rounds"]
    assert [p["line"] for p in round_["people"]] == [False, True, True, True]
    assert [p["row"] for p in round_["people"]] == [0, 2, 3, 1]                 # the rows of the match, as without names
    checked = [p["name"] for p in round_["people"][1:]]
    assert all(c and c["read"] and c["line"] and c["fits"] and not c["others"] for c in checked)
    assert round_["hud"]["names_read"] >= 2
    text = json.dumps(result, ensure_ascii=False)
    assert not has_name(text)
    assert not has_name(tool.summarise([logic.Item("1.0", 1.0, "a.mp4")], {"1.0": result})[0])
    # the pictures show the names (that is what they are for) – and lie where they were told to, nowhere else
    assert sorted(os.listdir(folder / "pictures")) == sorted(result["pictures"]) and result["pictures"]
    assert not os.path.exists(folder / "work") or not os.listdir(folder / "work")


def test_a_name_that_fits_another_survivors_line_is_told_without_the_name(named):
    """The cross-check asks the program itself: a name fits a menu line that holds it (a letter misread is let
    pass, as the program lets it), another name does not, and nothing fits an empty line or an unread name."""
    from fogscout import loadouts
    grid = loadouts.list_grid(W, H)
    line = "DWIGHT FAIRFIELD Zorblax Quenby 41 ms"
    assert tool.name_fits("Zorblax Quenby", line, grid) and tool.name_fits("Zorb1ax Quenby", line, grid)
    assert not tool.name_fits("Mirelda Voskuhn", line, grid)
    assert not tool.name_fits("", line, grid) and not tool.name_fits("Zorblax Quenby", "", grid)
    assert tool.name_fits("Zorblax Quenby", line, grid)                       # asked again: nothing was kept


def test_a_look_that_raises_is_kept_by_its_kind_and_place_never_by_its_message():
    text = ('Traceback (most recent call last):\n  File "C:\\x\\fogscout\\loadouts.py", line 12, in read\n'
            "    raise ValueError(name)\nValueError: Zorblax Quenby")
    assert tool.kind_and_place(text) == {"error": "ValueError", "at": "loadouts.py:12 read"}
    replay = tool.LoadoutReplay.__new__(tool.LoadoutReplay)
    replay.errors, replay.error_count, replay.clock, replay.events = [], 0, base.Clock(), []
    replay.failed("Loadouts", text)
    replay.event("warn", {"text": "Loadouts: ValueError: Zorblax Quenby"}, 1.0)
    assert not has_name(json.dumps([replay.errors, replay.events]))
    assert replay.errors[0]["look"] == "Loadouts" and replay.events == [{"vt": 1.0, "kind": "warn"}]


# ------------------------------------------------------------------ what Watch writes down, on boards made by hand
def face(seed):
    return np.random.default_rng(seed).integers(0, 255, (24, 24), dtype=np.uint8)


def test_a_menu_row_counted_for_the_wrong_survivor_is_seen_by_its_perks(tmp_path):
    """Two looks at the menu. In the second the portraits of rows 2 and 3 have changed places while their perks
    have not: the program finds its survivors by the portrait, so each row is counted for the other one – the pass
    writes down that the rows' perks were another survivor's. A menu whose rows really changed places (portrait and
    perks together) is not that."""
    from fogscout import loadouts
    a, b, c = (("A1", "A2", "A3", "A4"), ("B1", "B2", "B3", "B4"), ("C1", "C2", "C3", "C4"))

    def board(*rows):
        return loadouts.Board(rows=tuple(loadouts.Row(perks=perks, face=face(seed), own=own, sure=(True,) * 8)
                                         for perks, seed, own in rows), pitch=70.0)

    def counted(second):
        replay = tool.LoadoutReplay(ROOT, str(tmp_path))
        votes = replay.loadout_spies()["Votes"]()
        votes.note(board((a, 1, True), (b, 2, False), (c, 3, False)))
        votes.note(second)
        replay.watch.closed(votes, "Video zu Ende")
        return replay.watch.rounds[0]["menu"]["counted"], tool.judge({"watched": True, "menu": {"looks": 2, "read": 2},
                                                                     "rounds": replay.watch.rounds})

    looks, j = counted(board((a, 1, True), (b, 3, False), (c, 2, False)))      # the portraits swapped, the perks not
    assert looks[0]["who"] == [1, 2, 3] and looks[0]["own"] == [None, None, None] and looks[0]["face"] == [[], [], []]
    assert looks[1]["who"] == [1, 3, 2] and looks[1]["own"] == [4, 0, 0] and looks[1]["other"] == [0, 4, 4]
    assert looks[1]["differs"] == [0, 4, 4] and looks[1]["first"] == [0, 1, 2]
    # … and why: the program holds the second row's portrait for the third survivor's (its own comparison)
    assert looks[1]["face"][1][2] > 0.99 > 0.5 > looks[1]["face"][1][1]
    assert j["menu_mixed"] == 2
    looks, j = counted(board((a, 1, True), (c, 3, False), (b, 2, False)))      # the rows changed places
    assert looks[1]["who"] == [1, 3, 2] and looks[1]["own"] == [4, 4, 4] and j["menu_mixed"] == 0


def test_a_kit_is_another_ones_only_when_it_differs_from_the_own_and_fits_the_other_better():
    """Seen on a killer's menu in the sample: a survivor nothing was counted for yet whose offering another one
    has too is no mix-up – nothing of its own is contradicted."""
    assert tool.another_ones(0, 8, 8) and tool.another_ones(1, 3, 4)
    assert not tool.another_ones(0, 0, 1)          # nothing known of the own one: the same offering as another's
    assert not tool.another_ones(None, 0, 4)       # first seen
    assert not tool.another_ones(6, 2, 3)          # two slots read otherwise, still its own
    assert not tool.another_ones(4, 0, 4)          # two survivors with the same loadout
    one, two = ("A", "B", None, "D", None, None, None, "O"), ("A", "X", "C", None, None, None, None, "O")
    assert tool.same_slots(one, two) == 2 and tool.other_slots(one, two) == 1
    from fogscout import loadouts
    row = loadouts.Row(perks=("A", "B", None, "D"), item="I", addons=("P", None), offering="O")
    assert tool.kit(row) == ("A", "B", None, "D", "I", "P", None, "O")


def result_of(*people, alike=(), twins=(), counted=(), all_placed=True, **more):
    """A result line with one round whose survivors are ``people`` (dicts over the defaults)."""
    rows = []
    for i, p in enumerate(people):
        rows.append(dict({"s": i + 1, "own": i == 0, "face": True, "menu_rows": [i], "line": i > 0, "perks": 4,
                          "hud": [0.18, 0.42 + 0.082 * i, 0.05], "row": i, "off": 0.0, "at": 12.0, "step": "list",
                          "twin": False, "look": 2, "name": None, "changes": []}, **p))
    round_ = {"n": 1, "killer": False, "menu": {"first": 10.0, "last": 11.0, "looks": 2, "rows": [4, 4],
                                               "counted": list(counted)},
              "people": rows, "alike": list(alike), "twins": list(twins),
              "hud": {"looks": 2, "first": 12.0, "last": 13.0, "found": 6, "names_asked": 0, "names_read": 0},
              "placed_at": 13.0 if all_placed else None, "all_placed": all_placed,
              "took_s": 3.0 if all_placed else None, "end": "Video zu Ende", "end_vt": 600.0, "pictures": []}
    return dict({"v": logic.VERSION, "watched": True, "rounds": [round_], "events": [],
                 "menu": {"looks": 3, "read": 2, "span_count": 1, "open_s": 3.0, "first_read": 10.0},
                 "video": {"w": 3440, "h": 1440, "seconds": 600.0}, "perf": {"wall_s": 120.0},
                 "tick_errors": [], "tick_error_count": 0, "pictures": []}, **more)


def test_a_recording_without_a_menu_cannot_be_checked_and_is_no_error():
    """AC-04: how far a recording could be checked at all – no round on display, no pause menu, a menu nothing was
    read from – is its state; only a recording that could not be replayed counts as not measured."""
    assert tool.judge({"error": "nicht lesbar"})["state"] == "error"
    assert tool.judge({"watched": False, "rounds": [], "menu": {}})["state"] == "no_round"
    assert tool.judge({"watched": True, "rounds": [], "menu": {"looks": 0, "span_count": 0}})["state"] == "no_menu"
    unread = tool.judge({"watched": True, "rounds": [], "menu": {"looks": 4, "read": 0, "span_count": 2}})
    assert unread["state"] == "menu_unread" and unread["menu_looks"] == 4
    assert tool.judge(result_of({}, {}, {}, {}))["state"] == "read"


def test_the_rules_count_what_must_never_happen():
    fits = {"read": True, "line": True, "fits": True, "others": []}
    clean = tool.judge(result_of({}, {"name": fits}, {"name": fits}, {"step": "names", "name": fits}))
    assert (clean["same_row"], clean["changed"], clean["twin_by_portrait"], clean["menu_mixed"], clean["shown_other"],
            clean["name_differs"]) == (0, 0, 0, 0, 0, 0)
    assert clean["name_checked"] == 2 and clean["name_fits"] == 2 and clean["by_name"] == 1     # by name: not checked again
    assert clean["steps"] == {"list": 3, "names": 1} and clean["all_placed"] and clean["took_s"] == 3.0
    # what the rows can be compared by: the perks the program holds per survivor (none read as the killer)
    assert clean["perks"] == [4, 4, 4, 4]
    assert tool.judge(result_of({"perks": 1}, {"perks": 1}, {"perks": 0}, {"perks": 1}))["perks"] == [1, 1, 0, 1]
    killers = result_of({"perks": 0}, {"perks": 0}, {"perks": 0}, {"perks": 0})
    killers["rounds"][0]["killer"] = True
    assert tool.judge(killers)["perks"] == []
    # two survivors nearest to the same row of the list
    assert tool.judge(result_of({}, {"row": 2}, {"row": 2}, {}))["same_row"] == 1
    # a place given once is another one later
    assert tool.judge(result_of({}, {"changes": [{"at": 90.0, "step": "list", "row": 3}]}, {}, {}))["changed"] == 1
    # one of two alike survivors placed by its portrait
    assert tool.judge(result_of({}, {"twin": True}, {"twin": True, "step": "names"}, {}))["twin_by_portrait"] == 1
    # the name at the row is another one's
    wrong = {"read": True, "line": True, "fits": False, "others": [3]}
    j = tool.judge(result_of({}, {"name": wrong}, {"name": fits}, {"name": {"read": False, "line": True}}))
    assert (j["name_differs"], j["name_other"], j["name_fits"], j["name_unread"]) == (1, 1, 1, 1)
    # a row of the menu counted for a survivor whose perks were another's; the loadouts at each other's rows
    looks = [{"vt": 10.0, "who": [1, 2, 3, 4], "own": [None] * 4, "differs": [0] * 4, "other": [0] * 4},
             {"vt": 200.0, "who": [1, 2, 4, 3], "own": [4, 4, 0, 0], "differs": [0, 0, 4, 4], "other": [0, 0, 4, 4]}]
    swapped = {"shown": {"own": 0, "differs": 4, "other": 4}}
    j = tool.judge(result_of({}, {}, swapped, swapped, counted=looks, alike=[[3, 4]], twins=[3, 4]))
    assert (j["menu_mixed"], j["shown_other"], j["alike"], j["twins"]) == (2, 2, 1, 2)
    # … but not a survivor nothing was known of who has the same offering as another one
    same = [{"vt": 2.0, "who": [1, 2, 3, 4], "own": [0, 0, 1, 1], "differs": [0] * 4, "other": [0, 1, 0, 0]}]
    j = tool.judge(result_of({}, {"shown": {"own": 1, "differs": 0, "other": 1}}, {}, {}, counted=same))
    assert (j["menu_mixed"], j["shown_other"]) == (0, 0)
    # someone without a row when the video ends
    j = tool.judge(result_of({}, {}, {}, {"hud": None, "row": None, "step": None}, all_placed=False))
    assert (j["open"], j["placed"], j["all_placed"], j["took_s"]) == (1, 3, False, None)


def test_the_summary_counts_by_what_the_match_data_say_and_names_every_recording_by_its_start():
    items = [logic.Item(logic.key_of(t), t, f"{i}.mp4", truth={"link": "sure", "truth": {"role": "survivor"}})
             for i, t in enumerate((1000.25, 2000.5, 3000.75, 4000.0))]
    items[3].truth = None                                                     # no match data for it
    looks = [{"vt": 200.0, "who": [1, 2, 4, 3], "own": [4, 4, 0, 0], "differs": [0, 0, 4, 4], "other": [0, 0, 4, 4]}]
    results = {items[0].key: result_of({}, {}, {}, {}, counted=looks, alike=[[3, 4]], twins=[3, 4]),
               items[1].key: {"v": logic.VERSION, "watched": True, "rounds": [], "menu": {"looks": 0, "span_count": 0},
                              "video": {"w": 3440, "h": 1440, "seconds": 300.0}, "perf": {"wall_s": 60.0}},
               items[2].key: result_of({"perks": 1}, {"perks": 1}, {"perks": 0}, {"perks": 1}),
               items[3].key: {"v": logic.VERSION, "error": "nicht lesbar"}}
    twins = {items[0].key: {"t": 1000.25, "role": "survivor", "shape": "2+1+1", "own_twin": False},
             items[1].key: {"t": 2000.5, "role": "killer", "shape": "3+1", "own_twin": False}}
    text, rows = tool.summarise(items, results, twins)
    assert "4 gemessen" in text and text.index("Was die Wiederholung nicht zeigt") < text.index("Mit gleichen")
    assert "Mit gleichen Survivorn laut Match-Daten: 2 Aufnahmen" in text
    assert "Ohne gleiche Survivor: 1 Aufnahmen" in text and "Ohne Angabe: 1 Aufnahmen" in text
    assert "nicht prüfbar: kein Pausenmenü gesehen: 1" in text and "nicht messbar: 1" in text
    assert "Gleiche Porträts laut Programm: in 1 Aufnahmen (1 Paare), in 0 keines" in text
    assert "obwohl sie das Loadout eines anderen zeigten: 2 (in 1 Aufnahmen)" in text
    assert "MENÜ-ZEILEN VERTAUSCHT GEZÄHLT 2" in text and "survivor 2+1+1" in text and "killer 3+1" in text
    assert "je Survivor hält (ohne Killer-Menüs): 4 von 4: 4 Survivor" in text
    assert "1 von 4: 3 Survivor · 0 von 4: 1 Survivor" in text and "Perks gehalten 1/1/0/1" in text
    assert [r["when"] for r in rows] == [logic.when(it.t) for it in items]
    assert [r["group"] for r in rows] == ["gleich", "gleich", "ohne", "unbekannt"]
    assert ".mp4" not in text and ".mp4" not in json.dumps(rows)
    # without the table of the match data nothing is claimed about alike survivors
    assert "Ohne Angabe: 4 Aufnahmen" in tool.summarise(items, results)[0]


def test_a_picture_gets_its_labels_beside_it_not_on_it(tmp_path):
    picture = np.full((60, 80, 3), 90, np.uint8)
    for left in (True, False):
        out = tool.labelled(picture, [(20, "S1", False), (40, "S2 NEU", True)], left=left)
        x0 = tool.LABEL_W if left else 0
        assert out.shape == (60, 80 + tool.LABEL_W, 3) and (out[:, x0:x0 + 80] == 90).all()
    assert tool.save_picture(str(tmp_path / "deep" / "a.jpg"), picture) and os.path.getsize(tmp_path / "deep" / "a.jpg")
    assert tool.picture_folder(os.path.join("out", "work", "1000_25")) == os.path.abspath(
        os.path.join("out", tool.PICTURE_FOLDER, "1000_25"))


def test_the_pictures_of_a_round_show_the_menu_and_each_look_that_placed_someone(played):
    _replay, result, folder = played
    names = result["rounds"][0]["pictures"]
    assert names[0] == "r1-menu.jpg" and all(n.startswith("r1-hud-") for n in names[1:]) and len(names) >= 2
    assert sorted(names) == sorted(result["pictures"]) == sorted(os.listdir(folder / "pictures"))
    menu = cv2.imread(str(folder / "pictures" / names[0]))
    assert menu is not None and menu.shape[1] > tool.LABEL_W + 600 and menu.shape[0] > 300


# ------------------------------------------------------------------ AC-02/AC-03: the whole tool on a video
def write_video(path, frames, ffmpeg, fps=10):
    height, width = frames[0].shape[:2]
    proc = subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", f"{width}x{height}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast",
                             "-crf", "12", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    for frame in frames:
        for _ in range(fps // RATE):
            proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    assert proc.wait(timeout=600) == 0


def test_a_run_over_a_video_writes_no_name_goes_on_where_it_stopped_and_only_reads_the_folder(named, tmp_path,
                                                                                               monkeypatch, capfd):
    """The tool from its command line on a compressed video of the pictures with the invented names: refused where
    it must not write, stopped by the STOP file, run, started again with nothing left to do, summarised – the names
    are in none of its files and in nothing it (or a replay's process) prints; the folder is as it was."""
    from fogscout.obsrec import ffmpeg_exe
    ffmpeg = ffmpeg_exe()
    if not ffmpeg:
        pytest.skip("imageio-ffmpeg 0.6.0 missing")
    monkeypatch.setattr(base, "lower_priority", lambda *a: None)     # this process keeps its priority
    folder = tmp_path / "rec"
    folder.mkdir()
    write_video(folder / "a.mp4", named[3], ffmpeg)
    (folder / "fogscout-recordings.jsonl").write_text(
        json.dumps({"t": 1000.25, "file": "a.mp4", "map_id": "coal-tower", "label": "Coal Tower", "role": "survivor",
                    "end": 1015.25, "size": 1}) + "\n", encoding="utf-8")
    before = base.fingerprint(str(folder))
    out = tmp_path / "out"
    run = ["run", "--recordings", str(folder), "--threads", "2", "--assume-after", "0", "--priority", "below"]
    # never beside the recordings, never in the repository – asked before anything is made
    for bad in (folder, folder / "out", os.path.join(ROOT, "tools", "out-of-a-test")):
        assert tool.main([*run, "--out", str(bad)]) == 2
        assert tool.main(["summary", "--recordings", str(folder), "--out", str(bad)]) == 2
        assert not os.path.exists(os.path.join(ROOT, "tools", "out-of-a-test")) and not (folder / "out").exists()
    out.mkdir()
    (out / "STOP").write_text("", encoding="utf-8")
    assert tool.main([*run, "--out", str(out)]) == 0                 # told to stop: nothing is started
    assert not logic.load_results(str(out / tool.TABLE))
    os.remove(out / "STOP")
    assert tool.main([*run, "--out", str(out)]) == 0
    result = logic.load_results(str(out / tool.TABLE))["1000.25"]
    assert not result.get("error") and result["video"]["complete"] and result["tick_error_count"] == 0
    (round_,) = result["rounds"]
    assert round_["all_placed"] and [p["row"] for p in round_["people"]] == [0, 2, 3, 1]
    assert round_["hud"]["names_read"] >= 2 and [p["line"] for p in round_["people"]] == [False, True, True, True]
    assert tool.main([*run, "--out", str(out)]) == 0                 # finished: nothing left to do
    assert tool.main(["summary", "--recordings", str(folder), "--out", str(out)]) == 0
    printed = capfd.readouterr()
    assert "1 schon gemessen, 0 offen" in printed.out and "platziert 4/4" in printed.out
    assert not has_name(printed.out) and not has_name(printed.err)
    for name in (tool.TABLE, tool.SUMMARY_FILE, tool.JUDGED_TABLE):
        text = (out / name).read_text(encoding="utf-8")
        assert text and not has_name(text) and "a.mp4" not in text
    # the pictures are the only place a name is in – below --out/pictures; the replay's own folder kept nothing
    assert sorted(os.listdir(out / tool.PICTURE_FOLDER / "1000_25")) == sorted(result["pictures"]) and result["pictures"]
    assert not os.listdir(out / "work")
    assert base.fingerprint(str(folder)) == before                   # read, never written
