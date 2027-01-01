"""Native Windows overlay: a layered, click-through, always-on-top popup window.

The picture is pushed with UpdateLayeredWindow (per-pixel alpha), so the
transparent parts of a map really are transparent; Qt's window handling is not involved.
The window never takes the keyboard focus
(WS_EX_NOACTIVATE, shown with SW_SHOWNOACTIVATE) and lets every click through
to the game (WS_EX_TRANSPARENT) – except in edit mode, where it can be dragged.
"""
from __future__ import annotations

import ctypes
import re
import sys
import time

from PIL import Image

from .capture import is_above
from .layout import fit_height
from .mapimage import FONT as FIRA, floor_frames, floor_view   # FIRA: re-exported (tests, old imports)
from .overlay import BACKDROP, MAX_LOAD_H, load_frames   # BACKDROP: re-exported
from .overlay_render import (  # 1.38.34: the drawing lives there; every name stays importable from here
    _HAS, _GLYPHS, _CHAR_LEN,
    BORDER, CARD_BACKDROP, CARD_EDGE, GRAB_SURFACE, DIM_LABEL, FALLBACK_FONTS, FIT_MIN, GLYPHS_KEPT, INFO_DOT, INFO_MEMO,
    INFO_SERVER, INFO_TIMER, INFO_WARN, PING_COLOURS, REC_DOT, TIMER_GAP, TITLE_SCALE, UPNEXT_SCALE, _ascent, _below,
    _beside, _char_len, _content_bottom, _draw_run, _fallback_font, _font, _font_key, _glyph, _has_glyph, _line_cap,
    FIXED_DIGITS, _paste, _run_len, _stack, _steady_value, _tracked_width, _all_in, _runs, _upnext_draw, _upnext_still, add_border, add_info, backdrop, backdrop_pad, blend_cards, body_cols,
    compose, draw_text, fit_text, cover_radius, fira, fit_lines, font_for, guide_line, info_card, lines_above, map_backdrop, map_body,
    music_body, music_card, music_fit_height, music_full_width, music_picture, pad_to, ping_colour, premultiplied_bgra, premultiplied_bgra_numpy,
    progress_strip, rec_dot, rec_phase, render_hud, render_music, render_music_compact, text_box, text_length, upnext_block, upnext_rows,
    wrap_status, Same)
from .overlay_render import (  # 1.39: the input card
    INPUT_BG, INPUT_CAP, INPUT_CAP_DOWN, INPUT_EDGE, INPUT_EDGE_PX, INPUT_GAP, INPUT_H, INPUT_IDLE, INPUT_KEPT, INPUT_PAD, INPUT_PATCHES_KEPT, INPUT_RATIO, INPUT_SS, INPUT_W, PAD_FACE, _INPUT_MEMO, _INPUT_PATCHES, _cap_font, _centred_text, _draw_gamepad, _draw_keyboard, _input_box, _input_controls, _input_full, _input_keys, input_card, input_size)
from .overlay_render import (  # 1.57: the other survivors' loadouts
    LOADOUT_EDGE, LOADOUT_EMPTY, LOADOUT_FILL, LOADOUT_SQUARE, _LOADOUT_ICONS, _loadout_extras, _loadout_icon, _loadout_rows, _loadout_slot, loadout_card, loadout_size, offering_card, OFFERING_SHARE, LOADOUT_EXTRAS, loadout_kinds, loadout_slots)
_RENDER_NAMES = (FIRA, BACKDROP, _HAS, _GLYPHS, _CHAR_LEN, BORDER, CARD_BACKDROP, CARD_EDGE, GRAB_SURFACE, DIM_LABEL, FALLBACK_FONTS, FIT_MIN, GLYPHS_KEPT, INFO_DOT, INFO_MEMO, INFO_SERVER, INFO_TIMER, INFO_WARN, PING_COLOURS, REC_DOT, TIMER_GAP, TITLE_SCALE, UPNEXT_SCALE, _ascent, _below, _beside, _char_len, _content_bottom, _draw_run, _fallback_font, _font, _font_key, _glyph, _has_glyph, _line_cap, FIXED_DIGITS, _paste, _run_len, _stack, _steady_value, _tracked_width, _all_in, _runs, _upnext_draw, _upnext_still, add_border, add_info, backdrop, backdrop_pad, blend_cards, body_cols, compose, draw_text, fit_text, cover_radius, fira, fit_lines, font_for, guide_line, info_card, lines_above, map_backdrop, map_body, music_body, music_card, music_fit_height, music_full_width, music_picture, pad_to, ping_colour, premultiplied_bgra, premultiplied_bgra_numpy, progress_strip, rec_dot, rec_phase, render_hud, render_music, render_music_compact, text_box, text_length, upnext_block, upnext_rows, wrap_status, Same, INPUT_BG, INPUT_CAP, INPUT_CAP_DOWN, INPUT_EDGE, INPUT_EDGE_PX, INPUT_GAP, INPUT_H, INPUT_IDLE, INPUT_KEPT, INPUT_PAD, INPUT_PATCHES_KEPT, INPUT_RATIO, INPUT_SS, INPUT_W, PAD_FACE, _INPUT_MEMO, _INPUT_PATCHES, _cap_font, _centred_text, _draw_gamepad, _draw_keyboard, _input_box, _input_controls, _input_full, _input_keys, input_card, input_size, LOADOUT_EDGE, LOADOUT_EMPTY, LOADOUT_FILL, LOADOUT_SQUARE, _LOADOUT_ICONS, _loadout_extras, _loadout_icon, _loadout_rows, _loadout_slot, loadout_card, loadout_size, offering_card, OFFERING_SHARE, LOADOUT_EXTRAS, loadout_kinds, loadout_slots)   # re-exported (keeps pyflakes from calling them unused)

from .ticktime import during

IS_WIN = sys.platform == "win32"

WS_POPUP = 0x80000000
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOPMOST = 0x00000008
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
GWL_EXSTYLE = -20
GWLP_WNDPROC = -4
SW_HIDE = 0
SW_SHOWNOACTIVATE = 4
SWP_NOSIZE, SWP_NOMOVE, SWP_NOACTIVATE, SWP_FRAMECHANGED = 0x1, 0x2, 0x10, 0x20
ULW_ALPHA = 2
WM_NCHITTEST = 0x0084
WM_MOUSEWHEEL = 0x020A
MK_CONTROL = 0x0008                     # wParam key state of WM_MOUSEWHEEL: Ctrl held
WM_ENTERSIZEMOVE = 0x0231              # 1.44.1: Windows' own move loop begins (drag in edit mode) …
WM_EXITSIZEMOVE = 0x0232               # … and ends
WM_NCRBUTTONUP = 0x00A5                # 1.44.1: right click on the window (it says HTCAPTION in edit mode)
WM_MOVING = 0x0216                     # 1.45.1: during the move loop, lParam = the proposed RECT (may be changed)
WM_KEYDOWN = 0x0100                    # 1.45.1: arrow keys in the active own overlay window (edit mode only)
WM_CHAR = 0x0102                       # 1.45.1: Ctrl+Z arrives as character 26
NUDGE_KEYS = {0x25: (-1, 0), 0x26: (0, -1), 0x27: (1, 0), 0x28: (0, 1)}   # VK_LEFT/UP/RIGHT/DOWN
NUDGE_HELD = 5                         # px per auto-repeat while an arrow key is held (first press: 1 px)
HTCAPTION = 2

if IS_WIN:
    from ctypes import wintypes

    _u = ctypes.WinDLL("user32", use_last_error=True)
    _g = ctypes.WinDLL("gdi32", use_last_error=True)
    _k = ctypes.WinDLL("kernel32", use_last_error=True)
    LRESULT = ctypes.c_ssize_t
    WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                    ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                    ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                    ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                    ("biClrImportant", wintypes.DWORD)]

    class BITMAPINFO(ctypes.Structure):
        _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]

    class BLENDFUNCTION(ctypes.Structure):
        _fields_ = [("BlendOp", ctypes.c_ubyte), ("BlendFlags", ctypes.c_ubyte),
                    ("SourceConstantAlpha", ctypes.c_ubyte), ("AlphaFormat", ctypes.c_ubyte)]

    _k.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    _k.GetModuleHandleW.restype = wintypes.HMODULE
    _u.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
                                   ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                   wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID]
    _u.CreateWindowExW.restype = wintypes.HWND
    _u.DestroyWindow.argtypes = [wintypes.HWND]
    _u.DestroyWindow.restype = wintypes.BOOL
    _u.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    _u.ShowWindow.restype = wintypes.BOOL
    _u.IsWindowVisible.argtypes = [wintypes.HWND]
    _u.IsWindowVisible.restype = wintypes.BOOL
    _u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, wintypes.UINT]
    _u.SetWindowPos.restype = wintypes.BOOL
    _u.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    _u.GetWindowRect.restype = wintypes.BOOL
    _u.UpdateLayeredWindow.argtypes = [wintypes.HWND, wintypes.HDC, ctypes.POINTER(wintypes.POINT),
                                       ctypes.POINTER(wintypes.SIZE), wintypes.HDC, ctypes.POINTER(wintypes.POINT),
                                       wintypes.DWORD, ctypes.POINTER(BLENDFUNCTION), wintypes.DWORD]
    _u.UpdateLayeredWindow.restype = wintypes.BOOL
    _u.GetDC.argtypes = [wintypes.HWND]
    _u.GetDC.restype = wintypes.HDC
    _u.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    _u.ReleaseDC.restype = ctypes.c_int
    _u.CallWindowProcW.argtypes = [ctypes.c_void_p, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    _u.CallWindowProcW.restype = LRESULT
    if ctypes.sizeof(ctypes.c_void_p) == 8:
        _GetLong, _SetLong = _u.GetWindowLongPtrW, _u.SetWindowLongPtrW
    else:  # pragma: no cover
        _GetLong, _SetLong = _u.GetWindowLongW, _u.SetWindowLongW
    _GetLong.argtypes = [wintypes.HWND, ctypes.c_int]
    _GetLong.restype = ctypes.c_ssize_t
    _SetLong.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
    _SetLong.restype = ctypes.c_ssize_t
    _g.CreateCompatibleDC.argtypes = [wintypes.HDC]
    _g.CreateCompatibleDC.restype = wintypes.HDC
    _g.CreateDIBSection.argtypes = [wintypes.HDC, ctypes.POINTER(BITMAPINFO), wintypes.UINT,
                                    ctypes.POINTER(ctypes.c_void_p), wintypes.HANDLE, wintypes.DWORD]
    _g.CreateDIBSection.restype = wintypes.HBITMAP
    _g.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
    _g.SelectObject.restype = wintypes.HGDIOBJ
    _g.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    _g.DeleteObject.restype = wintypes.BOOL
    _g.DeleteDC.argtypes = [wintypes.HDC]
    _g.DeleteDC.restype = wintypes.BOOL
    HWND_TOPMOST = wintypes.HWND(-1)
    HWND_NOTOPMOST = wintypes.HWND(-2)




class LayeredSurface:
    """1.34.1 (review P1): the memory DC and DIB section of one layered window, kept while its size stays – before,
    every push (once a second for the timer, every 30 ms while fading) made and freed both. The pixels are copied
    only when they are other bytes than last time: a fade pushes the same picture with another opacity."""

    def __init__(self):
        self._dc = self._bmp = self._old = None
        self._bits, self._size, self._data = 0, None, None

    @during("push")
    def push(self, hwnd, data: bytes, w: int, h: int, pos, opacity: float) -> str:
        """Show premultiplied BGRA pixels in the layered window ``hwnd`` at ``pos``; returns an error text or "".
        1.44.1: ``pos`` None = only the picture, the window stays where it is (the user is dragging it)."""
        try:
            if self._dc is None or self._size != (w, h):
                self.free()
                self._make(w, h)
            if data is not self._data:
                ctypes.memmove(self._bits, data, min(len(data), w * h * 4))
                self._data = data
            screen = _u.GetDC(None)
            try:
                blend = BLENDFUNCTION(0, 0, max(1, min(255, int(round(opacity * 255)))), 1)
                dst = None if pos is None else ctypes.byref(wintypes.POINT(int(pos[0]), int(pos[1])))
                ok = _u.UpdateLayeredWindow(hwnd, screen, dst,
                                            ctypes.byref(wintypes.SIZE(w, h)), self._dc,
                                            ctypes.byref(wintypes.POINT(0, 0)), 0, ctypes.byref(blend), ULW_ALPHA)
            finally:
                _u.ReleaseDC(None, screen)
            return "" if ok else f"UpdateLayeredWindow Fehler {ctypes.get_last_error()}"
        except OSError as e:
            self.free()
            return str(e)

    def _make(self, w: int, h: int) -> None:
        screen = _u.GetDC(None)
        try:
            dc = _g.CreateCompatibleDC(screen)
            if not dc:
                raise OSError(f"CreateCompatibleDC fehlgeschlagen (Fehler {ctypes.get_last_error()})")
            bmi = BITMAPINFO()
            bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
            bmi.bmiHeader.biWidth = w
            bmi.bmiHeader.biHeight = -h               # top-down rows
            bmi.bmiHeader.biPlanes = 1
            bmi.bmiHeader.biBitCount = 32
            bits = ctypes.c_void_p()
            bmp = _g.CreateDIBSection(screen, ctypes.byref(bmi), 0, ctypes.byref(bits), None, 0)
        finally:
            _u.ReleaseDC(None, screen)
        if not bmp or not bits.value:
            if bmp:
                _g.DeleteObject(bmp)
            _g.DeleteDC(dc)
            raise OSError(f"CreateDIBSection fehlgeschlagen (Fehler {ctypes.get_last_error()})")
        self._dc, self._bmp, self._bits, self._size = dc, bmp, bits.value, (w, h)
        self._old = _g.SelectObject(dc, bmp)

    def free(self) -> None:
        if self._dc is not None:
            _g.SelectObject(self._dc, self._old)
            _g.DeleteObject(self._bmp)
            _g.DeleteDC(self._dc)
        self._dc = self._bmp = self._old = None
        self._bits, self._size, self._data = 0, None, None


def _surface(win) -> LayeredSurface:
    s = win.__dict__.get("_surface")
    if s is None:
        s = win._surface = LayeredSurface()
    return s




def edit_message(win, hwnd, msg, wp, lp):
    """1.45.1: the comfort messages of an own overlay window in edit mode – the window's own messages, nothing is
    read from the keyboard or sent anywhere: ``WM_MOVING`` lets ``win.on_snap(x, y, w, h) -> (x, y) | None`` move
    the proposed rectangle onto a line (Windows computes the next one from the mouse again, so it lets go by
    itself); arrow keys move it by 1 px (held: NUDGE_HELD) through ``win.on_moved`` like a drop; Ctrl+Z
    (WM_CHAR 26) calls ``win.on_undo``. Returns the result for Windows, or None = not handled."""
    if msg == WM_MOVING and getattr(win, "on_snap", None) and lp:
        rc = ctypes.cast(lp, ctypes.POINTER(wintypes.RECT)).contents
        w, h = rc.right - rc.left, rc.bottom - rc.top
        hit = win.on_snap(rc.left, rc.top, w, h)
        if hit:
            rc.left, rc.top = int(hit[0]), int(hit[1])
            rc.right, rc.bottom = rc.left + w, rc.top + h
        return 1
    if msg == WM_KEYDOWN and wp in NUDGE_KEYS and getattr(win, "on_moved", None):
        step = NUDGE_HELD if lp & (1 << 30) else 1      # bit 30: the key was down before = auto-repeat
        dx, dy = NUDGE_KEYS[wp]
        rc = wintypes.RECT()
        _u.GetWindowRect(hwnd, ctypes.byref(rc))
        win.on_moved(rc.left + dx * step, rc.top + dy * step)
        return 0
    if msg == WM_CHAR and wp == 26 and getattr(win, "on_undo", None):
        win.on_undo()
        return 0
    return None


class HudWindow:
    """Small click-through layered window for the system values at the top of a black bar (and, 1.64, the
    music card). In edit mode (the overlay's "Mit der Maus verschieben") it can be dragged like the map:
    ``on_moved(x, y)`` after the drop."""

    MEMO_KEPT = 4    # 1.8.31: the last pictures by key – the App measures at the natural size and then draws at
    #                  the steady one each tick; with one key only, both were drawn anew every tick

    def __init__(self, title: str = "Fog Scout Systemwerte"):
        ex = WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE
        self._hwnd = _u.CreateWindowExW(ex, "Static", title, WS_POPUP, 0, 0, 16, 16,
                                        None, None, _k.GetModuleHandleW(None), None)
        if not self._hwnd:
            raise OSError(f"CreateWindowExW fehlgeschlagen (Fehler {ctypes.get_last_error()})")
        self._hwnd = int(self._hwnd)
        self._key = None
        self._data = None
        self._pos = None
        self._bodies = {}                      # the music card's bodies (1.2.13), kept while a song plays
        self._pic = None                       # 1.8.89: the RGBA picture on display (obsoverlay composes it)
        self._memo = {}                        # 1.8.31: {key: (data, size)} of the last MEMO_KEPT pictures
        self._shown = False
        self.size = (0, 0)
        self._raised = 0.0
        self.opacity = 0.85
        self.last_error = ""
        self.editing = False
        self.edit_label = ""                   # name on the edit frame ("SYSTEMWERTE", "MUSIK")
        self.fade = 1.0                        # share of the opacity while fading in/out (music card, 1.2.4)
        self.on_moved = None
        self.on_reset = None                   # 1.44.1: right click in edit mode = back to its usual place
        self.on_menu = None                    # 1.46.2: … or, when set, its quick-action menu (hide, reset, lock)
        self.on_snap = self.on_undo = None     # 1.45.1: snap while dragged, Ctrl+Z (edit_message)
        self._moving = False                   # 1.44.1: Windows' move loop runs (the user drags it)
        self._moving_sig = None                # … the picture pushed during it (only the picture, not the place)
        self._proc = WNDPROC(self._wndproc)                    # keep a reference!
        self._old_proc = _SetLong(self._hwnd, GWLP_WNDPROC, ctypes.cast(self._proc, ctypes.c_void_p).value)

    def _wndproc(self, hwnd, msg, wp, lp):
        try:
            if self.editing:
                if msg == WM_NCHITTEST:
                    return HTCAPTION                  # drag anywhere on it
                if msg == WM_ENTERSIZEMOVE:
                    self._moving, self._moving_sig = True, None
                if msg == WM_EXITSIZEMOVE:
                    self._moving = False
                    rc = wintypes.RECT()
                    _u.GetWindowRect(self._hwnd, ctypes.byref(rc))
                    self._pos = (rc.left, rc.top, round(self.opacity * self.fade, 3))
                    if self.on_moved:
                        self.on_moved(rc.left, rc.top)
                if msg == WM_NCRBUTTONUP and (self.on_menu or self.on_reset):
                    (self.on_menu or self.on_reset)()
                    return 0
                done = edit_message(self, hwnd, msg, wp, lp)
                if done is not None:
                    return done
        except Exception as e:  # never let an exception escape into Windows
            self.last_error = repr(e)
        return _u.CallWindowProcW(self._old_proc, hwnd, msg, wp, lp)

    @property
    def dragging(self) -> bool:
        """1.44.1: the user is moving it right now – the App leaves its place alone until the drop (before, every
        tick and every new value put it back at the old place while the mouse still held it)."""
        return self._moving and self.editing

    def set_editing(self, on: bool):
        """Edit mode: clickable and draggable, with the yellow edit border."""
        if bool(on) == self.editing:
            return
        self.editing = bool(on)
        self._moving = False
        ex = _GetLong(self._hwnd, GWL_EXSTYLE)
        ex = ex & ~(WS_EX_TRANSPARENT | WS_EX_NOACTIVATE) if on else ex | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE
        _SetLong(self._hwnd, GWL_EXSTYLE, ex)
        _u.SetWindowPos(self._hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED)
        self._key = None                                  # re-render with/without border

    def set_picture(self, pic, key):
        """Show a ready picture (the centre guide lines, 1.64.5); ``key`` says when it changed."""
        if key != self._key:
            self._key = key
            self._data, self.size, self._pic = premultiplied_bgra(pic), pic.size, pic
            self._pos = None
        return self.size

    def picture(self):
        """1.8.89: the RGBA picture on display, None without one – composed into the picture OBS shows
        (obsoverlay) where the window capture lacks our windows."""
        return self._pic if self._data else None

    def render(self, rows, height: int, cover=None, style=None, progress=None, look=(), skin="classic",
               accent=None, title=None, upnext=None, upnext_pos="below", min_w=0, min_h=0):
        """Prepare the picture; returns its size (0, 0 without rows). ``cover``/``style``/``progress``/``look``: the
        music card (progress = (elapsed, total) seconds; redrawn once a second while a song plays). ``skin``
        (1.3): the overlay style – glass / chips / line draw the card in skin.py (``accent`` = the theme's colour,
        ``title`` = the card's header); "classic" as before. ``upnext`` (1.8) = (label, items) of the Spotify
        queue on the music card, ``upnext_pos`` below / right. ``min_w`` (1.8.28): at least this wide – the
        App's steady width, so a card never shrinks while its values change."""
        progress = (int(progress[0]), int(progress[1])) if progress else None
        look = tuple(sorted(look))
        upnext = (str(upnext[0]), tuple(tuple(i) for i in upnext[1])) if upnext and upnext[1] else None
        min_w, min_h = int(min_w or 0), int(min_h or 0)
        key = (tuple(tuple(r) for r in rows), int(height), self.editing, Same(cover), style, progress, look, skin,
               accent, title, upnext, upnext_pos, min_w, min_h)
        if key != self._key:
            self._key = key
            memo = getattr(self, "_memo", None)
            if memo is None:
                memo = self._memo = {}
            hit = memo.get(key) if rows else None
            if hit is not None:                       # drawn a moment ago (natural size ↔ steady size)
                self._data, self.size, self._pic = hit
                self._pos = None
                return self.size
            if not rows:
                self._data, self.size, self._pic = None, (0, 0), None
            elif style is not None:                   # the music card (1.2.13: body once per song, strip every second)
                pic = music_picture(rows, height, cover, style, progress, look, skin, accent, upnext, upnext_pos,
                                    None, self._bodies, min_w, min_h)
            elif skin != "classic":
                from . import skin as skins
                pic = skins.card(rows, height, skin, accent, title, min_w=min_w)
            else:
                pic = pad_to(render_hud(rows, height), min_w)
                if "backdrop" in look:
                    pic = backdrop(pic, height)
            if rows:
                if self.editing:
                    pic = add_border(pic, self.edit_label)
                self._data, self.size, self._pic = premultiplied_bgra(pic), pic.size, pic
                self._pos = None                      # push again
                memo[key] = (self._data, self.size, self._pic)
                while len(memo) > self.MEMO_KEPT:
                    memo.pop(next(iter(memo)))
        return self.size

    def render_blend(self, old: dict, new: dict, t: float):
        """A song change (1.8.1): the card of the ``old`` song cross-faded into the ``new`` one at ``t`` (0 → 1) –
        both dicts are keyword arguments of music_picture (``new`` may carry ``anim`` for the sliding queue rows).
        Drawn anew every frame; the next ``render`` draws the final card again."""
        a = music_picture(bodies=self._bodies, **old)
        b = music_picture(bodies=self._bodies, **new)
        pic = blend_cards(a, b, t, new.get("style", "big") == "big" and new.get("cover") is not None)
        self._key = None
        self._data, self.size, self._pic = premultiplied_bgra(pic), pic.size, pic
        self._pos = None
        return self.size

    def show_at(self, x: int, y: int):
        if not self._data:
            self.hide()
            return
        if self.dragging:                             # 1.44.1: only a new picture, the place is the user's
            sig = (id(self._data), round(self.opacity * self.fade, 3))
            if sig != self._moving_sig:
                self._moving_sig = sig
                err = _surface(self).push(self._hwnd, self._data, self.size[0], self.size[1], None,
                                          self.opacity * self.fade)
                if err:
                    self.last_error = err
            return
        # 1.55.6 (audit B4): the opacity on the screen includes the fade – after a fade-out the window was hidden at
        # opacity 0 and set_fade(1.0) does not push while hidden; with the bare opacity in the key the next show_at
        # at the same place pushed nothing and the card stayed invisible
        pos = (int(x), int(y), round(self.opacity * self.fade, 3))
        if pos != self._pos:
            self._pos = pos
            err = _surface(self).push(self._hwnd, self._data, self.size[0], self.size[1], pos[:2],
                                      self.opacity * self.fade)
            if err:
                self.last_error = err
                self._pos = None                      # 1.57.174: not on the screen – the next tick tries again
        flags = SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
        if not self._shown:
            _u.ShowWindow(self._hwnd, SW_SHOWNOACTIVATE)
            self._shown = True
            self._raised = 0.0
        now = time.monotonic()
        if now - self._raised >= 1.0:                 # stay above DBD; once a second is enough (the UI ticks 4×/s)
            self._raised = now
            _u.SetWindowPos(self._hwnd, HWND_TOPMOST, 0, 0, 0, 0, flags)

    def hide(self):
        if self._shown:
            _u.ShowWindow(self._hwnd, SW_HIDE)
            self._shown = False

    def set_fade(self, fade: float):
        """Opacity share 0…1 while fading (1.2.4); pushed again at once when shown."""
        fade = min(1.0, max(0.0, fade))
        if fade == self.fade:
            return
        self.fade = fade
        if self._shown and self._data and self._pos:
            err = _surface(self).push(self._hwnd, self._data, self.size[0], self.size[1],
                                      None if self.dragging else self._pos[:2], self.opacity * fade)
            if err:
                self.last_error = err
            else:
                self._pos = self._pos[:2] + (round(self.opacity * fade, 3),)    # what the screen has now (1.55.6)

    @property
    def shown(self):
        return self._shown

    def hwnd(self) -> int:
        return self._hwnd

    def destroy(self):
        try:
            _u.DestroyWindow(self._hwnd)
        except Exception:
            pass
        _surface(self).free()




class PictureOverlay:
    """The overlay's content and logic: map picture (+ caption), timer/server/ping/notes below it, the waiting
    card, floors, animation, edit mode. The window that shows it is a subclass's (Win32Overlay, QtOverlay):
    ``_push(pos)``, ``_show_window()``, ``_hide_window()``, ``_apply_editing()``, ``_raise()``,
    ``_destroy_window()``, ``hwnd()``, ``is_visible()``. ``root`` = mainloop.MainLoop (timers)."""

    BASES_KEPT = 3     # 1.46.4: scaled maps kept per size (measured size + settled size + one spare)
    SIZES_KEPT = 16    # 1.46.4: measured overlay sizes kept per content key
    INFO_KEPT = 4      # 1.46.4: info cards kept (measured + fitted text size)

    def __init__(self, root):
        self.root = root
        self.opacity = 0.85
        self.transparent = True
        self.show_caption = True
        self.show_name = True             # 1.57.161: realm and name in the header of the modern cards
        self.show_map = True            # off: only timer, server and ping ("nur Infos")
        self._show_map_wanted = True    # 1.57.51: the user's choice; a map without a picture shows the info only
        self._no_picture = False
        self.edit_label = ""            # name on the edit frame (1.64.7: "KARTE · Strg+Mausrad = Grösse")
        self.info_beside = False        # timer/server right of the map (low bar above/below the picture)
        self.show_info = True           # 1.57.49: the element "Infos" on (off: timer/server/record/note/last never drawn)
        self._raw = {}                  # … what the App set while they were off, shown again when switched on
        self.info_apart = False         # 1.8.24: the lines are an element of their own (info_picture), not drawn here
        self.lines_top = False          # 1.8.34: the lines drawn here go above the map (one block with it)
        self.text_height = 0            # px the timer/name/info are sized for (1.65: not the map's size); 0 = map
        self.backdrop = False           # dark area with rounded corners behind map and lines (1.2.4)
        self.skin = "classic"           # 1.3.1: overlay style of the map card (skin.map_card) – classic as before
        self.accent = None              # the theme's accent for the modern styles
        self.realm = ""                 # realm name for the card's header (glass, line)
        self.fade = 1.0                 # share of the opacity while fading in/out (1.2.9)
        self.on_moved = None
        self.on_wheel = None
        self.game_hwnd = None
        self.raised_over_game = 0
        self.last_error = ""
        self._frames = []               # [(PIL RGBA, duration)]
        self._caption = ""
        self._timer = ""                # round timer text below the map ("" = none)
        self._server = ""               # connected server region below the timer ("" = none)
        self._ping = None               # ping to that region in ms, below the region
        self._waiting = ()              # lines of the waiting card: shown instead of everything else
        self._waiting_memo = ()         # the own note on the lobby's killer below them (mapnotes.memo_lines)
        self._wait_wrap = False         # the lobby line in two lines: too wide for the bar even at the smallest text
        self._note = ""                 # warning below the timer ("" = none)
        self._record = ""               # own results on this map below the timer ("" = none)
        self._memo = ()                 # 1.8.54: lines of the own note on this map (mapnotes.lines)
        self._last = ()                 # the own last round on this map: (text, other texts it may become …)
        self._score = ()                # 1.57.56: points counted from the score events: (text, widest text)
        self._rec = False               # 1.4.1: OBS records the round – blinking red dot right of the timer
        self._base = []                 # [(PIL RGBA, duration)] scaled map (+ caption), cached per size
        self._base_key = None
        # 1.46.4: the App measures one size, then settles on another (bottom bar, fit_room, limiter lines) – with
        # one slot both sizes were drawn again on every tick (~2 × compose = 60–70 ms per tick). The last few
        # scaled maps (per base_key) and measured sizes (per key) are kept; ``_gen`` counts map/floor changes.
        self._bases = {}
        self._sizes = {}
        self._gen = 0
        self._prepared = []             # [(bytes, w, h, duration)]
        self._pics = []                 # 1.8.89: the frames' RGBA pictures (obsoverlay composes the shown one)
        self._key = None
        self._pushed_key = None         # _key of the picture last put on the screen
        self._fit = None                # fit_width(): (content key, text height, map height)
        self._fit_room = None           # fit_room(): (content key, map height) – 1.8.23
        self._frame_i = 0
        self._anim_base = None          # 1.57.192: (map generation, base key) of the animation on the screen
        self._anim_job = None
        self._floor = None              # frame index of the floor on display; None = all floors one below the other
        self._view = None               # (frames on display, floors stacked) – mapimage.floor_view, cached
        self._shown = False
        self._editing = False
        self._locked = False                  # 1.46: locked in the overlay editor – stays click-through while moving
        self._pos = None
        self._size = (0, 0)

    def _start(self):
        """End of a subclass's __init__ (window made): stay on top from now on."""
        self._keep_on_top()

    # ------------------------------------------------------------ content
    def set_map(self, path, caption: str = "", rotation: int = 0, realm: str = "", frames=None):
        """``frames``: load_frames(path, rotation) when the caller has them already (1.11.1: App.show_map decoded
        every map twice – ~80 ms of the 290 ms the window stood when a banner was detected)."""
        self._stop_anim()
        # 1.57.51 (Saru: a new map has no callout picture yet – "wichtig ist, dass Timer etc. trotzdem laufen"): a
        # map without a picture (no path, but a name) shows like "nur Infos" – an empty placeholder, no map drawn
        self._no_picture = not path and bool(caption)
        self.show_map = self._show_map_wanted and not self._no_picture
        if self._no_picture:
            self._frames = [(Image.new("RGBA", (1, 1), (0, 0, 0, 0)), 0)]
        else:
            self._frames = (frames if frames is not None else load_frames(path, rotation)) if path else []
        self._floor = self._view = None
        self._caption = caption
        self.realm = realm or ""
        self._base_key = self._key = None
        self._forget_sizes()

    def set_skin(self, style: str, accent=None):
        """1.3.1: the overlay style of the map card (classic | glass | chips | line) and the theme's accent."""
        style = style if style in ("classic", "glass", "chips", "line") else "classic"
        if (style, accent) != (self.skin, self.accent):
            self.skin, self.accent = style, accent
            self._base_key = self._key = self._fit = self._fit_room = None

    def set_timer(self, text: str):
        """Round timer shown below the map; only re-renders when the text changes."""
        self._raw["timer"] = text or ""
        self._timer = self._raw["timer"] if self.show_info else ""

    def set_server(self, text: str, ping: float | None = None):
        """Connected server region (and its ping) shown below the timer."""
        self._raw["server"] = (text or "", ping)
        text = (text or "") if self.show_info else ""
        self._server = text
        self._ping = round(ping) if ping is not None and self._server else None

    def set_waiting(self, lines, memo=()):
        """No map on screen: show only these lines ("Warte auf Map", lobby state); () = off. ``memo``: lines of the
        own note on the lobby's killer below them (the killer is read before the map is known). The lobby line goes
        back to one line until fit_width says it does not fit the bar (each tick sets the lines, then fits)."""
        self._waiting = tuple(lines or ())
        self._waiting_memo = tuple(memo or ()) if self._waiting else ()
        self._wait_wrap = False

    def set_note(self, text: str):
        """Warning in amber below the timer, e.g. a doubtful detection; "" = none."""
        self._note = text or ""

    def set_record(self, text: str):
        """Own results on the map on display ("Ø 2.8 Kills · 12 Runden"); "" = none."""
        self._raw["record"] = text or ""
        self._record = self._raw["record"] if self.show_info else ""

    def set_memo(self, lines):
        """1.8.54: the own note on the map on display as lines (mapnotes.lines); () = none."""
        self._raw["memo"] = tuple(lines or ())
        self._memo = self._raw["memo"] if self.show_info else ()

    def set_last(self, texts):
        """The own last round on the map on display ("Zuletzt hier: 12.11.26 · 3K") below the record: (text shown,
        every other text it may become …) – the line is sized for the widest of them; () = none."""
        self._raw["last"] = tuple(texts or ())
        self._last = self._raw["last"] if self.show_info else ()

    def set_score(self, texts):
        """1.57.56: the points counted from the score events (scorecount.line): (text, widest text); () = none."""
        self._raw["score"] = tuple(texts or ())
        self._score = self._raw["score"] if self.show_info else ()

    def set_show_info(self, on: bool):
        """1.57.49 (user: "Ein/Aus-Knopf für jedes Overlay-Element"): the element "Infos" off hides the timer, server,
        record, last round and note at once – wherever they are drawn; the amber note (doubtful detection) stays.
        The texts set meanwhile are kept and come back when it is switched on again."""
        on = bool(on)
        if on == self.show_info:
            return
        self.show_info = on
        raw = self._raw
        self.set_timer(raw.get("timer", ""))
        self.set_server(*raw.get("server", ("", None)))
        self.set_record(raw.get("record", ""))
        self.set_memo(raw.get("memo", ()))
        self.set_last(raw.get("last", ()))
        self.set_score(raw.get("score", ()))
        self._base_key = self._key = self._fit = self._fit_room = None

    def set_rec(self, on: bool):   # 1.4.1 / 1.5.2: blinking red dot right of the round timer
        """1.4.1: a red dot top right while OBS records the round."""
        self._rec = bool(on)

    def has_map(self) -> bool:
        return bool(self._frames)

    def _title_split(self, frames):
        """Row where the map starts below its drawn-in name (first picture; GIF floors have none), cached – with
        the columns of the map below it (``_cols``, 1.8.24)."""
        if not frames:
            return None
        key = (id(frames[0][0]), len(frames))
        if getattr(self, "_split_key", None) != key:
            from .mapimage import title_split
            parts = title_split(frames[0][0]) if len(frames) == 1 or self.stacked() <= 1 else None
            self._split_key, self._split = key, (parts[2] if parts else None)
            self._cols = body_cols(frames[0][0], self._split)
        return self._split

    def map_extent(self):
        """(w, h) to fit the map's size by (1.8.24): the loaded picture, as wide as what is drawn below its name."""
        iw, ih = self.map_size()
        if ih and self._title_split(self._view_frames()[0]) and self._cols:
            iw = self._cols[1] - self._cols[0]
        return iw, ih

    def floors(self) -> list:
        """Frame indices of the floors of the map (Midwich: bottom, top); [] = one floor."""
        return floor_frames(self._frames)

    def set_floor(self, index):
        """Show this frame (a floor) alone; None = all floors one below the other. The size changes with it:
        applied by the next render()."""
        index = index if index in floor_frames(self._frames) else None
        if index != self._floor:
            self._floor, self._view = index, None
            self._base_key = self._key = None
            self._forget_sizes()

    def _forget_sizes(self):
        """Another map or floor: the scaled maps and measured sizes kept by render() belong to the old one."""
        self._gen += 1
        self._bases.clear()
        self._sizes.clear()
        self._pushed_key = None     # 1.57.174 (audit): a floor of the same size has the same key – it was never shown

    def _view_frames(self):
        if self._view is None:
            self._view = floor_view(self._frames, self._floor, MAX_LOAD_H)
        return self._view

    def stacked(self) -> int:
        """Floors shown one below the other (Midwich: 2), else 1 – the app makes the overlay that much taller."""
        return self._view_frames()[1] if self._frames and self.show_map and not self._waiting else 1

    def floor_picture(self):
        """(picture, floors in it) of a map with floors as it is on display: all of them or the one chosen."""
        frames, stacked = self._view_frames()
        return frames[0][0], stacked

    def map_size(self):
        """Size of the map picture as loaded (w, h) – to fit it without rendering it first."""
        return self._view_frames()[0][0][0].size if self._frames and self.show_map and not self._waiting else (0, 0)

    def has_info(self) -> bool:
        return bool(self._timer or self._server or self._note or self._record or self._memo or self._last
                    or self._score)

    def set_lines_top(self, on: bool):
        """1.8.34 (user: "mit der Map kombinieren, oben oder unten"): the lines drawn with the map go above it."""
        if bool(on) != self.lines_top:
            self.lines_top = bool(on)
            self._key = self._fit = self._fit_room = None

    def set_info_apart(self, on: bool):
        """1.8.24: timer/record/server as their own element – the map window draws the map (+ name) alone."""
        if bool(on) != self.info_apart:
            self.info_apart = bool(on)
            self._base_key = self._key = self._fit = self._fit_room = None

    def _lines_here(self) -> bool:
        """The lines are drawn in this window (not apart; "nur Infos" always here)."""
        return not (self.info_apart and self.show_map)

    def waiting(self) -> bool:
        return bool(self._waiting)

    def info_picture(self, text_h: int, placeholder: str = ""):
        """The lines as a card of their own (1.8.24), None when there are none; ``placeholder``: a timer text to
        show without any lines (moving mode – something to drag)."""
        if not self.show_info:
            return None
        timer = self._timer or ("" if self.has_info() else placeholder)
        if not (timer or self._server or self._note or self._record or self._memo or self._last or self._score):
            return None
        rec = rec_phase() if self._rec else None
        key = (int(text_h), timer, self._server, self._ping, self._note, self._record, self._memo, rec, self.skin,
               self.accent, self.transparent, self.backdrop, self._last, self._score)
        if getattr(self, "_info_key", None) != key:
            # 1.46.4: the App measures at the full text size and then draws a smaller one when the card is wider
            # than the bar – a few cards are kept, so the pair is not drawn again on every tick
            memo = self.__dict__.setdefault("_info_memo", {})
            pic = memo.pop(key, None)
            if pic is None:
                pic = info_card(timer, self._server, self._ping, self._note, self._record, int(text_h),
                                self.skin, self.accent, self.transparent, self.backdrop, rec, self._memo, self._last,
                                self._score)
            memo[key] = pic
            while len(memo) > self.INFO_KEPT:
                memo.pop(next(iter(memo)))
            self._info_key, self._info_pic = key, pic
        return self._info_pic

    def info_size(self, text_h: int, score) -> tuple:
        """FSC-0104: the size ``info_picture`` will have with the points ``score`` (``set_score``) – drawn once for
        the lines on display, not again for every second of the timer or every ping."""
        key = (int(text_h), len(self._timer), self._server, self._ping is None, self._note, self._record, self._memo,
               bool(self._rec), self.skin, self.transparent, self.backdrop, self._last, score)
        if getattr(self, "_room_key", None) != key:
            self._room_key = key
            self._room = info_card(self._timer, self._server, self._ping, self._note, self._record, int(text_h),
                                   self.skin, self.accent, self.transparent, self.backdrop,
                                   rec_phase() if self._rec else None, self._memo, self._last, score).size
        return self._room

    def set_show_map(self, on: bool):
        self._show_map_wanted = bool(on)
        self.show_map = self._show_map_wanted and not self._no_picture
        self._base_key = self._key = None

    def set_transparent(self, on: bool):
        self.transparent = bool(on)
        self._key = None

    def set_backdrop(self, on: bool):
        self.backdrop = bool(on)
        self._key = None

    def set_fade(self, fade: float):
        """Opacity share 0…1 while fading (1.2.9); pushed at once when shown."""
        fade = min(1.0, max(0.0, float(fade)))
        if fade == self.fade:
            return
        self.fade = fade
        if self._shown:
            failed = self._push()
            self._pushed_opacity = None if failed else round(self.opacity * self.fade, 3)

    def backdrop_pad(self, text_h: int) -> int:
        """Edge the dark area adds around the map (0 without it) – the App lets it use the margin, so the map
        stays as big as without the area (1.2.5, user: "Warum wird die Map kleiner?"). 1.3.1: the frame of the
        glass / line card the same way."""
        if self._modern():
            from .skin import frame_pad
            return frame_pad(self.skin, text_h)
        return backdrop_pad(text_h) if self.backdrop else 0

    def _modern(self) -> bool:
        """The map card is drawn by skin.map_card (not classic; the block beside the map stays classic)."""
        return self.skin != "classic" and not self.info_beside

    @during("draw")
    def render(self, height: int, push: bool = True):
        """Prepare pictures for this height; returns (w, h) of the overlay. ``push=False``: only measure – the
        screen keeps the picture it has (the App tries sizes before it settles; pushing each one made the
        overlay grow and shrink on every tick)."""
        if self._waiting:
            return self._render_waiting(max(40, int(self.text_height) or int(height)), push)
        if not self._frames:
            return 0, 0
        height = max(40, int(height))
        if not self.show_map and not self.has_info():
            return 0, 0                   # nothing to show without the map
        # text below/above the map is sized for one floor: stacked floors would double it; since 1.65 the App
        # gives it its own size (user: a bigger map, the same text)
        text_h = max(40, int(self.text_height) or height // self.stacked())
        modern = self._modern()
        headed = modern                   # 1.8.27: every modern style puts the name into the card's header
        base_key = (height, self._caption if self.show_caption and not headed else "", self.transparent,
                    self.show_map, text_h, self.skin if modern else "", self.show_name or headed)
        new_base = base_key != self._base_key
        here = self._lines_here()                    # 1.8.24: the lines apart – the map alone
        rec = rec_phase() if self._rec and here else None     # 1.5.2: the dot blinks with the seconds
        timer, server, ping, note, record, memo, last, score = (
            (self._timer, self._server, self._ping, self._note, self._record, self._memo, self._last, self._score)
            if here else ("", "", None, "", "", (), (), ()))
        top = self.lines_top and not self.info_beside
        key = (base_key, self._editing, timer, server, ping, note, record, memo,
               self.info_beside, self.backdrop, self.skin, self.accent, self.realm, rec, top, last, score,
               self.show_name)
        size_key = (self._gen, key, self.edit_label if self._editing else "")
        if not push and key != self._key and size_key in self._sizes:
            return self._sizes[size_key]          # measured before: the picture on hand stays as it is
        if new_base:                      # scaling is the slow part: done once per size, not per timer tick
            memo_key = (self._gen, base_key)
            if memo_key in self._bases:
                self._base = self._bases.pop(memo_key)
            elif self.show_map:
                frames = self._view_frames()[0]
                split = self._title_split(frames)
                if headed:                # 1.3.1: the map alone, its drawn name becomes the header
                    self._base = [(map_body(img, height, split), dur) for img, dur in frames]
                else:
                    self._base = [(compose(img, height, base_key[1], self.transparent, False, text_h, split,
                                           self._cols if split else None, self.show_name), dur)
                                  for img, dur in frames]
            else:                         # info only: an empty picture, the info block is drawn below it
                self._base = [(Image.new("RGBA", (1, 1), (0, 0, 0, 0)), 0)]
            self._bases[memo_key] = self._base            # newest last
            while len(self._bases) > self.BASES_KEPT:
                self._bases.pop(next(iter(self._bases)))
            self._base_key = base_key
        if key != self._key:
            self._prepared, self._pics = [], []
            pics = []
            if modern:
                from .skin import map_card
                for pic, dur in self._base:
                    head = (self._caption, self.realm) if self.show_name else ("", "")
                    pics.append(map_card(pic if self.show_map else None, head[0], head[1], timer,
                                         note, record, server, ping, (), text_h, self.skin,
                                         self.accent, rec=rec, lines_top=top, memo=memo, last=last,
                                         score=score))
            for pic, dur in ([] if modern else self._base):
                if here and self.has_info() and top and self.show_map:      # 1.8.34: the lines above the map
                    pic = lines_above(pic, add_info(Image.new("RGBA", (1, 1), (0, 0, 0, 0)), self._timer,
                                                    self._server, text_h, backdrop=not self.transparent,
                                                    ping=self._ping, note=self._note, record=self._record,
                                                    rec=rec, memo=self._memo, last=self._last,
                                                    score=self._score), text_h)
                elif here and self.has_info():
                    pic = add_info(pic, self._timer, self._server, text_h, backdrop=not self.transparent,
                                   ping=self._ping, note=self._note, record=self._record,
                                   beside=self.info_beside and self.show_map, rec=rec, memo=self._memo,
                                   last=self._last, score=self._score)
                pics.append(pic)
            if self.backdrop and not modern:
                pics = map_backdrop(pics, text_h)
            for pic, (_b, dur) in zip(pics, self._base):
                if self._editing:
                    pic = add_border(pic.copy(), self.edit_label)
                self._prepared.append((premultiplied_bgra(pic), pic.width, pic.height, dur))
                self._pics.append(pic)
            self._key = key
            self._size = (self._prepared[0][1], self._prepared[0][2])
            self._sizes[size_key] = self._size
            while len(self._sizes) > self.SIZES_KEPT:
                self._sizes.pop(next(iter(self._sizes)))
            if self._frame_i >= len(self._prepared):
                self._frame_i = 0
            # else: timer text changed or only measured – same frame, the animation keeps running
        # 1.57.192: only a map, floor or size that goes on the screen starts the animation from its first frame.
        # Before, every size measured (push=False: fit_width/fit_room, again whenever the lines change – ping,
        # note, record) set the frame back to the first: an animated map jumped back to its start on each change.
        if push and self._prepared and (self._gen, base_key) != self._anim_base:
            self._anim_base, self._frame_i = (self._gen, base_key), 0
            self._restart_anim()
        if push and self._shown and self._pushed_key != self._key:
            self._pushed_key = None if self._push() else self._key
            if self._anim_job is None:
                self._restart_anim()
        return self._size

    def fit_width(self, height: int, text_h: int, avail: float) -> int:
        """Map height and ``text_height`` at which the overlay is at most ``avail`` wide (a black bar): the lines
        below the map get smaller text first, the map only when that is not enough. Measured without putting
        anything on the screen, with the widest digits in the timer, and kept until the content changes – before,
        the App rendered big, showed it, then smaller: the map grew and shrank on every tick."""
        key = (height, text_h, avail) + self._content_key()
        if self._fit is None or self._fit[0] != key:
            timer, self._timer = self._timer, key[3]
            waiting, self._waiting = self._waiting, key[-1]      # 1.55.6: measured with the widest digits too
            self._wait_wrap = False
            try:
                self.text_height = text_h
                if self._waiting:
                    self.text_height = self._fit_waiting(text_h, avail)
                else:
                    height = self._fit_map(height, avail)
            finally:
                self._timer, self._waiting = timer, waiting
            self._fit = (key, self.text_height, height, self._wait_wrap)
        self.text_height, self._wait_wrap = self._fit[1], self._fit[3]
        return self._fit[2]

    def _fit_map(self, height: int, avail: float) -> int:
        """fit_width with a map: smaller text first, then a smaller map (``text_height`` set on the way)."""
        pad2 = 2 * self.backdrop_pad(self.text_height)
        iw, ih = self.map_extent()
        if pad2 and ih:                 # the dark area's edge does not scale: the map makes room for it
            height = fit_height(height, avail - pad2, iw, ih)
        w, _h = self.render(height, push=False)
        for _try in range(4):           # the lines below are wider than the bar: smaller text, same map
            if w <= avail or self.text_height <= 40:
                break
            pad2 = 2 * self.backdrop_pad(self.text_height)
            self.text_height = max(40, int(self.text_height * (avail - pad2) / max(1, w - pad2)) - 1)
            w, _h = self.render(height, push=False)
        for _try in range(10):          # still too wide (the map with the area's edge): the map too
            if w <= avail or height <= 80:
                break
            # at least 2 px smaller each time: the area's edge and the text's shadow do not scale with the
            # map, a 1-px step could stall a few px too wide (sweep 1.2.10: 12 maps at text 160 %)
            height = max(80, min(height - 2, int(height * avail / w)))
            w, _h = self.render(height, push=False)
        return height

    def _fit_waiting(self, text_h: int, avail: float) -> int:
        """1.55.6: the text height of the waiting card (no map: its width depends on the text alone) – the largest
        one at most ``avail`` wide. The small lines have a minimum font size, so a long lobby line can stay wider
        than the bar at any text height: then the largest text height at that narrowest width (smaller text would
        only be harder to read). Searched by halving – the 4 proportional steps of the map card stopped anywhere
        in between, and before the waiting lines were part of the key, another line's fit was reused."""
        def width(t):
            self.text_height = t
            return self.render(t, push=False)[0]
        full = width(text_h)
        if text_h <= 40 or full <= avail:
            return text_h
        if len(self._waiting) > 1 and width(40) > avail:
            # the lobby line ("Suche läuft: 00:05 · Farming · Krankenschwester": 494 px in the 406 px bar of
            # 3440×1440, classic) is too wide even at the smallest text: two lines – only then; a line that fits
            # at some text height stays one line
            self._wait_wrap = True
            full = width(text_h)
            if full <= avail:
                return text_h
        goal = max(avail, width(40))
        if full <= goal:                # already as narrow as the smallest text
            return text_h
        lo, hi = 40, text_h             # width(lo) <= goal < width(hi)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if width(mid) <= goal:
                lo = mid
            else:
                hi = mid
        return lo

    def _content_key(self) -> tuple:
        """What the overlay's size depends on besides the heights (the timer with its widest digits)."""
        return (re.sub(r"\d", "0", self._timer), self._server, self._ping, self._note, self._record, self._memo,
                self.info_beside,
                self.info_apart, self.lines_top,
                self._editing, self.show_map, self.show_caption, self.show_name, self._caption, self.transparent, self.backdrop,
                self._floor, id(self._frames[0][0]) if self._frames else None, self.skin, self.accent, self.realm,
                self._rec, self._last, self._score, self._waiting_memo,
                # 1.55.6: the waiting card (its lobby line counts seconds: measured with the widest digits) – last
                tuple(re.sub(r"\d", "0", line) for line in self._waiting))

    def fit_room(self, height: int, room: int) -> int:
        """1.8.23 (user: right after 1.8.22 "the map got bigger and smaller all the time"): the map height at which
        the overlay is at most ``room`` tall – measured without putting anything on the screen and kept until
        the content changes. 1.8.22 rendered (and showed) the full size, then the smaller one, on every tick."""
        key = (height, room, self.text_height) + self._content_key()
        if self._fit_room is None or self._fit_room[0] != key:
            timer, self._timer = self._timer, key[3]
            try:
                _w, h = self.render(height, push=False)
                for _try in range(4):
                    if h <= room or height <= 80:
                        break
                    height = max(80, height - max(2, h - room))
                    _w, h = self.render(height, push=False)
            finally:
                self._timer = timer
            self._fit_room = (key, height)
        return self._fit_room[1]

    def _waiting_shown(self) -> tuple:
        """The waiting card's lines as drawn: each lobby line in two (wrap_status) while fit_width found it too
        wide for the bar (``_wait_wrap``), else as set."""
        if not self._wait_wrap:
            return self._waiting
        return self._waiting[:1] + tuple(part for line in self._waiting[1:] for part in wrap_status(line))

    def _render_waiting(self, height: int, push: bool = True):
        shown = self._waiting_shown()
        key = ("waiting", height, self.transparent, self._editing, shown, self._server, self._ping,
               self.backdrop, self.skin, self.accent, self._waiting_memo)
        if key != self._key:
            self._stop_anim()
            if self.skin != "classic":                           # 1.3.1: the waiting card in the overlay style
                from .skin import map_card
                pic = map_card(None, "", "", "", "", "", self._server, self._ping, shown, height, self.skin,
                               self.accent, memo=self._waiting_memo)
            else:
                pic = add_info(Image.new("RGBA", (1, 1), (0, 0, 0, 0)), "", self._server, height,
                               backdrop=not self.transparent, ping=self._ping, status=shown,
                               memo=self._waiting_memo)
                if self.backdrop:
                    pic = map_backdrop([pic], height)[0]
            if self._editing:
                pic = add_border(pic.copy(), self.edit_label)
            self._prepared = [(premultiplied_bgra(pic), pic.width, pic.height, 0)]
            self._pics = [pic]
            self._key, self._base_key, self._frame_i = key, None, 0     # the map is rebuilt afterwards
            self._anim_base = None
            self._size = (pic.width, pic.height)
        # 1.55.6: only measuring (fit_width) puts nothing on the screen – before, every size tried was pushed
        if push and self._shown and self._pushed_key != self._key:
            self._pushed_key = None if self._push() else self._key
        return self._size

    # ----------------------------------------------------------- animation
    def _restart_anim(self):
        self._stop_anim()
        if len(self._prepared) > 1:
            self._anim_job = self.root.after(self._prepared[self._frame_i][3], self._next_frame)

    def _next_frame(self):
        if not self._prepared:
            return
        self._frame_i = (self._frame_i + 1) % len(self._prepared)
        if self._shown:
            self._push()
        self._anim_job = self.root.after(self._prepared[self._frame_i][3], self._next_frame)

    def _stop_anim(self):
        if self._anim_job:
            try:
                self.root.after_cancel(self._anim_job)
            except Exception:
                pass
            self._anim_job = None

    # ----------------------------------------------------------- placement
    def show_at(self, x: int, y: int):
        if not self._prepared:
            self.hide()
            return
        if self.dragging:                             # 1.44.1: the place belongs to the user until the drop
            return
        pos = (int(x), int(y))
        opacity_key = round(self.opacity * self.fade, 3)
        if not self._shown or pos != self._pos or opacity_key != getattr(self, "_pushed_opacity", None):
            self._pos = pos
            failed = self._push(pos)
            self._pushed_key = None if failed else self._key
            self._pushed_opacity = None if failed else opacity_key
        if not self._shown:
            self._show_window()
            self._shown = True

    def hide(self):
        if self._shown:
            self._hide_window()
            self._shown = False

    @property
    def shown(self):
        return self._shown

    def picture(self):
        """1.8.89: the RGBA picture on display (the floor animation's current frame), None while nothing is
        prepared – composed into the picture OBS shows (obsoverlay) where the window capture lacks our windows."""
        if not self._prepared or not self._pics:
            return None
        return self._pics[min(self._frame_i, len(self._pics) - 1)]

    def _keep_on_top(self):
        # CR-013 (code review): a destroyed overlay (another overlay kind chosen) stops this 1-s timer – it kept
        # the old overlay and its pictures alive for the rest of the run
        if getattr(self, "_destroyed", False):
            return
        try:
            if self._shown:
                self._raise()
        except Exception as e:
            self.last_error = repr(e)
        self._top_job = self.root.after(1000, self._keep_on_top)

    # ----------------------------------------------------------- edit mode
    def set_editing(self, on: bool):
        self._editing = bool(on)
        self._apply_editing()
        self._key = None                                  # re-render with/without border

    def set_locked(self, on: bool):
        """1.46: the map locked in the overlay editor – in moving mode its window stays click-through (not dragged);
        ``editing`` stays the program's moving mode (the other elements, the preview read it)."""
        if bool(on) != self._locked:
            self._locked = bool(on)
            self._apply_editing()

    def grabbable(self) -> bool:
        return self._editing and not getattr(self, "_locked", False)

    @property
    def editing(self):
        return self._editing

    @property
    def dragging(self) -> bool:
        """The user is moving it right now. 1.44.1: Windows' own move loop (WM_ENTERSIZEMOVE … WM_EXITSIZEMOVE) –
        before always False: the ticks, the timer and the floor animation pushed the window back to its old place
        while the mouse still held it."""
        return bool(getattr(self, "_moving", False)) and self._editing

    def destroy(self):
        self._destroyed = True
        job, self._top_job = getattr(self, "_top_job", None), None
        if job is not None:
            try:
                self.root.after_cancel(job)
            except Exception:
                pass
        self._stop_anim()
        try:
            self._destroy_window()
        except Exception:
            pass


class Win32Overlay(PictureOverlay):
    """The overlay as a layered Win32 popup: per-pixel alpha (UpdateLayeredWindow), click-through, never active."""

    def __init__(self, root):
        super().__init__(root)
        ex = WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE
        self._hwnd = _u.CreateWindowExW(ex, "Static", "Fog Scout Overlay", WS_POPUP, 0, 0, 16, 16,
                                        None, None, _k.GetModuleHandleW(None), None)
        if not self._hwnd:
            raise OSError(f"CreateWindowExW fehlgeschlagen (Fehler {ctypes.get_last_error()})")
        self._hwnd = int(self._hwnd)
        self._moving = False                                   # 1.44.1: see PictureOverlay.dragging
        self.on_reset = None                                   # 1.44.1: right click in edit mode
        self.on_menu = None                                    # 1.46.2: … its quick-action menu, when set
        self.on_snap = self.on_undo = None                     # 1.45.1: see edit_message
        self._proc = WNDPROC(self._wndproc)                    # keep a reference!
        self._old_proc = _SetLong(self._hwnd, GWLP_WNDPROC, ctypes.cast(self._proc, ctypes.c_void_p).value)
        self._start()

    def _wndproc(self, hwnd, msg, wp, lp):
        try:
            if self.grabbable():                      # CR-017: locked in moving mode = click-through, not dragged
                if msg == WM_NCHITTEST:
                    return HTCAPTION                  # drag anywhere on the picture
                if msg == WM_ENTERSIZEMOVE:
                    self._moving = True
                if msg == WM_NCRBUTTONUP and (self.on_menu or self.on_reset):
                    (self.on_menu or self.on_reset)()
                    return 0
                if msg == WM_EXITSIZEMOVE:
                    self._moving = False
                    rc = wintypes.RECT()
                    _u.GetWindowRect(self._hwnd, ctypes.byref(rc))
                    self._pos = (rc.left, rc.top)
                    if self.on_moved:
                        self.on_moved(rc.left, rc.top)
                done = edit_message(self, hwnd, msg, wp, lp)
                if done is not None:
                    return done
                if msg == WM_MOUSEWHEEL and self.on_wheel and wp & MK_CONTROL:   # 1.3.2: Ctrl + wheel only
                    delta = ctypes.c_short((wp >> 16) & 0xFFFF).value
                    self.on_wheel(1 if delta > 0 else -1)
                    return 0
        except Exception as e:  # never let an exception escape into Windows
            self.last_error = repr(e)
        return _u.CallWindowProcW(self._old_proc, hwnd, msg, wp, lp)

    def _push(self, pos=None):
        """Hand the current frame to Windows (UpdateLayeredWindow). True: it failed – not to be remembered as shown."""
        if not self._prepared:
            return None
        data, w, h, _ = self._prepared[self._frame_i]
        pos = None if self.dragging else (pos or self._pos or (0, 0))   # 1.44.1: dragged = the picture only
        err = _surface(self).push(self._hwnd, data, w, h, pos, self.opacity * self.fade)
        if err:
            self.last_error = err
        return bool(err)

    def _show_window(self):
        _u.ShowWindow(self._hwnd, SW_SHOWNOACTIVATE)
        _u.SetWindowPos(self._hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)

    def _hide_window(self):
        _u.ShowWindow(self._hwnd, SW_HIDE)

    def _raise(self):
        flags = SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
        _u.SetWindowPos(self._hwnd, HWND_TOPMOST, 0, 0, 0, 0, flags)
        game = self.game_hwnd() if self.game_hwnd else None
        if game and is_above(game, self._hwnd):
            _u.SetWindowPos(self._hwnd, HWND_NOTOPMOST, 0, 0, 0, 0, flags)
            _u.SetWindowPos(self._hwnd, HWND_TOPMOST, 0, 0, 0, 0, flags)
            self.raised_over_game += 1

    def _apply_editing(self):
        ex = _GetLong(self._hwnd, GWL_EXSTYLE)
        if self.grabbable():                          # 1.46: not while locked
            ex &= ~(WS_EX_TRANSPARENT | WS_EX_NOACTIVATE)
        else:
            ex |= WS_EX_TRANSPARENT | WS_EX_NOACTIVATE
        _SetLong(self._hwnd, GWL_EXSTYLE, ex)
        _u.SetWindowPos(self._hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED)

    def _destroy_window(self):
        _u.DestroyWindow(self._hwnd)
        _surface(self).free()

    def hwnd(self) -> int:
        return self._hwnd

    def is_visible(self) -> bool:
        return bool(_u.IsWindowVisible(self._hwnd))


def make_overlay(root, prefer_native: bool = True):
    """Native overlay on Windows (fallback, and elsewhere: a Qt window)."""
    from .overlay_qt import QtOverlay
    if IS_WIN and prefer_native:
        try:
            return Win32Overlay(root)
        except Exception as e:
            ov = QtOverlay(root)
            ov.last_error = f"natives Overlay nicht verfügbar: {e}"
            return ov
    return QtOverlay(root)

