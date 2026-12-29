"""FSC-0080: the censor boxes remembered for the next clip (setting ``clip_censor_boxes``), as one editor window changes them.
The list belongs to every window: a change here touches the one entry a box of this clip stands for, never the list as a whole
and never an entry only because it lies at the same place. When in doubt an entry stays – a box too many in the next clip is
seen and removed, a missing one shows a name. No window, no file: the list comes in and goes out."""
from __future__ import annotations

import itertools

from .clipedit import _numbers, box_window, has_box, renewed_boxes

_serial = itertools.count(1)
_holds = []             # [(serial, window, place) …] – entries a window of this run put into the list, moved or found there


def place(box) -> list:
    """Where the box is, as the setting has it: four digits, no time window, the names box of older versions as today's."""
    box = list(box)[:4]
    return renewed_boxes([[round(float(v), 4) for v in box]])[0] if _numbers(box) else box


def _at(boxes, box):
    """The index of the entry at the place of ``box``: the very one before one beside it to the rounding; None without."""
    box = place(box)
    return next((i for i, b in enumerate(boxes) if place(b) == box),
                next((i for i, b in enumerate(boxes) if has_box([b], box)), None))


def _without(boxes, one) -> list:
    boxes, i = list(boxes), _at(boxes, one)
    return boxes if i is None else boxes[:i] + boxes[i + 1:]


def _less(boxes, others) -> list:
    """``boxes`` without one for each of ``others``: of two on each other the second is still there."""
    others, out = [list(b) for b in others], []
    for b in map(list, boxes):
        if b in others:
            others.remove(b)
        else:
            out.append(b)
    return out


class KeptBoxes:
    def __init__(self, boxes=(), known=None):
        """``boxes`` = the remembered ones this clip got, ``known`` = all that were remembered when it was opened."""
        self.last = [place(b) for b in boxes]                            # boxes of this clip that stand for an entry of then
        self.known = [place(b) for b in (boxes if known is None else known)]    # taking one away here is for this clip
        self._born = next(_serial)
        self._steps, self._undone = [], []      # [[before, after, what is asked, what was done, whose the entries were] …]

    def shows(self, boxes):
        """The clip has other boxes now (a project's), only ``boxes`` stand for remembered ones; no step leads back."""
        self.last = [place(b) for b in boxes]
        self._steps, self._undone = [], []

    # ---- whose an entry is
    def _mine(self, box) -> bool:
        return any(w is self and has_box([p], place(box)) for _n, w, p in _holds)

    def _theirs(self, box) -> bool:
        """Another window put a box there since this one was opened (what it did before was remembered then)."""
        return any(w is not self and n > self._born and has_box([p], place(box)) for n, w, p in _holds)

    def _hold(self, box):
        if not self._mine(box):
            _holds.append((next(_serial), self, place(box)))

    def _release(self, box, everyone=False):
        _holds[:] = [h for h in _holds if not ((everyone or h[1] is self) and has_box([h[2]], place(box)))]

    def _state(self):
        return list(self.last), list(self.known), [p for _n, w, p in _holds if w is self]

    def _restore(self, state):
        self.last, self.known = list(state[0]), list(state[1])
        for p in [p for _n, w, p in _holds if w is self]:
            if p not in state[2] and not has_box(self.known, p):
                self._release(p)
        for p in state[2]:
            self._hold(p)

    # ---- a change of the clip's boxes
    def change(self, kept, before, after, forget=False) -> list:
        """The list after the clip's boxes went from ``before`` to ``after``; ``forget`` = the one taken away is not wanted
        any more. A box with a time window is of this recording and never remembered."""
        before, after = [list(b) for b in before], [list(b) for b in after]
        if before == after:
            return kept
        other = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
        if len(before) == len(after) and len(other) == 1:                # one box: moved, sized or with another window
            old, new = before[other[0]], after[other[0]]
            if box_window(old) is None and box_window(new) is None:
                asked = [("move", old, new)]
            else:
                asked = [("limit", old, None)] * (box_window(old) is None) + [("add", None, new)] * (box_window(new) is None)
        else:
            asked = [("forget", b, None) for b in _less(before, after)] if forget else \
                [("drop", b, None) for b in _less(before, after) if box_window(b) is None]
            asked += [("add", None, b) for b in _less(after, before) if box_window(b) is None]
        step = [before, after, asked, [], self._state()]
        kept = self._do(kept, step)
        self._steps, self._undone = self._steps[-499:] + [step], []
        return kept

    def _do(self, kept, step) -> list:
        """What ``step`` asks for, as far as the list of now has it; the step keeps what was really done."""
        kept, done = [list(b) for b in kept], []
        stay = [b for b in step[1] if box_window(b) is None]             # the clip's boxes afterwards
        for what, old, new in step[2]:
            i = None if old is None else _at(kept, old)
            if what == "forget":
                while i is not None:
                    done.append((kept.pop(i), None, i))
                    i = _at(kept, old)
                self._release(old, everyone=True)
                continue
            if what == "add":
                self._hold(new)
                if not has_box(kept, place(new)):
                    kept.append(place(new))
                    done.append((None, place(new), len(kept) - 1))
                continue
            others = _without(stay, new) if new else stay
            last, mine = has_box(self.last, place(old)), self._mine(old)
            still = has_box([place(b) for b in others], place(old)) \
                and not has_box(kept[:i] + kept[i + 1:] if i is not None else kept, place(old))   # another box here needs the entry
            goes = i is not None and not still and (what == "move" if last else mine and not has_box(self.known, place(old))
                                                    ) and not self._theirs(old)
            if what == "drop" and last and not still:
                self.last = _without(self.last, old)
            if goes or (mine and not still and not has_box(self.known, place(old))):
                self._release(old, everyone=goes)
            if what == "move" and (last or mine):
                if last:                                                 # … and is one of then at its new place too
                    self.last = (self.last if still else _without(self.last, old)) + [place(new)]
                    self.known.append(place(new))
                if i is None:                                            # another window took the entry away or moved it on
                    continue
                gone = kept.pop(i) if goes else None
                came = None if has_box(kept, place(new)) else place(new)
                if came:
                    kept.insert(i if goes else len(kept), came)
                self._hold(new)
                done.append((gone, came, i if goes else len(kept) - 1))
            elif goes:
                done.append((kept.pop(i), None, i))
        step[3] = done
        return kept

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
            step[4] = self._state()
            return self._do(kept, step)
        kept, again, moved_on = [list(b) for b in kept], [], []
        for gone, came, i in reversed(step[3]):
            at = _at(kept, came) if came else None
            if came and at is None and gone:                             # moved on by another window: it stays where that put it
                moved_on.append(gone)
                continue
            if at is not None and not self._theirs(came):
                kept.pop(at)
                self._release(came, everyone=True)
            if gone:
                again.append(gone)
                if not has_box(kept, gone):
                    kept.insert(i, gone)
        for box in step[4][2]:                                           # an own box is back whose entry another window kept, then took
            if not self._mine(box) and not has_box(kept + moved_on, box):
                kept.append(list(box))
        self._restore(step[4])
        for box in again:                                                # one another window put there meanwhile is this one's too
            self._hold(box)
        return kept
