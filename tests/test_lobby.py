"""Lobby button, waiting time and role (lobby.py) – on crops of the user's screenshots (3440×1440)."""
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import lobby  # noqa: E402
from fogscout.lobby import Found, LobbyView, QueueTracker  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tests", "data", "lobby")
W, H = 3440, 1440


@pytest.fixture(scope="module")
def reader():
    pytest.importorskip("onnxruntime")
    from fogscout.ocr import Recognizer
    return lobby.LobbyReader(Recognizer(os.path.join(ROOT, "models", "ch_PP-OCRv4_rec_infer.onnx")))


def view(reader, name):
    return reader.read(cv2.imread(os.path.join(DATA, name + ".jpg")), W, H)


@pytest.mark.parametrize("name, button, kind, role, elapsed", [
    ("k_play", "play", "play", None, None),
    ("k_play_nurse", "play", "play", None, None),
    ("s_play", "play", "play", None, None),
    ("k_search_grizzly", "cancel", "search", "killer", 6),
    ("k_search_hb", "cancel", "search", "killer", 0),
    ("k_search_loadout", "cancel", "search", "killer", 7 * 60 + 29),   # search goes on in the loadout menu
    ("k_search_nurse", "cancel", "search", "killer", 2),
    ("s_search", "cancel", "search", "survivor", 0),
    ("k_ready", "ready", "lobby", "killer", None),
    ("s_ready", "ready", "lobby", "survivor", None),
    ("s_readied", "cancel", "lobby", "survivor", None),                 # CANCEL again, but no EST.
    ("s_readied_red", "cancel", "lobby", "survivor", None),
    ("custom_ready", "ready", "custom", None, None),                    # nothing below the button
    ("k_match", None, None, None, None),
    ("s_match", None, None, None, None),
    ("loading", None, None, None, None),
    ("k_result", None, None, None, None),
    ("s_result", None, None, None, None),
])
def test_lobby_button(reader, name, button, kind, role, elapsed):
    v = view(reader, name)
    assert (v.button, v.kind, v.role, v.elapsed) == (button, kind, role, elapsed), (v.fit, v.name, v.time_text)


@pytest.mark.parametrize("name, role", [("k_result", "killer"), ("s_result", "survivor"), ("k_match", None),
                                        ("s_match", None), ("loading", None), ("k_play", None)])
def test_result_screen_role(reader, name, role):
    assert reader.result_role(cv2.imread(os.path.join(DATA, name + ".result.jpg"))) == role


def test_zones_are_inside_the_window_and_scale():
    x, y, w, h = lobby.corner_box(W, H)
    assert x > 2400 and x + w <= W and y + h <= H                         # at the real right window edge
    x2, y2, w2, h2 = lobby.corner_box(2560, 1440)                          # 16:9 monitor: same size
    assert (w2, h2) == (w, h) and x2 == x - 880
    assert lobby.corner_box(1920, 1080)[2] == pytest.approx(w * 0.75, abs=2)
    assert reader_free_empty()


def test_a_window_narrower_than_16_9_reads_the_lobby_at_the_bottom(reader):
    """1.8.61 (user screenshot, DBD windowed 1714×1360, a custom lobby with Mephisto): the menus scale to the window
    width and stay at the bottom edge – the zones measured as shares of the full height looked 200 px too high and
    found no button. Now from the bottom in 16:9 heights; 16:9 and wider unchanged."""
    w, h = 1714, 1360
    v = reader.read(cv2.imread(os.path.join(DATA, "narrow_custom_cancel.jpg")), w, h)
    assert (v.button, v.killer, v.kind) == ("cancel", "The Nurse", "lobby") and "03" in v.time_text
    assert lobby.crossplay_off(cv2.imread(os.path.join(DATA, "narrow_crossplay_off.png")), w, h) is True
    x, y, bw, bh = lobby.corner_box(w, h)
    assert y > 1200 and y + bh <= h and x + bw <= w
    for size in ((3440, 1440), (2560, 1440), (1920, 1080)):           # no lift where the picture is 16:9 or wider
        vw = min(size[0], size[1] * 16 / 9)
        assert lobby.corner_box(*size)[1] == int(lobby.BUTTON_ZONE[2] * size[1]) and vw * 9 / 16 == size[1]


def reader_free_empty():
    r = lobby.LobbyReader.__new__(lobby.LobbyReader)
    return r.read(np.zeros((0, 0, 3), np.uint8), W, H).button is None


# ------------------------------------------------------------------ queue logic
def V(kind, role=None, elapsed=None):
    """A LobbyView that the reader would produce for this state."""
    name = "THE NURSE" if role == "killer" else ""
    if kind == "play":
        return LobbyView("play", 0.0)
    if kind == "search":
        t = f"{elapsed // 60}:{elapsed % 60:02d} EST. 4:16" if elapsed is not None else "EST. 4:16"
        return LobbyView("cancel", 0.0, name, t)
    if kind == "lobby":
        return LobbyView("ready", 0.0, name, "00:59")
    if kind == "readied":
        return LobbyView("cancel", 0.0, name, "00:34")
    if kind == "custom":
        return LobbyView("ready", 0.0, "", "")
    return None


def run(q, looks):
    out = []
    for t, v in looks:
        out += q.update(v, t)
    return out


def test_search_to_lobby_measures_the_wait():
    q = QueueTracker()
    ev = run(q, [(0, V("play")), (1, V("play")), (10, V("search", "killer", 0)), (11, V("search", "killer", 1)),
                 (50, None), (80, None),                                         # loadout/store: no button
                 (130, V("search", "killer", 120)), (200, V("lobby", "killer")), (201, V("lobby", "killer"))])
    assert ("search",) in ev and ("role", "killer") in ev
    found = [e[1] for e in ev if e[0] == "found"][0]
    assert found.role == "killer" and found.wait == pytest.approx(190, abs=1)
    assert q.take(400) == found and q.take(401) is None                        # handed out once


def test_start_missed_uses_dbd_counter():
    q = QueueTracker()
    ev = run(q, [(1000, V("search", "survivor", 300)), (1001, V("search", "survivor", 301)),
                 (1100, V("readied", "survivor")), (1101, V("readied", "survivor"))])
    found = [e[1] for e in ev if e[0] == "found"][0]
    assert found.wait == pytest.approx(400, abs=1) and found.role == "survivor"


def test_one_misread_does_not_end_a_search():
    q = QueueTracker()
    run(q, [(0, V("search", "killer", 0)), (1, V("search", "killer", 1)), (2, V("play")), (3, V("search", "killer", 3))])
    assert q.state == "search"


def test_cancelled_search_is_dropped():
    q = QueueTracker()
    ev = run(q, [(0, V("search", "killer", 0)), (1, V("search", "killer", 1)), (60, V("play")), (61, V("play"))])
    assert ("cancel",) in ev and q.state == "idle" and q.found is None


def test_custom_game_has_no_wait_and_no_role():
    q = QueueTracker()
    ev = run(q, [(0, V("custom")), (1, V("custom"))])
    found = [e[1] for e in ev if e[0] == "found"][0]
    assert found == Found(0, None, None, custom=True)


def test_a_second_custom_game_in_the_same_lobby_is_found_again():
    """1.8.43 (QA audit; user plays custom games with bots): after a custom match DBD returns straight to the same
    custom lobby – no PLAY screen between. Before, the state stayed "custom", no second "found" came and the round
    was stored as a public one. The map banner (round_started) uses the lobby up; the next looks find it again."""
    q = QueueTracker()
    ev = run(q, [(0, V("custom")), (1, V("custom"))])
    assert [e[1].custom for e in ev if e[0] == "found"] == [True]
    q.round_started()                                                           # the banner of round 1
    ev = run(q, [(700, None), (900, V("custom")), (901, V("custom"))])          # match, then the same lobby again
    found = [e[1] for e in ev if e[0] == "found"]
    assert len(found) == 1 and found[0].custom and found[0].wait is None and not any(e[0] == "left" for e in ev)
    # a public round: after the banner the PLAY screen does not say "left" (the lobby was used, not left)
    q = QueueTracker()
    run(q, [(0, V("search", "killer", 0)), (1, V("search", "killer", 1)), (60, V("lobby", "killer")),
            (61, V("lobby", "killer"))])
    q.round_started()
    ev = run(q, [(900, V("play")), (901, V("play"))])
    assert ev == [] and q.state == "idle"


def test_lobby_before_its_countdown_is_no_custom_game():
    """1.64.4 (user diagnosis: "Zustand custom" in a normal match): READY with nothing below right after a search
    is the found lobby before its countdown starts – with the wait; in a lobby (someone left, countdown stopped)
    it stays a lobby. Only without a search before is it a custom game."""
    q = QueueTracker()
    ev = run(q, [(0, V("search", "survivor", 0)), (1, V("search", "survivor", 1)),
                 (90, V("custom")), (91, V("custom")),                         # READY, no countdown yet
                 (100, V("lobby", "survivor")), (130, V("custom")), (131, V("custom"))])
    found = [e[1] for e in ev if e[0] == "found"]
    assert len(found) == 1 and not found[0].custom and found[0].wait == pytest.approx(90, abs=1)
    assert found[0].role == "survivor" and q.state == "lobby"


def test_an_instant_lobby_after_play_is_no_custom_game():
    """1.5.5 (user: farming rounds with cross-play off were counted as custom games): the search lasted under
    two looks, so READY with nothing below came without a confirmed search – right after the PLAY screen or a
    single search look it is a public lobby (with the wait from DBD's own counter and the cross-play state)."""
    q = QueueTracker()
    one_search = LobbyView("cancel", 0.0, "", "0:11 EST. 0:00", crossplay_off=True)
    ev = run(q, [(0, LobbyView("play", 0.0, crossplay_off=True)), (1, LobbyView("play", 0.0, crossplay_off=True)),
                 (2, one_search), (3, V("custom")), (4, V("custom")), (5, V("custom"))])
    found = [e[1] for e in ev if e[0] == "found"]
    assert len(found) == 1 and not found[0].custom and found[0].crossplay_off is True
    assert found[0].wait == pytest.approx(12, abs=1) and found[0].role == "survivor" and q.state == "lobby"
    q2 = QueueTracker()                                                      # PLAY -> READY, no search look seen
    ev = run(q2, [(0, V("play")), (1, V("play")), (2, V("custom")), (3, V("custom"))])
    found = [e[1] for e in ev if e[0] == "found"]
    assert len(found) == 1 and not found[0].custom and found[0].wait is None and found[0].role == "survivor"
    q3 = QueueTracker()                                                      # a real custom game: other screens between
    ev = run(q3, [(0, V("play")), (1, V("play")), (2, None), (3, None), (4, None), (5, V("custom")), (6, V("custom"))])
    assert [e[1] for e in ev if e[0] == "found"] == [Found(5, None, None, custom=True)]
    q4 = QueueTracker()                                                      # READY out of nowhere: still custom
    ev = run(q4, [(0, V("custom")), (1, V("custom"))])
    assert [e[1] for e in ev if e[0] == "found"] == [Found(0, None, None, custom=True)]


def test_lobby_without_seen_search_has_no_wait():
    q = QueueTracker()
    ev = run(q, [(0, V("lobby", "survivor")), (1, V("lobby", "survivor"))])
    assert [e[1] for e in ev if e[0] == "found"][0].wait is None


def test_old_lobby_is_not_used():
    q = QueueTracker()
    run(q, [(0, V("lobby", "killer")), (1, V("lobby", "killer"))])
    assert q.take(5000) is None


def test_elapsed_parsing():
    assert LobbyView("cancel", 0, "", "7:29 EST. 0:-01").elapsed == 449
    assert LobbyView("cancel", 0, "", "0:00 EST.4:39").elapsed == 0
    assert LobbyView("cancel", 0, "", "00:34").elapsed is None
    assert LobbyView("ready", 0, "", "00:：53").kind == "lobby"
    assert LobbyView("cancel", 0, "专M", "0:00 EST. 0:-01").role == "survivor"   # OCR noise is no name


def test_killer_lobby_after_ready():
    """Killer lobby: READY „THE NURSE 00:56“, after pressing it CANCEL „THE NURSE 00:49“ (no EST.)."""
    assert (LobbyView("ready", 0, "THE NURSE", "00:56").kind, LobbyView("ready", 0, "THE NURSE", "00:56").role) == \
        ("lobby", "killer")
    v = LobbyView("cancel", 0, "THE NURSE", "00:49")
    assert (v.kind, v.role, v.elapsed) == ("lobby", "killer", None)


STRIP_AT = (76, 259)       # where the strips were cut from the 3440×1440 recordings (x, y of the top left corner)


@pytest.mark.parametrize("name, role", [("k_result_old", "killer"), ("s_result_old", "survivor"),
                                        ("k_result_new", "killer"), ("s_result_new", "survivor")])
def test_the_result_zone_holds_the_category_headers_before_and_after_the_move(reader, name, role):
    """1.57.140 (video test of own recordings): since a DBD patch about 27.11.2026 the category headers of the
    result screen sit ~27 px lower – the old zone read no role there. Strips of real result screens (old: 15.11./
    08.11., new: 30.11./01.12.) at their place in a full screen, cut with result_box as the worker does."""
    frame = np.zeros((H, W, 3), np.uint8)
    strip = cv2.imread(os.path.join(DATA, name + ".strip.jpg"))
    x, y = STRIP_AT
    frame[y:y + strip.shape[0], x:x + strip.shape[1]] = strip
    rx, ry, rw, rh = lobby.result_box(W, H)
    assert x <= rx and rx + rw <= x + strip.shape[1] and y <= ry and ry + rh <= y + strip.shape[0]
    assert reader.result_role(frame[ry:ry + rh, rx:rx + rw]) == role


def test_result_role_with_our_overlay_blacked_out(reader):
    """The map overlay in the left bar covers the first category (BRUTALITY) – three words still do."""
    for name, role in (("k_result", "killer"), ("s_result", "survivor")):
        img = cv2.imread(os.path.join(DATA, name + ".result.jpg"))
        img[:, :423 - lobby.result_box(W, H)[0]] = 0
        assert reader.result_role(img) == role


def test_reminder_when_countdown_runs_out_without_ready():
    q = QueueTracker()
    lob = lambda s: LobbyView("ready", 0, "", f"00:{s:02d}")               # noqa: E731
    ev = run(q, [(0, V("search", "survivor", 0)), (1, V("search", "survivor", 1)), (50, lob(59)), (51, lob(58)),
                 (80, lob(20)), (95, lob(14)), (96, lob(13)), (97, lob(12))])
    assert [e for e in ev if e[0] == "remind"] == [("remind", 14)]           # once per lobby
    q2 = QueueTracker()                                                      # READY pressed: CANCEL, no reminder
    ev2 = run(q2, [(0, lob(59)), (1, lob(58)), (2, LobbyView("cancel", 0, "", "00:10"))])
    assert not [e for e in ev2 if e[0] == "remind"]
    assert LobbyView("ready", 0, "", "00:53").countdown == 53 and LobbyView("play", 0).countdown is None


# ------------------------------------------------------------------ own killer
@pytest.mark.parametrize("name, killer", [("k_search_hb", "The Hillbilly"), ("k_search_nurse", "The Nurse"),
                                          ("k_search_loadout", "The Hillbilly"), ("k_ready", "The Hillbilly"),
                                          ("k_search_grizzly", "The Oni"), ("s_search", ""),
                                          ("s_ready", ""), ("custom_ready", ""), ("k_play", "")])
def test_killer_name(reader, name, killer):
    assert view(reader, name).killer == killer


def test_killer_missing_from_the_list_is_kept_as_read(reader, monkeypatch):
    """A new killer must never be taken for a listed one (like unknown maps)."""
    monkeypatch.setattr(lobby, "KILLERS", tuple(k for k in lobby.KILLERS if k != "The Nurse"))
    r = lobby.LobbyReader(reader.rec)
    assert view(r, "k_search_nurse").killer == "The Nurse"                  # read text, not the lexicon
    assert r.killers.strings and "THENURSE" not in r.killers.strings
    assert lobby.plain_name("THE  NEW-ONE!") == "The New One"
    assert lobby.killer_label_en("The Nurse") == "Nurse" and lobby.killer_label("Frank Stone") == "Frank Stone"
    # 1.50: shown in the language of the user interface (German in the tests), English for Discord/YouTube
    assert lobby.killer_label("The Nurse") == "Krankenschwester" and lobby.killer_label("The Shape") == "Wandler"


def K(kind, name, elapsed=None):
    """A killer's LobbyView with the name as the reader matched it."""
    v = V(kind, "killer", elapsed)
    v.name, v.killer = name.upper(), name
    return v


def test_unlisted_skin_is_kept_and_can_be_assigned(reader, monkeypatch):
    monkeypatch.setattr(lobby, "SKINS", {})
    r = lobby.LobbyReader(reader.rec)
    name = view(r, "k_search_grizzly").killer
    assert name.replace(" ", "").lower() == "murderousgrizzly"             # as read, not a wrong killer
    assert lobby.resolve_killer(name, {"MURDEROUSGRIZZLY": "The Oni"}) == "The Oni"
    assert lobby.resolve_killer(name, {}) == name and lobby.resolve_killer("", {"X": "Y"}) == ""
    assert all(k in lobby.KILLERS for k in lobby.SKINS.values())


def test_found_lobby_carries_the_killer():
    q = QueueTracker()
    ev = run(q, [(0, K("search", "The Nurse", 0)), (1, K("search", "The Nurse", 1)),
                 (2, K("search", "The Nurce", 2)),                                  # one misread: majority wins
                 (60, K("lobby", "The Nurse")), (61, K("lobby", "The Nurse"))])
    assert [e[1] for e in ev if e[0] == "found"][0].killer == "The Nurse"
    run(q, [(100, V("play")), (101, V("play"))])
    assert q.killer == ""                                                    # next search starts fresh
    q2 = QueueTracker()                                                      # survivor: never a killer
    ev2 = run(q2, [(0, V("search", "survivor", 0)), (1, V("search", "survivor", 1)), (9, V("lobby")), (10, V("lobby"))])
    assert [e[1] for e in ev2 if e[0] == "found"][0].killer == ""


def test_leaving_a_lobby_drops_it():
    """Lobby found, then back on PLAY (left / dodged): the old lobby must not stick to the next round."""
    q = QueueTracker()
    ev = run(q, [(0, V("search", "killer", 0)), (1, V("search", "killer", 1)), (60, V("lobby", "killer")),
                 (61, V("lobby", "killer")), (90, V("play")), (91, V("play"))])
    assert ("left",) in ev and ("cancel",) not in ev
    assert q.state == "idle" and q.found is None and q.take(100) is None
    q2 = QueueTracker()                                                      # custom game left: same
    assert ("left",) in run(q2, [(0, V("custom")), (1, V("custom")), (5, V("play")), (6, V("play"))])
    q3 = QueueTracker()                                                      # plain PLAY screen: nothing to leave
    assert run(q3, [(0, V("play")), (1, V("play"))]) == []


def test_killer_name_read_with_a_slip_is_still_found():
    """1.61 (user, small window): "HILLILLY" – "THE" and one letter lost, the lexicon fit below KILLER_OK. A name
    very close to one listed name counts for it; a different (new) name stays as read."""
    r = lobby.LobbyReader.__new__(lobby.LobbyReader)
    r._names = list(lobby.KILLERS) + list(lobby.SKINS)
    assert r.fuzzy_killer("HILLILLY") == "The Hillbilly"
    assert r.fuzzy_killer("THE HILLBILY") == "The Hillbilly"
    assert r.fuzzy_killer("TRAPPER") == "The Trapper"
    assert r.fuzzy_killer("THE HUNTER") is None             # a new killer is not taken for the Huntress
    assert r.fuzzy_killer("THE NEW ONE") is None and r.fuzzy_killer("NURS") is None
    # 1.8.58 (user: the Diablo outfits rename the killer): Lilith / Belial / Mephisto count for their killer
    assert [lobby.resolve_killer(n, {}) for n in ("Lilith", "BELIAL", "MEPHSTO")] == \
        ["The Artist", "The Dredge", "The Nurse"]


def test_old_rounds_read_with_a_slip_count_for_the_killer():
    """rounds.jsonl keeps the name as read: "Hillilly" (before 1.61) shows as the Hillbilly; an own assignment
    still wins, a new killer stays as it is."""
    assert lobby.resolve_killer("Hillilly", {}) == "The Hillbilly"
    assert lobby.resolve_killer("Hillilly", {"HILLILLY": "The Nurse"}) == "The Nurse"
    assert lobby.resolve_killer("The Hunter", {}) == "The Hunter"
    assert lobby.resolve_killer("", {}) == ""


# ------------------------------------------------------------------ cross-play (farming rounds, 1.2.20)
@pytest.mark.parametrize("name, expected", [
    ("crossplay_off", True),             # the user's lobby screenshot (2000×837 copy): globe with the red cross
    ("crossplay_on_synthetic", False),   # the same globe with the cross painted over
    ("crossplay_on", False),             # 1.6.2: the user's screenshot with cross-play on – no globe, only "x1.00"
    ("crossplay_off_2", True),           # 1.6.2: the second screenshot, cross-play off
    ("crossplay_none", None),            # ground and fire only
])
def test_crossplay_globe(name, expected):
    img = cv2.imread(os.path.join(DATA, name + ".png"))
    assert lobby.crossplay_off(img, 2000, 837) is expected


def test_crossplay_box_sits_above_the_button_and_scales():
    x, y, w, h = lobby.crossplay_box(W, H)
    bx, by, bw, bh = lobby.corner_box(W, H)
    assert x + w <= W and y + h <= by + 2 and x >= bx                 # above the button, inside its columns
    assert lobby.crossplay_box(1920, 1080)[2] == pytest.approx(w * 0.75, abs=2)
    assert lobby.crossplay_off(np.zeros((h, w, 3), np.uint8), W, H) is None
    red = np.zeros((h, w, 3), np.uint8)
    red[:] = (20, 20, 220)                                             # a red-tinted zone without a globe
    assert lobby.crossplay_off(red, W, H) is None


def test_found_lobby_carries_crossplay_off():
    """The looks while searching decide; the PLAY screen before counts only when none of them could tell."""
    q = QueueTracker()
    play = LobbyView(button="play", crossplay_off=True)
    search = LobbyView(button="cancel", time_text="0:05 EST. 2:00", crossplay_off=True)
    blind = LobbyView(button="cancel", time_text="0:06 EST. 2:00")           # globe hidden (overlay, notification)
    ready = LobbyView(button="ready", time_text="00:50", crossplay_off=True)
    t = 0.0
    for v in (play, play, search, search, blind, ready, ready):
        ev = q.update(v, t)
        t += 1
    found = [e for e in ev if e[0] == "found"][0][1]
    assert found.crossplay_off is True
    # a new search with cross-play on: the old looks do not stick
    q.update(LobbyView(button="play", crossplay_off=False), t)
    q.update(LobbyView(button="play", crossplay_off=False), t + 1)
    on = LobbyView(button="cancel", time_text="0:05 EST. 2:00", crossplay_off=False)
    for i in range(2):
        q.update(on, t + 2 + i)
    assert q.crossplay_off is False
    # 1.5.5: a third of the looks with the cross is enough (a missed cross is likelier than an invented one)
    q2 = QueueTracker()
    for i, off in enumerate([False, True, False, False, True, False]):
        q2.update(LobbyView(button="cancel", time_text="0:05 EST. 2:00", crossplay_off=off), 10.0 + i)
    assert q2.crossplay_off is True and q2.cross_looks == (2, 4)
    q2.update(LobbyView(button="cancel", time_text="0:05 EST. 2:00", crossplay_off=False), 20.0)
    assert q2.crossplay_off is False                                        # 2 of 7: below a third
    q2.update(ready, 21.0)
    q2.update(ready, 22.0)
    assert q2.found.cross_looks == (4, 5) and q2.found.crossplay_off is True   # both READY looks count
    for i in range(2):
        ev = q.update(LobbyView(button="ready", time_text="00:50"), t + 4 + i)
    assert [e for e in ev if e[0] == "found"][0][1].crossplay_off is False
    # never seen: unknown
    q2 = QueueTracker()
    for i in range(2):
        ev = q2.update(LobbyView(button="ready", time_text="00:50"), float(i))
    assert [e for e in ev if e[0] == "found"][0][1].crossplay_off is None


def test_any_multiplier_without_a_globe_means_cross_play_on():
    """1.6.2 (user: "x1.00 can vary"): other multipliers drawn into the real crops – no globe = on, globe with the
    cross = off, whatever the number."""
    from PIL import Image, ImageDraw, ImageFont
    on = cv2.imread(os.path.join(DATA, "crossplay_on.png"))
    off = cv2.imread(os.path.join(DATA, "crossplay_off_2.png"))
    font = ImageFont.truetype(os.path.join(os.path.dirname(DATA), "..", "..", "fogscout", "fonts",
                                           "Inter-Medium.otf"), 14)

    def draw(base, clear, text, right):
        img = base.copy()
        img[14:36, 0:clear] = base[0:12, 0:clear].mean(axis=(0, 1))     # the old text away
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(im)
        left, _t, r, b = d.textbbox((0, 0), text, font=font)
        d.text((right - (r - left) - left, 29 - b), text, font=font, fill=(235, 235, 235))
        return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    for text in ("x1.00", "x1.25", "x2.00", "x1.5", "x10.00", "x0.75", "x3"):
        assert lobby.crossplay_off(draw(on, 45, text, 41), 2000, 837) is False, text
    for text in ("x2.00", "x1.25", "x1.5"):
        assert lobby.crossplay_off(draw(off, 20, text, 17), 2000, 837) is True, text


def test_a_lobby_seen_only_briefly_still_gives_its_round_role_and_cross_play():
    """1.8.71 (user log, farming with cross-play off: "Lobby found" → "Started searching" → banner → "No lobby for
    this round (lobby not seen)", and rounds with no lobby line at all): the lobby fills in seconds, its second look
    never comes – the match still gets what the looks since the previous match told (role, killer, cross-play), no
    waiting time. Never from looks before the previous match, never for a custom game, never when too old."""
    def off(v):
        v.crossplay_off = True
        return v

    q = QueueTracker()
    run(q, [(0, off(V("search", "killer", 0))), (1, off(V("search", "killer", 1))), (20, off(V("lobby", "killer")))])
    assert q.found is None                                              # one lobby look: not confirmed
    f = q.lobby_for_round(40)
    assert f is not None and f.role == "killer" and f.crossplay_off and not f.custom
    assert f.wait is None and f.t == 20
    q.round_started(40)
    assert q.lobby_for_round(300) is None                               # those looks belonged to that match
    # "found", then the search came back for a moment: the confirmed lobby is still the one
    q = QueueTracker()
    run(q, [(0, off(V("search", "killer", 0))), (1, off(V("search", "killer", 1))), (20, off(V("lobby", "killer"))),
            (21, off(V("lobby", "killer"))), (40, off(V("search", "killer", 0))), (41, off(V("search", "killer", 1)))])
    f = q.lobby_for_round(60)
    assert f is not None and f.crossplay_off and f.t == 20 and f.wait is not None
    # too old, or a custom game: nothing
    q = QueueTracker()
    run(q, [(0, off(V("search", "killer", 0)))])
    assert q.lobby_for_round(QueueTracker.UNCONFIRMED_S + 1) is None
    q = QueueTracker()
    run(q, [(0, V("custom")), (1, V("custom"))])
    f = q.lobby_for_round(30)
    assert f is not None and f.custom                                   # the confirmed custom game, as before
    q.round_started(30)
    run(q, [(700, V("custom"))])
    assert q.lobby_for_round(720) is None


def test_a_result_screen_without_a_role_is_kept_for_the_diagnosis(tmp_path, monkeypatch):
    """1.11.1 (user: farming rounds stored without a role, though the round ended on the result screen): what the
    reader saw goes to the diagnosis and the picture of the category zone to debug/result – the newest
    RESULT_MISSES_KEPT only."""
    import collections
    from fogscout import worker
    w = worker.DetectionWorker.__new__(worker.DetectionWorker)
    w.root_dir, w.role_misses = str(tmp_path), collections.deque(maxlen=5)
    w.data_dir = w.root_dir                                  # 1.30.1: debug pictures go to the data folder
    monkeypatch.setattr(worker, "RESULT_MISSES_KEPT", 2)
    stamps = iter(["20261022-140000", "20261022-140100", "20261022-140200"])
    monkeypatch.setattr(worker.time, "strftime", lambda fmt, *a: next(stamps) if "%Y" in fmt else "14:00:00")
    for _ in range(3):
        w._result_miss(np.zeros((30, 200, 3), np.uint8), "SCOREBOARD")
    assert sorted(os.listdir(tmp_path / "debug" / "result")) == ["20261022-140100.jpg", "20261022-140200.jpg"]
    assert len(w.role_misses) == 3 and "„SCOREBOARD“" in w.role_misses[0] and "200×30" in w.role_misses[0]


def _retry_worker(tmp_path, debug=False):
    import collections
    from fogscout import worker
    w = worker.DetectionWorker.__new__(worker.DetectionWorker)
    w.root_dir, w.role_misses, w.posted = str(tmp_path), collections.deque(maxlen=5), []
    w.data_dir = w.root_dir                                  # 1.30.1: debug pictures go to the data folder
    w.settings = {"save_debug_images": debug}
    w.post = lambda kind, **d: w.posted.append((kind, d))
    w._report = lambda where, text: (_ for _ in ()).throw(AssertionError(text))
    for name in ("overlay_rect", "hud_rect", "media_rect", "today_rect", "info_rect", "toast_rect"):
        setattr(w, name, None)
    w.guide_rects = []
    return w


def _result_frame(words):
    """A 3440×1440 screen with the category bar: empty (the words not faded in yet) or with the reference words."""
    frame = np.zeros((H, W, 3), np.uint8)
    x, y, w, h = lobby.result_box(W, H)
    frame[y:y + h, x:x + w] = (55, 49, 46)
    if words:
        crop = cv2.imread(os.path.join(DATA, "k_result.result.jpg"))
        frame[y:y + h, x:x + w] = cv2.resize(crop, (w, h))
    return frame


def test_a_role_less_end_looks_at_the_result_screen_again(reader, tmp_path):
    """1.11.8 (user's crops from debug/result: the category bar there, its words not yet): the first look after the
    end saw an empty bar – one of the next looks (ROLE_RETRY_S) reads the words and posts "result_role" with the
    round's end; nothing goes to debug/result then."""
    from fogscout import worker
    w = _retry_worker(tmp_path)
    frames = iter([_result_frame(False), _result_frame(True)])
    retry = {"gen": (3, "auto"), "t": 500.0, "due": [500.0 + s for s in worker.ROLE_RETRY_S], "crop": None,
             "text": ""}
    retry = w._role_again(retry, 501.5, lambda box: next(frames), W, H, (0, 0), {"screen": False}, "sim", reader)
    assert retry is not None and len(retry["due"]) == 2 and not w.posted
    assert w._role_again(retry, 503.0, lambda box: next(frames), W, H, (0, 0), {"screen": False}, "sim",
                         reader) is None
    assert w.posted == [("result_role", {"gen": (3, "auto"), "t": 500.0, "role": "killer", "after": 2})]
    assert not (tmp_path / "debug").exists()


def test_after_the_last_look_without_a_role_the_crop_and_the_screen_are_kept(reader, tmp_path):
    """No words on any look: as 1.11.1 the crop goes to debug/result once (after the last look), and with debug
    pictures on the whole screen to debug/frames tagged "rolle" – the picture that tells timing from layout."""
    from fogscout import worker
    w = _retry_worker(tmp_path, debug=True)
    retry = {"gen": 1, "t": 9.0, "due": [9.0 + s for s in worker.ROLE_RETRY_S], "crop": None, "text": ""}
    for tick in (10.5, 12.0, 14.0):
        retry = w._role_again(retry, tick, lambda box: _result_frame(False), W, H, (0, 0), {"screen": False},
                              "sim", reader)
    assert retry is None and not w.posted and len(w.role_misses) == 1
    assert len(os.listdir(tmp_path / "debug" / "result")) == 1
    assert [f for f in os.listdir(tmp_path / "debug" / "frames") if f.endswith("-rolle.jpg")]
    w2 = _retry_worker(tmp_path / "gone")
    retry = {"gen": 1, "t": 9.0, "due": [10.5], "crop": np.zeros((4, 4, 3), np.uint8), "text": "X"}
    assert w2._role_again(retry, 10.5, None, W, H, (0, 0), {"screen": False}, None, reader) is None   # DBD gone
    assert len(w2.role_misses) == 1


def test_the_lobby_is_read_from_one_grab_per_tick_and_as_before(tmp_path, monkeypatch):
    """1.16.2 (A7): in menus and the lobby the worker takes the whole picture once a second (loading screen look);
    banner strip, lobby corner, globe and currency bar are now cut from it instead of up to five grabs of their
    own. The real worker loop with a fake DBD window and a counting grabber on the user's READY screenshot: one
    grab per tick that looks at the lobby, and the lobby reads as it did from the separate grabs."""
    pytest.importorskip("onnxruntime")
    import queue
    import time
    from types import SimpleNamespace
    from fogscout import config, worker
    from fogscout.catalog import Catalog
    frame = np.full((H, W, 3), 30, np.uint8)
    x, y, w, h = lobby.corner_box(W, H)
    frame[y:y + h, x:x + w] = cv2.imread(os.path.join(DATA, "k_ready.jpg"))
    grabs = []

    class Grabber:
        def grab(self, left, top, width, height):
            grabs.append((time.time(), width * height))
            return frame[top:top + height, left:left + width].copy()

        def primary_monitor(self):
            return 0, 0, W, H

    game = SimpleNamespace(hwnd=1, left=0, top=0, width=W, height=H, minimized=False)
    monkeypatch.setattr(worker, "ScreenGrabber", Grabber)
    monkeypatch.setattr(worker, "find_game_window", lambda known=None: game)
    monkeypatch.setattr(worker, "foreground_root", lambda: grabs.append((time.time(), "tick")) or 1)   # once a tick
    wk = worker.DetectionWorker(ROOT, config.Settings(str(tmp_path / "settings.json")), Catalog(ROOT, ["en"]),
                                queue.Queue(), data_dir=str(tmp_path))
    wk.start()
    try:
        deadline = time.time() + 60                                # generous: shared CI runners
        while "ready" not in wk.lobby_info and time.time() < deadline:
            time.sleep(0.05)
        time.sleep(2.5)                                            # a few more lobby looks
    finally:
        wk.stop()
        wk.join(timeout=10)
    assert wk.lobby_info.startswith("ready") and "„THE HILLBILLY“ „00:59“ → lobby" in wk.lobby_info
    ticks, tick = [], None
    for _t, size in grabs:
        if size == "tick":
            tick = []
            ticks.append(tick)
        elif tick is not None:
            tick.append(size)
    with_picture = [t for t in ticks if W * H in t]
    assert len(with_picture) >= 2 and all(t == [W * H] for t in with_picture), with_picture[:3]


def test_one_grab_per_match_tick_banner_and_round_end_look_share_it(tmp_path, monkeypatch):
    """1.34.1 (review P3): in a match the round-end look takes the whole picture about once a second and the banner
    strip was a second grab of its own – now the strip is cut from the whole picture: one grab per tick, and the
    round-end look still sees the picture (its history line)."""
    pytest.importorskip("onnxruntime")
    import queue
    import time
    from types import SimpleNamespace
    from fogscout import config, worker
    from fogscout.catalog import Catalog
    frame = np.full((H, W, 3), 60, np.uint8)
    grabs = []

    class Grabber:
        def grab(self, left, top, width, height):
            grabs.append((time.time(), width * height))
            return frame[top:top + height, left:left + width].copy()

        def primary_monitor(self):
            return 0, 0, W, H

    game = SimpleNamespace(hwnd=1, left=0, top=0, width=W, height=H, minimized=False)
    monkeypatch.setattr(worker, "ScreenGrabber", Grabber)
    monkeypatch.setattr(worker, "find_game_window", lambda *a, **k: game)
    monkeypatch.setattr(worker, "foreground_root", lambda: 1)
    monkeypatch.setattr(worker, "cursor_state", lambda: None)
    wk = worker.DetectionWorker(ROOT, config.Settings(str(tmp_path / "settings.json")), Catalog(ROOT, ["en"]),
                                queue.Queue(), data_dir=str(tmp_path))
    wk.map_on_screen, wk.watch_gen = True, (1, "auto")              # a map shown: the trial runs
    wk.start()
    try:
        deadline = time.time() + 60                                # generous: shared CI runners
        while not wk.end_history and time.time() < deadline:
            time.sleep(0.05)
        # a few more looks – counted, not timed: a busy Windows runner made only two ticks in a fixed 2.5 s
        while len([g for g in list(grabs) if g[1] == W * H]) < 3 and time.time() < deadline:
            time.sleep(0.05)
        time.sleep(0.5)                                            # the strips of the last tick, if any
    finally:
        wk.stop()
        wk.join(timeout=10)
    assert wk.end_history                                          # the round-end look saw the picture
    wholes = [t for t, size in grabs if size == W * H]
    assert len(wholes) >= 3                                        # ticks are ~1 s apart, grabs of one tick ms
    later = [g for g in grabs if g[0] > wholes[0] + 0.3]          # (the tick the map came: no look prepared)
    # 1.57.56: between the ticks the live score tracker grabs only its corner (worker.score_box), ~4 a second
    sx, sy, sw, sh = worker.score_box(W, H)
    corners = [t for t, size in later if size == sw * sh]
    strips = [t for t, size in later if size not in (W * H, sw * sh)]
    assert not [t for t in strips if any(abs(t - u) < 0.3 for u in wholes)], grabs[:8]
    assert len(corners) >= 2 * (len(wholes) - 1)                  # several corner looks per tick, never the whole


def test_an_unchanged_lobby_corner_is_not_read_again(reader):
    """1.38.14 (plan stage 4, C2 – measured: LobbyReader.read 100–400 ms CPU per look, once a second also in a
    still menu): while the corner is the same as at the last reading, the worker takes a copy of that reading;
    a changed corner, a changed size or an older reading than LOBBY_STEADY_S is read again."""
    img = cv2.imread(os.path.join(DATA, "k_search_nurse.jpg"))
    st = lobby.SteadyCorner()
    assert st.reuse(img, 0.0) is None                                   # nothing read yet
    v = reader.read(img, W, H)
    st.remember(img, v, 0.0)
    again = st.reuse(img.copy(), 1.0)
    assert again == v and again is not v and st.reused == 1              # a copy (crossplay_off is set on it)
    again.crossplay_off = True
    assert st.reuse(img, 2.0).crossplay_off is v.crossplay_off           # the kept reading stays as read
    rng = np.random.default_rng(1)                                       # noise / JPEG: still the same corner
    noisy = np.clip(img.astype(np.int16) + rng.normal(0, 4, img.shape).round(), 0, 255).astype(np.uint8)
    jpeg = cv2.imdecode(cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 70])[1], 1)
    assert st.reuse(noisy, 2.0) is not None and st.reuse(jpeg, 2.0) is not None
    # the waiting time goes on by one second: one digit – read again
    cx, cy = lobby.corner_box(W, H)[:2]
    x, y, _w, h = lobby._right_box(lobby.TIME_ZONE, W, H)
    a, b = img.copy(), img.copy()
    for pic, text in ((a, "0:02"), (b, "0:03")):
        cv2.putText(pic, text, (x - cx + 10, y - cy + int(h * 0.7)), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (200, 200, 200), 1, cv2.LINE_AA)
    st.remember(a, v, 10.0)
    assert st.reuse(a, 11.0) is not None and st.reuse(b, 11.0) is None
    assert st.reuse(a[:-2], 11.0) is None                               # another window size
    assert st.reuse(a, 10.0 + lobby.LOBBY_STEADY_S) is None              # read again after LOBBY_STEADY_S
    st.remember(None, v, 20.0)                                           # nothing grabbed: nothing kept
    assert st.reuse(a, 20.5) is None


def test_a_lasting_fault_of_a_look_is_logged_once_a_minute_not_every_second(tmp_path, monkeypatch, caplog):
    """1.50.5 (review): the looks report about once a second; the same traceback went to the log file each time
    (a file without a size limit). The UI still hears it once."""
    import logging
    import queue
    from fogscout import config, worker
    from fogscout.catalog import Catalog
    wk = worker.DetectionWorker(ROOT, config.Settings(str(tmp_path / "settings.json")), Catalog(ROOT, ["en"]),
                                queue.Queue(), data_dir=str(tmp_path))
    posted, now = [], [1000.0]
    wk.post = lambda kind, **kw: posted.append((kind, kw))
    monkeypatch.setattr(worker.time, "time", lambda: now[0])
    with caplog.at_level(logging.ERROR, logger=worker.log.name):
        for i in range(30):
            now[0] = 1000.0 + i
            wk._report("Lobby-Erkennung", "Traceback\nValueError: x")
        assert len(caplog.records) == 1 and len(posted) == 1
        wk._report("Lobby-Erkennung", "Traceback\nKeyError: y")            # another fault: at once
        wk._report("Matchbeginn", "Traceback\nValueError: x")              # another look: its own count
        assert len(caplog.records) == 3
        now[0] = 1030.0 + worker.TICK_FAIL_LOG_S + 1
        wk._report("Lobby-Erkennung", "Traceback\nKeyError: y")
        assert len(caplog.records) == 4 and len(posted) == 2


def test_the_debug_pictures_never_prune_through_a_junction_nor_foreign_files(tmp_path, monkeypatch, dir_link):
    """CR-001 (code review): the elevated program pruned debug/<x> with a raw os.remove – a debug folder swapped for
    a junction/link had its target's files deleted, and foreign files inside were deleted as well. Now: a linked
    debug folder is neither written nor pruned, and only our own stamped names are ever deleted."""
    import collections
    from fogscout import worker
    w = worker.DetectionWorker.__new__(worker.DetectionWorker)
    w.role_misses = collections.deque(maxlen=5)
    victim = tmp_path / "victim"
    victim.mkdir()
    for i in range(30):
        (victim / f"keep{i:02d}.txt").write_text("x")
    data = tmp_path / "data"
    (data / "debug").mkdir(parents=True)
    dir_link(victim, data / "debug" / "result")                        # debug/result is a link (Windows: a junction)
    w.data_dir = str(data)
    monkeypatch.setattr(worker, "RESULT_MISSES_KEPT", 1)
    w._result_miss(np.zeros((30, 200, 3), np.uint8), "X")
    w._save_globe(np.zeros((10, 10, 3), np.uint8), "PLAY")
    assert len(os.listdir(victim)) == 30                              # nothing deleted, nothing written there
    import shutil
    shutil.rmtree(str(data / "debug"))                                # the debug folder itself a link (rmtree
    dir_link(victim, data / "debug")                                  # never empties a junction's target, 3.8+)
    w._result_miss(np.zeros((30, 200, 3), np.uint8), "X")
    assert sorted(os.listdir(victim)) == [f"keep{i:02d}.txt" for i in range(30)]
    # a plain folder: foreign files stay, only our own stamped names are pruned
    (os.rmdir if sys.platform == "win32" else os.remove)(str(data / "debug"))     # a junction goes with rmdir
    res = data / "debug" / "result"
    res.mkdir(parents=True)
    (res / "notes.jpg").write_text("x")
    stamps = iter(["20261022-140000", "20261022-140100"])
    monkeypatch.setattr(worker.time, "strftime", lambda fmt, *a: next(stamps) if "%Y" in fmt else "14:00:00")
    w._result_miss(np.zeros((30, 200, 3), np.uint8), "X")
    w._result_miss(np.zeros((30, 200, 3), np.uint8), "X")
    assert sorted(os.listdir(res)) == ["20261022-140100.jpg", "notes.jpg"]
