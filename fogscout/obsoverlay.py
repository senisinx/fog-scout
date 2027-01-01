"""1.8.89 (user: "nur das DBD-Fenster aufnehmen und das Overlay im Spiel"): the overlay in the recording.

OBS's window capture of DBD does not contain our overlay – it lives in windows of its own. So the visible elements
(map card, lines, system values, "today", music) are composed into one RGBA picture, written as PNG below cache/,
and OBS shows that file through an image source of its own (obsrec.OVERLAY_SOURCE), placed where the elements lie
over the DBD window (``overlay_transform``). Pure: nothing here talks to OBS or Windows; the ``Writer`` only encodes
and writes, off the GUI thread.
"""
from __future__ import annotations

import os
import threading
import time

from PIL import Image

FILE = os.path.join("cache", "obs-overlay.png")   # below the program folder (a runtime file, gitignored)
EMPTY = (1, 1)                                     # written when nothing is shown: OBS draws nothing
RETRY_S = 2.0                                      # a picture that could not be written is tried again after this
COMPRESS = 1                                       # PNG level: fast (a picture a second while the timer runs)

ALIGN_LEFT, ALIGN_RIGHT, ALIGN_TOP, ALIGN_BOTTOM = 1, 2, 4, 8     # OBS alignment bits (0 = centre)
TOP_LEFT = ALIGN_TOP | ALIGN_LEFT


def path(root: str) -> str:
    return os.path.join(os.path.abspath(root), FILE)


def compose(elements):
    """``elements``: [(RGBA picture, (x, y) on screen, opacity 0..1)] → (picture, (x, y, w, h)) of their union, or
    None without a visible element. Each element's alpha is scaled by its opacity – the layered windows show them
    so, and an image source has no opacity of its own."""
    items = [(pic, (int(x), int(y)), float(op)) for pic, (x, y), op in elements
             if pic is not None and pic.width > 0 and pic.height > 0 and op > 0]
    if not items:
        return None
    x0 = min(x for _p, (x, _y), _o in items)
    y0 = min(y for _p, (_x, y), _o in items)
    x1 = max(x + p.width for p, (x, _y), _o in items)
    y1 = max(y + p.height for p, (_x, y), _o in items)
    out = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    for pic, (x, y), op in items:
        if pic.mode != "RGBA":
            pic = pic.convert("RGBA")
        if op < 1.0:
            alpha = pic.getchannel("A").point(lambda v, f=min(1.0, op): int(v * f + 0.5))
            pic = pic.copy()
            pic.putalpha(alpha)
        out.alpha_composite(pic, (x - x0, y - y0))
    return out, (x0, y0, x1 - x0, y1 - y0)


def _edge(pos: float, size: float, align: int, low: int, high: int) -> float:
    """Left/top edge of a box of ``size`` whose alignment point is at ``pos``."""
    if align & low:
        return pos
    if align & high:
        return pos - size
    return pos - size / 2.0


# FSC-0112: what a canvas in OBS is – the sizes of screens
CANVASES = ((1280, 720), (1366, 768), (1440, 900), (1600, 900), (1680, 1050), (1920, 1080), (1920, 1200), (2560, 1080), (2560, 1440),
            (2560, 1600), (3440, 1440), (3840, 1080), (3840, 1600), (3840, 2160), (5120, 1440), (5120, 2160))
CLOSE = 1.5                      # px: the same place or size
NEARLY = 0.02                    # of the canvas: a gap this small at its edge is none


def picture_rect(tf: dict):
    """Where OBS draws the (cropped) source of a scene item: (left, top, scale_x, scale_y, crop_left, crop_top)
    on the canvas, from its sceneItemTransform (GetSceneItemList). None while the source has no size yet."""
    sw, sh = float(tf.get("sourceWidth") or 0), float(tf.get("sourceHeight") or 0)
    cl, cr = float(tf.get("cropLeft") or 0), float(tf.get("cropRight") or 0)
    ct, cb = float(tf.get("cropTop") or 0), float(tf.get("cropBottom") or 0)
    cw, ch = sw - cl - cr, sh - ct - cb
    if cw <= 0 or ch <= 0:
        return None
    align = int(tf.get("alignment") or 0)
    px, py = float(tf.get("positionX") or 0), float(tf.get("positionY") or 0)
    bounds = str(tf.get("boundsType") or "OBS_BOUNDS_NONE")
    if bounds == "OBS_BOUNDS_NONE":
        sx, sy = float(tf.get("scaleX") or 1.0), float(tf.get("scaleY") or 1.0)
        left = _edge(px, cw * sx, align, ALIGN_LEFT, ALIGN_RIGHT)
        top = _edge(py, ch * sy, align, ALIGN_TOP, ALIGN_BOTTOM)
        return left, top, sx, sy, cl, ct
    bw, bh = float(tf.get("boundsWidth") or 0), float(tf.get("boundsHeight") or 0)
    if bw <= 0 or bh <= 0:
        return None
    if bounds == "OBS_BOUNDS_STRETCH":
        sx, sy = bw / cw, bh / ch
    elif bounds == "OBS_BOUNDS_SCALE_OUTER":
        sx = sy = max(bw / cw, bh / ch)
    elif bounds == "OBS_BOUNDS_SCALE_TO_WIDTH":
        sx = sy = bw / cw
    elif bounds == "OBS_BOUNDS_SCALE_TO_HEIGHT":
        sx = sy = bh / ch
    elif bounds == "OBS_BOUNDS_MAX_ONLY":
        sx = sy = min(1.0, bw / cw, bh / ch)
    else:                                               # OBS_BOUNDS_SCALE_INNER (obsrec.Recorder._fit)
        sx = sy = min(bw / cw, bh / ch)
    pw, ph = cw * sx, ch * sy
    bl = _edge(px, bw, align, ALIGN_LEFT, ALIGN_RIGHT)
    bt = _edge(py, bh, align, ALIGN_TOP, ALIGN_BOTTOM)
    balign = int(tf.get("boundsAlignment") or 0)
    left = bl + (0.0 if balign & ALIGN_LEFT else bw - pw if balign & ALIGN_RIGHT else (bw - pw) / 2.0)
    top = bt + (0.0 if balign & ALIGN_TOP else bh - ph if balign & ALIGN_BOTTOM else (bh - ph) / 2.0)
    return left, top, sx, sy, cl, ct


def old_fit(item: dict, width: float, height: float) -> bool:
    """FSC-0112: is this scene item of ours fitted into another canvas than the one of ``width`` × ``height``? Only what can be nothing
    else: whole, upright and scaled into bounds that are a canvas (CANVASES, or one as tall as this), smaller than this one, at its
    top left or in its middle. Anything a user would do with the mouse is not that – cropped, turned, locked, another size or place."""
    at = _untouched(item)
    if at is None:
        return False
    bounds, place = at
    if _same(bounds, (width, height)) or bounds[0] > width + CLOSE or bounds[1] > height + CLOSE:
        return False
    if not any(_same(bounds, size) or _same(bounds, (height * size[0] / size[1], height)) for size in CANVASES):
        return False
    return _same(place, (0, 0)) or _same(place, ((width - bounds[0]) / 2, (height - bounds[1]) / 2))


def fitted_to(item: dict, width: float, height: float) -> bool:
    """FSC-0127: this scene item of ours fills a canvas of ``width`` × ``height`` as we fit it (Recorder._fit), and nobody moved it."""
    at = _untouched(item)
    return at is not None and _same(at[0], (width, height)) and _same(at[1], (0, 0))


def _same(a, b) -> bool:
    return all(abs(p - q) <= CLOSE for p, q in zip(a, b))


def _untouched(item: dict):
    """(its bounds, its place) of a scene item that is whole, upright and scaled into bounds from its top left; None = the user did more."""
    tf = item.get("sceneItemTransform") or {}
    if item.get("sceneItemLocked") or tf.get("boundsType") != "OBS_BOUNDS_SCALE_INNER" or tf.get("cropToBounds"):
        return None
    if int(tf.get("alignment") or 0) != TOP_LEFT or int(tf.get("boundsAlignment") or 0) or float(tf.get("rotation") or 0) \
            or any(float(tf.get(k) or 0) for k in ("cropLeft", "cropTop", "cropRight", "cropBottom")) \
            or float(tf.get("scaleX") or 0) < 0 or float(tf.get("scaleY") or 0) < 0:
        return None
    return ((float(tf.get("boundsWidth") or 0), float(tf.get("boundsHeight") or 0)),
            (float(tf.get("positionX") or 0), float(tf.get("positionY") or 0)))


def fills(tf: dict, width: float, height: float) -> bool | None:
    """The picture reaches from edge to edge of the canvas, across or down. None: OBS has no picture of the window yet, or it is
    turned (the user's own)."""
    rect = picture_rect(tf or {})
    if rect is None or float(tf.get("rotation") or 0):
        return None
    left, top, sx, sy, cl, ct = rect
    right = left + (float(tf["sourceWidth"]) - cl - float(tf.get("cropRight") or 0)) * sx
    bottom = top + (float(tf["sourceHeight"]) - ct - float(tf.get("cropBottom") or 0)) * sy
    near_x, near_y = width * NEARLY, height * NEARLY
    return left <= near_x and right >= width - near_x or top <= near_y and bottom >= height - near_y


def overlay_transform(window_tf: dict, box):
    """The sceneItemTransform of our overlay picture whose top left lies at ``box`` = (x, y, w, h) relative to
    the DBD window's client area, over the window item drawn with ``window_tf``: same scale, same crop offset.
    None while OBS reports no source size (the capture has not started)."""
    rect = picture_rect(window_tf or {})
    if rect is None:
        return None
    left, top, sx, sy, cl, ct = rect
    return {"positionX": round(left + (float(box[0]) - cl) * sx, 2),
            "positionY": round(top + (float(box[1]) - ct) * sy, 2),
            "scaleX": round(sx, 5), "scaleY": round(sy, 5), "alignment": TOP_LEFT,
            "boundsType": "OBS_BOUNDS_NONE"}


class Writer(threading.Thread):
    """Composes and writes the overlay picture off the GUI thread; the newest request wins. ``on_written(box)``
    runs on this thread after each write with the picture's box relative to the game window, None when nothing
    is shown (a transparent EMPTY picture was written)."""

    def __init__(self, file: str, on_written=None):
        super().__init__(daemon=True, name="obs-overlay")
        self.file = file
        self.on_written = on_written
        self.key = object()           # of the last request (equal keys are not written again); none yet: what an earlier start
        #                               left in the file goes with the first one, also when that is "nothing"
        self._failed = None           # when the last one could not be written
        self.writes = 0
        self.last_error = ""
        self._latest = None
        self._stopping = False       # not _stop: Thread.join() calls self._stop() on Python 3.12
        self._cv = threading.Condition()

    def submit(self, elements, game_xy, key) -> bool:
        """From the GUI thread: the visible elements (see compose) and the game window's origin on screen; ``key``
        says whether anything changed. False = same as last time, nothing to do."""
        failed = self._failed
        if key == self.key and (failed is None or time.monotonic() - failed < RETRY_S):
            return False
        self.key, self._failed = key, None
        with self._cv:
            self._latest = (list(elements), (int(game_xy[0]), int(game_xy[1])))
            self._cv.notify()
        return True

    def stop(self):
        with self._cv:
            self._stopping = True
            self._cv.notify()

    def run(self):
        while True:
            with self._cv:
                while self._latest is None and not self._stopping:
                    self._cv.wait()
                if self._stopping:
                    return
                job, self._latest = self._latest, None
            try:
                self._write(*job)
            except Exception as e:                   # never let the thread die; the next change tries again
                self.last_error = f"{type(e).__name__}: {e}"
                self._failed = time.monotonic()

    def clear(self):
        """At the end of the program: the last picture would stay in OBS, over whatever it records without Fog Scout."""
        self.stop()
        self.join(timeout=2)
        self.on_written = None
        if not self.is_alive() and (self.key is not None or self._failed is not None):
            self._write([], (0, 0))

    def _write(self, elements, game_xy):
        made = compose(elements)
        if made is None:
            pic, box = Image.new("RGBA", EMPTY, (0, 0, 0, 0)), None
        else:
            pic, (x, y, w, h) = made
            box = (x - game_xy[0], y - game_xy[1], w, h)
        from . import fsops
        if not fsops.plain_dir(os.path.dirname(self.file) or ".", 1):   # CR-4: cache is a link – nothing written
            raise OSError("linked folder")
        fsops.write_atomic_stream(self.file, lambda fh: pic.save(fh, "PNG", compress_level=COMPRESS), sync=False)
        self.writes += 1
        if self.on_written is not None:
            self.on_written(box)
