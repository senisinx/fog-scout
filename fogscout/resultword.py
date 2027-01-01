"""FSC-0097: what the result screen says of a survivor – the red word below "MATCH RESULT" (detector.heading_place).

Read against a fixed list like the lobby's button (lexicon fit): a word that is not on it, another game language or a cut
word gives nothing, never a guess. Only an observation for the streaks, kept with the round as ``history.ENDS``.
"""
from __future__ import annotations

import cv2
import numpy as np

from .ocr import LexiconScorer, best_path_logp
from .textnorm import fold

# Only words seen on a real result screen. A killer's result is a rating ("THE ENTITY HUNGERS") and never belongs here.
WORDS = {"ESCAPED": "escaped", "SACRIFICED": "dead", "DEAD": "dead"}
WORD_OK = -2.0        # fit of the word (0 = perfect, as measured from 1024x768 to 4K); ESCAPE, ESCAPES, SCAPED: -10 and worse
LOOKS = 2             # the same word in this many looks in a row …
GAP_S = 5.0           # … none later than this after the one before
WIDEST = 24           # no word is wider than this many times its height
LETTER_GAP = 1.2      # a gap this wide (in heights) ends the line; between two of its words: about 0.3


def word_box(frame, at):
    """(x0, y0, x1, y1) of the whole red line that begins at ``at`` (heading_place); None: it has no end in the picture."""
    x, y, high = at
    band = np.ascontiguousarray(frame[y:y + high, x:x + WIDEST * high, :3])
    if not band.size:
        return None
    cols = np.flatnonzero(cv2.inRange(band, (0, 0, 190), (45, 45, 255)).any(axis=0))
    if not len(cols):
        return None
    wide = np.flatnonzero(np.diff(cols) > LETTER_GAP * high)
    end = int(cols[wide[0]] if len(wide) else cols[-1]) + 1
    if end + LETTER_GAP * high > band.shape[1]:
        return None
    pad = max(2, high // 4)
    return max(0, x - pad), max(0, y - pad), x + end + pad, min(frame.shape[0], y + high + pad)


class Reader:
    def __init__(self, recognizer, words=None):
        self.rec = recognizer
        self.words = {fold(w): end for w, end in (WORDS if words is None else words).items()}
        self.scorer = LexiconScorer(list(self.words))

    def read(self, frame, box):
        """(word, what it means) of the line in ``box`` (word_box), None: none of the list."""
        x0, y0, x1, y1 = box
        groups = self.rec.groups(self.rec.probs(np.ascontiguousarray(frame[y0:y1, x0:x1, :3])))
        fits = self.scorer.score(groups)
        if not len(fits) or not fits.max() - best_path_logp(groups) >= WORD_OK:
            return None
        word = self.scorer.strings[int(fits.argmax())]
        return word, self.words[word]


class Votes:
    """One round's looks at the word. Two different words in a round: nothing."""

    def __init__(self):
        self._words = set()
        self._last, self._t, self._row = None, 0.0, 0
        self._end = None

    def feed(self, t: float, word) -> None:
        """One look: ``word`` as ``Reader.read`` gives it."""
        self._row = self._row + 1 if word is not None and word == self._last and t - self._t <= GAP_S else 1
        self._last, self._t = word, t
        if word is not None:
            self._words.add(word[0])
            if self._row >= LOOKS:
                self._end = word[1]

    def end(self):
        """"escaped" / "dead", None: not known for certain."""
        return self._end if len(self._words) == 1 else None
