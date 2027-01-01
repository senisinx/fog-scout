"""FSC-0100: Fog Scout's own profile and its own scene collection in OBS (``Own``) – made on the user's click only, so that the
user's set-up stays as it is. OBS is moved into them when DBD starts and back afterwards.

What counts (docs/regeln/obs.md):
* Nothing of the user's is changed or deleted, and of ours nothing is deleted either.
* Written is only into the profile and the collection that are ours: both carry a mark that only our own file knows (``SECTION``/
  ``MARK`` in the profile, ``KEY`` in the settings of the collection's first source). One that has our name only is never taken over:
  ours is called "Fog Scout 2" then.
* OBS is never moved while it records, streams, keeps the last seconds or runs its virtual camera – asked before every move.
* Moved is only between ours and the two the user came from, and only from where we left OBS. When it is somewhere else, the user
  chose that: it stays, and nothing moves by itself until the next click.
* From the click that chose ours to the one that takes it back (``State.wanted``) nothing is set up in the user's own scenes,
  wherever OBS is and whatever went wrong (``hands_off``): recorded is what they show by themselves.
* Before the first request of anything that takes more than one, the file says where OBS belongs (``State.half``). What broke off –
  OBS closed, Fog Scout ended – is put back at the next connection (``settle``).

Everything here runs on the recorder's thread. The file is Fog Scout's own; no file of OBS is read or written."""
from __future__ import annotations

import json
import logging
import time
import uuid
from dataclasses import asdict, dataclass, replace

from . import fsops
from .i18n import N_, _
from .obssource import ObsError, buffer_missing

log = logging.getLogger("fogscout")

FILE = "obs_own.json"
MAX_BYTES = 64 * 1024
NAME = "Fog Scout"
SECTION, MARK = "FogScout", "Setup"         # where in our profile the mark stands
KEY = "fogscout_setup"                      # … and in our collection: a setting of our window capture (OBS keeps those it does not know)
PROFILE, COLLECTION = 0, 1                  # the places in every pair here
LISTS = (("GetProfileList", "currentProfileName", "profiles"),
         ("GetSceneCollectionList", "currentSceneCollectionName", "sceneCollections"))
MOVES = (("SetCurrentProfile", "profileName"), ("SetCurrentSceneCollection", "sceneCollectionName"))
MAKES = (("CreateProfile", "profileName"), ("CreateSceneCollection", "sceneCollectionName"))
OUTPUTS = ("GetStreamStatus", "GetVirtualCamStatus", "GetReplayBufferStatus", "GetRecordStatus")
NOT_READY = 207                             # OBS changes its scene collection just now
NO_SUCH = (600, 602)                        # it has no source of that name
ELSEWHERE = 0                               # not OBS's: nothing was asked, OBS is not in ours (Recorder._look_first)
ANSWER_S = 30.0                             # a move answers when it is done: a big collection takes its time
ARRIVE_S, READY_S, POLL_S = 10.0, 10.0, 0.1

EXTRA_S = 10                                # the buffer keeps this much more than a clip
BUFFER_MB, BUFFER_MAX_MB = 512, 2048        # OBS's own size, and never more memory than that
BITS = 0.3                                  # of a pixel in a frame at the quality "HQ", rather too many
MAX_SIDE = 4096                             # obs-websocket takes no larger canvas or output
OBS_CANVAS = (1920, 1080)                   # what OBS gives a new profile on any larger screen
ENCODERS = (("nvidia", "nvenc"), ("amd", "amd"), ("radeon", "amd"), ("intel", "qsv"))     # OBS's words in the simple mode

# how it ended, or stands
WORKING, READY, INSIDE, STAYS, BUSY, CHOSEN, GONE, MISSING, FAILED, DISK, AWAY, BACK, LATER, HELD, OTHER, OUTSIDE = (
    "working", "ready", "inside", "stays", "busy", "chosen", "gone", "missing", "failed", "disk", "away", "back", "later", "held", "other",
    "outside")
TEXTS = {
    WORKING: N_("Richte das eigene Profil in OBS ein …"),
    READY: N_("Das Profil „Fog Scout“ ist eingerichtet. OBS wechselt dorthin, wenn DBD startet, und danach zurück."),
    INSIDE: N_("OBS nutzt gerade das Profil „Fog Scout“ und wechselt nach DBD zurück."),
    STAYS: N_("OBS nutzt das Profil „Fog Scout“."),
    BUSY: N_("OBS nimmt gerade auf, streamt oder hält die letzten Sekunden bereit. Fog Scout wechselt das Profil dann nicht. "
            "Klicke danach noch einmal auf „OBS einrichten“."),
    CHOSEN: N_("Du hast in OBS selbst gewechselt, dabei bleibt es. „OBS einrichten“ schaltet das eigene Profil wieder ein."),
    GONE: N_("Dein früheres Profil oder deine Szenensammlung gibt es in OBS nicht mehr. Bitte wähle in OBS selbst."),
    MISSING: N_("Das Profil „Fog Scout“ gibt es in OBS nicht mehr. „OBS einrichten“ legt es neu an."),
    FAILED: N_("Das eigene Profil liess sich nicht einrichten. Deine Einrichtung in OBS ist unverändert."),
    DISK: N_("Fog Scout kann sich deine Einrichtung nicht merken, darum bleibt OBS, wie es ist."),
    AWAY: N_("OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal auf „OBS einrichten“."),
    BACK: N_("OBS nutzt wieder deine Einrichtung. Das Profil „Fog Scout“ bleibt in OBS liegen."),
    LATER: N_("OBS wechselt zurück zu deiner Einrichtung, sobald es nichts mehr aufnimmt und erreichbar ist."),
    HELD: N_("In OBS läuft noch der Wiederholungspuffer. Bitte beende ihn in OBS, dann wechselt OBS zurück zu deiner Einrichtung."),
    OTHER: N_("Das eigene Profil gibt es nur, wenn OBS aufnimmt. Wähle zuerst „Aufnehmen mit: OBS“."),
    OUTSIDE: N_("OBS ist nicht im Profil „Fog Scout“. „OBS einrichten“ schaltet es wieder ein."),
}
AS_IT_IS = N_("Aufgenommen wird, was du in OBS selbst eingerichtet hast.")      # … while it is not in ours
GOOD = frozenset({READY, INSIDE, STAYS, BACK})

IN, OUT = "in", "out"                       # whose set-up OBS is in for the recorder (Own.enter); "" = as if there were no ours


def text(what: str) -> str:
    return _(TEXTS[what]) if what in TEXTS else ""


class Stopped(Exception):
    """It does not go on; ``args[0]``: one of the words above."""


class NotMade(Stopped):
    """OBS refused to make it: what has that name is not ours."""


@dataclass(frozen=True)
class State:
    profile: str = ""            # ours in OBS, "" = never made
    collection: str = ""
    mark: str = ""               # what stands in our profile
    before: tuple = ("", "")     # the user's own profile and collection
    only: bool = False           # OBS had nothing else in it when ours were made
    made: bool = False           # ours are complete
    place: str = ""              # where OBS was left: "in" ours or "out"; "" = nothing moves by itself
    half: bool = False           # OBS may be anywhere between the two: it belongs back to ``before``
    wanted: bool = False         # the user chose ours and has not taken it back since
    canvas: tuple = (0, 0)       # FSC-0127: the size we gave our profile, (0, 0) = none was noted

    @property
    def ours(self) -> tuple:
        return self.profile, self.collection


def read_state(raw: bytes) -> State:
    """What the file says; ValueError for anything that is not as we write it."""
    d = json.loads(raw.decode("utf-8"))
    if not isinstance(d, dict):
        raise ValueError("no object")
    d.setdefault("canvas", (0, 0))                              # a file from before there was one
    s = State(**{k: tuple(d[k]) if k in ("before", "canvas") else d[k] for k in State.__dataclass_fields__})
    if len(s.canvas) != 2 or not all(type(v) is int and v >= 0 for v in s.canvas):
        raise ValueError("no size")
    if (not all(isinstance(v, str) for v in (s.profile, s.collection, s.mark, s.place, *s.before)) or len(s.before) != 2
            or not all(isinstance(v, bool) for v in (s.only, s.made, s.half, s.wanted)) or s.place not in ("", "in", "out")):
        raise ValueError("not as written")
    return s


def free_name(taken) -> str:
    """"Fog Scout", or the first of "Fog Scout 2", "Fog Scout 3" … that OBS does not have."""
    had, name, n = {str(t).casefold() for t in taken}, NAME, 1
    while name.casefold() in had:
        n += 1
        name = f"{NAME} {n}"
    return name


def encoder_for(cards) -> str:
    """OBS's word for the encoder of the graphics card, the one with the most memory first; the processor when none is known. OBS
    itself puts the processor back when it cannot use it."""
    for card in cards:
        for maker, word in ENCODERS:
            if maker in card.lower():
                return word
    return "x264"


def buffer_for(clip_s: float, width: int, height: int) -> tuple:
    """(seconds, megabytes) of OBS's replay buffer for clips of ``clip_s``."""
    seconds = int(clip_s) + EXTRA_S
    need = width * height * 60 * BITS / 8 / 1e6 * seconds
    return seconds, int(min(BUFFER_MAX_MB, max(BUFFER_MB, need)))


def output_for(width: int, height: int) -> tuple:
    """The size of our canvas and of the recording: the picture's own, smaller only when obs-websocket cannot set that."""
    f = min(1.0, MAX_SIDE / max(width, height, 1))
    return tuple(int(v * f) // 2 * 2 if f < 1 else v for v in (width, height))


class Own:
    """``path``: our file, "" = there is none and nothing is ever made. ``leaving()``: the program is being quit. ``source``: our window
    capture, ``begin(c, settings)`` puts it into a collection just made, with ``settings`` more. ``size(screen)``: (width, height) of
    DBD's window, without one of the screen when ``screen``, else (0, 0). ``fitted(c, old)``: the canvas was ``old`` until now."""

    def __init__(self, path: str = "", leaving=lambda: False, source: str = "", begin=None, size=lambda screen: (0, 0), fitted=None):
        self.path, self.leaving, self.source, self.begin, self.size, self.fitted = path, leaving, source, begin, size, fitted
        self._state = None
        self.within = None           # FSC-0138: … s for all of it together (the recorder, while it must not wait for OBS)
        self._beginning = False      # our new collection has no mark yet: it gets it with its first source

    # ---- our file
    @property
    def state(self) -> State:
        if self._state is None:
            self._state = State()
            try:
                with open(self.path, "rb") as fh:
                    self._state = read_state(fh.read(MAX_BYTES))
            except FileNotFoundError:
                pass
            except (OSError, ValueError, TypeError, KeyError, RecursionError) as e:
                log.warning("OBS: das eigene Profil ist nicht bekannt (%s)", type(e).__name__)
        return self._state

    def _save(self, **changes):
        """First the file, then OBS: what cannot be kept is not begun."""
        new = replace(self.state, **changes)
        try:
            if not self.path:
                raise OSError("no file")
            fsops.write_atomic(self.path, json.dumps(asdict(new), ensure_ascii=False).encode("utf-8"))
        except OSError as e:
            log.warning("OBS: eigenes Profil nicht vermerkt (%s)", type(e).__name__)
            raise Stopped(DISK) from e
        self._state = new

    def _settled(self, **changes):
        """As _save, for what is true already: it counts for this start of the program when the disk does not take it."""
        try:
            self._save(**changes)
        except Stopped:
            self._state = replace(self.state, **changes)

    def words(self) -> str:
        """What the settings say of it at the start of the program."""
        s = self.state
        if s.half:
            return LATER
        if not s.made or not s.place:
            return OUTSIDE if s.wanted else ""
        return READY if s.place == "out" else STAYS if s.only else INSIDE

    # ---- asking OBS
    @staticmethod
    def _ask(c, kind: str, data: dict | None = None, wait: bool = True) -> dict:
        """``c.request``, once more while OBS changes its collection. Only for what changes nothing, and not right before a move
        (``wait`` False): there what was seen before would be old by then, see _step."""
        end = time.monotonic() + (READY_S if wait else 0)
        while True:
            try:
                return c.request(kind, data)
            except ObsError as e:
                if e.code != NOT_READY or time.monotonic() >= end:
                    raise
            time.sleep(POLL_S)

    def _where(self, c, wait: bool = True) -> tuple:
        """((profile, collection) on air, ([profiles], [collections]))."""
        got = [self._ask(c, kind, wait=wait) for kind, _now, _all in LISTS]
        return (tuple(str(d.get(now) or "") for d, (_k, now, _a) in zip(got, LISTS)),
                tuple([str(n) for n in d.get(names) or ()] for d, (_k, _n, names) in zip(got, LISTS)))

    def _free(self, c, kinds=OUTPUTS, wait: bool = True):
        """Nothing runs in OBS that a move would disturb; what it has not got does not run."""
        for kind in kinds:
            try:
                on = self._ask(c, kind, wait=wait).get("outputActive")
            except ObsError as e:
                if kind in ("GetVirtualCamStatus", "GetReplayBufferStatus") and e.code is not None and buffer_missing(e):
                    continue
                raise
            if on is not False:
                raise Stopped(BUSY)

    @staticmethod
    def _value(c, category: str, name: str) -> str:
        d = c.request("GetProfileParameter", {"parameterCategory": category, "parameterName": name})
        value = d.get("parameterValue")
        return str((d.get("defaultParameterValue") if value is None else value) or "")

    def _mine(self, c) -> bool:
        """The profile on air is the one we made: it carries our mark."""
        return bool(self.state.mark) and self._value(c, SECTION, MARK) == self.state.mark

    def _marked(self, c) -> bool:
        """The collection on air is the one we made: our window capture in it carries our mark."""
        try:
            had = self._ask(c, "GetInputSettings", {"inputName": self.source})
        except ObsError as e:
            if e.code in NO_SUCH:
                return False
            raise
        return bool(self.state.mark) and (had.get("inputSettings") or {}).get(KEY) == self.state.mark

    def inside(self, c) -> bool:
        """OBS is in ours, both of them, and they are the ones we made. Asks nothing when there are none."""
        s = self.state
        return s.made and self._where(c)[0] == s.ours and self._mine(c) and self._marked(c)

    def hands_off(self, c) -> bool:
        """Nothing may be set up in what is on air: the user chose ours, and that is not it. Asks nothing when there is none."""
        s = self.state
        return (s.wanted or s.half) and (not s.profile or not (self._beginning or self._marked(c))
                                         or self._where(c)[0] != s.ours)       # last

    def on_air(self, c) -> bool:
        """OBS is in our profile. Asks nothing when there is none."""
        kind, now, _names = LISTS[PROFILE]
        return bool(self.state.profile) and self._ask(c, kind).get(now) == self.state.profile

    # ---- moving
    def _step(self, c, i: int, name: str, at: tuple, how=MOVES) -> tuple:
        """One move from ``at`` to ``name`` and the wait until OBS is there; where it is then."""
        kind, field = how[i]
        end = time.monotonic() + READY_S
        while True:                             # OBS was not ready: everything is looked at again before it is asked once more
            try:
                self._free(c, OUTPUTS[:-1], wait=False)
                if self._where(c, wait=False)[0] != at:
                    raise Stopped(CHOSEN)
                self._free(c, OUTPUTS[-1:], wait=False)     # last: between this and the move there is nothing any more
                c.request(kind, {field: name})
                break
            except ObsError as e:
                if e.code is None or e.code == NOT_READY and time.monotonic() >= end:
                    raise
                if e.code != NOT_READY:
                    raise NotMade(FAILED) if how is MAKES else Stopped(FAILED)
            time.sleep(POLL_S)
        want = (name, at[COLLECTION]) if i == PROFILE else (at[PROFILE], name)
        end = time.monotonic() + ARRIVE_S
        while True:
            now, _have = self._where(c)
            if now == want:
                return now
            if now != at:
                raise Stopped(CHOSEN)
            if time.monotonic() >= end:
                raise Stopped(FAILED)
            time.sleep(POLL_S)

    def _go(self, c, at: tuple, to: tuple):
        """OBS from ``at`` to ``to`` = (profile, collection)."""
        now, have = self._where(c)
        if now != at:
            raise Stopped(CHOSEN)
        if any(name not in names for name, names in zip(to, have)):
            raise Stopped(GONE)
        for i in (PROFILE, COLLECTION):
            if at[i] != to[i]:
                at = self._step(c, i, to[i], at)

    def _home(self, at: tuple) -> tuple:
        """Where OBS belongs without us: only what is ours is replaced."""
        return tuple(was if now and now == own else now for now, own, was in zip(at, self.state.ours, self.state.before))

    def _run(self, c, work):
        """``work()``; whatever stops it, OBS is put back to where it was – never against the user, and never while it is busy
        (then ``half`` stays, and settle does it). An ObsError without a code is a lost connection: it goes to the caller, and
        ``half`` stays as well."""
        patience, c.timeout = c.timeout, max(c.timeout, ANSWER_S)
        c.limit(self.within)
        try:
            return self._stopped(c, work)
        finally:
            c.timeout = patience
            c.limit(None)

    def _stopped(self, c, work):
        try:
            return work()
        except ObsError as e:
            if e.code is None or e.code == NOT_READY:
                raise
            log.info("OBS: eigenes Profil: %s", e)
            why = FAILED
        except Stopped as e:
            why = e.args[0]
        if why == CHOSEN:
            self._settled(half=False, place="")
        elif self.state.half:
            why = self._put_back(c) or why
        log.info("OBS: eigenes Profil: %s", why)
        return why

    def _put_back(self, c) -> str:
        """Ends what is half done. "" = OBS is where it belongs."""
        try:
            at = self._where(c)[0]
            self._go(c, at, self._home(at))
        except Stopped as e:
            why = e.args[0]
        except ObsError as e:
            if e.code is None or e.code == NOT_READY:
                raise
            why = FAILED
        else:
            self._settled(half=False, place="out" if self.state.place == "in" else self.state.place)
            return ""
        if why in (CHOSEN, GONE):
            self._settled(half=False, place="")
        return why

    # ---- what the recorder asks for
    def settle(self, c) -> str:
        """A connection to OBS after something broke off: OBS goes back to the user's own set-up. "" = done."""
        def work():
            at, s = self._where(c)[0], self.state
            if any(now not in (own, was) for now, own, was in zip(at, s.ours, s.before)):
                raise Stopped(CHOSEN)
            return self._put_back(c)
        return self._run(c, work) if self.state.half else ""

    def enter(self, c, clip_s: float, move: bool = True) -> tuple:
        """DBD runs: (IN, OUT or "", what to tell or ""). Asks nothing when there is none. ``move`` False: OBS stays where it is, only
        looked at."""
        if not self.state.profile:
            return (OUT, OUTSIDE) if self.state.wanted else ("", "")
        told = (self.settle(c) or self._run(c, lambda: self._enter(c, clip_s))) if move else ""
        if self.inside(c):
            return IN, ""
        s = self.state
        if s.wanted or s.half:
            return OUT, told or (LATER if s.half else OUTSIDE if move else BUSY)
        return "", told

    def _enter(self, c, clip_s) -> str:
        s = self.state
        if not s.made:
            return ""
        at, have = self._where(c)
        if at != s.ours:
            if not s.place:
                return ""
            if s.place == "in" or at != s.before:
                raise Stopped(CHOSEN)
            if any(name not in names for name, names in zip(s.ours, have)):
                self._settled(place="")
                return MISSING
            self._save(half=True)
            self._go(c, at, s.ours)
        if not self._mine(c) or not self._marked(c):
            self._settled(place="")
            raise Stopped(MISSING)
        if self.state.half:
            self._save(half=False, place="in")
        self._resize(c, clip_s)
        self._longer(c, clip_s)
        return ""

    def leave(self, c) -> str:
        """DBD is gone. BUSY: once more later. "" = nothing to do."""
        def work():
            s = self.state
            at, have = self._where(c)
            if at != s.ours:
                raise Stopped(CHOSEN)
            if s.only and all([n for n in names if n != own] == [was] for names, own, was in zip(have, s.ours, s.before)):
                return STAYS
            self._free(c)
            self._save(half=True, place="out")
            return self._put_back(c) or READY
        return self._run(c, work) if self.state.place == "in" else ""

    def want_back(self) -> bool:
        """The user's click on the way back: from now on OBS belongs to the user's own set-up. False: it cannot be kept."""
        try:
            self._save(half=bool(self.state.profile), place="", wanted=False)
        except Stopped:
            return False
        return True

    def back(self, c) -> str:
        """… and there it goes, or later."""
        why = self._run(c, lambda: self._put_back(c))
        return {"": BACK, BUSY: LATER, FAILED: LATER, CHOSEN: BACK}.get(why, why)

    # ---- making them
    def want(self, on: bool = True):
        """The user's click on ours, before anything else: from now on theirs is left alone, also when it goes wrong. False: nothing
        came of it, and it was not so before."""
        self._settled(wanted=on)

    def make(self, c, clip_s: float, cards, own_inputs=()) -> str:
        """The user's click: our profile and collection are there, complete and tried out. OBS stays in them only when it has nothing
        else (``State.only``); DBD's start brings it there otherwise."""
        return self._run(c, lambda: self._make(c, clip_s, cards, own_inputs))

    def _make(self, c, clip_s, cards, own_inputs) -> str:
        if self.inside(c):
            self._save(half=False, place="in")
            return STAYS if self.state.only else INSIDE
        at, _have = self._where(c)
        s = self.state
        if at[COLLECTION] == s.collection and not s.half and s.place != "in" and not self._marked(c):
            self._save(collection="", made=False)               # it has our name only: that is where the user is
        home = self._home(at)
        if home != at:
            self._save(half=True)
            self._go(c, at, home)
        at, have = self._where(c)
        only = self._alone(c, at, have, own_inputs)
        sound = [("Audio", n, self._value(c, "Audio", n)) for n in ("SampleRate", "ChannelSetup")]
        there = self._take_up(c, at, have, only)
        if not there:
            self._new(c, at, have, only)
        if not self.state.made:
            self._fill(c, at, clip_s, cards, sound, there)
        if self.leaving():
            raise Stopped(FAILED)
        if self.state.only:
            self._save(made=True, half=False, place="in")
            return STAYS
        self._save(made=True, place="out")
        why = self._put_back(c)
        return {"": READY, BUSY: LATER}.get(why, why)

    def _alone(self, c, at, have, own_inputs) -> bool:
        """OBS is there for Fog Scout only: one profile and one collection besides ours, and in that one no source of the user's.
        In doubt it is not."""
        if any([n for n in names if n != own] != [now] for names, own, now in zip(have, self.state.ours, at)):
            return False
        special = {v for v in c.request("GetSpecialInputs").values() if v}
        inputs = {i.get("inputName") for i in c.request("GetInputList").get("inputs", [])}
        return not inputs - special - set(own_inputs)

    def _take_up(self, c, at, have, only) -> bool:
        """What an earlier click made and is still there: OBS is in it, and its mark was seen. False: OBS is where it was."""
        s = self.state
        if not s.profile or s.profile not in have[PROFILE]:
            return False
        self._save(before=at, only=only, half=True, place="")
        there = (s.profile, at[COLLECTION])
        self._go(c, at, there)
        if not self._mine(c):
            self._go(c, there, at)
            return False
        if s.collection and s.collection in have[COLLECTION]:
            self._go(c, there, s.ours)
            if self._marked(c):
                return True
            self._go(c, s.ours, there)                          # it has our name only, or broke off before its mark
            self._save(only=False)
        self._save(made=False, collection="")
        self._new_collection(c, have, at[COLLECTION])
        return True

    def _new(self, c, at, have, only):
        name = free_name(have[PROFILE])
        self._save(profile=name, collection="", mark=uuid.uuid4().hex, before=at, only=only, made=False, half=True, place="")
        try:
            self._step(c, PROFILE, name, at, MAKES)
        except NotMade:
            self._settled(profile="", mark="")
            raise
        self._write(c, SECTION, MARK, self.state.mark, marked=False)
        if not self._mine(c):
            raise Stopped(FAILED)
        self._new_collection(c, have, at[COLLECTION])

    def _new_collection(self, c, have, at: str):
        """``at``: the collection the user is in – when it is another one by now, they chose that."""
        name = free_name(have[COLLECTION])
        self._save(collection=name)
        try:
            self._step(c, COLLECTION, name, (self.state.profile, at), MAKES)
        except NotMade:
            self._settled(collection="")
            raise
        self._beginning = True
        try:
            self.begin(c, {KEY: self.state.mark})
        except ObsError as e:
            raise Stopped(CHOSEN) if e.code == ELSEWHERE else e
        finally:
            self._beginning = False
        if not self._marked(c):
            raise Stopped(FAILED)

    def _write(self, c, category, name, value, marked=True):
        """One value, and only into our profile: looked at right before."""
        if marked and not self._mine(c):
            raise Stopped(CHOSEN)
        if not self.on_air(c):                  # last
            raise Stopped(CHOSEN)
        c.request("SetProfileParameter", {"parameterCategory": category, "parameterName": name, "parameterValue": str(value)})

    def _fill(self, c, at, clip_s, cards, sound, there: bool):
        """The values (PLAN-001, 3), then away and back: OBS builds its outputs from them only when it comes into a profile. ``there``: the
        profile is an earlier one, only its collection was gone – a size the user gave it stays (FSC-0127)."""
        ours = self.state.ours
        video = c.request("GetVideoSettings")
        had = tuple(int(video.get(k) or 0) for k in ("baseWidth", "baseHeight"))
        size = self.size(True)                      # FSC-0127: what OBS gives a new profile is no more than OBS_CANVAS
        theirs = there and had != (self.state.canvas if min(self.state.canvas) > 0 else OBS_CANVAS)
        out = output_for(*(size if min(size) > 0 and not theirs else had))
        seconds, room = buffer_for(clip_s, *out)
        want = [("Output", "Mode", "Simple"), ("SimpleOutput", "RecQuality", "HQ"), ("SimpleOutput", "RecTracks", "31"),
                ("SimpleOutput", "RecRB", "true"), ("SimpleOutput", "RecRBTime", str(seconds)),
                ("SimpleOutput", "RecRBSize", str(room))]
        for row in [s for s in sound if s[2]] + want + [("SimpleOutput", "RecEncoder", encoder_for(cards))]:
            self._write(c, *row)
        if min(out) > 0 and not theirs:
            self._set_canvas(c, had, out, {"fpsNumerator": 60, "fpsDenominator": 1})
        away = (at[PROFILE], ours[COLLECTION])
        self._go(c, ours, away)
        self._go(c, away, ours)
        if not self._mine(c) or any(self._value(c, cat, name) != value for cat, name, value in want):
            raise Stopped(FAILED)
        c.request("GetReplayBufferStatus")          # refused: OBS has none, the values did not take
        log.info("OBS: eigenes Profil eingerichtet, Encoder %s", self._value(c, "SimpleOutput", "RecEncoder"))
        for name in c.request("GetSpecialInputs").values():
            if name:
                if self._where(c)[0] != ours:       # last: elsewhere these are the user's
                    raise Stopped(CHOSEN)
                c.request("SetInputMute", {"inputName": name, "inputMuted": True})

    def _set_canvas(self, c, had: tuple, size: tuple, more: dict):
        if not self.on_air(c):                      # last
            raise Stopped(CHOSEN)
        c.request("SetVideoSettings", dict(more, baseWidth=size[0], baseHeight=size[1], outputWidth=size[0], outputHeight=size[1]))
        self._settled(canvas=size)                  # afterwards: noted before and refused, it would look like the user's own next time
        if self.fitted is not None and had != size:
            self.fitted(c, had)

    def _resize(self, c, clip_s):
        """FSC-0127: our profile gets the size of DBD's window, as long as it still has the one we gave it – or, when none was noted,
        the one OBS gives a new profile. Any other is the user's and stays. Not while OBS puts anything out; then the next time."""
        try:
            self._free(c)                           # first: measuring may take its time (Recorder._own_size), and a round may be waiting
        except Stopped as e:
            if e.args[0] != BUSY:
                raise
            return
        size = self.size(self.state.canvas == (0, 0))
        if min(size) <= 0:
            return
        want = output_for(*size)
        video = c.request("GetVideoSettings")
        base, out = (tuple(int(video.get(a + b) or 0) for b in ("Width", "Height")) for a in ("base", "output"))
        ours = self.state.canvas if min(self.state.canvas) > 0 else OBS_CANVAS
        if base != ours or any(not 0 <= a - b < 4 for a, b in zip(ours, out)):      # (OBS cuts the output to what its encoders take)
            return
        if base == want:
            if self.state.canvas != want:
                self._settled(canvas=want)
            return
        try:
            self._free(c)
            if not self._mine(c):
                raise Stopped(CHOSEN)
            self._set_canvas(c, base, want, {})
            seconds, room = buffer_for(clip_s, *want)
            if int(float(self._value(c, "SimpleOutput", "RecRBSize") or 0)) < room:
                self._write(c, "SimpleOutput", "RecRBSize", room)
        except Stopped as e:
            if e.args[0] != BUSY:
                raise
        except ValueError:
            pass
        except ObsError as e:
            if e.code is None:
                raise
            log.info("OBS: Leinwand nicht angepasst (%s)", e)

    def _longer(self, c, clip_s):
        """The clips got longer since: so does the buffer. It counts from its next start on."""
        try:
            if int(float(self._value(c, "SimpleOutput", "RecRBTime") or 0)) >= int(clip_s) + EXTRA_S:
                return
            video = c.request("GetVideoSettings")
            seconds, room = buffer_for(clip_s, int(video.get("outputWidth") or 0), int(video.get("outputHeight") or 0))
            self._write(c, "SimpleOutput", "RecRBTime", seconds)
            self._write(c, "SimpleOutput", "RecRBSize", room)
        except ValueError:
            pass
