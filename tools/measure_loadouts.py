"""Measure the element "Loadouts" on own recordings: do the loadouts read in the pause menu get the right rows of
DBD's survivor list – above all when several survivors play the same character?

A recording goes through the program's own detection loop (``worker.DetectionWorker._run``) as in
``measure_recordings``, but through the loop's LIVE path, not the path of ``--simulate``: with a picture source the
worker takes every picture for an open menu (``menu_open = paused or (source is not None)``), so its looks at the
HUD – ``HudFinder``, ``Votes.place``, ``place_by_names``, ``place_last`` – are never reached there. In the live
path the loop itself decides when the menu is open and when the HUD is looked at: nothing of that order is written
a second time here. What the tool puts in from outside, for the time of a replay and only in its own process
(nothing in fogscout/ is changed):

* ``worker.time``             → ``Clock``: the video's time, as in the other pass;
* ``worker.ScreenGrabber``    → ``Screen``: the "screen" is the recording's frame at that time (a copy of the part
  asked for);
* ``worker.find_game_window`` → a window of the video's size at (0, 0), not minimised;
* ``worker.foreground_root``  → that window: DBD is in front for the whole recording;
* ``worker.cursor_state``     → None, "not known": a video does not show the Windows pointer;
* ``worker.windows_above``    → nothing (never asked while DBD is in front);
* the setting ``window_capture`` off (no Windows Graphics Capture of anything) and
  ``DetectionWorker.loadouts_wanted`` on – what ``App._loadouts_want`` sets with the element switched on;
* ``worker.loadouts``         → the same module with ``Reader``, ``Votes`` and ``HudFinder`` as subclasses that hand
  every call to the program's method unchanged and only write down what it did;
* the App's part as in the other pass (``Replay.event``); a board the worker posts is only counted.

Where the replay differs from the program live – named in every summary, never papered over:

* The menu counts as open only by the program's own reading of "QUIT" bottom right (its way for a controller,
  1.57.21), never by the pointer. Live with a mouse it is open from the first tick the pointer shows; here from the
  first round-end look that reads QUIT (about one a second, none while the start banner is seen), and it stays
  "open" for ``MENU_QUIT_HOLD_S`` after the last one: one more menu look falls on the game picture, and the first
  look at the HUD comes that much later.
* Our own windows recorded with the picture cannot be blacked out (live the worker knows their boxes:
  ``_mask_screen``, the reader's ``avoid``) – the loadout card in the picture can be read as a menu.
* The score and hook looks between two ticks are off and no banner is kept for the corpus (as in the other pass).
* Scaled-down recordings, compression, frames of a variable frame rate: as in the other pass.

What the tool adds of its own (it decides nothing in the replay):

* the step that gave a survivor its row – read off which of ``Votes``' methods changed its ``hud``;
* which survivor each row of a menu look was counted for, and whether what the row shows (perks, item, add-ons,
  offering) was that survivor's before the look or another one's – two alike survivors taken for each other
  between two looks at the menu show up here, and at the end as a row that shows the other one's loadout; with
  it, how alike the program's own comparison (``same_face``) holds the row's portrait and each survivor's;
* a cross-check the program does not make: at the look that places a survivor, the name below the portrait of that
  row is read with the worker's own OCR, and the program is asked whether it would put the survivor's menu line
  there (``Votes.place_by_names`` on a board of that one survivor) – and whose line it would put there as well;
* pictures for a person to judge. They show player names: written only below ``--out``/pictures, and ``--out`` is
  refused inside the recordings folder and inside the repository.

Names stay in memory, as in the program: no result line, summary or console line carries a name or any text read
from a name line – only yes/no, numbers and S1 … S4 (the survivors in the order first seen, as ``Votes.describe``).
The program's log is not shown and a look that raised is kept by its kind and place, never by its message.

    .venv\\Scripts\\python tools\\measure_loadouts.py run --recordings "D:\\Videos\\Fog Scout" --inventory inventory.jsonl
        --out D:\\messung --keys 1000.25,2000.5 --threads 8
    .venv\\Scripts\\python tools\\measure_loadouts.py summary --recordings "D:\\Videos\\Fog Scout" --out D:\\messung
        --twins twins.jsonl --truth truth.jsonl

Started again, a run goes on with what is missing; a file named STOP in ``--out`` ends it after the recordings
under way. It reads the recordings folder only and opens no connection.
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import json
import logging
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import measure_logic as logic  # noqa: E402
import measure_recordings as mr  # noqa: E402

TABLE = "loadouts.jsonl"            # this pass's result list (start time, numbers – no file name, no player name)
JUDGED_TABLE = "loadouts-judged.jsonl"
SUMMARY_FILE = "loadouts-summary.txt"
PICTURE_FOLDER = "pictures"         # below --out: pictures of the game (they show player names)
PASS_VERSION = 1                    # of this pass's result lines (kept in their params)
STAND_IN_WINDOW = 0x0D8D            # the handle of the window a recording is shown in (no window of Windows)
MENU_LOOKS_KEPT = 80                # looks at the menu kept per recording (more are only counted)
SPANS_KEPT = 200                    # times the menu was open kept per recording
PICTURES_KEPT = 12                  # pictures of the HUD kept per round (one per look that placed someone)
MIXED_KEPT = 4                      # pictures of menu looks whose rows were counted for another survivor, per round
UNREAD_KEPT = 3                     # pictures of menu looks nothing was read from, while no menu was read at all
UNREAD_APART_S = 3.0                # … each the first look of a time the menu was open (seconds since the look before)
JPEG_QUALITY = 92
LABEL_W = 250                       # the strip beside a picture the labels stand in (nothing is drawn on the game)
# the step that gave a survivor its row: the method of ``Votes`` that set ``hud`` (the summary's words for it)
STEP_WORDS = {"own": "eigene Zeile (oben, ohne Suche)", "list": "Porträt auf DBDs Liste",
              "grid": "Porträt im Raster der gefundenen", "names": "Name", "elimination": "Ausschluss",
              "last": "letzter an freier Zeile", "": "ausserhalb eines Schritts"}
# … and for the labels of a picture (the font drawn with has no umlauts)
STEP_LABELS = {"own": "eigene Zeile", "list": "Portraet (Liste)", "grid": "Portraet (Raster)", "names": "Name",
               "elimination": "Ausschluss", "last": "letzter, freie Zeile", "": "?"}


# ---------------------------------------------------------------- the recording in the place of the screen
class Screen:
    """In the place of ``capture.ScreenGrabber``: what is "on screen" is the recording's frame at the clock's time."""

    def __init__(self, source):
        self.source = source

    def primary_monitor(self):
        return 0, 0, self.source.width, self.source.height

    def grab(self, left, top, width, height):
        frame = self.source.current()
        if frame is None:                   # the video is over: nothing to look at (the loop ends with this tick)
            return None
        left, top, width, height = int(left), int(top), int(width), int(height)
        h, w = frame.shape[:2]
        if left >= 0 and top >= 0 and left + width <= w and top + height <= h:
            return frame[top:top + height, left:left + width].copy()
        out = frame[:0, :0].copy()          # partly beside the recording: that part is black, the size as asked
        out.resize((max(0, height), max(0, width), 3), refcheck=False)
        x0, y0, x1, y1 = max(0, left), max(0, top), min(w, left + width), min(h, top + height)
        if x1 > x0 and y1 > y0:
            out[y0 - top:y1 - top, x0 - left:x1 - left] = frame[y0:y1, x0:x1]
        return out

    def close(self) -> None:
        pass


class Wrapped:
    """A module as the worker sees it during a replay: a few names replaced, every other one the module's own."""

    def __init__(self, module, **names):
        self.__dict__.update(names, _module=module)

    def __getattr__(self, name):
        return getattr(self._module, name)


def name_fits(read: str, line: str, grid) -> bool:
    """Would the program put a survivor whose menu line reads ``line`` on a row of the list where it reads ``read``
    below the portrait? Asked of the program itself – ``Votes.place_by_names`` on a board of that one survivor, two
    looks that agree – so no rule of it stands here a second time. Both texts stay in memory."""
    from fogscout import loadouts
    if not read or not line:
        return False
    votes = loadouts.Votes()
    votes.note(loadouts.Board(rows=(loadouts.Row(line=line),)))
    for _look in range(2):
        votes.place_by_names({1: read}, grid)
    return votes.board().rows[0].hud is not None


def list_row(at, width: int, height: int, size: float = 1.0) -> tuple:
    """(the row of DBD's survivor list nearest to the place ``at``, how far off it in rows) – on the program's own
    grid (``loadouts.list_grid``); 0 is the top row."""
    from fogscout import loadouts
    _gx, gy, step, _side = loadouts.list_grid(width, height, size)
    k = round((at[1] - gy) / step)
    return int(k), round(abs(at[1] - (gy + k * step)) / step, 3)


def kit(row) -> tuple:
    """What a row of a board shows, slot by slot: four perks, the item, two add-ons, the offering."""
    return tuple(row.perks) + (row.item,) + tuple(row.addons) + (row.offering,)


def same_slots(a: tuple, b: tuple) -> int:
    """In how many slots two kits show the same thing (a slot nothing was read in is no match)."""
    return sum(1 for x, y in zip(a, b) if x is not None and x == y)


def other_slots(a: tuple, b: tuple) -> int:
    """In how many slots two kits show different things (only slots read in both)."""
    return sum(1 for x, y in zip(a, b) if x is not None and y is not None and x != y)


def another_ones(own, differs, other) -> bool:
    """A kit counted for (or shown at) a survivor is rather another survivor's: it differs from what that survivor
    had and fits another one better. (A survivor nothing is known of yet, or two with the same offering, are not
    that.)"""
    return own is not None and differs > 0 and other > own


def kind_and_place(text: str) -> dict:
    """An exception by its type and the place it was raised – never its message (it may quote what a look read)."""
    f = logic.failure(text)
    return {"error": str(f.get("error") or "").split(":", 1)[0][:80], "at": f.get("at")}


# ---------------------------------------------------------------- pictures for a person to judge
def labelled(picture, labels, left: bool = True):
    """``picture`` with a dark strip beside it and each of ``labels`` ((y, text, strong)) at its height – nothing is
    drawn over the game picture itself."""
    import cv2
    import numpy as np
    h, w = picture.shape[:2]
    out = np.full((h, w + LABEL_W, 3), 24, np.uint8)
    x0 = LABEL_W if left else 0
    out[:, x0:x0 + w] = picture
    tx = 8 if left else w + 8
    for y, text, strong in labels:
        y = int(min(max(14, y), h - 6))
        cv2.putText(out, text, (tx, y + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (90, 230, 255) if strong else (225, 225, 225),
                    1, cv2.LINE_AA)
        cv2.line(out, (x0 - 5 if left else w, y), (x0 - 1 if left else w + 4, y), (120, 120, 120), 1)
    return out


def save_picture(path: str, picture) -> bool:
    import cv2
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ok, data = cv2.imencode(".jpg", picture, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
    if not ok:
        return False
    with open(path, "wb") as fh:
        fh.write(data.tobytes())
    return True


def cut(frame, x0: float, y0: float, x1: float, y1: float):
    """(the part of the frame, its left, its top) – clipped to the frame."""
    h, w = frame.shape[:2]
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(w, int(x1)), min(h, int(y1))
    return frame[y0:y1, x0:x1].copy(), x0, y0


# ---------------------------------------------------------------- what the loadout looks did
class Watch:
    """What the loadout looks of one replay did – written down by the wrapped classes; none of this decides."""

    def __init__(self, clock, pictures: str | None = None):
        self.clock = clock
        self.pictures = pictures            # folder for this recording's pictures, None: none are kept
        self.worker = None
        self.votes = None                   # the loop's Votes
        self.rounds = []                    # one entry per round whose menu was read
        self.round = None
        self.known = []                     # each survivor's ``hud`` as written down last
        self.steps = []                     # (name, the twins when it began) of the steps under way
        self.row_who = {}                   # menu row → survivor of the look being counted
        self.kits = []                      # each survivor's kit as counted before that look
        self.before = []                    # each survivor's (portrait, menu row first seen at) before that look
        self.unread_last = None             # video time of the last look nothing was read from
        self.kits_placed = {}               # survivor → every survivor's kit when it got its row
        self.mixed_kept = 0                 # pictures of mixed-up menu looks written this round
        self.lines = []                     # (places, pitch, rows) of ``Reader._lines`` during the look under way
        self.menu_last = None               # (frame, places, pitch) of the look just read
        self.menu_best = None               # (rows, picture, labels) of the round's clearest menu look
        self.hud_frame = None               # the picture of the HUD look under way
        self.placed_now = set()             # survivors placed by it
        self.menu = {"looks": 0, "read": 0, "first": None, "last": None, "first_read": None, "kept": []}
        self.files = []                     # the pictures written (names below the recording's picture folder)

    # ---- the menu
    def menu_look(self, frame, board) -> None:
        m, vt = self.menu, self.clock.video
        m["looks"] += 1
        m["first"] = vt if m["first"] is None else m["first"]
        m["last"] = vt
        if board is not None:
            m["read"] += 1
            m["first_read"] = vt if m["first_read"] is None else m["first_read"]
        if len(m["kept"]) < MENU_LOOKS_KEPT:
            m["kept"].append([vt, None if board is None else len(board.rows)])
        if board is None:
            self._unread(frame, vt)
        self.menu_last = None
        if board is not None:
            for places, pitch, rows in reversed(self.lines):
                if len(rows) == len(board.rows) and all(a is b for a, b in zip(rows, board.rows)):
                    self.menu_last = (frame, places, pitch)
                    break
        self.lines = []

    def _unread(self, frame, vt: float) -> None:
        """A look at an open menu nothing was read from – while no menu of this recording was read at all, the
        first look of each time it was open is kept as a picture (the whole game picture at half size): why a
        recording could not be checked is for a person to see."""
        first = self.unread_last is None or vt - self.unread_last >= UNREAD_APART_S
        self.unread_last = vt
        kept = sum(1 for name in self.files if name.startswith("menu-unread-"))
        if not (self.pictures and first and not self.menu["read"] and kept < UNREAD_KEPT):
            return
        import cv2
        small = cv2.resize(frame, (frame.shape[1] // 2, frame.shape[0] // 2), interpolation=cv2.INTER_AREA)
        name = f"menu-unread-{vt:07.1f}.jpg"
        if save_picture(os.path.join(self.pictures, name), small):
            self.files.append(name)

    def _open(self, votes) -> dict:
        self.round = {"n": len(self.rounds) + 1, "killer": False,
                      "menu": {"first": self.clock.video, "last": None, "looks": 0, "rows": [], "counted": []},
                      "people": [], "alike": [], "twins": [],
                      "hud": {"looks": 0, "first": None, "last": None, "found": 0, "names_asked": 0, "names_read": 0},
                      "placed_at": None, "all_placed": False, "took_s": None, "end": None, "end_vt": None,
                      "pictures": []}
        self.rounds.append(self.round)
        self.menu_best = None
        self.mixed_kept = 0
        self.kits_placed = {}
        self.known = [p["hud"] for p in votes._people]
        return self.round

    def _grow(self, votes) -> None:
        people = self.round["people"]
        while len(people) < len(votes._people):
            people.append({"s": len(people) + 1, "own": False, "face": False, "menu_rows": [], "line": False,
                           "perks": 0, "hud": None, "row": None, "off": None, "at": None, "step": None,
                           "twin": False, "look": None, "name": None, "changes": []})

    def _describe(self, votes) -> None:
        """The survivors as the program holds them now: own, portrait, menu line read (yes/no), perks read."""
        from fogscout import loadouts
        r = self.round
        self._grow(votes)
        board = votes.board()
        for i, (p, row) in enumerate(zip(votes._people, board.rows)):
            r["people"][i].update(own=bool(row.own), face=p["face"] is not None, line=bool(p.get("line")),
                                  perks=sum(1 for name in row.perks if name))
        faces = [p["face"] for p in votes._people]
        r["alike"] = [[i + 1, j + 1] for i in range(len(faces)) for j in range(i + 1, len(faces))
                      if faces[i] is not None and faces[j] is not None
                      and loadouts.hud_alike(faces[i], faces[j]) >= loadouts.HUD_TWIN]
        # whom the program holds for one of two alike survivors – ever in the round: once one of them has its place
        # the other is no longer in doubt, and ``twins`` is empty again
        r["twins"] = sorted(set(r["twins"]) | {i + 1 for i in votes.twins()})
        r["killer"] = bool(votes.killer)

    def noted(self, votes, board) -> None:
        """``Votes.note`` counted a look at the menu."""
        if board is None:
            return
        r = self.round or self._open(votes)
        r["menu"]["last"], r["menu"]["looks"] = self.clock.video, int(votes.looks)
        r["menu"]["rows"].append(len(board.rows))
        counted = self._counted(board)
        mixed = any(another_ones(*row) for row in zip(counted["own"], counted["differs"], counted["other"]))
        if len(r["menu"]["counted"]) < MENU_LOOKS_KEPT:
            r["menu"]["counted"].append(counted)
        self._describe(votes)
        for index, who in self.row_who.items():
            rows = r["people"][who]["menu_rows"]
            if index not in rows:
                rows.append(index)
                rows.sort()
        self.tell(votes)
        if self.pictures and self.menu_last is not None:
            frame, places, pitch = self.menu_last
            if self.menu_best is None or len(board.rows) > self.menu_best[0]:
                self.menu_best = (len(board.rows),) + self._menu_picture(frame, places, pitch, board)
            if mixed and self.mixed_kept < MIXED_KEPT:      # a row counted for a survivor whose kit it does not show
                name = f"r{r['n']}-menu-{self.clock.video:07.1f}.jpg"
                if save_picture(os.path.join(self.pictures, name),
                                labelled(*self._menu_picture(frame, places, pitch, board, counted["face"]))):
                    self.mixed_kept += 1
                    r["pictures"].append(name)
                    self.files.append(name)
        self.menu_last = None

    def _counted(self, board) -> dict:
        """One look at the menu as ``Votes.note`` counted it: the survivor each row went to; in how many slots the
        row showed what that survivor had before the look (None: first seen), in how many something else, and in
        how many, at most, what another survivor had – a row that fits another one better was counted for the wrong
        one. ``face``: how alike the program's ``same_face`` holds the row's portrait and each survivor's of before
        the look (what ``Votes._who`` chooses by); ``first``: the menu row each survivor was first seen at."""
        from fogscout import loadouts
        who, own, differs, other, face = [], [], [], [], []
        for index, row in enumerate(board.rows):
            w = self.row_who.get(index)
            same = [same_slots(kit(row), known) for known in self.kits]
            known = w is not None and w < len(same)
            who.append(None if w is None else w + 1)
            own.append(same[w] if known else None)
            differs.append(other_slots(kit(row), self.kits[w]) if known else 0)
            other.append(max((n for i, n in enumerate(same) if i != w), default=0))
            face.append([round(float(loadouts.same_face(row.face, f)), 3) for f, _first in self.before])
        return {"vt": self.clock.video, "who": who, "own": own, "differs": differs, "other": other, "face": face,
                "first": [first for _f, first in self.before]}

    def _menu_picture(self, frame, places, pitch, board, face=None) -> tuple:
        """(the menu's rows cut from the look, a label per row: its survivor – with ``face`` also how alike the
        program holds the row's portrait and each survivor's)."""
        at = [tuple(float(v) for v in place[1:].split(",")) for place in places]
        xs, ys = [x for x, _y in at], [y for _x, y in at]
        part, _left, top = cut(frame, min(xs) - 3.8 * pitch, min(ys) - 2.3 * pitch, max(xs) + 12.0 * pitch,
                               max(ys) + 1.1 * pitch)
        labels = []
        for index, (_x, y) in enumerate(at):
            who = self.row_who.get(index)
            own = " eigener" if index < len(board.rows) and board.rows[index].own else ""
            labels.append((y - top, f"Menue-Zeile {index + 1}: " + ("?" if who is None else f"S{who + 1}") + own, False))
            if face is not None and index < len(face):
                labels.append((y - top + 22, " ".join(f"S{i + 1} {v:.2f}" for i, v in enumerate(face[index])), True))
        return part, labels

    # ---- the HUD
    def hud_look(self, frame, found) -> None:
        self.hud_frame = frame
        r = self.round
        if r is not None:
            hud, vt = r["hud"], self.clock.video
            hud["looks"] += 1
            hud["first"] = vt if hud["first"] is None else hud["first"]
            hud["last"] = vt
            hud["found"] += len(found or ())

    def names_read(self, read: dict) -> None:
        """The rows whose names the worker read for ``place_by_names`` – how many, never what."""
        if self.round is not None:
            self.round["hud"]["names_asked"] += len(read)
            self.round["hud"]["names_read"] += sum(1 for text in read.values() if text)

    @contextlib.contextmanager
    def step(self, votes, name: str):
        """One of ``Votes``' placing methods is running: what changes while it does was done by it (a step it calls
        writes its own changes down first)."""
        self.tell(votes)                    # what the step around this one did so far is that step's
        self.steps.append((name, frozenset(votes.twins())))
        try:
            yield
        finally:
            self.tell(votes)
            self.steps.pop()

    def tell(self, votes) -> None:
        """Write down every survivor whose place changed since the last time."""
        people = votes._people
        if self.round is None:
            self.known = [p["hud"] for p in people]
            return
        self._grow(votes)
        name, twins = self.steps[-1] if self.steps else ("", frozenset())
        for i, p in enumerate(people):
            was = self.known[i] if i < len(self.known) else None
            if p["hud"] != was:
                self._placed(votes, i, was, p["hud"], name, i in twins)
        self.known = [p["hud"] for p in people]
        if not votes.placed:
            self.round["placed_at"] = None      # (again) someone without a place: a survivor seen later in the menu
        elif self.round["placed_at"] is None:
            self.round["placed_at"] = self.clock.video

    def _placed(self, votes, i: int, was, now, name: str, twin: bool) -> None:
        r, vt = self.round, self.clock.video
        person = r["people"][i]
        if name == "list" and votes._own(gold_only=True) == i:
            name = "own"                    # the top row, taken without looking for the portrait
        row = off = None
        if now is not None and self.hud_frame is not None:
            row, off = list_row(now, self.hud_frame.shape[1], self.hud_frame.shape[0], votes.size)
        entry = {"at": vt, "step": name, "twin": bool(twin), "look": r["hud"]["looks"],
                 "hud": None if now is None else [round(float(v), 4) for v in now], "row": row, "off": off,
                 "name": None if now is None else self._name_check(votes, i, now)}
        if was is None and person["at"] is None:
            person.update(entry)
            self.kits_placed[i] = [kit(row) for row in votes.board().rows]
        else:                               # a place given before is another one now (or gone)
            person["changes"].append(dict(entry, was=None if was is None else [round(float(v), 4) for v in was]))
            person.update(hud=entry["hud"], row=row, off=off)
        self.placed_now.add(i)

    def _name_check(self, votes, i: int, at) -> dict | None:
        """The cross-check (see the head of the file): yes/no only – the texts are dropped here."""
        from fogscout import loadouts
        frame, rec = self.hud_frame, getattr(self.worker, "recognizer", None)
        if frame is None or rec is None:
            return None
        h, w = frame.shape[:2]
        line = votes._people[i].get("line") or ""
        part = loadouts.name_box(frame, loadouts.hud_name_box(at, w, h))
        try:
            read = rec.text(rec.probs(part)) if part is not None else ""
        except Exception:
            read = ""
        if not read:
            return {"read": False, "line": bool(line)}
        grid = loadouts.list_grid(w, h, votes.size)
        others = [j + 1 for j, q in enumerate(votes._people)
                  if j != i and q.get("line") and name_fits(read, q["line"], grid)]
        return {"read": True, "line": bool(line), "fits": name_fits(read, line, grid), "others": others}

    def flush(self) -> None:
        """After a tick: the picture of a HUD look that placed someone; the look's pictures are let go."""
        r = self.round
        if (self.placed_now and self.hud_frame is not None and self.pictures and r is not None
                and len(r["pictures"]) < PICTURES_KEPT):
            name = f"r{r['n']}-hud-{self.clock.video:07.1f}.jpg"
            if save_picture(os.path.join(self.pictures, name), self._hud_picture(r, self.hud_frame)):
                r["pictures"].append(name)
                self.files.append(name)
        self.placed_now = set()
        self.hud_frame = self.menu_last = None
        self.lines = []

    def _hud_picture(self, r: dict, frame):
        """DBD's survivor list cut from the look, each survivor placed so far named beside its row."""
        from fogscout import loadouts
        h, w = frame.shape[:2]
        gx, gy, step, side = loadouts.list_grid(w, h, self.votes.size if self.votes is not None else 1.0)
        ys = [gy] + [p["hud"][1] for p in r["people"] if p["hud"]]
        part, _left, top = cut(frame, gx * w - 2.2 * side * h, (min(ys) - 1.4 * side) * h,
                               gx * w + 8.5 * side * h, (max(ys + [gy + 3 * step]) + 1.4 * side) * h)
        labels = [((gy + k * step) * h - top - 16, f"Liste Zeile {k + 1}", False) for k in range(4)]
        for i, p in enumerate(r["people"]):
            if p["hud"]:
                new = " NEU" if i in self.placed_now else ""
                labels.append((p["hud"][1] * h - top + 8,
                               f"S{i + 1}{' eigener' if p['own'] else ''}: {STEP_LABELS.get(p['step'], '?')}{new}",
                               bool(new)))
        return labelled(part, labels, left=False)

    # ---- a round's end
    def closed(self, votes, why: str) -> None:
        """The round's survivors are let go (a new map) or the video is over."""
        r = self.round
        if r is None:
            return
        self._describe(votes)
        shown = votes.board().rows
        for i, kits in self.kits_placed.items():
            # the loadout shown at a survivor's row at the end against the ones counted when it got the row: in
            # how many slots it is still its own, and in how many, at most, another survivor's of then
            same = [same_slots(kit(shown[i]), known) for known in kits]
            r["people"][i]["shown"] = {"own": same[i] if i < len(same) else 0,
                                       "differs": other_slots(kit(shown[i]), kits[i]) if i < len(kits) else 0,
                                       "other": max((n for j, n in enumerate(same) if j != i), default=0)}
        self.kits_placed = {}
        r["all_placed"] = bool(votes.placed)
        r["end"], r["end_vt"] = why, self.clock.video
        if r["placed_at"] is not None:
            r["took_s"] = round(r["placed_at"] - r["menu"]["first"], 2)
        r["tally"] = dict(getattr(self.worker, "loadout_menu_tally", None) or {})
        if self.pictures and self.menu_best is not None:
            _rows, part, labels = self.menu_best
            name = f"r{r['n']}-menu.jpg"
            if save_picture(os.path.join(self.pictures, name), labelled(part, labels)):
                r["pictures"].insert(0, name)
                self.files.append(name)
        self.round = self.menu_best = None
        self.known = []


# ---------------------------------------------------------------- one replay
class LoadoutReplay(mr.Replay):
    """One recording through the live path of the program's loop (see the head of the file)."""

    def __init__(self, root: str, data_dir: str, clock=None, assume_at=None, languages=None, alive=lambda: True,
                 pictures: str | None = None):
        super().__init__(root, data_dir, clock, assume_at, languages, alive)
        self.settings.set("window_capture", False)      # no Windows Graphics Capture of anything
        self.watch = Watch(self.clock, pictures)
        self.spans, self.span_count, self.open_s = [], 0, 0.0
        self.open_since = None
        self.boards = 0                     # boards the worker posted for the App

    def build(self):
        from fogscout import worker
        w = worker.DetectionWorker(self.root, self.settings, self.catalog, self.posted, data_dir=self.data_dir)
        w.loadouts_wanted = True            # App._loadouts_want with the element on
        self.watch.worker = w
        return w

    def stand_ins(self, source) -> dict:
        from fogscout import capture, loadouts
        window = capture.GameWindow(hwnd=STAND_IN_WINDOW, title="", left=0, top=0, width=source.width,
                                    height=source.height)
        return dict(time=self.clock, ScreenGrabber=lambda: Screen(source),
                    find_game_window=lambda known=None: window, foreground_root=lambda: window.hwnd,
                    cursor_state=lambda: None, windows_above=lambda hwnd, limit=500: [],
                    loadouts=Wrapped(loadouts, **self.loadout_spies()), **self.spies())

    def loadout_spies(self) -> dict:
        """Subclasses of the program's menu reader, votes and HUD finder that only write down what the program's
        own methods did."""
        from fogscout import loadouts
        watch = self.watch

        class Reader(loadouts.Reader):
            def read(self, frame, text=None, avoid=()):
                watch.lines = []
                board = super().read(frame, text=text, avoid=avoid)
                watch.menu_look(frame, board)
                return board

            @staticmethod
            def _lines(frame, rows, pitch, text, every=False):
                places = [row.line for row in rows]     # each row's place – the text of its line comes after
                out = loadouts.Reader._lines(frame, rows, pitch, text, every)
                watch.lines.append((places, pitch, out))
                return out

        class Votes(loadouts.Votes):
            def __init__(self):
                super().__init__()
                watch.votes = self

            def _who(self, face, index, used=frozenset(), own=False, perks=()):
                who = super()._who(face, index, used, own, perks)
                watch.row_who[index] = who
                return who

            def note(self, board):
                watch.row_who = {}
                watch.kits = [kit(row) for row in self.board().rows]
                watch.before = [(p["face"], p["index"]) for p in self._people]
                changed = super().note(board)
                watch.noted(self, board)
                return changed

            def place(self, found, grid=None):
                with watch.step(self, "grid"):
                    return super().place(found, grid)

            def place_on_list(self, found, grid):
                with watch.step(self, "list"):
                    return super().place_on_list(found, grid)

            def _eliminate(self, grid):
                with watch.step(self, "elimination"):
                    return super()._eliminate(grid)

            def place_by_names(self, read, grid):
                watch.names_read(read)
                with watch.step(self, "names"):
                    return super().place_by_names(read, grid)

            def place_last(self, who, scores):
                with watch.step(self, "last"):
                    return super().place_last(who, scores)

            def reset(self):
                watch.closed(self, "neue Runde")
                super().reset()

        class HudFinder(loadouts.HudFinder):
            def find(self, frame, faces, menu_side, scales=loadouts.HUD_SCALES, box=None):
                found = super().find(frame, faces, menu_side, scales, box=box)
                watch.hud_look(frame, found)
                return found

        return {"Reader": Reader, "Votes": Votes, "HudFinder": HudFinder}

    # ---- what is written down
    def failed(self, look: str, text: str) -> None:
        self.error_count += 1
        if len(self.errors) < mr.ERRORS_KEPT:
            self.errors.append({"vt": self.clock.video, "look": look, **kind_and_place(text)})

    def between(self) -> None:
        super().between()
        self.watch.flush()
        now, is_open = self.clock.video, bool(self.worker.menu_open)
        if is_open and self.open_since is None:
            self.open_since = now
        elif not is_open and self.open_since is not None:
            self._span(now)

    def _span(self, now: float) -> None:
        self.span_count += 1
        self.open_s += now - self.open_since
        if len(self.spans) < SPANS_KEPT:
            self.spans.append([self.open_since, now])
        self.open_since = None

    def event(self, kind: str, d: dict, now: float) -> None:
        if kind == "loadouts":
            self.boards += 1                # the App would draw this board; its rows are written down by Watch
        elif kind in ("warn", "error"):
            self.events.append({"vt": now, "kind": kind})       # the text may quote what a look read: left out
        else:
            super().event(kind, d, now)

    def result(self) -> dict:
        if self.watch.votes is not None:
            self.watch.closed(self.watch.votes, "Video zu Ende")
        if self.open_since is not None:
            self._span(self.clock.video)
        t = self.tracker
        return {
            "events": [{k: v for k, v in e.items() if k != "text"} for e in self.events],
            "watched": self.gen > 0, "looks": self.looks,
            "menu": dict(self.watch.menu, spans=self.spans, span_count=self.span_count, open_s=round(self.open_s, 2)),
            "rounds": self.watch.rounds, "boards": self.boards, "pictures": self.watch.files,
            # the outcomes of the menu looks as the worker counts them for its diagnosis (of the last round)
            "tally": dict(getattr(self.worker, "loadout_menu_tally", None) or {}),
            "end_state": None if t is None else {"active": bool(t.active), "ended": bool(t.ended)},
            "tick_errors": self.errors, "tick_error_count": self.error_count,
        }


def quiet_log() -> None:
    """The program's log stays out of the console of this pass (it is written for the user's own log file)."""
    log = logging.getLogger("fogscout")
    if not any(isinstance(h, logging.NullHandler) for h in log.handlers):
        log.addHandler(logging.NullHandler())
    log.propagate = False


def picture_folder(work_dir: str) -> str:
    """The pictures of the recording replayed in ``work_dir`` (``--out``/work/<key>): ``--out``/pictures/<key>."""
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(work_dir))), PICTURE_FOLDER,
                        os.path.basename(os.path.abspath(work_dir)))


def measure(path: str, key: str, params: dict, work_dir: str, assume_at: float | None, threads: int = 3) -> dict:
    """Replay one recording (in a child process of the run); the result line."""
    quiet_log()
    pictures = picture_folder(work_dir) if params.get("pictures") else None

    def make(root, data_dir, **more):
        return LoadoutReplay(root, data_dir, pictures=pictures, **more)

    return mr.measure(path, key, params, work_dir, assume_at, threads, make=make)


# ---------------------------------------------------------------- judging (pure: result lines only)
def judge(result: dict) -> dict:
    """What one replayed recording says about the loadouts: could the menu be checked at all, were all placed, by
    which steps – and what the automatic rules count. Rules of the measurement, nothing of the detection:

    * ``same_row``: two survivors of a round whose places are nearest to the same row of DBD's list (must be 0);
    * ``changed``: a place given once is another one later (must be 0 – the program only fills empty places);
    * ``twin_by_portrait``: a survivor the program held for one of two alike ones (``Votes.twins``) when it was
      placed, placed by anything but a name (must be 0);
    * ``menu_mixed``: rows of a menu look counted for a survivor although they differed from what that survivor
      had before the look and showed more of what another one had (must be 0 – alike survivors taken for each
      other between two looks);
    * ``shown_other``: survivors whose row shows, at the end, something else than they had when the rows were
      given and more of another survivor's loadout of then (must be 0 – the loadouts stand at each other's rows);
    * ``name_differs``: the name read at the row a survivor got does not fit its menu line; ``name_other`` of
      those: another survivor's line fits it – a likely mix-up. ``name_fits`` counts the ones that fit. A survivor
      placed by its name is left out of these (the check would repeat the placing).

    ``perks``: how many of its four perks the program holds for each survivor at the end – what the rows could be
    compared by (a menu read badly shows next to nothing to compare; as the killer the program reads no perks)."""
    if result.get("error"):
        return {"state": "error", "why": str(result["error"])[:120]}
    menu = result.get("menu") or {}
    rounds = [r for r in result.get("rounds") or () if (r.get("menu") or {}).get("looks")]
    out = {"tally": dict(result.get("tally") or {}),
           "menu_looks": int(menu.get("looks") or 0), "menu_read": int(menu.get("read") or 0),
           "menu_spans": int(menu.get("span_count") or 0), "menu_open_s": float(menu.get("open_s") or 0.0),
           "first_read": menu.get("first_read"), "errors": int(result.get("tick_error_count") or 0),
           "loadout_errors": sum(1 for e in result.get("tick_errors") or () if e.get("look") == "Loadouts")}
    out["pictures"] = len(result.get("pictures") or ())
    if not result.get("watched"):
        return dict(out, state="no_round")
    if not rounds:
        return dict(out, state="menu_unread" if out["menu_spans"] or out["menu_looks"] else "no_menu")
    people = [p for r in rounds for p in r["people"]]
    faced = [p for p in people if p.get("face")]
    steps = collections.Counter(p["step"] for p in people if p.get("hud") and p.get("step") is not None)
    same_row = 0
    for r in rounds:
        rows = [p["row"] for p in r["people"] if p.get("hud") and p.get("row") is not None]
        same_row += len(rows) - len(set(rows))
    checked = [p for p in people if p.get("hud") and p.get("step") != "names" and (p.get("name") or {}).get("read")
               and (p.get("name") or {}).get("line")]
    differs = [p for p in checked if not p["name"].get("fits")]
    first = rounds[0]
    out.update(
        state="read", rounds=len(rounds), killer=bool(first.get("killer")),
        people=len(people), faced=len(faced), placed=sum(1 for p in people if p.get("hud")),
        open=sum(1 for p in faced if not p.get("hud")), all_placed=all(r.get("all_placed") for r in rounds),
        took_s=first.get("took_s"), first_menu=(first.get("menu") or {}).get("first"), placed_at=first.get("placed_at"),
        hud_looks=sum((r.get("hud") or {}).get("looks", 0) for r in rounds),
        alike=sum(len(r.get("alike") or ()) for r in rounds), twins=sum(len(r.get("twins") or ()) for r in rounds),
        steps=dict(steps), same_row=same_row, changed=sum(len(p.get("changes") or ()) for p in people),
        twin_by_portrait=sum(1 for p in people if p.get("hud") and p.get("twin") and p.get("step") != "names"),
        menu_mixed=sum(1 for r in rounds for look in (r.get("menu") or {}).get("counted") or ()
                       for row in zip(look["own"], look["differs"], look["other"]) if another_ones(*row)),
        shown_other=sum(1 for p in people if p.get("shown")
                        and another_ones(p["shown"]["own"], p["shown"]["differs"], p["shown"]["other"])),
        name_checked=len(checked), name_fits=len(checked) - len(differs), name_differs=len(differs),
        name_other=sum(1 for p in differs if p["name"].get("others")),
        name_unread=sum(1 for p in people if p.get("hud") and p.get("name") is not None and not p["name"].get("read")),
        by_name=steps.get("names", 0),
        perks=[] if first.get("killer") else [int(p.get("perks") or 0) for p in people])
    return out


STATE_WORDS = {"error": "nicht messbar", "no_round": "nicht prüfbar: keine Runde auf der Anzeige",
               "no_menu": "nicht prüfbar: kein Pausenmenü gesehen",
               "menu_unread": "Menü offen, aber kein Board gelesen", "read": "Menü gelesen"}

NOT_SHOWN = """Was die Wiederholung nicht zeigt (gilt für jede Zahl darunter):
- Den Mauszeiger. Das Menü gilt als offen, solange das Programm selbst „QUIT“ unten rechts liest (sein Weg für
  Controller) und 1,5 s danach – live mit Maus folgt es dem Zeiger: früher offen, früher wieder zu.
- Die eigenen Fenster im Bild werden nicht geschwärzt (live kennt der Worker ihre Plätze).
- Ob eine Zuordnung stimmt, sagt keine Zahl sicher: „Name passt“ vergleicht nur, was das Programm selbst an der
  Zeile liest, mit seiner Menü-Zeile. Das Urteil fällt an den Bildern."""


def twin_group(key: str, twins: dict | None, sure: bool) -> str:
    """Which recordings a line counts with: "gleich" (the match data list survivors with the same character),
    "ohne" (match data known, none alike), "unbekannt" (no table, or no match data for the recording)."""
    if twins is None:
        return "unbekannt"
    if key in twins:
        return "gleich"
    return "ohne" if sure else "unbekannt"


def summarise(items: list, results: dict, twins: dict | None = None) -> tuple:
    """(the summary as text, one line per measured recording – by start time, no file name, no player name)."""
    rows = []
    for it in items:
        res = results.get(it.key)
        if res is None:
            continue
        tw = (twins or {}).get(it.key) or {}
        video, perf = res.get("video") or {}, res.get("perf") or {}
        rows.append(dict(judge(res), key=it.key, when=logic.when(it.t), group=twin_group(it.key, twins, it.sure),
                         role=tw.get("role") or it.true.get("role") or it.role or "", shape=tw.get("shape") or "",
                         own_twin=bool(tw.get("own_twin")), size=f"{video.get('w', 0)}×{video.get('h', 0)}",
                         seconds=float(video.get("seconds") or 0.0), wall_s=float(perf.get("wall_s") or 0.0)))
    lines = [f"Loadouts an eigenen Aufnahmen: {len(rows)} gemessen.", "", NOT_SHOWN, ""]
    for group, title in (("gleich", "Mit gleichen Survivorn laut Match-Daten"), ("ohne", "Ohne gleiche Survivor"),
                         ("unbekannt", "Ohne Angabe")):
        part = [r for r in rows if r["group"] == group]
        if part:
            lines += group_lines(title, part) + [""]
    if rows:
        lines += ["Je Aufnahme (S1 … = Survivor in der Reihenfolge, in der das Menü sie zuerst zeigte):"]
        lines += [row_line(r) for r in rows]
        video_s, wall_s = sum(r["seconds"] for r in rows), sum(r["wall_s"] for r in rows)
        if wall_s > 0:
            lines += ["", f"Durchsatz: {video_s / 3600:.2f} h Video in {wall_s / 60:.1f} min Rechenzeit der Läufe "
                          f"zusammen = {video_s / wall_s:.1f}× Echtzeit je Lauf."]
    return "\n".join(lines), rows


def group_lines(title: str, rows: list) -> list:
    states = collections.Counter(r["state"] for r in rows)
    read = [r for r in rows if r["state"] == "read"]
    out = [f"{title}: {len(rows)} Aufnahmen",
           "  " + " · ".join(f"{STATE_WORDS[s]}: {states[s]}" for s in STATE_WORDS if states[s])]
    if not read:
        return out
    steps = collections.Counter()
    for r in read:
        steps.update(r["steps"])
    took = [r["took_s"] for r in read if r.get("took_s") is not None]
    out += [f"  Menü gelesen in {len(read)}: alle platziert in {sum(1 for r in read if r['all_placed'])}, "
            f"am Ende offen in {sum(1 for r in read if not r['all_placed'])} "
            f"({sum(r['open'] for r in read)} Survivor ohne Zeile von {sum(r['faced'] for r in read)} mit Porträt)",
            f"  Gleiche Porträts laut Programm: in {sum(1 for r in read if r['alike'])} Aufnahmen "
            f"({sum(r['alike'] for r in read)} Paare), in {sum(1 for r in read if not r['alike'])} keines; "
            f"als Gleiche behandelt (Votes.twins): {sum(r['twins'] for r in read)} Survivor",
            "  Schritte: " + (" · ".join(f"{STEP_WORDS.get(s, s)} {n}" for s, n in steps.most_common()) or "–"),
            "  Regeln: zwei Survivor auf derselben Zeile " + str(sum(r["same_row"] for r in read))
            + " · Zuordnung später geändert " + str(sum(r["changed"] for r in read))
            + " · als Gleicher ohne Namen platziert " + str(sum(r["twin_by_portrait"] for r in read)),
            "  Menü-Zeilen einem Survivor gezählt, obwohl sie das Loadout eines anderen zeigten: "
            f"{sum(r['menu_mixed'] for r in read)} (in {sum(1 for r in read if r['menu_mixed'])} Aufnahmen) · "
            "am Ende steht an der Zeile das Loadout eines anderen: "
            f"{sum(r['shown_other'] for r in read)} Survivor (in {sum(1 for r in read if r['shown_other'])} Aufnahmen)",
            f"  Gegenprobe Name an der zugewiesenen Zeile ({sum(r['name_checked'] for r in read)} lesbar, ohne die "
            f"über den Namen platzierten {sum(r['by_name'] for r in read)}): passt "
            f"{sum(r['name_fits'] for r in read)}, passt nicht {sum(r['name_differs'] for r in read)} "
            f"(davon passt die Zeile eines anderen: {sum(r['name_other'] for r in read)}); nicht lesbar "
            f"{sum(r['name_unread'] for r in read)}"]
    held = collections.Counter(n for r in read for n in r["perks"])
    if held:
        out.append("  Perks, die das Programm am Ende je Survivor hält (ohne Killer-Menüs): "
                   + " · ".join(f"{n} von 4: {held[n]} Survivor" for n in sorted(held, reverse=True)))
    if took:
        out.append(f"  Erster Menü-Blick bis alle platziert: Median {statistics.median(took):.0f} s, "
                   f"kürzeste {min(took):.0f} s, längste {max(took):.0f} s ({len(took)} Aufnahmen)")
    return out


def row_line(r: dict) -> str:
    head = f"  {r['when']} · {r['size']}"
    if r.get("role") or r.get("shape"):
        head += f" · {r.get('role') or '?'} {r.get('shape') or ''}".rstrip() + (" (eigener doppelt)" if r["own_twin"] else "")
    if r["state"] != "read":
        why = f" ({r['why']})" if r.get("why") else ""
        if r["state"] == "menu_unread":     # the worker's own words for what its looks found
            why = (f" ({r['menu_looks']} Blicke: " + ", ".join(f"{k} {n}" for k, n in sorted(r["tally"].items())) + ")"
                   + (f" · {r['pictures']} Bilder" if r.get("pictures") else ""))
        return f"{head} · {STATE_WORDS[r['state']]}{why}"
    steps = ", ".join(f"{STEP_WORDS.get(s, s)} {n}" for s, n in sorted(r["steps"].items(), key=lambda kv: -kv[1]))
    took = "–" if r.get("took_s") is None else f"{r['took_s']:.0f} s"
    flags = [f"{word} {r[field]}" for field, word in (("same_row", "DIESELBE ZEILE"), ("changed", "GEÄNDERT"),
                                                      ("twin_by_portrait", "GLEICHER OHNE NAMEN"),
                                                      ("menu_mixed", "MENÜ-ZEILEN VERTAUSCHT GEZÄHLT"),
                                                      ("shown_other", "LOADOUT EINES ANDEREN AN DER ZEILE"),
                                                      ("name_differs", "NAME PASST NICHT"),
                                                      ("loadout_errors", "FEHLER IM LOADOUT-BLICK")) if r.get(field)]
    return (f"{head} · Menü {r['menu_read']}/{r['menu_looks']} Blicke gelesen, ab {r['first_menu']:.0f} s · "
            f"platziert {r['placed']}/{r['people']}" + ("" if r["all_placed"] else " OFFEN")
            + f" nach {took} · gleiche Porträts {r['alike']} · {steps or 'kein Schritt'}"
            + f" · Name passt {r['name_fits']}/{r['name_checked']}"
            + (" · Perks gehalten " + "/".join(str(n) for n in r["perks"]) if r["perks"] else "")
            + (" · " + ", ".join(flags) if flags else ""))


# ---------------------------------------------------------------- the commands
def cmd_run(args) -> int:
    from fogscout import paths
    if mr.inside_folder(args.out, ROOT):
        print("--out liegt im Repository: Bilder aus Aufnahmen zeigen Spielernamen und kommen dort nie hin.")
        return 2
    if mr.inside_folder(args.out, args.recordings):
        print("--out liegt im Aufnahmeordner: dorthin wird nie geschrieben.")
        return 2
    # whatever of the program asks for the per-user data folder gets one below --out, never the user's own
    os.environ.setdefault(paths.ENV, os.path.join(os.path.abspath(args.out), "data"))
    params = {"pass": "loadouts", "pass_v": PASS_VERSION, "rate": int(args.rate),
              "assume_after": float(args.assume_after), "pictures": not args.no_pictures}
    return mr.cmd_run(args, job=measure, table=TABLE, params=params)


def cmd_summary(args) -> int:
    if mr.inside_folder(args.out, args.recordings) or mr.inside_folder(args.out, ROOT):
        print("--out liegt im Aufnahmeordner oder im Repository: dorthin wird nie geschrieben.")
        return 2
    items = mr.load_items(args)
    results = logic.load_results(os.path.join(args.out, TABLE))
    twins = None
    if args.twins:
        twins = {logic.key_of(d["t"]): d for d in logic.read_jsonl(args.twins) if isinstance(d.get("t"), (int, float))}
    text, rows = summarise(items, results, twins)
    print(text)
    with open(os.path.join(args.out, SUMMARY_FILE), "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    with open(os.path.join(args.out, JUDGED_TABLE), "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Element „Loadouts“ gegen eigene Aufnahmen messen")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def tables(p):
        p.add_argument("--recordings", required=True, help="Aufnahmeordner (wird nur gelesen)")
        p.add_argument("--index", help="Index-Datei (Standard: fogscout-recordings.jsonl im Aufnahmeordner)")
        p.add_argument("--truth", help="Wahrheitstabelle (JSON-Zeilen, Schlüssel t)")
        p.add_argument("--inventory", help="Bestandsaufnahme (JSON-Zeilen, Schlüssel t)")
        p.add_argument("--out", required=True, help="Ausgabeordner (ausserhalb von Aufnahmeordner und Repository)")

    p = sub.add_parser("run", help="messen (fortsetzbar)")
    tables(p)
    p.add_argument("--keys", help="nur diese Aufnahmen (t, durch Komma getrennt)")
    p.add_argument("--threads", type=int, default=8, help="Threads zusammen (Standard 8)")
    p.add_argument("--decoder-threads", type=int, default=3, help="ffmpeg-Threads je Lauf (Standard 3)")
    p.add_argument("--rate", type=int, default=5,
                   help="Bilder je Sekunde aus dem Video = scans_per_second des Programms (Standard 5)")
    p.add_argument("--assume-after", type=float, default=logic.ASSUME_AFTER_S,
                   help="Sekunden ohne Banner, nach denen die Map als angezeigt gilt")
    p.add_argument("--retry", action="store_true", help="nicht messbare Aufnahmen erneut versuchen")
    p.add_argument("--no-pictures", action="store_true", help="keine Bilder für das Urteil schreiben")
    p.add_argument("--priority", choices=sorted(mr.PRIORITIES), default="idle",
                   help="Prozesspriorität: idle (niedrigste, Standard) oder below (niedriger als normal)")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("summary", help="Ergebnisliste dieses Durchgangs auswerten")
    tables(p)
    p.add_argument("--twins", help="Tabelle der Aufnahmen mit gleichen Survivorn (JSON-Zeilen: t, role, shape, own_twin)")
    p.set_defaults(func=cmd_summary)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
