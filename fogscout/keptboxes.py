"""FSC-0080: the censor boxes remembered for the next clip (setting ``clip_censor_boxes``), as one editor window changes them.
The list belongs to every window. A window takes an entry out or moves it only when it put exactly this one there, or when its
box was that very entry as the clip was opened (_Right) – never because two places are close to each other: that only says
whether a box would be there twice. When in doubt an entry stays – a box too many in the next clip is seen and removed, a
missing one shows a name. No window, no file: the list comes in and goes out."""
from __future__ import annotations

import weakref
from typing import NamedTuple

from .clipedit import _numbers, box_window, has_box, renewed_boxes

_rights = weakref.WeakSet()      # what the windows of this run may still take out (_Right)


def place(box) -> list:
    """Where a box is, as it is compared: four digits, no time window."""
    box = list(box)[:4]
    return [round(float(v), 4) for v in box] if _numbers(box) else box


def entry(box) -> list:
    """What the list has for a box: its place – at the names box of older versions today's, as reading the setting gives it."""
    return renewed_boxes([place(box)])[0]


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
    def __init__(self, boxes=(), known=None):
        """``boxes`` = the remembered ones this clip got, ``known`` = all that were remembered when it was opened."""
        boxes, self._me = list(boxes), object()
        self.known = [entry(b) for b in (boxes if known is None else known)]    # what the window says of a box goes by these
        self._opened = [_Link(place(b), _Right(entry(b), self._me) if entry(b) in self.known else None, True) for b in boxes]
        self._links = list(self._opened)
        self._steps, self._undone = [], []      # [[before, after, what is asked, what was done, links and known before] …]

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
        for b in [entry(b) for b in others if has_box([what], entry(b))]:
            if not has_box(rest, b):
                return None
            self._shared([k for k in rest if has_box([k], b)])
        return i

    def _put(self, kept, box, i, then):
        """``box`` is remembered: by the entry that is there already, else by its own at ``i``. What was put in, or None."""
        new, there = entry(box), [b for b in kept if has_box([b], entry(box))]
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
                while (i := self._loose(kept, gone, others)) is not None:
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
                then = link.then if link is not None else bool(back) and has_box(kept, entry(new))
                came = self._put(kept, new, len(kept) if gone is None else i, then)
                if then:                                                 # one of last time's stays that at its new place
                    self.known.append(entry(new))
            if gone or came:
                done.append((gone, came, kept.index(came) if came else i, self._links[-1].right if came else None))
        return kept

    @staticmethod
    def _entry_of(kept, link, box):
        """The entry a box that is not wanted any more stands for: its own, without one that at its place or beside it."""
        if link is not None and link.right is not None and link.right.entry is not None:
            return link.right.entry
        near = [b for b in kept if has_box([b], place(box))]
        return place(box) if place(box) in near else near[0] if near else None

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
