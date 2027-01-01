"""Text-line recognition (PP-OCRv4 via ONNX Runtime) and lexicon scoring.

Instead of turning the network output into a string and fuzzy-matching that
string afterwards, every known map / realm name is scored directly against the
network's per-frame character probabilities with the CTC forward algorithm.
The result is P(name | image) for each candidate, which

* uses all the evidence (a half-sure "I" still counts),
* cleanly separates "COAL TOWER" from "COAL TOWER II",
* is independent of case, accents, spaces and punctuation (these are folded
  into the CTC blank symbol).
"""
from __future__ import annotations

import math
import os
import threading
import unicodedata

import cv2
import numpy as np

from .textnorm import ALPHABET, MAIN, MODEL_FILES, fold, fold_any

_RUNTIME = []


def runtime():
    """onnxruntime, loaded at the first use (None when it is not installed). 1.51.1 (measured, Linux: 17 MB and
    23 ms): the module was imported with the program although the first session is only built once DBD is found
    (LazyRecognizer) – from the tray, without the game, it was loaded for nothing."""
    if not _RUNTIME:
        try:
            import onnxruntime as ort
            try:
                ort.disable_telemetry_events()      # no usage events (Windows ETW)
            except Exception:
                pass
        except ImportError:  # pragma: no cover - reported to the user by the app
            ort = None
        _RUNTIME.append(ort)
    return _RUNTIME[0]


def installed() -> bool:
    """onnxruntime can be loaded – asked without loading it (LazyRecognizer reports a missing one at once)."""
    if _RUNTIME:
        return _RUNTIME[0] is not None
    import importlib.util
    try:
        return importlib.util.find_spec("onnxruntime") is not None
    except (ImportError, ValueError):
        return False


def giving_back():
    """FSC-0139: options for a run after which the model returns the working memory it took for it. Without them it keeps the most it
    ever needed – measured on Windows: one text 2000 columns wide left each model with 55 to 120 MB more for good. Taking it again
    costs a run about 5 %, so the usual narrow texts go without."""
    options = runtime().RunOptions()
    options.add_run_config_entry("memory.enable_memory_arena_shrinkage", "cpu:0")
    return options


REC_HEIGHT = 48
MAX_REC_WIDTH = 2000                    # 1.57.70 (STAB-02): network input columns at most (real cuts: <= 947)
WIDE_REC = 480                          # FSC-0139: a wider network input gives its memory back (most are 320)
MIN_REC_HEIGHT = 6                      # 1.57.70 (STAB-02): a flatter cut holds no text – nothing is run on it
N_GROUPS = len(ALPHABET) + 2          # 0 = blank/ignorable, 1..36 = A-Z0-9, 37 = other
JUNK = N_GROUPS - 1
_GROUP_OF = {c: i + 1 for i, c in enumerate(ALPHABET)}

# Characters the network likes to emit for strokes of an upper-case font.
_VISUAL = {"l": "I", "|": "I", "!": "I", "¡": "I", "0": "O", "1": "I", "5": "S"}


def _char_group(ch: str) -> int:
    if ch in ("<blank>", " "):
        return 0
    if ch in _VISUAL:
        return _GROUP_OF[_VISUAL[ch]]
    f = fold(ch)
    if len(f) == 1:
        return _GROUP_OF[f]
    if f == "":
        # punctuation, symbols, spaces of all kinds -> treat like blank
        cat = unicodedata.category(ch[0]) if ch else "Zs"
        if cat[0] in ("P", "Z", "S", "C"):
            return 0
    return JUNK


def _wide_group(ch: str, group_of: dict, junk: int) -> int:
    """``_char_group`` for an alphabet with letters of other scripts (1.49): a class of the model that is one of
    the alphabet's symbols counts as it, punctuation and spaces as blank, everything else as "other"."""
    if ch in ("<blank>", " ", ""):
        return 0
    if ch in _VISUAL:
        return group_of[_VISUAL[ch]]
    if ch in group_of:
        return group_of[ch]                  # also Ⅱ, which fold_any would make two letters (textnorm.roman_sign)
    f = fold_any(ch)
    if len(f) == 1 and f in group_of:
        return group_of[f]
    if f == "" and unicodedata.category(ch[0])[0] in ("P", "Z", "S", "C"):
        return 0
    return junk


class Recognizer:
    """Thin wrapper around a PP-OCR recognition model (v4, or v5 with its character list beside it)."""

    def __init__(self, model_path: str, threads: int = 2):
        ort = runtime()
        if ort is None:
            raise RuntimeError("onnxruntime ist nicht installiert")
        so = ort.SessionOptions()
        so.intra_op_num_threads = max(1, int(threads))
        so.inter_op_num_threads = 1
        so.log_severity_level = 3
        so.add_session_config_entry("session.intra_op.allow_spinning", "0")   # 1.8.38: no busy wait after a run
        self.session = ort.InferenceSession(model_path, so, providers=["CPUExecutionProvider"])
        self._giving_back = giving_back()
        meta = self.session.get_modelmeta().custom_metadata_map
        chars = meta.get("character", "").splitlines()
        if not chars:
            own = os.path.splitext(model_path)[0] + ".txt"         # 1.49: PP-OCRv5 – one character per line
            if os.path.exists(own):
                # one character per line; a Windows checkout may have turned the line ends into CRLF (1.49: every
                # character then carried a "\r" and the model read nothing)
                with open(own, encoding="utf-8", newline="") as fh:
                    chars = [c[:-1] if c.endswith("\r") else c for c in fh.read().split("\n")[:-1]]
            else:
                keys = os.path.join(os.path.dirname(model_path), "ppocr_keys_v1.txt")
                with open(keys, encoding="utf-8") as fh:
                    chars = [ln.rstrip("\r\n") for ln in fh]
        self.chars = ["<blank>"] + chars + [" "]
        self.input_name = self.session.get_inputs()[0].name
        groups = np.array([_char_group(c) for c in self.chars], dtype=np.int64)
        self.group_matrix = np.zeros((len(self.chars), N_GROUPS), dtype=np.float32)
        self.group_matrix[np.arange(len(self.chars)), groups] = 1.0
        self._lock = threading.Lock()
        self._wide: dict = {}             # alphabet -> (group of each class, classes that are no "other")

    built = True

    def load(self) -> "Recognizer":
        return self

    def wide_groups(self, probs: np.ndarray, alphabet: str) -> np.ndarray:
        """``groups`` for an alphabet with letters of other scripts: blank + the alphabet's symbols + other, shape
        (T, len(alphabet) + 2). Only the classes that are a symbol or blank are summed (a few hundred of up to
        18 000); "other" is the rest of each row."""
        if alphabet == ALPHABET:
            return self.groups(probs)
        known = self._wide.get(alphabet)
        if known is None:
            group_of = {c: i + 1 for i, c in enumerate(alphabet)}
            junk = len(alphabet) + 1
            grp = np.array([_wide_group(c, group_of, junk) for c in self.chars], dtype=np.int64)
            keep = np.nonzero(grp != junk)[0]
            known = self._wide[alphabet] = (grp[keep], keep)
        grp, keep = known
        g = np.zeros((len(alphabet) + 2, len(probs)), np.float64)
        np.add.at(g, grp, probs[:, keep].T.astype(np.float64))
        g[-1] = np.maximum(0.0, probs.sum(1) - g[:-1].sum(0))
        return np.clip(g.T, 1e-9, 1.0)

    @staticmethod
    def _prepare(bgr: np.ndarray) -> np.ndarray:
        h, w = bgr.shape[:2]
        # 1.57.70 (deep review STAB-02, measured on Windows): a 1 px high cut stretched to 52 944 columns – 4 s and
        # 6.4 GB that stayed until the restart. Real cuts reach 947 (tests with real pictures); wider is squeezed
        new_w = min(MAX_REC_WIDTH, max(16, int(math.ceil(REC_HEIGHT * w / max(1, h)))))
        interp = cv2.INTER_AREA if h > REC_HEIGHT else cv2.INTER_CUBIC
        img = cv2.resize(bgr, (new_w, REC_HEIGHT), interpolation=interp).astype(np.float32)
        img = (img.transpose(2, 0, 1) / 255.0 - 0.5) / 0.5
        width = max(new_w, 320)
        out = np.zeros((3, REC_HEIGHT, width), np.float32)
        out[:, :, :new_w] = img
        return out

    def probs(self, bgr: np.ndarray) -> np.ndarray:
        """Per-frame class probabilities, shape (T, C)."""
        if bgr is None or bgr.size == 0 or bgr.shape[0] < MIN_REC_HEIGHT:   # 1.57.70 (STAB-02): no text that flat
            return np.zeros((0, len(self.chars)), np.float32)
        if bgr.ndim == 2:
            bgr = cv2.cvtColor(bgr, cv2.COLOR_GRAY2BGR)
        x = self._prepare(bgr)[None]
        with self._lock:
            out = self.session.run(None, {self.input_name: x}, self._giving_back if x.shape[-1] > WIDE_REC else None)[0][0]
        return out

    def groups(self, probs: np.ndarray) -> np.ndarray:
        """Collapse the ~6600 classes into blank + A-Z0-9 + other. Shape (T, 38)."""
        g = probs @ self.group_matrix
        return np.clip(g, 1e-9, 1.0)

    def text(self, probs: np.ndarray) -> str:
        """Greedy decoding, only used for logs / the debug view."""
        if len(probs) == 0:
            return ""
        idx = probs.argmax(1)
        res, prev = [], -1
        for i in idx:
            if i != prev and i != 0:
                res.append(self.chars[i])
            prev = i
        return "".join(res).strip()


class LazyRecognizer:
    """A ``Recognizer`` built on first use (1.50.4): the detection thread starts with the program – from the tray
    too – and building the main model's session costs ~34 MB and ~130 ms while DBD may not run for hours. The
    first attribute that is asked for builds it; the object then *becomes* that Recognizer (class and attributes),
    so the hot path pays nothing afterwards and ``isinstance(…, Recognizer)`` holds. A missing onnxruntime or model
    file is still reported at once, as before."""

    def __init__(self, model_path: str, threads: int = 2):
        if not installed():
            raise RuntimeError("onnxruntime ist nicht installiert")
        if not os.path.isfile(model_path):
            raise FileNotFoundError(model_path)
        self._lazy = (model_path, threads)
        self._lazy_lock = threading.Lock()

    @property
    def built(self) -> bool:
        return False

    def load(self) -> "Recognizer":
        """Builds the session now (the worker calls it once DBD is found, so the first banner look is not slowed)."""
        with self._lazy_lock:
            if self.__class__ is LazyRecognizer:
                real = Recognizer(*self._lazy)
                self.__dict__.update(real.__dict__)
                self.__class__ = Recognizer
        return self                                  # type: ignore[return-value]

    def __getattr__(self, name):                     # only for names the lazy object does not have
        if name.startswith("__") or name in ("_lazy", "_lazy_lock"):
            raise AttributeError(name)
        return getattr(self.load(), name)


class ModelPool:
    """1.49: the recognition models of the other scripts (textnorm.MODEL_FILES), loaded when first asked for and
    kept – a user with Latin game languages never loads one. ``get`` returns None for a model that is not there
    or does not load (said once through ``on_error``); the main model is not this pool's business."""

    def __init__(self, models_dir: str, threads: int = 2, on_error=None):
        self.models_dir = models_dir
        self.threads = threads
        self.on_error = on_error
        self._recs: dict = {}

    def get(self, model: str):
        if model not in self._recs:
            rec = None
            name = MODEL_FILES.get(model)
            try:
                if name is None or model == MAIN:
                    raise KeyError(model)
                rec = Recognizer(os.path.join(self.models_dir, name), threads=self.threads)
            except Exception as e:
                if self.on_error is not None:
                    self.on_error(model, e)
            self._recs[model] = rec
        return self._recs[model]

    def drop(self, keep=()):
        """Forget the models not in ``keep`` (the ones a probe loaded for a single banner)."""
        for model in [m for m in self._recs if m not in keep]:
            del self._recs[model]


def best_path_logp(groups: np.ndarray) -> float:
    """log-probability of the single most likely frame labelling (upper bound)."""
    if len(groups) == 0:
        return 0.0
    return float(np.log(groups.max(1)).sum())


class LexiconScorer:
    """Vectorised CTC forward pass for a fixed list of folded strings. ``alphabet`` (1.49): the symbols the strings
    are made of – A-Z0-9, or ``alphabet_for`` the names of a game language in another script."""

    def __init__(self, strings, alphabet: str = ALPHABET):
        _GROUP_OF = {c: i + 1 for i, c in enumerate(alphabet)}
        N_GROUPS = len(alphabet) + 2
        self.alphabet = alphabet
        self.strings = list(dict.fromkeys(s for s in strings if s))
        self.index = {s: i for i, s in enumerate(self.strings)}
        n = len(self.strings)
        smax = 2 * max((len(s) for s in self.strings), default=1) + 1
        pad = N_GROUPS  # extra all-zero column
        z = np.full((n, smax), pad, dtype=np.int64)
        skip = np.zeros((n, smax), dtype=bool)
        self.last = np.zeros(n, dtype=np.int64)
        self.min_frames = np.zeros(n, dtype=np.int64)
        for i, s in enumerate(self.strings):
            lab = [_GROUP_OF[c] for c in s]
            ext = [0]
            for c in lab:
                ext += [c, 0]
            z[i, :len(ext)] = ext
            for k in range(2, len(ext)):
                if ext[k] != 0 and ext[k] != ext[k - 2]:
                    skip[i, k] = True
            self.last[i] = len(ext) - 1
            self.min_frames[i] = len(lab) + sum(1 for a, b in zip(lab, lab[1:]) if a == b)
        self.z = z
        self.skip = skip.astype(np.float64)
        self.smax = smax

    def score(self, groups: np.ndarray) -> np.ndarray:
        """log P(string | frames) for every string (−inf if impossible)."""
        n = len(self.strings)
        T = len(groups)
        out = np.full(n, -np.inf)
        if n == 0 or T == 0:
            return out
        g = np.concatenate([groups.astype(np.float64), np.zeros((T, 1))], axis=1)
        z = self.z
        e0 = g[0][z]
        alpha = np.zeros((n, self.smax))
        alpha[:, 0] = e0[:, 0]
        alpha[:, 1] = e0[:, 1]
        logscale = np.zeros(n)
        s = alpha.sum(1, keepdims=True)
        s[s <= 0] = 1e-300
        alpha /= s
        logscale += np.log(s[:, 0])
        for t in range(1, T):
            a1 = np.zeros_like(alpha)
            a1[:, 1:] = alpha[:, :-1]
            a2 = np.zeros_like(alpha)
            a2[:, 2:] = alpha[:, :-2]
            alpha = (alpha + a1 + a2 * self.skip) * g[t][z]
            s = alpha.sum(1, keepdims=True)
            s[s <= 0] = 1e-300
            alpha /= s
            logscale += np.log(s[:, 0])
        rows = np.arange(n)
        final = alpha[rows, self.last] + alpha[rows, self.last - 1]
        with np.errstate(divide="ignore"):
            out = logscale + np.log(final)
        out[self.min_frames > T] = -np.inf
        return out
