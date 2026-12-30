"""FSC-0080: the censor boxes remembered for the next clip (setting ``clip_censor_boxes``), as one editor window changes them.
The list belongs to every window. A window takes an entry out or moves it only when it put exactly this one there, or when its
box was that very entry as the clip was opened (_Right) – never because two places are close to each other: that only says
whether a box would be there twice. When in doubt an entry stays – a box too many in the next clip is seen and removed, a
missing one shows a name. No window, no file: the list comes in and goes out.
FSC-0086: a fraction of a 21:9 picture is another place in a 16:9 one. An entry is [x, y, w, h, part]: where the box lies in
the pictures it was made on, and what share of their width the 16:9 game picture takes (clipedit.game_part). A window shows it
where the same of the game lies in its own recording (here) and never writes that back. Without ``part`` (versions before) it
is not known where it belongs: it stays where it is and the window says so. The setting keeps the places as ever, so that
older versions can read them, and [x, y, w, h, part] in ``clip_censor_formats``."""
from __future__ import annotations

import math
import weakref
from typing import NamedTuple

from . import hudnames
from .clipedit import NAMES_BOX, _numbers, box_window, game_part, has_box, renewed_boxes

SAME_PART = 0.001                # so close two formats are the same (1366x768 is one of 16:9)

_rights = weakref.WeakSet()      # what the windows of this run may still take out (_Right)


def place(box) -> list:
    """Where a box is, as it is compared: four digits, no time window."""
    box = list(box)[:4]
    return [round(float(v), 4) for v in box] if _numbers(box) else box


def entry(box) -> list:
    """What the list has for a box: its place – at the names box of older versions today's, as reading the setting gives it."""
    return renewed_boxes([place(box)])[0]


def _names_part(box) -> float | None:
    """The names box is put by a button: its place says for which format."""
    nx, ny, nw, nh = NAMES_BOX
    part = box[2] / nw
    fits = (abs(box[1] - ny) <= 0.0002 and abs(box[3] - nh) <= 0.0002 and 0.3 <= part <= 1.001
            and abs(box[0] - ((1 - part) / 2 + nx * part)) <= 0.0006)
    return min(1.0, round(part, 4)) if fits else None


def _part(value) -> float | None:
    """The share of an entry's format; None = damaged, as if it were not known."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0.05 <= value <= 1:
        return None
    return round(float(value), 4)


def remembered(boxes, formats=()) -> list:
    """The entries of the setting: its ``boxes`` with what ``formats`` has for exactly this place. The names box of older
    versions is today's (renewed_boxes), once."""
    parts = {}
    for f in formats or ():
        if isinstance(f, (list, tuple)) and len(f) == 5 and _numbers(f[:4]) and (part := _part(f[4])) is not None:
            parts.setdefault(tuple(place(f)), []).append(part)
    out = []                                                             # [(entry, was it an old names box) …]
    for box in boxes or ():
        if not isinstance(box, (list, tuple)) or len(box) not in (4, 5):
            continue
        at = place(box)
        mine = [p for p in [_part(box[4])] if p is not None] if len(box) == 5 else parts.get(tuple(at), [])[:1] if _numbers(at) else []
        if len(box) == 4 and mine:
            parts[tuple(at)].pop(0)
        new = renewed_boxes([at])[0]
        if not mine and _numbers(new) and (part := _names_part(new)) is not None:
            mine = [part]
        out.append((new + mine, new != at))
    return [e for i, (e, old) in enumerate(out)
            if not (old and has_box([o[:4] for j, (o, was) in enumerate(out) if (j < i or not was) and o[4:] == e[4:]], e[:4]))]


def saved(kept) -> tuple:
    """(clip_censor_boxes, clip_censor_formats) for these entries."""
    return [list(e[:4]) for e in kept], [list(e) for e in kept if len(e) == 5]


def here(entry, part) -> list:
    """Where the box of ``entry`` lies in a picture of the format ``part``: over the same of the game, rather a little more
    than less. What lay mostly beside the game picture is no part of it – a window of another program keeps its distance from
    the edge of the screen: both places are covered. What went to the edge does so here."""
    box = list(entry[:4])
    if part is None or len(entry) != 5 or abs(entry[4] - part) <= SAME_PART:
        return box
    (x, y, w, h), own = box, entry[4]
    a, b = ((v - (1 - own) / 2) / own for v in (x, x + w))               # in the game picture
    left, right = (1 - part) / 2 + a * part, (1 - part) / 2 + b * part
    if (min(b, 1.0) - max(a, 0.0)) * own < w / 2:
        far = part / own
        ends = (x * far, (x + w) * far) if x + w / 2 < 0.5 else (1 - (1 - x) * far, 1 - (1 - x - w) * far)
        left, right = min(left, ends[0]), max(right, ends[1])
    left = 0.0 if x <= 0.0005 else max(0.0, math.floor(left * 1e4 + 1e-3) / 1e4)
    right = 1.0 if x + w >= 0.9995 else min(1.0, math.ceil(right * 1e4 - 1e-3) / 1e4)
    return [round(left, 4), y, round(right - left, 4), h]


def shown(kept, part) -> list:
    """The boxes a new clip of the format ``part`` gets: one for each place, though two formats have an entry for it."""
    out = []
    for e in kept:
        box = here(e, part)
        if not has_box([b for b, of in out if of != e[4:]], box):
            out.append((box, e[4:]))
    return [b for b, _of in out]


def moved(box, own, other) -> list:
    """Where ``box``, seen on a picture of the size of ``own``, lies on one of ``other`` (both clipedit.Info): over the same of the
    game. With bars above and below in one of them both heights are covered."""
    x, y, w, h = here([*box[:4], game_part(own.width, own.height)], game_part(other.width, other.height))
    (oy, oh), (ty, th) = (hudnames.game_rect(i.width, i.height)[1::2] for i in (own, other))
    if abs(oh / own.height - th / other.height) > SAME_PART:                                    # rather a little more, as in here
        a, b = ((v * own.height - oy) / oh * th / other.height + ty / other.height for v in (y, y + h))
        a, b = max(0.0, math.floor(min(a, y) * 1e4 + 1e-3) / 1e4), min(1.0, math.ceil(max(b, y + h) * 1e4 - 1e-3) / 1e4)
        y, h = round(a, 4), round(b - a, 4)
    return [x, y, w, h]


def on_picture(boxes, first, own) -> list:
    """FSC-0107: what the ``boxes`` of a montage hide on the picture of one of its recordings (``own``, a clipedit.Info): themselves,
    and in another format than that of the ``first`` recording also where each lies there (moved), for the same seconds. The one
    sum for the preview, every export, a still and what an AI sees; in the first one's format ``boxes`` as they are."""
    out = [list(b) for b in boxes]
    if (own.width, own.height) == (first.width, first.height) or min(first.width, first.height, own.width, own.height) <= 0:
        return out
    seen = set(map(tuple, out))                          # the very same only: one nearly the same may begin a picture later
    for box in boxes:
        if not all(map(math.isfinite, box[:4])):         # broken settings: the others are hidden all the same
            continue
        there = [*moved(box, first, own), *box[4:]]
        if tuple(there) not in seen:
            seen.add(tuple(there))
            out.append(there)
    return out


class _Right:
    """The entry one box of the window ``of`` may take along when it goes. It ends for good (``entry`` None) once another
    window counts on it. ``moved``: another window put it elsewhere."""

    def __init__(self, entry, of):
        self.entry, self.of, self.moved = entry, of, False
        _rights.add(self)


class _Link(NamedTuple):
    """A box of the clip that is remembered. One without a time window that has none is of this clip (a project's)."""
    at: list
    right: _Right | None         # None: it lies on an entry that was there already
    then: bool                   # remembered when the clip was opened: taking it away here is for this clip


def _aside(box) -> list:
    """Where the link of a remembered box is while that has a time window: no box of the clip is found there (_take)."""
    return place(box) + ["for a while"]


class KeptBoxes:
    def __init__(self, boxes=(), known=None, part=None):
        """``boxes`` = the remembered ones this clip got, ``known`` = all entries there were when it was opened, ``part`` = the
        format of its recording (None: the boxes are the entries)."""
        boxes, self._me, self.part = list(boxes), object(), part
        self.known = [self._entry(b) for b in boxes] if known is None else \
            [list(e) if len(e) == 5 else entry(e) for e in known]                # what the window says of a box goes by these
        self._opened = []
        for b in boxes:
            own = next((e for e in reversed(self.known) if here(e, part) in (place(b), entry(b))), None)
            self._opened.append(_Link(place(b), None if own is None else _Right(own, self._me), True))
        self._links = list(self._opened)
        self._steps, self._undone = [], []      # [[before, after, what is asked, what was done, links and known before] …]

    def _entry(self, box) -> list:
        """What the list gets for a box of this clip."""
        return entry(box) + ([] if self.part is None else [self.part])

    def near(self, entries, box) -> list:
        """Those of ``entries`` that put a box where ``box`` is in this clip."""
        return [e for e in entries if has_box([here(e, self.part)], box)]

    def unsure(self) -> bool:
        """This clip has a box of which is not known for which format it is."""
        return self.part is not None and any(k.right is not None and k.right.entry is not None and len(k.right.entry) == 4
                                             for k in self._links)

    def shows(self, boxes):
        """The clip has other boxes now (a project's), only ``boxes`` are remembered ones, of those it was opened with. What the
        window put there before is no longer its own; no step leads back."""
        opened, self._links = list(self._opened), []
        for b in boxes:
            link = next((k for k in opened if k.at == place(b)), None)
            if link is not None:
                opened.remove(link)
            self._links.append(link or _Link(place(b), None, True))
        self._steps, self._undone = [], []

    # ---- whose an entry is
    def _take(self, box, others) -> _Link | None:
        """The link of ``box``, no longer one of this clip's. Which of two on each other it was nobody can tell: the one with a
        right goes first, its entry stays for the one of ``others`` there (_loose) – that one takes nothing along later. Was one
        of them remembered when the clip was opened, both count as that: taken away here, they stay."""
        here = [k for k in self._links if k.at == place(box)]
        if any(k.then for k in here) and not all(k.then for k in here):
            here = [k._replace(then=True) for k in here]
            self._links = [k for k in self._links if k.at != place(box)] + here
        link = next((k for k in here if k.right is not None and k.right.entry is not None), here[0] if here else None)
        if link is not None:
            self._links = [k for k in self._links if k is not link]
            if len(here) == 1 and any(place(b) == link.at for b in others):
                self._links.append(_Link(link.at, None, False))
        return link

    def _shared(self, entries, mine=False):
        """This window counts on ``entries`` too: no other one takes them out any more (``mine``: nor does this one)."""
        for right in list(_rights):
            if right.entry in entries and (mine or right.of is not self._me):
                right.entry, right.moved = None, False

    def _loose(self, kept, what, others) -> int | None:
        """The index of the entry ``what`` that may go now: none that one of ``others``, the clip's other boxes, needs. Those
        that lie on another entry too count on that one from now on."""
        if what is None or what not in kept:
            return None
        i = kept.index(what)
        rest = kept[:i] + kept[i + 1:]
        for b in [entry(b) for b in others if self.near([what], entry(b))]:
            if not self.near(rest, b):
                return None
            self._shared(self.near(rest, b))
        return i

    def _put(self, kept, box, i, then):
        """``box`` is remembered: by the entry that is there already, else by its own at ``i``. What was put in, or None."""
        new, there = self._entry(box), self.near(kept, entry(box))
        self._shared(there or [new])
        if not there:
            kept.insert(i, new)
        self._links.append(_Link(place(box), None if there else _Right(new, self._me), then))
        return None if there else new

    # ---- a change of the clip's boxes
    def change(self, kept, before, after, forget=False) -> list:
        """The list after the clip's boxes went from ``before`` to ``after``; ``forget`` = the one taken away is not wanted
        any more. A box with a time window is of this recording and never remembered; one of last time's that had one for a while
        is that again afterwards."""
        before, after = [list(b) for b in before], [list(b) for b in after]
        if before == after:
            return kept
        other = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
        if len(before) == len(after) and len(other) == 1:                # one box: moved, sized or with another window
            gone, came = [before[other[0]]], [after[other[0]]]
        else:
            gone, came = _less(before, after), _less(after, before)
        always = [[b for b in boxes if box_window(b) is None] for boxes in (gone, came)]
        if len(gone) == len(came) == 1 and all(always):
            asked = [("move", gone[0], came[0])]
        elif len(gone) == len(came) == 1 and any(always) and place(gone[0]) == place(came[0]):
            asked = [("limit", gone[0], None) if always[0] else ("always", None, came[0])]
        else:
            asked = [("forget", b, None) for b in gone] if forget else [("drop", b, None) for b in always[0]]
            asked += [("add", None, b) for b in always[1]]
        step = [before, after, asked, [], None, False]                   # …, done, links and known before, stayed on undo
        kept = self._do(kept, step)
        self._steps, self._undone = self._steps[-499:] + [step], []
        return kept

    def _do(self, kept, step, again=False) -> list:
        """What ``step`` asks for (``again``: a redo), as far as the list of now has it; the step keeps what was really done."""
        step[3], step[4] = [], (list(self._links), list(self.known))
        aside = [_aside(b) for b in step[0] if box_window(b) is not None]          # one that was moved or removed is no longer it
        self._links = [k for k in self._links if len(k.at) == 4 or k.at in aside]
        kept, done = [list(b) for b in kept], step[3]                    # [(entry taken out, entry put in, where, its right) …]
        for what, old, new in step[2]:
            others = [b for b in step[1] if box_window(b) is None]       # the clip's boxes afterwards, without the moved one
            if what == "move":
                others.remove(new)
            link = None if old is None or box_window(old) is not None else self._take(old, others)
            if what == "forget":
                gone = self._entry_of(kept, link, old)
                same = [] if gone is None else [e for e in self.near(kept, here(gone, self.part)) if e[4:] != gone[4:]]
                for e in [gone, *same]:                                  # one of another format there would bring it back
                    while (i := self._loose(kept, e, others)) is not None:
                        done.append((kept.pop(i), None, i, None))
                continue
            if what == "move" and link is None:                          # not a remembered one
                continue
            if what == "limit" and link is not None and link.then:       # its entry stays, and so does whose it is
                self._links.append(link._replace(at=_aside(old)))
                continue
            back = what == "always" and next((k for k in self._links if k.at == _aside(new)), None)
            if back and not any(b not in others and place(b) == place(new) for b in step[1]):       # else: whose it is, is not sure
                self._links.remove(back)
                if back.right is not None and back.right.entry in kept:
                    self._shared([back.right.entry])
                    self._links.append(back._replace(at=place(new)))
                    continue
            if again and step[5] and (link.right is None or link.right.entry not in kept):
                self._links.append(link._replace(at=place(new)))         # it stays where the other window put it
                continue
            i = self._loose(kept, link.right.entry if link is not None and link.right is not None else None, others)
            gone = kept.pop(i) if i is not None and (what == "move" or not link.then) else None
            came = None
            if what == "move" and gone:
                for right in [r for r in list(_rights) if r.entry == gone and r.of is not self._me]:
                    right.moved = True
            if new is not None:
                then = link.then if link is not None else bool(back) and bool(self.near(kept, entry(new)))
                came = self._put(kept, new, len(kept) if gone is None else i, then)
                if then:                                                 # one of last time's stays that at its new place
                    self.known.append(self._entry(new))
            if gone or came:
                done.append((gone, came, kept.index(came) if came else i, self._links[-1].right if came else None))
        return kept

    def _entry_of(self, kept, link, box):
        """The entry a box that is not wanted any more stands for: its own, without one that at its place or beside it."""
        if link is not None and link.right is not None and link.right.entry is not None:
            return link.right.entry
        near = self.near(kept, place(box))
        return next((e for e in near if here(e, self.part) == place(box)), near[0] if near else None)

    def went(self, kept, before, now, back: bool) -> list:
        """Undo (``back``) or redo took the clip's boxes from ``before`` to ``now``: the list follows by the step recorded for
        it. Undo takes back what the step did, as far as it is still there; without a step (an AI edit) nothing changes."""
        before, now = [list(b) for b in before], [list(b) for b in now]
        steps, other = (self._steps, self._undone) if back else (self._undone, self._steps)
        if before == now or not steps or steps[-1][:2] != ([now, before] if back else [before, now]):
            return kept
        step = steps.pop()
        other.append(step)
        if not back:
            return self._do(kept, step, again=True)
        kept = [list(b) for b in kept]
        for gone, came, i, right in reversed(step[3]):
            step[5] = bool(came and came not in kept and gone and right.moved)
            if step[5]:                                                  # it stays where the other window put it
                for link in step[4][0]:
                    if link.right is not None and link.right.entry == gone:
                        link.right.moved = True
                continue
            if came in kept and right.entry is not None:
                kept.remove(came)
            if gone:
                self._shared([gone], mine=gone in kept)                  # put there again by another window: it stays from now on
                if gone not in kept:
                    kept.insert(i, gone)
        self._links, self.known = list(step[4][0]), list(step[4][1])
        return kept


def _less(boxes, others) -> list:
    """``boxes`` without one for each of ``others``: of two on each other the second is still there."""
    others, out = [list(b) for b in others], []
    for b in map(list, boxes):
        if b in others:
            others.remove(b)
        else:
            out.append(b)
    return out
