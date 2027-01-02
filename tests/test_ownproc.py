"""FSC-0099: the recording's own process – what of it is no Windows call, and which Windows calls it may make at all.
Nothing here needs a graphics card, a sound device or Windows."""
import ast
import ctypes
import io
import itertools
import os
import subprocess
import sys
import types

import pytest

from fogscout import ownproc, ownrec, recindex, wincom

PACKAGE = os.path.dirname(os.path.abspath(ownproc.__file__))
ROOT = os.path.dirname(PACKAGE)


# ------------------------------------------------------------------ pictures and sound in their places
def run_slots(times):
    s, places = ownproc.Slots(times[0]), []
    for t in times:
        place = s.place(t)
        if place is not None:
            s.take(place)
            places.append(place)
    return s, places


@pytest.mark.parametrize("shift", [0.0, 0.002, -0.002, 0.0083])
def test_a_game_at_sixty_pictures_a_second_loses_none(shift):
    """The pictures come now a little before, now a little after the line between two places."""
    s, places = run_slots([10.0] + [10.0 + shift + i / 60 + (0.0015 if i % 3 else -0.0015) for i in range(1, 600)])
    assert places[1:] == list(range(places[1], places[-1] + 1)) and s.used >= 599
    assert s.missing == (1 if shift > 0.005 else 0)            # half a place late from the second picture on: one hole, once


def test_a_faster_game_gives_one_picture_for_each_place():
    s, places = run_slots([5.0 + i / 160 for i in range(1600)])
    assert places == list(range(len(places))) and s.missing == 0
    assert abs(s.used - 600) <= 2


def test_what_did_not_come_is_counted_as_missing():
    s, places = run_slots([0.0, 1 / 60, 10 / 60, 11 / 60])
    assert places == [0, 1, 10, 11] and s.missing == 8 and s.used == 4
    assert s.place(5 / 60) is None                             # never backwards


def test_a_picture_that_was_not_written_is_not_counted():
    s = ownproc.Slots(0.0)
    s.take(s.place(0.0))
    assert s.place(1 / 60) == 1                                # the encoder was behind: no take
    s.take(s.place(2 / 60))
    assert (s.used, s.missing) == (2, 1)


def test_sound_is_put_where_it_belongs():
    slack = ownproc.SOUND_SLACK
    assert ownproc.fit_sound(4800, 4800, 480) == (0, 0)
    assert ownproc.fit_sound(4800, 4800 + slack, 480) == (0, 0)          # the clocks' own difference stays
    assert ownproc.fit_sound(4800, 9600, 480) == (4800, 0)                # nothing came for a while: silence
    assert ownproc.fit_sound(9600, 9000, 1000) == (0, 600)               # silence was there already: its start is cut
    assert ownproc.fit_sound(9600, 4800, 480) == (0, 480)
    assert ownproc.fit_sound(0, -100, 480) == (0, 100)                   # before the first picture
    assert ownproc.fit_sound(0, -4800, 480) == (0, 480)


def test_sizes_and_names():
    assert ownproc.megabits(1920, 1080) == 20 and ownproc.megabits(3440, 1440) == 40
    for name in (ownproc.PICTURE, *ownproc.TRACKS):                       # a part alone is no recording for the list
        assert not ownproc.part_path("x", name).endswith(tuple(recindex.VIDEO_EXTS))


@pytest.mark.parametrize("step, code, kind", [
    ("encoder", -2147467259, "encoder"), ("recording", -2147024784, "full"), ("folder", -2147024893, "folder"),
    ("recording", -2005270523, "card")])                                 # E_FAIL, disk full, path not found, device removed
def test_what_a_failed_call_means(step, code, kind):
    assert ownproc.trouble_of(step, wincom.ComError("Call", code)).kind == kind


def test_an_id_is_the_one_of_the_windows_sdk():
    assert bytes(wincom.guid("00000000-0000-0000-c000-000000000046").bytes) == bytes(8) + b"\xc0" + bytes(6) + b"\x46"
    assert wincom.iid("IUnknown") == wincom.guid("00000000-0000-0000-C000-000000000046")
    for interface, (_, places) in wincom.INTERFACES.items():
        assert wincom.iid(interface) and len(set(places.values())) == len(places)
    for name in wincom.MF:
        assert wincom.mf(name)


# ------------------------------------------------------------------ Discord's window
@pytest.fixture
def windows(monkeypatch):
    """{window: (title, process id)} instead of the desktop's; asked = the windows whose process was asked for."""
    there, asked = {}, []

    def following(_parent, after, cls, _title):
        assert cls in (*ownproc.DISCORD_CLASSES, ownproc.GAME_CLASS)
        return next((w for w in sorted(there) if w > (after or 0) and (*there[w], "Chrome_WidgetWin_1")[2] == cls), None)

    def text(window, buffer, _size):
        buffer.value = there[window][0]

    def process(window, out):
        asked.append(window)
        out._obj.value = there[window][1]
    monkeypatch.setattr(ownproc, "_next_window", following)
    monkeypatch.setattr(ownproc, "_window_text", text)
    monkeypatch.setattr(ownproc, "_window_process", process)
    return there, asked


def test_only_a_window_of_discord_is_asked_for_its_process(windows):
    there, asked = windows
    there.update({1: ("DeadByDaylight  ", 11), 2: ("Discord fans - Browser", 12), 3: ("#general | Friends - Discord", 13), 4: ("", 14)})
    assert ownproc.discord_pid() == [13] and asked == [3]
    del there[3]
    assert ownproc.discord_pid() == []


def test_discord_is_found_by_its_new_window_and_by_the_one_before(windows):
    """December 2026: Discord's window got another class – it was not found, its track stayed silent and its voices were in the
    PC's track."""
    there, asked = windows
    there.update({1: ("DeadByDaylight  ", 11, "Zed::Window"), 2: ("Friends - Discord", 12, "Zed::Window"), 3: ("Discord", 13, "Notepad")})
    assert ownproc.discord_pid() == [12] and asked == [2]
    there[4] = ("Friends - Discord PTB", 14)                                           # a test version with the old window
    assert ownproc.discord_pid() == [12, 14]
    del there[2]
    assert ownproc.discord_pid() == [14]


# ------------------------------------------------------------------ the game's sound alone (FSC-0141)
GAME = "DeadByDaylight  "


def test_only_the_window_being_recorded_is_asked_and_only_when_it_is_the_games(windows):
    there, asked = windows
    there.update({1: (GAME, 11, ownproc.GAME_CLASS), 2: (GAME, 12, "Notepad"), 3: ("Another game", 13, ownproc.GAME_CLASS),
                  4: (GAME, 14, ownproc.GAME_CLASS), 5: ("Dead by Daylight", 15, ownproc.GAME_CLASS),
                  7: ("Dead by Daylight Companion", 17, ownproc.GAME_CLASS)})
    assert [ownproc.game_pid(w) for w in (2, 3, 6, 7, 0)] == [0, 0, 0, 0, 0] and asked == []      # another program's, or gone: nothing is asked
    assert ownproc.game_pid(4) == 14 and asked == [4]                                       # not the one beside it
    assert ownproc.game_pid(5) == 15 and ownproc.game_pid(1) == 11 and asked == [4, 5, 1]


@pytest.mark.parametrize("names, muted, looked", [(("dbd",), (), True), (("dbd", "discord", "mic"), ("mic",), True), (("pc", "discord"), (), False),
                                                  ((), (), False), (("dbd",), ("dbd",), False)])
def test_the_games_process_is_asked_for_only_while_its_track_is_listened_to(monkeypatch, names, muted, looked):
    asked = []
    monkeypatch.setattr(ownproc, "discord_pid", lambda: [])
    monkeypatch.setattr(ownproc, "game_pid", lambda window: asked.append(window) or 55)
    recording = object.__new__(ownproc.Recording)
    recording._window, recording._names, recording._clock = 4, names, ownproc.Clock()
    recording._clock.muted, recording._clock.game = set(muted), 99
    recording._look_who()
    assert asked == ([4] if looked else []) and recording._clock.game == (55 if looked else 0)


def test_the_games_track_has_the_game_or_nothing(sound):
    """It is said when it cannot be had, and nothing else is listened to in its place."""
    clock, log = begun(), []
    clock.discord = 77
    sound.source = lambda what: Quiet(what, log, sound)

    def at_time():
        clock.game = 55 if 2.0 <= sound.now < 4.0 else 0
        if sound.now >= 6.0 and not clock.ended.is_set():
            end(clock, sound.now)
    sound.at_time = at_time
    sound.run("dbd", clock)
    assert [(did, what) for did, what, _at in log] == [("open", (ownproc.ONLY_PROCESS, 55)), ("close", (ownproc.ONLY_PROCESS, 55))]
    off = ("sound", {"track": "dbd", "on": False, "code": ""})
    assert sound.said == [off, ("sound", {"track": "dbd", "on": True, "code": ""}), off]
    assert sound.file.written == clock.samples()


def test_two_discords_silence_the_track_that_could_leave_out_only_one(windows):
    there, _ = windows
    clock = ownproc.Clock()
    pc, discord = ownproc.Track("pc", "", clock), ownproc.Track("discord", "", clock)

    def look():
        clock.note_discord(ownproc.discord_pid())
        return pc.wanted(), discord.wanted()
    there.update({1: ("Discord", 21), 2: ("", 21), 3: ("Friends - Discord", 21)})      # one program, several windows
    assert look() == ((ownproc.ALL_BUT_PROCESS, 21), (ownproc.ONLY_PROCESS, 21))
    there[4] = ("Friends - Discord PTB", 22)
    assert look() == (None, (ownproc.ONLY_PROCESS, 21))
    del there[1], there[3]
    assert look() == ((ownproc.ALL_BUT_PROCESS, 22), (ownproc.ONLY_PROCESS, 22))       # the other one is left
    there.clear()
    assert look() == ((ownproc.ALL_BUT_PROCESS, 22), (ownproc.ONLY_PROCESS, 22))       # gone: nothing is switched


def test_without_a_track_of_its_own_discord_is_still_kept_out():
    clock = ownproc.Clock()
    pc, discord = ownproc.Track("pc", "", clock), ownproc.Track("discord", "", clock)
    assert pc.wanted() == (ownproc.ALL_BUT_PROCESS, os.getpid()) and discord.wanted() is None
    clock.discord = 77
    assert pc.wanted() == (ownproc.ALL_BUT_PROCESS, 77) and discord.wanted() == (ownproc.ONLY_PROCESS, 77)


# ------------------------------------------------------------------ a sound track, with a clock and a source of the test's own
class SoundFile:
    def __init__(self, _path):
        self.written, self.parts = 0, []

    def write(self, count, data=None):
        if count > 0:
            self.written += count
            self.parts.append((count, data))

    def close(self):
        pass


@pytest.fixture
def sound(monkeypatch):
    """.now is the time: waiting moves it. .run(track) records with Source = .source, which the test sets; .said = the messages."""
    s = types.SimpleNamespace(now=0.0, default="headset", said=[], file=None, source=None, at_time=lambda: None)

    def wait(seconds):
        s.now += seconds
        s.at_time()

    def made(path):
        s.file = SoundFile(path)
        return s.file

    def run(name, clock):
        track = ownproc.Track(name, "", clock)
        track._record()
        return track
    s.run = run
    monkeypatch.setattr(ownproc, "time", types.SimpleNamespace(perf_counter=lambda: s.now, sleep=wait))
    monkeypatch.setattr(ownproc, "_wait", lambda _event, ms: wait(ms / 1000))
    monkeypatch.setattr(ownproc, "_make_event", lambda *_a: 1)
    monkeypatch.setattr(ownproc, "default_microphone", lambda: s.default)
    monkeypatch.setattr(ownproc, "SoundFile", made)
    monkeypatch.setattr(ownproc, "open_source", lambda what, event: s.source(what))
    monkeypatch.setattr(ownproc, "say", lambda state, **more: s.said.append((state, more)))
    return s


def end(clock, at):
    clock.end = at
    clock.ended.set()


def begun(at=0.0):
    clock = ownproc.Clock()
    clock.begin = at
    clock.begun.set()
    return clock


def test_two_discords_are_said_with_a_reason_of_their_own(sound):
    clock = begun()
    clock.note_discord([21, 22])
    sound.at_time = lambda: sound.now > 2 and not clock.ended.is_set() and end(clock, sound.now)
    track = sound.run("pc", clock)
    assert sound.said == [("sound", {"track": "pc", "on": False, "code": ownproc.TWO_DISCORDS})]
    assert sound.file.written == clock.samples() == track.silence and {d for _, d in sound.file.parts} == {None}


def test_the_background_is_all_but_the_game_and_discord_and_never_guessed():
    """FSC-0142: where one of them cannot be left out nothing is listened to: the game's window is not known, its track is off, two Discords."""
    clock = begun()
    track = ownproc.Track("other", "", clock)
    assert track.wanted() is None
    clock.game = 55
    assert track.wanted() == (ownproc.ALL_BUT_TWO, os.getpid(), 55)
    clock.note_discord([21])
    assert track.wanted() == (ownproc.ALL_BUT_TWO, 21, 55)
    clock.muted.add("dbd")
    assert track.wanted() is None
    clock.muted.clear()
    clock.note_discord([21, 22])
    assert track.wanted() is None


class Mixer:
    """Windows' mixer for Rest: a game and music, both noise, in packets of 10 ms. ``late``: the game's own stream begins this many packets
    after the other; ``lost``: packets of it that never come; ``other``: it hands out another sound than the game's."""
    def __init__(self, monkeypatch, late=0, lost=(), other=False, game=0.1, music=0.1, packets=900):
        import numpy
        noise = numpy.random.default_rng(1)
        self.game, self.music, self.strange = (noise.normal(0, v, (packets, 960)).astype("f4") for v in (game, music, game))
        self.late, self.lost, self.other, self.now, self.closed = late, lost, other, 0, []
        monkeypatch.setattr(ownproc, "Source", self.open)
        self.rest = ownproc.Rest((ownproc.ALL_BUT_TWO, 21, 55), 1)

    def open(self, what, event, real=False):
        assert real and what in ((ownproc.ALL_BUT_PROCESS, 21), (ownproc.ONLY_PROCESS, 55))
        mixer, alone, seen = self, what[0] == ownproc.ONLY_PROCESS, [0]

        def packets():
            while seen[0] < mixer.now:
                i, seen[0] = seen[0], seen[0] + 1
                if alone and (i in mixer.lost):
                    continue
                data = (mixer.strange if mixer.other else mixer.game)[i] if alone else mixer.game[i] + mixer.music[i]
                yield i * 0.01 + (mixer.late * 0.01 if alone else 0), 480, data.ctypes.data if data.any() else None
        return types.SimpleNamespace(packets=packets, close=lambda: mixer.closed.append(what[0]))

    def heard(self, until=None):
        """{packet: its samples, None for silence} – given out as Windows delivers, one or two at a time."""
        out = {}
        while self.now < (until or len(self.game)):
            self.now = min(self.now + 1 + self.now % 2, len(self.game))
            for began, count, data in self.rest.packets():
                assert count == 480 and round(began * 100) not in out
                out[round(began * 100)] = data and [v / 32768 for v in (ctypes.c_int16 * 960).from_address(data)]
        return out

    def far(self, heard, i, sound):
        return max(abs(a - b) for a, b in zip(heard[i], sound[i].tolist()))


@pytest.mark.parametrize("late", [-1.9, -0.6, 0, 0.4, 0.9, 2])
def test_the_background_is_the_music_without_the_game(monkeypatch, late):
    """The game's own stream is told a beginning of its own: it is taken off where it belongs, from the first packet given out on."""
    mixer = Mixer(monkeypatch, late, packets=300)
    heard = mixer.heard()
    first = min(i for i, data in heard.items() if data)
    assert first <= 2 * ownproc.Rest.SETTLES and sorted(heard) == list(range(min(heard), max(heard) + 1))
    assert all(heard[i] and mixer.far(heard, i, mixer.music) < 2 / 32768 for i in range(first, max(heard) + 1))
    mixer.rest.close()
    assert sorted(mixer.closed) == [ownproc.ONLY_PROCESS, ownproc.ALL_BUT_PROCESS]


@pytest.mark.parametrize("game, music", [(0, 0.1), (0.1, 0), (0.0005, 0.2)])
def test_a_background_without_game_or_music(monkeypatch, game, music):
    mixer = Mixer(monkeypatch, 0, game=game, music=music, packets=200)
    heard = mixer.heard()
    settled = [i for i in heard if i >= 2 * ownproc.Rest.SETTLES]
    assert settled and all((heard[i] or not music) and mixer.far({i: heard[i] or [0.0] * 960}, i, mixer.music) < 0.01 for i in settled)


def test_a_gap_in_the_games_own_stream_lets_no_game_through(monkeypatch):
    mixer = Mixer(monkeypatch, 0, lost=range(100, 104), packets=200)
    heard = mixer.heard()
    assert all(heard[i] is None for i in range(100, 104))
    assert all(data is None or mixer.far(heard, i, mixer.music) < 2 / 32768 for i, data in heard.items()) and heard[150]


def test_a_game_that_cannot_be_taken_off_is_silence_and_told(monkeypatch):
    """Windows hands out another sound for it than it mixed: nothing is given out, and after three seconds the source counts as gone."""
    mixer = Mixer(monkeypatch, 0, other=True)
    assert not any(mixer.heard(300).values())
    with pytest.raises(wincom.ComError):
        mixer.heard()


def test_a_steady_tone_of_the_game_is_never_left_in_part(monkeypatch):
    """Second review of FSC-0142: a tone is like itself a packet later – at a wrong place most of it goes and a part stays. Nothing of it is
    given out before the place is the right one."""
    import numpy
    mixer = Mixer(monkeypatch, 1, packets=400)
    t = numpy.arange(400 * 480) / 48000
    mixer.game = (0.1 * numpy.stack([numpy.sin(2 * numpy.pi * 410 * t), numpy.cos(2 * numpy.pi * 410 * t)], 1)).astype("f4").reshape(400, 960)
    heard = mixer.heard()
    assert all(data is None or mixer.far(heard, i, mixer.music) < 2 / 32768 for i, data in heard.items()) and heard[300]


def test_after_a_gap_the_place_is_found_anew_before_anything_is_given_out(monkeypatch):
    """… the game's stream jumps by a packet and goes on much more quietly: what was known of the place is forgotten."""
    mixer = Mixer(monkeypatch, 0, packets=600)
    mixer.game[200:] *= 0.1
    real = mixer.open

    def open_(what, event, real_=False):
        source = real(what, event, real_)
        if what[0] != ownproc.ONLY_PROCESS:
            return source
        return types.SimpleNamespace(close=source.close, packets=lambda: ((began + (0.01 if began >= 2.0 else 0), n, d) for began, n, d in source.packets()))
    monkeypatch.setattr(ownproc, "Source", open_)
    mixer.rest = ownproc.Rest((ownproc.ALL_BUT_TWO, 21, 55), 1)
    heard = mixer.heard()
    assert all(data is None or mixer.far(heard, i, mixer.music) < 2 / 32768 for i, data in heard.items()) and heard[150] and heard[500]


@pytest.mark.parametrize("silent", [ownproc.ONLY_PROCESS, ownproc.ALL_BUT_PROCESS])
def test_a_stream_that_gives_nothing_is_told_and_fills_no_memory(monkeypatch, silent):
    mixer = Mixer(monkeypatch, 0, packets=2000)
    real = mixer.open
    monkeypatch.setattr(ownproc, "Source", lambda what, event, real_=False: types.SimpleNamespace(packets=lambda: iter(()), close=lambda: None)
                        if what[0] == silent else real(what, event, real_))
    mixer.rest = ownproc.Rest((ownproc.ALL_BUT_TWO, 21, 55), 1)
    with pytest.raises(wincom.ComError) as e:
        mixer.heard()
    assert e.value.call == ownproc.REST and mixer.now <= ownproc.Rest.UNSURE + 3
    assert max(len(mixer.rest._waiting), len(mixer.rest._taken)) <= ownproc.Rest.UNSURE + 2


def _steady(mixer, packets):
    import numpy
    t = numpy.arange(packets * 480) / 48000
    mixer.game = (0.1 * numpy.stack([numpy.sin(2 * numpy.pi * 410 * t), numpy.cos(2 * numpy.pi * 410 * t)], 1)).astype("f4").reshape(packets, 960)


def _late(monkeypatch, mixer, late):
    """The game's own stream tells ``late(i)`` seconds more for its packet i."""
    real = mixer.open

    def open_(what, event, real_=False):
        source = real(what, event, real_)
        if what[0] != ownproc.ONLY_PROCESS:
            return source
        return types.SimpleNamespace(close=source.close, packets=lambda: ((b + late(round(b * 100)), n, d) for b, n, d in source.packets()))
    monkeypatch.setattr(ownproc, "Source", open_)
    mixer.rest = ownproc.Rest((ownproc.ALL_BUT_TWO, 21, 55), 1)


def test_a_place_farther_off_than_can_be_told_is_never_taken(monkeypatch):
    """Last review of FSC-0142: three packets whose time is 6 ms late move the order by three – the tone would go in part at the nearest
    place that is looked at. Nothing is given out there, and it is told."""
    mixer = Mixer(monkeypatch, 0, music=0, packets=700)
    _steady(mixer, 700)
    _late(monkeypatch, mixer, lambda i: 0.006 if i in (20, 40, 60) else 0)
    try:
        heard = mixer.heard()
    except wincom.ComError:
        heard = {}
    assert not any(heard.get(i) for i in heard if i > 70)


def test_one_loud_moment_moves_no_place_unseen(monkeypatch):
    """… the game is heard once, the music once, two packets later, with the very same sound: neither is given out for the other."""
    import numpy
    mixer = Mixer(monkeypatch, 0, game=0, music=0, packets=120)
    hit = numpy.random.default_rng(3).normal(0, 0.1, 960).astype("f4")
    mixer.game, mixer.music = numpy.zeros((120, 960), "f4"), numpy.zeros((120, 960), "f4")
    mixer.game[20], mixer.music[22] = hit, hit
    heard = mixer.heard()
    assert not heard.get(20) and (not heard.get(22) or mixer.far(heard, 22, mixer.music) < 2 / 32768)


def test_what_was_not_looked_at_is_not_given_out(monkeypatch):
    """… the game's own stream stops and the game begins: what could not be compared is silence."""
    import numpy
    mixer = Mixer(monkeypatch, 0, game=0, music=0, lost=range(100, 2000), packets=600)
    mixer.game = numpy.zeros((600, 960), "f4")
    mixer.game[100:] = numpy.random.default_rng(4).normal(0, 0.1, (500, 960)).astype("f4")
    with pytest.raises(wincom.ComError):
        heard = {}
        while mixer.now < 600:
            heard.update(mixer.heard(mixer.now + 10))
    assert not any(heard.values()) and mixer.now <= 100 + ownproc.Rest.UNSURE + 20


def test_a_fault_of_the_background_is_its_own(monkeypatch):
    """Whatever goes wrong in taking the game off: the track is silent and says so, the recording goes on (Track.run knows ComError only)."""
    mixer = Mixer(monkeypatch, 0, packets=100)
    monkeypatch.setattr(mixer.rest, "_look", lambda at: 1 / 0)
    with pytest.raises(wincom.ComError) as e:
        mixer.heard()
    assert e.value.call == ownproc.REST


def test_the_background_needs_nothing_but_the_standard_library():
    """The recording runs in the Python without packages (ownrec.command): a source that loaded one ended the whole recording."""
    names = set()
    for n in ast.walk(tree_of("ownproc.py")):
        if isinstance(n, ast.Import):
            names |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and not n.level:
            names.add(n.module.split(".")[0])
    assert names <= set(sys.stdlib_module_names)


def test_what_comes_late_belongs_where_it_was_heard_not_into_the_pause(sound):
    """The background is given out a tenth of a second after it was heard: what was heard before a pause is still written in it, what was
    heard in the pause never – it took the place of the last tenth before it."""
    clock, late = begun(), 0.1

    class Heard:
        at = 0.0

        def packets(self):
            while self.at + 0.01 + late <= sound.now:
                yield self.at, 480, 1000 + round(self.at * 100)
                self.at += 0.01

        def close(self):
            pass
    sound.source = lambda _what: Heard()

    def at_time():
        if 1.0 <= sound.now < 4.0 and not clock.paused:
            clock.paused = sound.now
        elif sound.now >= 4.0 and clock.paused:
            clock.begin += sound.now - clock.paused
            clock.pauses += ((clock.paused, sound.now),)
            clock.paused = 0.0
        elif sound.now >= 5.0 and not clock.ended.is_set():
            end(clock, sound.now)
    sound.at_time = at_time
    clock.game = 55
    sound.run("other", clock)
    written = [d - 1000 for _n, d in sound.file.parts if d]
    paused = [i for i in written if 100 < i < 400 - 1]
    assert not paused and {95, 96, 97, 98, 410, 450} <= set(written)


def test_a_source_that_opens_after_the_end_adds_nothing(sound):
    """The picture lasted two seconds, the source opens in the fifth: the track is two seconds long, all of it silence."""
    clock = begun()

    def source(_what):
        end(clock, 2.0)
        sound.now = 5.0
        return types.SimpleNamespace(packets=lambda: iter([(4.9, 480, 1000)]), close=lambda: None)
    sound.source = source
    sound.run("pc", clock)
    assert sound.file.written == 2 * ownproc.SOUND_RATE and {d for _, d in sound.file.parts} == {None}


def test_what_is_heard_after_the_picture_ended_is_left_out(sound):
    clock = begun()

    def packets():
        yield 0.0, 48000, 1000
        end(clock, 1.5)                                        # while the packets are read
        yield 1.0, 48000, 2000
        yield 3.0, 48000, 3000
    sound.source = lambda _what: types.SimpleNamespace(packets=packets, close=lambda: None)
    sound.run("pc", clock)
    assert sound.file.parts == [(48000, 1000), (24000, 2000)]


@pytest.mark.parametrize("fails", ["opening", "listening"])
def test_a_source_that_keeps_failing_is_closed_and_asked_less_and_less(sound, fails):
    clock, opened, closed = begun(), [], []
    sound.at_time = lambda: sound.now > 600 and not clock.ended.is_set() and end(clock, sound.now)

    def packets():
        raise wincom.ComError("GetNextPacketSize", -2004287484)
        yield

    def source(_what):
        opened.append(sound.now)
        if fails == "opening":
            raise wincom.ComError("ActivateAudioInterfaceAsync", -1)
        return types.SimpleNamespace(packets=packets, close=lambda: closed.append(sound.now))
    sound.source = source
    sound.run("mic", clock)
    pauses = [b - a for a, b in zip(opened, opened[1:])]
    assert pauses[0] < 2 * ownproc.RETRY_S and pauses[-1] >= ownproc.RETRY_MOST_S and len(opened) < 600 / ownproc.RETRY_MOST_S + 6
    assert len(closed) == (len(opened) if fails == "listening" else 0)
    assert sound.file.written == clock.samples()


def test_a_source_that_lasted_is_tried_again_soon(sound):
    clock, opened = begun(), []
    sound.at_time = lambda: sound.now > 200 and not clock.ended.is_set() and end(clock, sound.now)

    def packets():
        if sound.now - opened[-1] > 50:
            raise wincom.ComError("GetNextPacketSize", -2004287484)
        return iter(())

    def source(_what):
        opened.append(sound.now)
        return types.SimpleNamespace(packets=lambda: iter_or_raise(packets), close=lambda: None)

    def iter_or_raise(make):
        yield from make()
    sound.source = source
    sound.run("mic", clock)
    assert len(opened) == 4 and all(b - a < 50 + 2 * ownproc.RETRY_S for a, b in zip(opened, opened[1:]))


def test_a_source_that_opens_and_gives_nothing_is_told_until_it_has_lasted(sound):
    """It was opened anew again and again, each time said to be there, and the track stayed silent unnoticed."""
    clock, opened = begun(), []
    sound.at_time = lambda: sound.now > 100 and not clock.ended.is_set() and end(clock, sound.now)

    def packets():
        if sound.now < 40:
            raise wincom.ComError("GetNextPacketSize", -2004287484)
        yield from ()

    def source(_what):
        opened.append(sound.now)
        return types.SimpleNamespace(packets=packets, close=lambda: None)
    sound.source = source
    sound.run("mic", clock)
    assert len(opened) > 3
    assert [(more["on"], more["code"]) for kind, more in sound.said if kind == "sound"] == [(True, ""), (False, "read"), (True, "")]


def test_a_source_that_cannot_begin_lets_go_of_what_it_opened(monkeypatch):
    released = []

    def refuse(*_a):
        raise wincom.ComError("IAudioClient.Initialize", -1)
    monkeypatch.setattr(ownproc, "loopback_client", lambda *_a: "client")
    monkeypatch.setattr(ownproc, "_sound_begin", refuse)
    monkeypatch.setattr(ownproc, "_sound_stop", types.SimpleNamespace(ask=lambda _c: None))
    monkeypatch.setattr(wincom, "release", lambda *p: released.extend(x for x in p if x))
    with pytest.raises(wincom.ComError):
        ownproc.Source((ownproc.ONLY_PROCESS, 5), 1)
    assert released == ["client"]


@pytest.fixture
def activation(monkeypatch):
    """ActivateAudioInterfaceAsync as Windows does it: holds the handler, calls it (``answers``), lets it go. It never succeeds."""
    monkeypatch.setattr(ctypes, "WINFUNCTYPE", ctypes.CFUNCTYPE, raising=False)
    monkeypatch.setattr(wincom.Callback, "_kept", [])
    monkeypatch.setattr(wincom.Callback, "KEPT_S", 0.0)
    a = types.SimpleNamespace(answers=True)

    def method(this, place, *more):
        table = ctypes.cast(ctypes.cast(this, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
        return ctypes.CFUNCTYPE(ctypes.c_uint32, ctypes.c_void_p, *[ctypes.c_void_p] * len(more))(table[place])(this, *more)

    def activate(_device, _iid, _params, handler, _out):
        method(handler, 1)
        if a.answers:
            method(handler, 3, None)
            method(handler, 2)

    def result(_operation, _code, _client):
        return -1
    monkeypatch.setattr(ownproc, "_open_loopback", activate)
    monkeypatch.setattr(ownproc, "_open_result", types.SimpleNamespace(ask=result))
    return a


def test_a_handler_goes_when_windows_let_it_go(activation, monkeypatch):
    for _ in range(30):
        with pytest.raises(wincom.ComError):
            ownproc.loopback_client(5, ownproc.ONLY_PROCESS)
    assert len(wincom.Callback._kept) == 1                     # the newest, until the next one is made
    monkeypatch.setattr(ownproc, "OPEN_S", 0.0)
    activation.answers = False
    for _ in range(3):
        with pytest.raises(wincom.ComError):
            ownproc.loopback_client(5, ownproc.ONLY_PROCESS)
    assert len(wincom.Callback._kept) == 3                     # Windows may still call these


@pytest.mark.parametrize("order, tracks", [
    ({}, ("pc",)), ({"discord": False, "mic": True}, ("pc", "mic")), ({"pc": True, "discord": True, "mic": True}, ("pc", "discord", "mic")),
    ({"dbd": True}, ("dbd",)), ({"pc": True, "dbd": True, "discord": True, "mic": True}, ("dbd", "discord", "mic")),      # never the game twice
    ({"dbd": True, "other": True, "mic": True}, ("dbd", "other", "mic")), ({"other": True}, ("pc",)), ({"pc": False, "other": True}, ()),
    ({"pc": False}, ()), ({"pc": False, "mic": True}, ("mic",)), ({"pc": False, "discord": True}, ("discord",))])
def test_which_tracks_an_order_asks_for(order, tracks):
    assert ownproc.chosen(order) == tracks


@pytest.mark.parametrize("track", ownproc.TRACKS)
def test_a_track_that_is_switched_off_listens_to_nothing_any_more(sound, track):
    """What it listened to is closed, what that had heard already is left out, and the track lasts as long as the picture."""
    clock, opened, closed = begun(), [], []
    clock.discord, clock.game = 77, 55

    class Heard:
        def __init__(self, what):
            self.at = sound.now
            opened.append(what)

        def packets(self):
            while self.at + 0.01 <= sound.now:
                yield self.at, 480, 1000
                self.at += 0.01

        def close(self):
            closed.append(sound.now)
    sound.source = Heard

    def at_time():
        if sound.now >= 2.0:
            clock.muted.add(track)
        if sound.now >= 4.0 and not clock.ended.is_set():
            end(clock, sound.now)
    sound.at_time = at_time
    done = sound.run(track, clock)
    assert len(opened) == 1 and closed == [pytest.approx(2.0, abs=0.06)]
    assert sound.said == [("sound", {"track": track, "on": True, "code": ""}), ("sound", {"track": track, "on": False, "code": ownproc.MUTED})]
    heard = sum(n for n, data in sound.file.parts if data)
    assert heard == pytest.approx(2.0 * ownproc.SOUND_RATE, abs=0.1 * ownproc.SOUND_RATE) and sound.file.written == clock.samples()
    assert done.silence == pytest.approx(2.0 * ownproc.SOUND_RATE, abs=0.1 * ownproc.SOUND_RATE)


class Quiet:
    """A source that hears nothing, and says when it was opened and closed."""
    def __init__(self, what, log, sound):
        self.what, self.log, self.sound = what, log, sound
        log.append(("open", what, sound.now))

    def packets(self):
        return iter(())

    def close(self):
        self.log.append(("close", self.what, self.sound.now))


def test_the_microphone_follows_windows_and_the_choice_within_a_recording(sound):
    """Test round 1.65: the default was changed from the headset to the microphone in the middle of a round, and the headset went on
    being recorded."""
    clock, log, chosen = begun(), [], [""]
    clock.microphone = lambda: chosen[0]
    sound.source = lambda what: Quiet(what, log, sound)

    def at_time():
        if sound.now >= 3.0:
            sound.default = "desk"
        if sound.now >= 6.0:
            chosen[0] = "webcam"
        if sound.now >= 9.0:
            chosen[0] = ""
        if sound.now >= 12.0 and not clock.ended.is_set():
            end(clock, sound.now)
    sound.at_time = at_time
    sound.run("mic", clock)
    opened = [(what, at) for did, what, at in log if did == "open"]
    assert [what for what, _at in opened] == [(ownproc.MIC, i) for i in ("headset", "desk", "webcam", "desk")]
    assert opened[1][1] == pytest.approx(3.0, abs=ownproc.MIC_LOOK_S + 0.2) and opened[2][1] == pytest.approx(6.0, abs=0.2)
    assert len([1 for did, *_x in log if did == "close"]) == 4 and sound.file.written == clock.samples()


def test_windows_not_telling_its_microphone_costs_no_recording(sound, monkeypatch):
    """The look once a second failed, and the thread of the microphone ended the whole recording."""
    clock, opened = begun(), []

    def default():
        if 2.0 < sound.now < 6.0:
            raise wincom.ComError("CoCreateInstance", -1)
        return "headset"
    monkeypatch.setattr(ownproc, "default_microphone", default)
    sound.source = lambda what: opened.append(what) or types.SimpleNamespace(packets=lambda: iter(()), close=lambda: None)
    sound.at_time = lambda: sound.now > 9 and not clock.ended.is_set() and end(clock, sound.now)
    track = sound.run("mic", clock)
    assert opened == [(ownproc.MIC, "headset")] and track.trouble is None and sound.file.written == clock.samples()


def test_windows_naming_no_microphone_for_a_moment_leaves_no_gap(sound):
    """"" is no other microphone: the one that is heard was closed for it, and opened anew when it had its name again."""
    clock, log = begun(), []
    sound.source = lambda what: log.append(what) or types.SimpleNamespace(packets=lambda: iter(()), close=lambda: log.append("closed"))

    def at_time():
        sound.default = "" if 2.0 < sound.now < 6.0 else "headset"
        if sound.now > 9 and not clock.ended.is_set():
            end(clock, sound.now)
    sound.at_time = at_time
    sound.run("mic", clock)
    assert log == [(ownproc.MIC, "headset"), "closed"] and sound.file.written == clock.samples()


@pytest.mark.parametrize("meanwhile", ["another one", "off"])
def test_a_microphone_that_was_windows_default_before_is_not_opened_later(monkeypatch, meanwhile):
    """Windows names none just when its default is chosen again: the one from before that was neither chosen nor the default."""
    clock = begun()
    track, default = ownproc.Track("mic", "", clock), ["old"]
    monkeypatch.setattr(ownproc, "default_microphone", lambda: default[0])
    assert track.wanted() == (ownproc.MIC, "old")
    if meanwhile == "off":
        clock.muted.add("mic")
        assert track.wanted() is None
        clock.muted.clear()
    else:
        monkeypatch.setattr(clock, "microphone", lambda: "chosen", raising=False)
        assert track.wanted() == (ownproc.MIC, "chosen")
        monkeypatch.setattr(clock, "microphone", lambda: "", raising=False)
    default[0] = ""
    assert track.wanted() == (ownproc.MIC, "")                       # Windows' own default, whichever that is
    default[0] = "new"
    monkeypatch.setattr(ownproc, "MIC_LOOK_S", 0)
    assert track.wanted() == (ownproc.MIC, "new")


def test_who_has_the_microphone_off_is_asked_for_none(sound, monkeypatch):
    clock, asked = begun(), []
    clock.muted.add("mic")
    monkeypatch.setattr(ownproc, "default_microphone", lambda: asked.append(1) or "headset")
    sound.source = lambda what: asked.append(what)
    sound.at_time = lambda: sound.now > 5 and not clock.ended.is_set() and end(clock, sound.now)
    sound.run("mic", clock)
    assert asked == []


# ------------------------------------------------------------------ the role
def orders_of(monkeypatch, text):
    """The Orders after reading ``text``, and what it did once there was nothing more to read."""
    did = []
    monkeypatch.setattr(ownproc, "open", lambda *_a, **_k: io.BytesIO(text), raising=False)
    monkeypatch.setattr(ownproc, "time", types.SimpleNamespace(sleep=lambda s: did.append(s)))
    monkeypatch.setattr(ownproc.os, "_exit", lambda code: did.append("exit"))
    orders = ownproc.Orders()
    orders.run()
    return orders, did


def test_without_fog_scout_it_ends_even_when_it_hangs(monkeypatch):
    orders, did = orders_of(monkeypatch, b'{"do": "start"}\n')
    assert did == [ownproc.STUCK_S, "exit"]                    # on the thread that reads: no other one has to come back
    assert orders.wait() == {"do": "start"} and orders.now() == "parent"


def test_the_choice_of_the_microphone_does_not_wait_in_the_line(monkeypatch):
    first = b'{"window": 1, "base": "x", "mic_id": "a"}\n'
    orders, _did = orders_of(monkeypatch, first)
    assert orders.microphone == "a"
    orders, _did = orders_of(monkeypatch, first + b'{"do": "start"}\n{"do": "microphone", "id": "b"}\n')
    assert orders.microphone == "b" and orders.wait()["mic_id"] == "a" and orders.wait() == {"do": "start"}
    assert orders_of(monkeypatch, first + b'{"do": "microphone", "id": ""}\n')[0].microphone == ""


@pytest.mark.parametrize("lines, recorded, why", [
    (b'{"window": 1}\n{"do": "start"}\n{"do": "stop"}\n', True, "stop"),
    (b'{"window": 1}\n{"do": "stop"}\n', False, "stop"),
    (b'{"window": 1}\n{"do": "mute", "track": "mic"}\n{"do": "start"}\n{"do": "mute", "track": "pc"}\n{"do": "stop"}\n', True, "stop"),
    (b'{"window": 1}\n{"do": "mute", "track": "mic"}\n', False, "parent"),
    (b'{"window": 1}\n', False, "parent")])
def test_only_a_start_starts(monkeypatch, lines, recorded, why):
    orders, did = orders_of(monkeypatch, lines)
    did.clear()
    orders.start = lambda: None
    runs, said = [], []

    class Recording:
        width = height = 2
        encoder = ""

        def __init__(self, _order, _starting):
            pass

        def run(self, orders):
            runs.append(1)
            return orders.now()

        def finish(self):
            return True, {}
    monkeypatch.setattr(ownproc, "sys", types.SimpleNamespace(platform="win32", setswitchinterval=lambda _s: None))
    monkeypatch.setattr(ownproc, "Orders", lambda: orders)
    monkeypatch.setattr(ownproc, "Recording", Recording)
    monkeypatch.setattr(ownproc, "say", lambda state, **more: said.append((state, more.get("why"))))
    for name in ("_write_out", "_set_priority_class", "lift_driver_threads", "begin_thread"):
        monkeypatch.setattr(ownproc, name, lambda *_a: None)
    ownproc.main()
    assert did == ["exit"]                                     # at once: Windows may still call back
    assert bool(runs) == recorded and said == [("ready", None), ("finished", why)]
    assert orders.muted == {t for t in ("mic", "pc") if t.encode() in lines}      # known at once, never waiting behind another order


def test_a_pause_is_no_end(monkeypatch):
    orders, _did = orders_of(monkeypatch, b'{"do": "pause"}\n{"do": "resume"}\n{"do": "what"}\n')
    assert [orders.now() for _ in range(4)] == ["pause", "resume", "stop", "parent"]


def test_the_file_goes_on_where_it_was_paused(monkeypatch):
    said = []
    monkeypatch.setattr(ownproc, "say", lambda state, **more: said.append((state, more["seconds"], more["paused"])))
    r = ownproc.Recording.__new__(ownproc.Recording)
    r._clock, r._slots, r._base, r._names = ownproc.Clock(), None, "none", []
    r._pause(True, 5.0)
    assert said == [] and not r._clock.paused                  # nothing has begun
    r._clock.begin, r._slots = 10.0, ownproc.Slots(10.0)
    r._slots.take(r._slots.place(11.0))
    r._pause(True, 12.0)
    r._pause(True, 13.0)                                       # once is enough
    r._pause(False, 20.0)
    r._pause(False, 21.0)
    assert said == [("running", 2.0, True), ("running", 2.0, False)]
    assert r._slots.place(20.5) == 150 and r._clock.begin == r._slots.begin == 18.0      # 2.5 s, not 10.5


def test_what_is_heard_in_a_pause_is_left_out_and_no_silence_put_in(sound):
    clock = begun()

    class Heard:
        def __init__(self, _what):
            self.at = 0.0

        def packets(self):
            while self.at + 0.01 <= sound.now:
                yield self.at, 480, None
                self.at += 0.01

        def close(self):
            pass
    sound.source = Heard

    def at_time():
        if 1.0 <= sound.now < 4.0 and not clock.paused:
            clock.paused = sound.now
        elif sound.now >= 4.0 and clock.paused:
            clock.begin += sound.now - clock.paused
            clock.paused = 0.0
        elif sound.now >= 5.0 and not clock.ended.is_set():
            end(clock, sound.now)
    sound.at_time = at_time
    track = sound.run("mic", clock)
    assert track.seconds == pytest.approx(clock.end - clock.begin, abs=1 / 48) and clock.begin > 2.9 and track.silence < 0.2 * ownproc.SOUND_RATE


def test_two_pauses_close_together_keep_every_sound_where_it_was_heard(sound):
    """Last review of FSC-0142: a pause of 50 ms, and another right after: what was heard in the first never lands before it, and what
    was heard between them is there."""
    clock = begun()

    class Heard:
        at = 0.0

        def packets(self):
            while self.at + 0.11 <= sound.now:
                yield self.at, 480, 1000 + round(self.at * 100)
                self.at += 0.01

        def close(self):
            pass
    sound.source = lambda _what: Heard()

    def pause(on):
        if on and not clock.paused:
            clock.paused = sound.now
        elif not on and clock.paused:
            clock.pauses += ((clock.paused, sound.now),)
            clock.begin += sound.now - clock.paused
            clock.paused = 0.0

    def at_time():
        pause(1.0 <= sound.now < 1.05 or 1.10 <= sound.now < 2.0)
        if sound.now >= 3.0 and not clock.ended.is_set():
            end(clock, sound.now)
    sound.at_time = at_time
    clock.game = 55
    sound.run("other", clock)
    written = [d - 1000 for _n, d in sound.file.parts if d]
    assert not [i for i in written if 100 < i < 104 or 111 < i < 199] and {97, 98, 107, 108, 205, 250} <= set(written)
    assert written == sorted(written)


def test_a_game_that_is_always_ahead_does_not_hold_the_loop(monkeypatch):
    """There is a next picture every time it is asked for one."""
    def another(_pool, out):
        out._obj.value = 1
    monkeypatch.setattr(ownproc, "_next_frame", another)
    for name in ("_frame_time", "_frame_size", "close"):
        monkeypatch.setattr(ownproc, name, lambda *_a: None)
    for name in ("new", "query", "release", "iid"):
        monkeypatch.setattr(wincom, name, lambda *_a: ctypes.c_void_p(1))
    picture = object.__new__(ownproc.WindowPicture)
    picture._pool = ctypes.c_void_p(1)
    frames = picture.frames()
    count = len(list(itertools.islice(frames, 1000)))
    frames.close()
    assert count == ownproc.POOL


def test_the_role_loads_nothing_but_the_standard_library():
    """Started as Fog Scout starts it, told nothing: it ends. Then with the packages of this Python in reach: none is loaded."""
    p = subprocess.run([*ownrec.command()], cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    assert p.returncode == (0 if sys.platform == "win32" else 2) and not p.stdout
    p = subprocess.run([sys.executable, "-X", "importtime", "-m", "fogscout", "--own-recording"], cwd=ROOT, stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=120)
    loaded = {line.split("|")[-1].strip() for line in p.stderr.decode(errors="replace").splitlines() if line.startswith("import time:")}
    assert "fogscout.ownproc" in loaded
    assert not {m.split(".")[0] for m in loaded} & {"PySide6", "cv2", "numpy", "onnxruntime", "PIL", "mss"}


# ------------------------------------------------------------------ what it may ask of Windows
ALLOWED = {
    "kernel32": {"WaitForSingleObject", "CreateEventW", "SetEvent", "CloseHandle", "GetCurrentThread", "GetThreadPriority",
                 "SetThreadPriority", "SetPriorityClass"},
    "ntdll": {"NtGetNextThread"},
    "gdi32": {"D3DKMTSetProcessSchedulingPriorityClass"},
    "user32": {"IsWindow", "FindWindowExW", "GetWindowTextW", "GetWindowThreadProcessId"},
    "combase": {"RoInitialize", "RoUninitialize", "RoGetActivationFactory", "WindowsCreateString"},
    "ole32": {"CoCreateInstance", "CoTaskMemFree", "PropVariantClear"},
    "d3d11": {"D3D11CreateDevice", "CreateDirect3D11DeviceFromDXGIDevice"},
    "mfplat": {"MFStartup", "MFCreateDXGIDeviceManager", "MFCreateVideoSampleAllocatorEx", "MFCreateMemoryBuffer", "MFCreateSample",
               "MFCreateAttributes", "MFCreateMediaType"},
    "mfreadwrite": {"MFCreateSinkWriterFromURL"},
    "mmdevapi": {"ActivateAudioInterfaceAsync"},
}
OTHERS_PROCESS = ("OpenProcess", "OpenThread", "NtOpenProcess", "NtOpenThread", "NtGetNextProcess", "ReadProcessMemory",
                  "CreateToolhelp32Snapshot", "EnumProcesses", "EnumProcessModules", "NtQuerySystemInformation", "NtQueryInformationProcess",
                  "WTSEnumerateProcessesW", "DuplicateHandle", "SetWindowsHookExW", "SetWinEventHook")


def text_of(name):
    with open(os.path.join(PACKAGE, name), encoding="utf-8") as fh:
        return fh.read()


def tree_of(name):
    return ast.parse(text_of(name))


def modules():
    return sorted(f for f in os.listdir(PACKAGE) if f.endswith(".py"))


def without_docs(tree):
    docs = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)}
    return [n for n in ast.walk(tree) if id(n) not in docs]


def names_in(node):
    """What this node names: a name, an attribute, or a text that is one."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
        return node.value if isinstance(node.value, str) else node.value.decode("latin-1")
    return ""


def test_every_windows_function_of_the_recording_is_on_this_list():
    found = {}
    for name in ("ownproc.py", "wincom.py"):
        for n in ast.walk(tree_of(name)):
            if not isinstance(n, ast.Call):
                continue
            called = names_in(n.func)
            if called == "function":
                library, function = n.args[0], n.args[1]
                assert isinstance(library, ast.Constant) and isinstance(function, ast.Constant), (name, n.lineno)
                found.setdefault(library.value, set()).add(function.value)
            elif called == "dll":                              # only function() itself asks for a library by a name it was given
                assert name == "wincom.py" and isinstance(n.args[0], ast.Name) and n.args[0].id == "library"
            assert called not in ("windll", "oledll", "LoadLibrary", "CDLL", "OleDLL", "PyDLL", "getattr"), (name, n.lineno)
    assert found == ALLOWED


def test_only_the_recording_uses_these_calls():
    for name in modules():
        if name in ("ownproc.py", "wincom.py") or "wincom" not in text_of(name):
            continue
        for n in ast.walk(tree_of(name)):
            if isinstance(n, ast.ImportFrom):
                assert "wincom" not in [n.module or "", *(a.name for a in n.names)], name
            elif isinstance(n, ast.Import):
                assert not any("wincom" in a.name for a in n.names), name


def test_no_other_process_is_opened_or_listed():
    for name in ("ownproc.py", "wincom.py", "ownrec.py"):
        assert not [(n.lineno, names_in(n)) for n in without_docs(tree_of(name)) if names_in(n) in OTHERS_PROCESS], name


def places_of(wanted):
    """(module, function) of every place that names ``wanted``."""
    out = []
    for name in modules():
        if wanted not in text_of(name):
            continue
        tree = tree_of(name)
        inside = {}
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for n in ast.walk(fn):
                    inside[id(n)] = fn.name
        out += [(name, inside.get(id(n), "")) for n in without_docs(tree) if names_in(n) == wanted]
    return out


def test_a_windows_process_id_is_asked_for_in_two_functions_only():
    assert places_of("GetWindowThreadProcessId") == [("ownproc.py", "")]                       # where it is declared …
    assert places_of("_window_process") == [("ownproc.py", ""), ("ownproc.py", "game_pid"), ("ownproc.py", "discord_pid")]      # … and used
    tree = next(n for n in tree_of("ownproc.py").body if isinstance(n, ast.FunctionDef) and n.name == "discord_pid")
    asked = [n for n in ast.walk(tree) if isinstance(n, ast.If) and "_window_process" in {names_in(x) for x in ast.walk(n)}]
    assert len(asked) == 1 and names_in(asked[0].test.func.value) == "DISCORD_TITLE"           # only behind the look at its title


def test_the_games_process_id_goes_to_the_sound_and_nowhere_else():
    """The user's exception (docs/regeln/aufnahme.md): asked in one place, behind the look at the window's class and title; kept in one
    variable, which only what Windows is asked for the sound reads."""
    tree = next(n for n in tree_of("ownproc.py").body if isinstance(n, ast.FunctionDef) and n.name == "game_pid")
    asked = [n for n in ast.walk(tree) if isinstance(n, ast.If) and "_window_process" in {names_in(x) for x in ast.walk(n)}]
    assert len(asked) == 1 and names_in(asked[0].test.left) == "GAME_TITLE"                    # only behind the look at its title …
    assert [type(op) for op in asked[0].test.ops] == [ast.Eq]                                  # … the whole of it
    listed = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and names_in(n.func) == "_next_window"]
    assert len(listed) == 1 and names_in(listed[0].args[2]) == "GAME_CLASS"                    # … among the windows of its class
    assert places_of("game_pid") == [("ownproc.py", "_look_who")]
    used = [(fn.name, type(n.ctx).__name__) for fn in ast.walk(tree_of("ownproc.py")) if isinstance(fn, ast.FunctionDef)
            for n in ast.walk(fn) if isinstance(n, ast.Attribute) and n.attr == "game"]
    assert sorted(used) == [("__init__", "Store"), ("_look_who", "Store"), ("wanted", "Load"), ("wanted", "Load"), ("wanted", "Load")]
    assert not [n for n in ast.walk(tree_of("ownproc.py")) if names_in(n) in ("vars", "__dict__", "repr")]      # nor all of it at once


def test_only_threads_of_this_process_are_named():
    assert places_of("NtGetNextThread") == [("ownproc.py", "")]
    assert sorted(places_of("_next_thread")) == [("ownproc.py", ""), ("ownproc.py", "lift_driver_threads")]
    calls = [n for n in ast.walk(tree_of("ownproc.py")) if isinstance(n, ast.Call) and names_in(n.func) == "_next_thread"]
    assert [names_in(n.args[0]) for n in calls] == ["THIS_PROCESS"]
    assert ownproc.THIS_PROCESS == -1                                                          # the caller, whoever it is
    assert [p for p in places_of("THIS_PROCESS") if p[1] == ""] == [("ownproc.py", "")]        # set once
