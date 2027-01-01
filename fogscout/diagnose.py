"""Collects window/overlay facts for troubleshooting (text to copy & paste)."""
from __future__ import annotations

import ctypes
import os
import platform
import re
import sys
import time
from functools import lru_cache

from . import __version__, scope

# 1.38.16 (user's diagnosis: start step "Log 0,48 s" on Windows): __main__ imports CRASH_FILE/keep_crash from here
# before the splash shows – capture (cv2 + numpy) is imported only where the diagnosis text is made
IS_WIN = sys.platform == "win32"


def spotify_match(app) -> str:
    """1.8.36 (user: queue read, 10 titles, but not shown): whether Spotify's current track is the song Windows
    shows – without any title: Spotify knows one / Windows knows one / they match / the player is Spotify."""
    from . import spotify
    sp, now = getattr(app, "spotify", None), getattr(getattr(app, "media", None), "now", None)
    if sp is None or now is None:
        return "Abgleich –"
    up = sp.upnext
    return (f"Abgleich: Spotify-Titel={'ja' if up.title else 'leer'}, Windows-Titel={'ja' if now.title else 'leer'}, "
            f"gleich={spotify.matches(up, now.title, now.artist)}, Player=Spotify:{spotify.is_spotify(now.app)}")


def _win_info(hwnd):
    if not IS_WIN or not hwnd:
        return "—"
    from ctypes import wintypes
    from .capture import describe_window
    u = ctypes.WinDLL("user32", use_last_error=True)
    u.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    u.IsWindowVisible.argtypes = [wintypes.HWND]
    u.IsIconic.argtypes = [wintypes.HWND]
    get_long = u.GetWindowLongPtrW if ctypes.sizeof(ctypes.c_void_p) == 8 else u.GetWindowLongW
    get_long.argtypes = [wintypes.HWND, ctypes.c_int]
    get_long.restype = ctypes.c_ssize_t
    rc = wintypes.RECT()
    u.GetWindowRect(hwnd, ctypes.byref(rc))
    style = get_long(hwnd, -16) & 0xFFFFFFFF
    ex = get_long(hwnd, -20) & 0xFFFFFFFF
    out = (f"hwnd=0x{int(hwnd):x} {describe_window(hwnd)} rect=({rc.left},{rc.top})-({rc.right},{rc.bottom}) "
           f"style=0x{style:08x} exstyle=0x{ex:08x} visible={bool(u.IsWindowVisible(hwnd))} "
           f"iconic={bool(u.IsIconic(hwnd))} topmost={bool(ex & 0x8)} layered={bool(ex & 0x80000)} "
           f"transparent={bool(ex & 0x20)}")
    try:
        u.GetLayeredWindowAttributes.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD),
                                                 ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(wintypes.DWORD)]
        key, alpha, flags = wintypes.DWORD(), ctypes.c_ubyte(), wintypes.DWORD()
        if u.GetLayeredWindowAttributes(hwnd, ctypes.byref(key), ctypes.byref(alpha), ctypes.byref(flags)):
            out += f" layeredAttr(key=0x{key.value:06x}, alpha={alpha.value}, flags={flags.value})"
        else:
            out += " layeredAttr(nicht gesetzt)"
    except Exception as e:  # pragma: no cover
        out += f" layeredAttr(Fehler {e})"
    try:
        u.GetDpiForWindow.argtypes = [wintypes.HWND]
        out += f" dpi={u.GetDpiForWindow(hwnd)}"
    except Exception:
        pass
    return out


def _own_hwnd(app) -> int:
    try:
        return app._qt_hwnd()
    except Exception:
        return 0


def home_short(path) -> str:
    """1.28 (audit F13): a folder for the diagnosis – the user's home folder as "~" (it holds the account name)."""
    path = str(path or "")
    home = os.path.expanduser("~")
    if home and home not in ("~", os.sep):
        for h in {home, os.path.normcase(home)}:
            if os.path.normcase(path).startswith(os.path.normcase(h)):
                rest = path[len(h):]
                if not rest or rest[0] in "\\/":
                    return "~" + rest
    return path


# FSC-0049: how a path is written in the texts that are logged or copied – repr and JSON double the backslash, Qt and
# ffmpeg write "/", an address writes "%2F", "%20" and "%C3%B6", faulthandler "\xf6", JSON "\u00f6". FSC-0060: read sign by
# sign from each separator on, so every mix of them counts and the time grows with the text only
_SEPARATORS = re.compile(r"(?:[\\/]|%5[Cc]|%2[Ff])+")
_GOES_ON = tuple("-.+~$#@&=")                             # "Saru.old", "Saru-PC": another folder
_PERCENT = re.compile(r"(?:%[0-9A-Fa-f]{2}){1,4}")
_BACKSLASHES = re.compile(r"\\*")                         # read on their own: an escape is only looked for behind the last one
_ESCAPE = re.compile(r"[Xx]([0-9A-Fa-f]{2})|(['\"])|[Uu]([0-9A-Fa-f]{4})([0-9A-Fa-f]{4})?")
_SECOND_HALF = re.compile(r"[Uu]([0-9A-Fa-f]{4})")          # of a pair: "\\ud83d\\ude00"


@lru_cache(maxsize=256)
def _like(sign: str):
    """Whether another sign is ``sign`` but for the case – as ``re`` sees it: "ipek" is "İpek", "ſ" an "S"."""
    return re.compile(re.escape(sign), re.IGNORECASE).fullmatch


def _signs(text: str, i: int) -> list:
    """What stands at ``i``: [(sign, where it ends)] – as it is written and, for an escape, the sign it means ("\\u00f6abcd"
    may be four digits or eight)."""
    c = text[i]
    out = [(c, i + 1)]
    if c == "%" and (m := _PERCENT.match(text, i)):
        raw = bytes.fromhex(m.group().replace("%", ""))
        n = 1 if raw[0] < 0x80 else 2 if raw[0] < 0xE0 else 3 if raw[0] < 0xF0 else 4
        raw = raw[:n]
        try:
            out.append((raw.decode("utf-8"), i + 3 * n))
        except UnicodeDecodeError:
            pass
    elif c == "\\" and (m := _ESCAPE.match(text, _BACKSLASHES.match(text, i).end())):
        two, quote, four, more = m.groups()
        behind = _BACKSLASHES.match(text, m.end()).end() if four and not more else m.end()
        low = _SECOND_HALF.match(text, behind) if behind > m.end() else None
        if quote:
            out.append((quote, m.end()))
        else:
            out.append((chr(int(two or four, 16)), m.end(1 if two else 3)))
        try:
            if more:
                out.append((chr(int(four + more, 16)), m.end()))
            elif low:
                out.append((bytes.fromhex(four + low[1]).decode("utf-16-be"), low.end()))
        except (ValueError, OverflowError):             # no such character, no pair
            pass
    return out


def _read(text: str, i: int, name: str, win: bool) -> set:
    """Where the folder ``name`` ends that is written at ``i``, in whatever spelling; empty: another one stands there.
    One blank of the name is any number of blanks or line breaks."""
    if "%" not in name and text.startswith(name, i):     # as it is, by far the most ("Saru%25" may go on as "Saru%2525")
        return {i + len(name)}
    c = text[i:i + 1]
    if c.isascii() and c.isalnum() and name[0].isascii() and c.lower() != name[0].lower():
        return set()                                     # another folder, seen at its first letter
    at = {i}
    for want in name:
        found = [(sign, end) for p in at if p < len(text) for sign, end in _signs(text, p)]
        if want == " ":
            at, more = set(), {end for sign, end in found if sign.isspace()}
            while more:
                at |= more
                more = {end for p in more if p < len(text) for sign, end in _signs(text, p) if sign.isspace()} - at
        else:
            at = {end for sign, end in found if sign == want or win and (
                sign.lower() == want.lower() if sign.isascii() and want.isascii() else _like(want)(sign))}
        if not at:
            break
    return at


def _name_starts(text: str, run: int, end: int, name: str):
    """Where ``name`` may begin behind the separators ``run``..``end``: after them – the last one may be the backslash of
    an escape ("Users\\\xf6…") or, for a folder called "%2Fritz", its own first signs look like some."""
    yield end
    if text[end - 1] == "\\":
        yield end - 1
    if _SEPARATORS.match(name):
        yield from (i for i in range(run + 1, end) if text[i] == "%")


def short_path(path: str) -> str:
    """The 8.3 spelling of ``path`` (C:\\Users\\LANGER~1 – Windows may write it, for one into %TEMP%), "" without one."""
    if not IS_WIN:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        n = ctypes.windll.kernel32.GetShortPathNameW(path, buf, len(buf))
    except (AttributeError, OSError):
        return ""
    return buf.value if 0 < n < len(buf) else ""


def _folders(path: str, win: bool) -> tuple:
    """(drive letter or "", folder names) of ``path``."""
    names = [p for p in re.split(r"[\\/]+", path) if p]
    if win and names and re.fullmatch("[A-Za-z]:", names[0]):
        return names[0][0].lower(), names[1:]
    return "", names


@lru_cache(maxsize=8)
def _home_names(home: str, win: bool) -> tuple:
    """(drive letter or "", for each folder of ``home`` the names it goes by – on Windows also the 8.3 one)."""
    letter, names = _folders(home, win)
    short = _folders(short_path(home), win)[1] if win else names
    return letter, tuple({a, b} for a, b in zip(names, short if len(short) == len(names) else names))


def _word(text: str, i: int) -> bool:
    return 0 <= i < len(text) and (text[i].isalnum() or text[i] == "_")


def _begins(text: str, i: int, win: bool) -> bool:
    """Whether a path may begin at ``i`` – not the rear of another one."""
    return i == 0 or not (_word(text, i - 1) or text[i - 1] in ("-.~$):" if win else "-."))


def _start(text: str, i: int, letter: str, win: bool) -> int | None:
    """Where the path begins whose first folder follows the separators at ``i``: at the drive of the home folder ("C:",
    "C%3A", "C$" of a share, "/c") or, without one, at ``i``. None: another drive or another folder is in front."""
    if letter:
        for drive in (letter + ":", letter + "%3a", letter + "$"):
            p = i - len(drive)
            if p >= 0 and text[p:i].lower() == drive and not _word(text, p - 1):
                return p
        if text[max(0, i - 1):i].lower() == letter:
            p = i - 1
            while p and text[p - 1] in "\\/":
                p -= 1
            if p < i - 1 and _begins(text, p, win):
                return p
    return i if _begins(text, i, win) else None


class Told(str):
    """FSC-0138: a line for the user that names a file, a folder or another player: the window shows it as it is, the log file leaves
    the ``names`` out (unnamed). An error in them stands for the files it names."""
    def __new__(cls, text, *names):
        line = super().__new__(cls, text)
        line.names = tuple(str(n) for x in names for n in ((x.filename, x.filename2) if isinstance(x, OSError) else (x,)) if n)
        return line


def unnamed(text, names=None) -> str:
    """``text`` without its names (Told), what is left of a file's is its kind: "Clip gelöscht: ….mp4"."""
    names = getattr(text, "names", ()) if names is None else names
    ways = {way: os.path.splitext(n)[1] for n in names for way in (n, home_masked(n), repr(n)[1:-1], repr(home_masked(n))[1:-1])}
    text = str(text)
    for way in sorted(ways, key=len, reverse=True):
        text = text.replace(way, "…" + (ways[way] if re.fullmatch(r"\.\w{1,5}", ways[way]) else ""))
    return text


def home_masked(text) -> str:
    """1.38.57 (security review): the home folder as "~" anywhere in a text (log lines, crash stacks) – not only
    at the start like home_short. Case-insensitive on Windows; only whole folder names. FSC-0049: in every
    spelling, also at the end of a sentence or in brackets. FSC-0060: a path that only looks like it (D:\\Users\\Saru,
    C:\\Users\\Saru.old, a copy of the folder elsewhere) stays a path, with "~" for the account's name."""
    text = str(text or "")
    home = os.path.expanduser("~").rstrip("\\/")
    if home in ("", "~") or len(home) < 3:
        return text
    letter, names = _home_names(home, IS_WIN)
    runs = {m.start(): m.end() for m in _SEPARATORS.finditer(text)}
    if not names:
        return text
    out, done = [], 0
    for run, first in runs.items():
        if first <= done:
            continue
        at = {run: 0}                                    # {where a folder's name ends: where the account's begins}
        for k, spellings in enumerate(names):
            found = {}
            for p, account in at.items():
                m = None if p in runs else _SEPARATORS.match(text, p)         # inside a run: the name ended in "%2F"
                behind = m.end() if m else runs.get(p)
                for name in spellings if behind else ():
                    for i in _name_starts(text, p, behind, name):
                        for end in _read(text, i, name, IS_WIN):
                            begins = max(i, p + 1) if k < 2 else account
                            found[end] = min(begins, found.get(end, begins))
            at = found
            if not at:
                break
        at = {p: account for p, account in at.items() if not _word(text, p)}     # not the start of C:\Users\Saruman
        if not at:
            continue
        whole = [p for p in at if not (text[p:p + 1] in _GOES_ON and _word(text, p + 1))]
        end = max(whole or at)
        start = _start(text, run, letter, IS_WIN)
        if start is None or done and start <= done or not whole:
            if len(names) == 1 and not IS_WIN:           # "/root" is no account's name in another path
                continue
            start = at[end]
        out += [text[done:start], "~"]
        done = end
    return "".join(out) + text[done:]


def _text(data) -> str:
    return home_masked((data.decode("utf-8", "replace") if isinstance(data, (bytes, bytearray)) else str(data or "")).strip())


def tail(data, n: int) -> str:
    """FSC-0049: the last ``n`` characters of an error text (ffmpeg's words as bytes, a traceback) for the log, a
    window or the editor – masked before it is cut: of a home folder cut in two, home_masked knows neither half."""
    return _text(data)[-n:].strip()


def head(data, n: int) -> str:
    """FSC-0060: the first ``n`` characters of an error text, masked before it is cut (tail)."""
    return _text(data)[:n].strip()


def last_line(text) -> str:
    """FSC-0070: the last line of an error text (a traceback: what went wrong), masked before the line is taken – a line
    break may stand for a blank of the home folder's name."""
    lines = _text(text).splitlines()
    return lines[-1] if lines else ""


def _qt_version() -> str:
    try:
        import PySide6
        from PySide6.QtCore import qVersion
        return f"{qVersion()} (PySide6 {PySide6.__version__})"
    except Exception as e:  # pragma: no cover
        return f"? ({e})"


HEALTH_ROUNDS = 20          # detection health: the last this many auto-detected rounds
TREND_ROUNDS = 10           # … the newest this many compared with the same number before them
# Name fit (detector: ≈ 0 = a clean banner, Accumulator.unsure_fit = -3 = unsure): the newest TREND_ROUNDS' median
# this much below the median of the TREND_ROUNDS before is "worse" – a third of the way from clean to unsure, far
# above the spread of clean banners (their fits sit within a few tenths of 0), so a single odd round never says it
FIT_DROP = 1.0


def detection_health(rounds) -> list:
    """Lines for the diagnosis: how the banner decisions of the last HEALTH_ROUNDS auto-detected rounds went
    (``Round.fit``/``frames``/``unsure``/``latency``, rounds without them are left out) and, with 2 × TREND_ROUNDS
    of them, "Erkennung wird schlechter seit …" when the newest TREND_ROUNDS fit clearly worse (FIT_DROP) than
    the TREND_ROUNDS before. Pure: only the rounds."""
    from .history import median
    rs = sorted((r for r in rounds if getattr(r, "fit", None) is not None), key=lambda r: r.t)
    if not rs:
        return ["Erkennung je Runde: noch keine automatisch erkannte Runde mit Messwerten"]
    last = rs[-HEALTH_ROUNDS:]
    fit = median([r.fit for r in last])
    lat = median([r.latency for r in last])
    frames = median([r.frames for r in last])
    unsure = sum(1 for r in last if r.unsure)
    lines = [f"Erkennung je Runde (letzte {len(last)}): Passung Median {fit:.1f} · Banner→Entscheidung Median "
             + ("–" if lat is None else f"{lat:.1f} s") + " · Bilder Median " + ("–" if frames is None else f"{frames:g}")
             + f" · unsicher {unsure}"]
    if len(rs) >= 2 * TREND_ROUNDS:
        new, old = rs[-TREND_ROUNDS:], rs[-2 * TREND_ROUNDS:-TREND_ROUNDS]
        f_new, f_old = median([r.fit for r in new]), median([r.fit for r in old])
        if f_new <= f_old - FIT_DROP:
            since = next(r.t for r in new if r.fit <= f_old - FIT_DROP)
            lines.append(f"Erkennung wird schlechter seit {time.strftime('%Y-%m-%d %H:%M', time.localtime(since))}: "
                         f"Passung Median {f_new:.1f} in den letzten {TREND_ROUNDS} Runden, davor {f_old:.1f}")
    return lines


def collect(app) -> str:
    from .capture import find_game_window, foreground_root, is_above, window_kind
    lines = [f"Fog Scout {__version__} – Diagnose {time.strftime('%Y-%m-%d %H:%M:%S')}",
             f"Python {sys.version.split()[0]} · Qt {_qt_version()} · {platform.platform()}"]
    try:
        import cv2, mss, numpy, onnxruntime, PIL
        lines.append(f"numpy {numpy.__version__} · opencv {cv2.__version__} · onnxruntime {onnxruntime.__version__} · "
                     f"Pillow {PIL.__version__} · mss {mss.__version__}")
    except Exception as e:
        lines.append(f"Pakete: {e}")
    if IS_WIN:
        try:
            u = ctypes.windll.user32
            lines.append(f"Bildschirm {u.GetSystemMetrics(0)}×{u.GetSystemMetrics(1)}, virtuell "
                         f"{u.GetSystemMetrics(78)}×{u.GetSystemMetrics(79)} ab ({u.GetSystemMetrics(76)},{u.GetSystemMetrics(77)}), "
                         f"Monitore {u.GetSystemMetrics(80)}")
        except Exception:
            pass
    game = find_game_window()
    lines.append(f"Spiel: {game}")
    if game:
        lines.append(f"  {_win_info(game.hwnd)}")
    ov = app.overlay
    oh = ov.hwnd()
    lines.append(f"Overlay: {_win_info(oh)}")
    lines.append(f"  Art: {type(ov).__name__}  letzter Fehler: {getattr(ov, 'last_error', '') or '—'}")
    win = getattr(ov, "win", None)
    if win is not None:                         # the Qt overlay (fallback)
        try:
            g = win.geometry()
            lines.append(f"  qt: sichtbar={win.isVisible()} geometrie=({g.x()},{g.y()} {g.width()}×{g.height()}) "
                         f"dpr={win.devicePixelRatioF()}")
        except Exception as e:
            lines.append(f"  qt: {e}")
    lines.append(f"  shown={ov.shown} pos={ov._pos} hat_map={ov.has_map()} transparent={ov.transparent} "
                 f"über_spiel_gehoben={ov.raised_over_game}×")
    if game and oh:
        lines.append(f"Z-Reihenfolge: Overlay über Spiel = {is_above(oh, game.hwnd)}")
    own = {h for h in (oh, _own_hwnd(app)) if h}
    lines.append(f"Vordergrund: {window_kind(foreground_root(), own)}")     # 1.28: never another program's title
    if IS_WIN:
        from . import appid
        link = appid.start_menu_link()
        lines.append(f"Taskleiste: App-ID={appid.process_app_id() or '—'}  Startmenü-Verknüpfung="
                     f"{(appid.link_app_id(link) or 'ohne App-ID') if os.path.exists(link) else 'fehlt'}")
    lines.append(f"Status: map={app.current} quelle={app.source} sichtbar_gewünscht={app.user_visible} "
                 f"nach_match_aus={app.hidden_after_match} edit={ov.editing} zustand={getattr(app, '_vis_state', None)} "
                 f"letzte_position={getattr(app, '_last_place', None)}")
    lines.append(f"Umfang: {app.settings.get('scope')}, in Kraft={scope.minimal(app.settings)}")       # FSC-0081
    lines.append(f"Einstellungen overlay: {app.settings['overlay']}")
    lines.append(f"Einstellungen Erkennung: auto={app.settings.get('auto_detect')} "
                 f"nach_runde_aus={app.settings.get('hide_after_match')} menü_pause={app.settings.get('pause_in_menus')} "
                 f"sprachen={app.settings.get('languages')}")
    moved = sorted(app.settings.get("tab_order") or {})          # 1.8.70: dragged tabs (AutoPage.visible_keys)
    lines.append(f"Reiter umsortiert: {', '.join(moved) if moved else 'nein'}")
    w = getattr(app, "worker", None)
    if w is not None:
        lines.append(f"Rundenende-Erkennung: {w.watch_status}  (Menü pausiert={getattr(app, 'menu_paused', None)}, "
                     f"Überwachung={w.watch_gen}, Overlay-Rechteck={w.overlay_rect})")
        lines.append(f"Banner-Scans: {getattr(w, 'scan_rate', 0):.0f}/s")
        lines.append(f"Aufnahme: {getattr(w, 'capture_info', '?')}  (Fensteraufnahme erlaubt="
                     f"{app.settings.get('window_capture', True)})")
        q = getattr(w, "queue", None)
        lines.append(f"Lobby: letzter Blick {getattr(w, 'lobby_info', '?')} · Zustand "
                     f"{getattr(q, 'state', '?')}, Rolle {getattr(q, 'role', None)}, "
                     f"Crossplay aus={getattr(q, 'crossplay_off', None)} (Blicke mit/ohne Kreuz "
                     f"{getattr(q, 'cross_looks', None)}), letzte Lobby={getattr(q, 'found', None)}, "
                     f"Blicke ohne neues Lesen {getattr(getattr(w, 'lobby_steady', None), 'reused', 0)}")
        lines.append(f"Matchbeginn (Aufnahme ab Ladebildschirm): {w.match_start.describe()}"
                     if getattr(w, "match_start", None) is not None else "Matchbeginn: –")
        bp = getattr(app, "bloodpoints", None)               # 1.13: balance from the lobby, cap check
        lines.append(f"Blutpunkte: {bp.describe() if bp is not None else '–'} · letzter Blick "
                     f"{getattr(w, 'bp_info', '–')}")
        lines.append(f"Loadouts (Pausenmenü): gewünscht={getattr(w, 'loadouts_wanted', None)} · letzter Blick "
                     f"{getattr(w, 'loadout_info', '–')}")            # 1.57: no names – what was found, not read
        lines.append(f"  letzter Menü-Blick: {getattr(w, 'loadout_menu_info', '–')}")      # 1.57.11
        tally = getattr(w, "loadout_menu_tally", None) or {}     # 1.57.16: a later look hid why the others failed
        lines.append("  Menü-Blicke dieser Runde: " + (" · ".join(f"{k} {v}×" for k, v in tally.items()) or "–"))
        lines.append(f"  Zustand: {getattr(w, 'loadout_state', '–')}")
        lines.append(f"Score-Tracker (oben rechts): an={bool(getattr(app, 'settings', {}).get('score_track', True))} · "
                     f"{getattr(w, 'score_info', '–')}")                # 1.57.56: looks, time per look, counted
        lines.append(f"Survivor-Liste (Haken, Zustände): gewünscht={getattr(w, 'hook_wanted', None)} · "
                     f"{getattr(w, 'hook_info', '–')}")                 # 1.57.121: counters and states, no names
        lines.append(f"Runde: {getattr(app, '_hist', None)} · Lobby der App: "
                     f"{ {k: v for k, v in getattr(app, '_queue', {}).items() if k != 'since'} }")
        try:                                                  # 1.38.29: the corpus of decided banners
            from . import corpus
            rep = getattr(app, "_corpus_last", None)
            lines.append(f"Korpus: {corpus.count(app.data_dir)} Banner" + (
                f" · letzte Prüfung {rep.hits}/{rep.total} ({rep.broken} unlesbar, {rep.seconds:.1f} s)" if rep else
                " · noch nicht geprüft"))
        except Exception as e:
            lines.append(f"Korpus: {e}")
        seen = list(getattr(w, "banner_history", []))
        lines.append(f"Letzte Banner ({len(seen)}):" if seen else "Letzte Banner: keine")
        lines.extend("  " + h for h in seen)
        try:                                                  # the decisions stored with the rounds
            from . import history
            lines.extend(detection_health(history.load(os.path.join(app.data_dir, history.FILE))))
        except Exception as e:
            lines.append(f"Erkennung je Runde: {e}")
        miss = list(getattr(w, "role_misses", []))           # 1.11.1
        lines.append(f"Rolle nicht gelesen (Ergebnisbildschirm, debug/result, {len(miss)}):" if miss
                     else "Rolle nicht gelesen: nie seit Start")
        lines.extend("  " + m for m in miss)
        hist = list(getattr(w, "end_history", []))
        lines.append(f"Letzte Prüfungen ({len(hist)}):" if hist else "Letzte Prüfungen: keine")
        lines.extend("  " + h for h in hist[-40:])
    rec = getattr(app, "recorder", None)                 # 1.8.31: the REC dot shows only while this records
    if rec is not None:
        from .obsrec import by_itself
    if rec is not None and by_itself(rec):
        lines.append(f"Eigene Aufnahme: an={bool(app.settings.get('rec_on', False))} {rec.state()} "
                     f"wartende_Einträge={getattr(rec, 'waiting', 0)}")
    elif rec is not None:
        lines.append(f"OBS-Aufnahme: an={bool(app.settings.get('rec_on', False))} nimmt_auf={rec.recording} "
                     f"REC-Punkt={getattr(getattr(app, 'overlay', None), '_rec', None)} "
                     f"Status={getattr(rec, 'status', '') or '–'} wartende_Einträge={getattr(rec, 'waiting', 0)} "
                     f"Overlay-Bild={bool(app.settings.get('rec_overlay', False))}/"
                     f"{getattr(getattr(app, '_overlay_writer', None), 'writes', 0)}")
        if getattr(rec, "picture", ""):                    # FSC-0112
            lines.append(f"Bildquelle in OBS: {rec.picture}")
    sp = getattr(app, "spotify", None)
    if sp is not None:
        lines.append(sp.diag_line() + f" (Position={app.settings['overlay'].get('media_next_pos')}, "
                     f"ID gesetzt={bool(app.settings.get('spotify_client_id'))}, "
                     f"{spotify_match(app)})")
    yt = getattr(app, "youtube", None)
    if yt is not None:
        lines.append(yt.diag_line() + f" (ID gesetzt={bool(app.settings.get('youtube_client_id'))}, "
                     f"Sichtbarkeit={app.settings.get('youtube_privacy')})")
    clock = getattr(app, "start_clock", None)             # 1.35: how long the start took, in phases
    if clock is not None:
        lines.append(clock.diag())
    if hasattr(app, "_claude_diag"):                      # 1.26: counts only – never the key or a question
        lines.append(app._claude_diag())
    mon = getattr(app, "sysmon", None)
    if mon is not None:
        lines.append(mon.diag_line() + f" (Anzeige={app.settings.get('sysinfo')}, Rechteck="
                     f"{getattr(getattr(app, 'worker', None), 'hud_rect', None)})")
    own = getattr(app, "selfload", None)                 # 1.11.3: what the program itself costs
    if own is not None:
        lines.append(own.diag_line())
    back = getattr(app, "note_fallback", None)           # 1.57.214: own window although the game was closed
    lines.append("Meldung im eigenen Fenster ohne Spiel: " + (
        f"zuletzt {time.strftime('%d.%m. %H:%M:%S', time.localtime(back[0]))}, {back[1]}" if back else "keine")
        + f" · wartend: {len(getattr(app, '_notes', ()))}")
    med = getattr(app, "media", None)
    if med is not None:
        lines.append(med.diag_line() + f" (Anzeige={app.settings['overlay'].get('show_media')})")
    try:
        lines.extend(app._official_diag())
    except Exception as e:
        lines.append(f"Offizielle Daten: {e}")
    tt = getattr(app, "_ticktimes", None)                 # 1.8.31: where the overlay's tick spends its time
    if tt is not None:
        lines.append(tt.line())
        lines.append(tt.worst_line())
    wk = getattr(app, "worker", None)                    # 1.38.22: the detection's looks and its thread's CPU
    if getattr(wk, "times", None) is not None:
        lines.append(wk.times.line())
        lines.append(wk.grabs.line())
        lines.append(wk.cpu.line())
    errs = getattr(app, "_errors_seen", set())
    counts = getattr(app, "_error_counts", {}) or {}                 # 1.38.9: how often each kind came
    lines.append("Fehler seit Start: " + (", ".join(f"{k} {counts.get(k, 1)}×" for k in sorted(errs)) if errs
                                          else "keine"))
    data = getattr(app, "data_dir", None) or getattr(app, "root_dir", None)    # 1.30.1: crash files live there
    if data:
        lines.extend(crash_lines(data))
        lines.extend(previous_log_lines(data))                  # 1.57.60: what went wrong before the last start
    root = getattr(app, "root", None)
    lines.extend(lag_lines(getattr(root, "slow", ()), getattr(root, "worst", ())))
    # V-001 (code review): the home folder as "~" in the whole text – status lines, exception texts and paths of
    # every part, not only the crash lines (the text goes to the clipboard and diagnose.txt, unfiltered by logging)
    return home_masked("\n".join(lines))


CRASH_FILE = "fogscout-crash.txt"            # 1.8.66: faulthandler of the running program (empty = no crash)
CRASH_LAST = "fogscout-crash-last.txt"       # what the run before this one left there: it crashed hard
CRASH_LINES = 30


def keep_crash(root: str):
    """At start: a non-empty crash file is the last run's hard crash – kept as CRASH_LAST (the previous one goes)."""
    path = os.path.join(root, CRASH_FILE)
    try:
        if os.path.getsize(path) > 0:
            os.replace(path, os.path.join(root, CRASH_LAST))
    except OSError:
        pass


# 1.36: exception codes faulthandler writes on Windows although nothing crashed – a C++ exception a library catches
# itself (MSVC 0xE06D7363), a thread naming (0x406D1388), debug output (0x40010006, 0x4001000A)
HARMLESS_CODES = ("0xe06d7363", "0x406d1388", "0x40010006", "0x4001000a")


def real_crash(text: str) -> bool:
    """1.36: does a crash file show a real crash? "Fatal Python error", "Segmentation fault" (Linux) or a Windows
    exception other than HARMLESS_CODES – a file with only those is a run Windows ended (shutdown), not a crash."""
    for line in str(text or "").splitlines():
        low = line.strip().lower()
        if low.startswith(("fatal python error", "segmentation fault", "bus error", "illegal instruction")):
            return True
        if low.startswith("windows fatal exception:"):
            if not any(code in low for code in HARMLESS_CODES):
                return True
    return False


def last_crash(root: str):
    """1.36: (time, True) of the kept last crash when it was a real one, else None – for the start's hint."""
    path = os.path.join(root, CRASH_LAST)
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read(200_000)
        return (os.path.getmtime(path), True) if real_crash(text) else None
    except OSError:
        return None


def crash_lines(root: str) -> list:
    """1.8.66 (user: "das Programm crasht ab und zu, wenn ich Videos öffne" – a hard crash left nothing in the log):
    the start of the last hard crash's thread stacks, written by faulthandler."""
    path = os.path.join(root, CRASH_LAST)
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = _text(fh.read()).splitlines()       # 1.38.57: the stack's paths hold the account name
        when = time.strftime("%d.%m.%y %H:%M", time.localtime(os.path.getmtime(path)))
    except OSError:
        return ["Letzter harter Absturz: keiner aufgezeichnet"]
    if not text:
        return ["Letzter harter Absturz: keiner aufgezeichnet"]
    more = [f"  … {len(text) - CRASH_LINES} Zeilen mehr in {CRASH_LAST}"] if len(text) > CRASH_LINES else []
    return ([f"Letzter harter Absturz ({when}, {CRASH_LAST}):"]
            + ["  " + t for t in text[:CRASH_LINES]] + more)


PREVIOUS_LOG = "fogscout.log.1"
PREVIOUS_LINES = 12
LOG_TROUBLE = re.compile(r"\S+ \S+ (WARNING|ERROR|CRITICAL) ")      # the level at its place (__main__._setup_logging)


def previous_log_lines(root: str) -> list:
    """1.57.60: the last warnings and errors of the session before (fogscout.log.1, kept since the log is no longer
    overwritten) – a problem that ended with a restart still shows here. Masked like the rest (home folder)."""
    try:
        with open(os.path.join(root, PREVIOUS_LOG), encoding="utf-8", errors="replace") as fh:
            bad = [ln.rstrip() for ln in home_masked(fh.read()).split("\n") if LOG_TROUBLE.match(ln)]
    except OSError:
        return ["Vorige Sitzung: kein Log"]
    if not bad:
        return ["Vorige Sitzung: keine Warnungen oder Fehler im Log"]
    return ([f"Vorige Sitzung ({PREVIOUS_LOG}), letzte {min(len(bad), PREVIOUS_LINES)} von {len(bad)} Warnungen/Fehlern:"]
            + ["  " + ln for ln in bad[-PREVIOUS_LINES:]])


def _lag_line(t, what, took, late) -> str:
    return (f"  {time.strftime('%H:%M:%S', time.localtime(t))}  {what}  {took:.0f} ms"
            + (f" / {late:.0f} ms" if late >= 1 else ""))


def lag_lines(slow, worst=()) -> list:
    """Fenster-Hänger: Timer/Ereignisse ≥ 30 ms oder ≥ 60 ms zu spät (mainloop.MainLoop.note), neueste zuerst;
    seit 1.8.69 dazu die längsten seit dem Start (im Match verdrängen die Takte mit 30–48 ms sonst alles Ältere)."""
    slow = list(slow)
    if not slow:
        return ["Fenster-Hänger (≥ 30 ms): keine"]
    out = [f"Fenster-Hänger (≥ 30 ms, letzte {len(slow)}; dauerte / zu spät):"]
    out += [_lag_line(*e) for e in reversed(slow)]
    worst = list(worst)
    if worst:
        out.append(f"Längste Fenster-Hänger seit dem Start ({len(worst)}; dauerte / zu spät):")
        out += [_lag_line(*e) for e in worst]
    return out
