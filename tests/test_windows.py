"""Windows only (CI job on windows-latest): the Win32 code paths that Linux never runs.

No game is needed: native overlay, notification window, window/cursor queries, hotkey registration and
the window-capture package are exercised on the runner's own desktop.
"""
import importlib
import os
import pkgutil
import sys
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows only")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_every_module_imports():
    import fogscout
    names = [m.name for m in pkgutil.iter_modules(fogscout.__path__)]
    assert "overlay_win32" in names and "toast" in names
    for name in names:
        if name == "__main__":
            continue
        importlib.import_module(f"fogscout.{name}")


@pytest.fixture(scope="module")
def root():
    """The program's main loop (Qt) – what the overlays and the notification window get as ``root``."""
    from fogscout import qt_window
    from fogscout.mainloop import MainLoop
    return MainLoop(qt_window.application())


def pump(ms=100):
    """Let Qt's loop run a moment (window messages, timers)."""
    import time
    from PySide6.QtWidgets import QApplication
    end = time.monotonic() + ms / 1000
    while time.monotonic() < end:
        QApplication.processEvents()
        time.sleep(0.01)


def _window(x, y, w, h):
    """A plain top-level window at this place: (widget, hwnd)."""
    from PySide6.QtWidgets import QWidget
    win = QWidget()
    win.setWindowTitle("test")
    win.setGeometry(x, y, w, h)
    win.show()
    pump()
    return win, int(win.winId())


def test_native_overlay_renders_and_shows(root):
    from fogscout.overlay_win32 import Win32Overlay, make_overlay
    ov = make_overlay(root, prefer_native=True)
    assert isinstance(ov, Win32Overlay), getattr(ov, "last_error", "")
    ov.set_map(os.path.join(ROOT, "maps", "McMillan", "Coal Tower.webp"), "Coal Tower", 90)
    ov.set_timer("01:23")
    ov.set_server("Frankfurt", 24)
    w, h = ov.render(400)
    assert w > 0 and h > 400                                  # map + info block below it
    ov.show_at(20, 20)
    pump()
    assert ov.is_visible()
    ov.hide()
    pump()
    assert not ov.is_visible()
    ov.destroy()


def test_a_locked_map_stays_click_through_while_moving(root):
    """1.46: the overlay editor's lock – the map's window keeps WS_EX_TRANSPARENT in moving mode while locked."""
    from fogscout import overlay_win32 as ow
    ov = ow.make_overlay(root, prefer_native=True)
    assert isinstance(ov, ow.Win32Overlay), getattr(ov, "last_error", "")
    ex = lambda: ow._GetLong(ov._hwnd, ow.GWL_EXSTYLE)          # noqa: E731
    ov.set_editing(True)
    assert not ex() & ow.WS_EX_TRANSPARENT and ov.grabbable()
    ov.set_locked(True)
    assert ex() & ow.WS_EX_TRANSPARENT and ov.editing and not ov.grabbable()
    ov.set_locked(False)
    assert not ex() & ow.WS_EX_TRANSPARENT
    ov.set_editing(False)
    assert ex() & ow.WS_EX_TRANSPARENT
    ov.destroy()


def test_notification_window_never_takes_the_focus(root):
    import ctypes
    from fogscout.overlay import GWL_EXSTYLE, WS_EX_NOACTIVATE, _GetLong
    from fogscout.toast import Toast
    t = Toast(root)
    t.show("Lobby gefunden", "nach 04:12 – READY drücken.", seconds=5)
    pump()
    h = int(t.win.winId())
    assert _GetLong(h, GWL_EXSTYLE) & WS_EX_NOACTIVATE
    assert ctypes.windll.user32.GetForegroundWindow() != h
    t.close()
    assert not t.shown


def test_window_and_cursor_queries():
    from fogscout import capture
    assert capture.find_game_window() is None                # no DBD on the runner
    cur = capture.cursor_state()
    assert cur is None or len(cur) == 3
    capture.foreground_root()                                  # must not raise


def test_window_geometry_of_a_real_window(root):
    from fogscout import capture
    w, hwnd = _window(50, 60, 640, 400)
    r = w.devicePixelRatioF()
    client, outer, window, monitor = capture.window_geometry(hwnd)
    w.close()
    assert client and outer and window and monitor
    assert client[2] >= 600 * r and client[3] >= 380 * r
    # title bar: client starts below the outer top, outer lies inside GetWindowRect
    assert outer[1] < client[1] and window[0] <= outer[0] and outer[2] <= window[2]
    assert monitor[2] > 0 and monitor[3] > 0


def test_windows_above_see_what_covers_a_window(root):
    from fogscout import capture
    from fogscout.overlay_win32 import Win32Overlay, make_overlay
    low, lo = _window(80, 80, 400, 300)
    high, hi = _window(150, 150, 200, 150)
    high.raise_()
    pump()
    hi_rect = capture.window_geometry(hi)[1]
    above = capture.windows_above(lo)
    assert hi_rect in above and capture.overlaps(capture.window_geometry(lo)[0], above)
    assert capture.window_geometry(lo)[1] not in capture.windows_above(hi)     # below, not above
    ov = make_overlay(root, prefer_native=True)
    assert isinstance(ov, Win32Overlay), getattr(ov, "last_error", "")
    ov.set_map(os.path.join(ROOT, "maps", "McMillan", "Coal Tower.webp"))
    ov.render(200)
    ov.show_at(100, 100)
    pump()
    assert ov.shown and capture.window_geometry(ov._hwnd)[1] not in capture.windows_above(lo)  # click-through
    ov.destroy()
    high.hide()
    pump()
    assert hi_rect not in capture.windows_above(lo)                            # hidden windows hide nothing
    high.close()
    low.close()


def test_hotkeys_register_and_stop():
    import time
    from fogscout.config import DEFAULTS
    from fogscout.hotkeys import HotkeyThread
    t = HotkeyThread(DEFAULTS["hotkeys"], lambda name: None)
    t.start()
    time.sleep(1.0)
    t.stop()
    t.join(timeout=3)
    assert not t.is_alive()


def test_own_taskbar_identity():
    from fogscout import appid
    assert appid.set_process_app_id()
    assert appid.process_app_id() == appid.APP_ID


def test_shortcut_app_id_is_written_and_read_back(tmp_path):
    from fogscout import appid
    from fogscout.autostart import powershell
    lnk = str(tmp_path / "Fog Scout.lnk")
    ok, out = powershell(f"$s = (New-Object -ComObject WScript.Shell).CreateShortcut('{lnk}')\n"
                         "$s.TargetPath = \"$env:SystemRoot\\System32\\schtasks.exe\"\n$s.Save()")
    assert ok and os.path.exists(lnk), out
    assert appid.link_app_id(lnk) is None
    assert appid.set_link_app_id(lnk)
    assert appid.link_app_id(lnk) == appid.APP_ID


def _locked_mutex(name):
    """A named mutex nobody may open – what a copy running as administrator owns, seen from a normal one."""
    import ctypes
    from ctypes import wintypes
    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    conv = adv.ConvertStringSecurityDescriptorToSecurityDescriptorW
    conv.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p]
    conv.restype = wintypes.BOOL
    sd = ctypes.c_void_p()
    assert conv("D:(D;;GA;;;WD)", 1, ctypes.byref(sd), None), ctypes.get_last_error()     # deny everyone

    class SA(ctypes.Structure):
        _fields_ = [("nLength", wintypes.DWORD), ("lpSecurityDescriptor", ctypes.c_void_p),
                    ("bInheritHandle", wintypes.BOOL)]
    sa = SA(ctypes.sizeof(SA), sd, False)
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    k32.CreateMutexW.restype = wintypes.HANDLE
    h = k32.CreateMutexW(ctypes.byref(sa), False, name)
    assert h, ctypes.get_last_error()
    return h


def test_single_instance_also_against_a_copy_with_more_rights():
    import ctypes
    from fogscout.__main__ import _claim_mutex
    from fogscout.restart import _program_running
    free = f"Local\\FogScout.Test.{os.getpid()}.free"
    assert not _program_running(free)
    assert _claim_mutex(free)                                  # first copy
    assert _program_running(free)
    assert not _claim_mutex(free, elevated=False)              # second copy: ERROR_ALREADY_EXISTS
    locked = f"Local\\FogScout.Test.{os.getpid()}.locked"
    h = _locked_mutex(locked)
    try:
        assert not _claim_mutex(locked, elevated=False)        # ERROR_ACCESS_DENIED is another copy, too
        assert _program_running(locked)                        # restart helper: wait, no second copy
    finally:
        ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(h))


def test_a_copy_with_admin_rights_yields_only_to_a_mutex_an_administrator_owns():
    """1.57.151 (red-team round RT-03, reproduced): any program of the user created the name first and the program
    started as administrator never ran. The owner tells them apart: what a process with administrator rights
    creates belongs to the Administrators group, and a normal program cannot make itself that owner."""
    import ctypes
    from fogscout import __main__ as m

    def elevated():                # the real answer: conftest makes launch.elevated() a plain user for every test
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    for error in (m.ERROR_ALREADY_EXISTS, m.ERROR_ACCESS_DENIED):
        assert m.another_copy(error, elevated=False, admin_held=False)        # a normal copy: as before
        assert m.another_copy(error, elevated=True, admin_held=True)          # two copies with admin rights
        assert not m.another_copy(error, elevated=True, admin_held=False)     # the name was only taken
    assert not m.another_copy(0, elevated=True, admin_held=False)
    name = f"Local\\FogScout.Test.{os.getpid()}.owner"
    assert m._claim_mutex(name)
    assert m._admin_owned(m._mutex) == elevated()      # this process made it: an administrator's only when elevated
    assert not m._admin_owned(None)
    m._mutex_foreign = False
    assert m._claim_mutex(name, elevated=True) != elevated()       # held by a normal program: passed over
    assert m._mutex_foreign != elevated()
    m._mutex_foreign = False


def test_window_capture_package_is_the_checked_version():
    from importlib.metadata import version
    assert version("windows-capture") == "2.0.1"             # CLAUDE.md: re-audit before changing it
    importlib.import_module("windows_capture")


def test_native_overlay_stacks_the_floors(root):
    from fogscout.overlay_win32 import Win32Overlay, make_overlay
    ov = make_overlay(root, prefer_native=True)
    assert isinstance(ov, Win32Overlay), getattr(ov, "last_error", "")
    ov.set_map(os.path.join(ROOT, "maps", "Other", "Midwich.gif"), "Midwich")
    assert ov.floors() == [0, 3]
    assert ov.stacked() == 2
    w, h = ov.map_size()
    assert 1.9 < h / w < 2.2                                  # both floors, one below the other
    ov.set_timer("1:23")
    both = ov.render(600)
    assert both[0] < 330 and not ov._anim_job                 # one still picture
    ov.set_floor(3)
    assert ov.stacked() == 1 and ov.map_size()[0] == ov.map_size()[1]
    one = ov.render(both[0])                                  # square floor, as high as the stack is wide
    assert not ov._anim_job and abs(one[0] - both[0]) <= 1    # one floor as wide as each stacked one
    assert abs((both[1] - 600) - (one[1] - both[0])) <= 2     # timer below: same size either way
    ov.set_floor(None)
    assert ov.stacked() == 2
    ov.destroy()


def test_single_key_hotkeys_only_while_dbd_is_in_front():
    import ctypes
    import time
    from fogscout.hotkeys import VK, HotkeyThread
    user32 = ctypes.windll.user32

    def free(vk):                      # can another program still take the key?
        if user32.RegisterHotKey(None, 0x7ABC, 0, vk):
            user32.UnregisterHotKey(None, 0x7ABC)
            return True
        return False

    vk = VK["f9"]
    assert free(vk), "F9 is taken by another program on this machine"
    t = HotkeyThread({"next_floor": "f9"}, lambda name: None)
    t.start()
    assert t.ready.wait(3)
    assert free(vk)                                           # DBD not in front: the key stays free
    t.set_game_active(True)
    time.sleep(0.3)
    assert not free(vk)                                       # DBD in front: ours
    t.set_game_active(False)
    time.sleep(0.3)
    assert free(vk)
    t.stop()
    t.join(timeout=3)
    assert not t.is_alive()


def test_a_dragged_window_keeps_its_place_until_the_drop_and_a_right_click_resets(root):
    """1.44.1 (user: elements jump while dragging): during Windows' move loop new pictures change only the pixels,
    never the place; a right click in edit mode asks for the usual place."""
    from fogscout import overlay_win32 as ow
    hud = ow.HudWindow()
    rows = [[("CPU ", (210, 214, 224, 255)), ("62°C", (134, 239, 172, 255))]]
    hud.render(rows, 1440)
    hud.show_at(40, 40)
    pump()
    hud.set_editing(True)
    hud.render(rows, 1440)
    hud.show_at(40, 40)
    assert not hud.dragging
    hud._wndproc(hud.hwnd(), ow.WM_ENTERSIZEMOVE, 0, 0)
    assert hud.dragging
    hud.render([[("CPU ", (210, 214, 224, 255)), ("63°C", (134, 239, 172, 255))]], 1440)   # a new value
    hud.show_at(400, 400)                                     # a tick wants the old/computed place
    pump()
    rc = ow.wintypes.RECT()
    ow._u.GetWindowRect(hud.hwnd(), ow.ctypes.byref(rc))
    assert (rc.left, rc.top) == (40, 40)                      # the window stayed where the mouse holds it
    moved, reset = [], []
    hud.on_moved, hud.on_reset = (lambda x, y: moved.append((x, y))), (lambda: reset.append(1))
    hud._wndproc(hud.hwnd(), ow.WM_EXITSIZEMOVE, 0, 0)
    assert moved == [(40, 40)] and not hud.dragging
    assert hud._wndproc(hud.hwnd(), ow.WM_NCRBUTTONUP, 0, 0) == 0 and reset == [1]
    menus = []                                                # 1.46.2: with a menu the right click opens it
    hud.on_menu = lambda: menus.append(1)
    assert hud._wndproc(hud.hwnd(), ow.WM_NCRBUTTONUP, 0, 0) == 0 and menus == [1] and reset == [1]
    hud.set_editing(False)
    hud._wndproc(hud.hwnd(), ow.WM_NCRBUTTONUP, 0, 0)
    assert reset == [1] and menus == [1]                      # only in edit mode
    hud.destroy()


def test_a_dragged_window_snaps_and_takes_arrow_keys_and_ctrl_z_in_edit_mode(root):
    """1.45.1: WM_MOVING lets the App move the proposed rectangle onto a line; arrow keys move by 1 px (held: more)
    like a drop; Ctrl+Z (WM_CHAR 26) asks for undo – only in edit mode, nothing sent anywhere."""
    from fogscout import overlay_win32 as ow
    hud = ow.HudWindow()
    hud.render([[("CPU ", (210, 214, 224, 255))]], 1440)
    hud.show_at(40, 40)
    pump()
    moved, undo = [], []
    hud.on_snap = lambda x, y, w, h: (x - 3, y) if x == 103 else None
    hud.on_moved, hud.on_undo = (lambda x, y: moved.append((x, y))), (lambda: undo.append(1))
    rc = ow.wintypes.RECT(103, 50, 203, 90)
    hud._wndproc(hud.hwnd(), ow.WM_MOVING, 0, ow.ctypes.addressof(rc))
    assert (rc.left, rc.top, rc.right, rc.bottom) == (103, 50, 203, 90)        # not in edit mode: untouched
    hud.set_editing(True)
    assert hud._wndproc(hud.hwnd(), ow.WM_MOVING, 0, ow.ctypes.addressof(rc)) == 1
    assert (rc.left, rc.top, rc.right, rc.bottom) == (100, 50, 200, 90)        # snapped, same size
    rc2 = ow.wintypes.RECT(300, 50, 400, 90)
    hud._wndproc(hud.hwnd(), ow.WM_MOVING, 0, ow.ctypes.addressof(rc2))
    assert rc2.left == 300                                                     # no line: free
    assert hud._wndproc(hud.hwnd(), ow.WM_KEYDOWN, 0x27, 1) == 0               # → once
    hud._wndproc(hud.hwnd(), ow.WM_KEYDOWN, 0x28, 1 | (1 << 30))               # ↓ held (auto-repeat)
    assert moved == [(41, 40), (40, 40 + ow.NUDGE_HELD)]
    assert hud._wndproc(hud.hwnd(), ow.WM_CHAR, 26, 1) == 0 and undo == [1]
    hud.set_editing(False)
    hud._wndproc(hud.hwnd(), ow.WM_KEYDOWN, 0x25, 1)
    hud._wndproc(hud.hwnd(), ow.WM_CHAR, 26, 1)
    assert len(moved) == 2 and undo == [1]                                     # only in edit mode
    hud.destroy()


def test_system_values_window_can_be_dragged_in_edit_mode(root):
    from fogscout import overlay_win32 as ow
    hud = ow.HudWindow()
    rows = [[("CPU ", (210, 214, 224, 255)), ("62°C", (134, 239, 172, 255))]]
    w, h = hud.render(rows, 1440)
    hud.show_at(30, 30)
    pump()
    ex = ow._GetLong(hud.hwnd(), ow.GWL_EXSTYLE)
    assert ex & ow.WS_EX_TRANSPARENT                          # click-through while playing
    hud.set_editing(True)
    w2, h2 = hud.render(rows, 1440)
    ex = ow._GetLong(hud.hwnd(), ow.GWL_EXSTYLE)
    assert not ex & ow.WS_EX_TRANSPARENT and (w2, h2) == (w, h)   # draggable, same size (border drawn inside)
    moved = []
    hud.on_moved = lambda x, y: moved.append((x, y))
    hud._wndproc(hud.hwnd(), ow.WM_EXITSIZEMOVE, 0, 0)
    assert moved == [(30, 30)]
    hud.set_editing(False)
    # 1.2.13: the music card keeps its body (cover + text) while the song plays, a new second draws only the strip
    from PIL import Image
    cover = Image.new("RGBA", (160, 160), (200, 30, 60, 255))
    song = [[("Blinding Lights", (255, 255, 255, 255))], [("The Weeknd", (150, 156, 170, 255))]]
    # (1.8.37: the body cache is ``_bodies`` since 1.8.1 – this test still read the old ``_body_key``)
    size1 = hud.render(song, 1440, cover, "big", (70, 176), ("accent",))
    bodies = dict(hud._bodies)
    size2 = hud.render(song, 1440, cover, "big", (71, 176), ("accent",))
    assert len(bodies) == 1 and size1 == size2
    assert hud._bodies.keys() == bodies.keys() and all(hud._bodies[k] is v for k, v in bodies.items())
    hud.render(song, 1440, cover, "compact", (71, 176), ("accent",))
    assert set(hud._bodies) - set(bodies)                      # another style: a new body
    hud.destroy()


def test_window_gets_real_clicks_while_the_timers_run(root):
    """Qt's loop is the program's main loop: real Win32 clicks reach the window, the slot only hands the action
    over (post), and the timers (MainLoop.after) keep running."""
    import ctypes
    from PySide6.QtCore import QPoint
    from fogscout import qt_window
    posted = []
    win = qt_window.MainWindow(lambda a, arg=None: posted.append(a))
    win.apply_theme(True, 1.0)
    win.show()
    btn = win.overview.buttons["scan"]
    btn.setText("Scannen")
    ticks = []
    user32 = ctypes.windll.user32
    user32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]

    def tick(n=0):
        ticks.append(n)
        if n == 10:                                  # a real click, delivered by the message loop
            p = btn.mapTo(win, QPoint(btn.width() // 2, btn.height() // 2))
            r = win.devicePixelRatioF()
            lparam = (round(p.y() * r) << 16) | round(p.x() * r)
            user32.PostMessageW(win.hwnd(), 0x0201, 1, lparam)       # WM_LBUTTONDOWN, MK_LBUTTON
            user32.PostMessageW(win.hwnd(), 0x0202, 0, lparam)       # WM_LBUTTONUP
        if n < 40:
            root.after(25, lambda: tick(n + 1))
        else:
            root.quit()
    root.after(25, tick)
    root.after(15000, root.quit)                     # watchdog: a broken tick fails the test instead of hanging
    root.mainloop()
    assert len(ticks) == 41 and posted == ["scan"]
    win.allow_close = True
    win.close()
    import shiboken6
    shiboken6.delete(win)                            # no Qt window may live on until the interpreter shuts down


def test_media_controls_are_read_without_error():
    """1.64 "Läuft gerade": the checked pywinrt version reads the Windows media controls (the runner plays
    nothing: no title, but no error either)."""
    from importlib.metadata import version
    from fogscout import media
    assert version("winrt-Windows.Media.Control") == version("winrt-runtime") == "3.2.1"
    assert version("winrt-Windows.Storage.Streams") == "3.2.1"
    from winrt.windows.storage.streams import Buffer, InputStreamOptions     # the cover is read with these
    assert bytes(memoryview(Buffer(4))) is not None and InputStreamOptions.READ_AHEAD
    import time
    w = media.MediaWatcher()
    w.active = w.want_cover = True
    w.start()                                 # the real way: its own thread with its own COM apartment
    try:
        deadline = time.time() + 15
        while w.now.t == 0 and not w.error and time.time() < deadline:
            time.sleep(0.2)
    finally:
        w.stop()
    assert w.error == "" and w.now.t > 0, w.error
    assert "Fehler" not in w.diag_line()



def test_a_second_start_asks_the_running_copy_for_its_window():
    """1.65.1 (user: "es läuft bereits", but no window): the running copy answers a second start's request;
    one that does not answer (hung) is reported as such."""
    from fogscout import restart
    name = f"Local\\FogScout.Test.{os.getpid()}.show"
    assert not restart.ask_running_copy_to_show(name, wait=0.2)          # no running copy at all
    h = restart.show_event_create(name)
    assert h and not restart.show_requested(h)
    import threading
    answered = []

    def running_copy():                                                     # its 250-ms timer
        for _i in range(40):
            if restart.show_requested(h):
                answered.append(1)
                return
            time.sleep(0.05)
    t = threading.Thread(target=running_copy)
    t.start()
    assert restart.ask_running_copy_to_show(name, wait=3.0)
    t.join()
    assert answered == [1]
    assert not restart.ask_running_copy_to_show(name, wait=0.3)          # nobody takes it: "does not answer"
    assert not restart.show_requested(h)                                  # and it was taken back


# ------------------------------------------------------------------ 1.8.45: program folder with "&" and "%"
ODD_FOLDER = "Spiele & Tools 'x' 100%"


def _read_when_there(path, wait=30.0):
    end = time.time() + wait
    while time.time() < end:
        try:
            text = path.read_text().strip()
        except OSError:
            text = ""
        if text:
            return text
        time.sleep(0.2)
    return None


def _cmd():
    return os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "cmd.exe")


def test_task_and_restart_start_bat_in_a_folder_with_and_and_percent(tmp_path):
    """The command lines of the scheduled task and of "Aktualisieren und neu starten", run by the real cmd in a
    folder whose name holds "&", "'" and "%" – before 1.8.45 the folder was on the command line and cmd split
    it at "&"."""
    import re
    import subprocess
    from fogscout import autostart, restart
    folder = tmp_path / ODD_FOLDER
    folder.mkdir()
    (folder / "start.bat").write_text('@echo off\r\necho run %*> "%~dp0started.txt"\r\n')
    marker = folder / "started.txt"
    subprocess.run(f'"{_cmd()}" {autostart.bat_args(tray=True)}', cwd=folder, timeout=60)      # the Startup shortcut
    assert _read_when_there(marker) == "run tray"
    marker.unlink()
    arg = re.search(r"-Argument '([^']*)'", autostart.task_script(str(folder), autostart.TASK)).group(1)
    subprocess.run(f'"{_cmd()}" {arg}', cwd=folder, timeout=60)      # as the task runs it: cmd.exe + argument
    assert _read_when_there(marker) == "run"
    marker.unlink()
    subprocess.run(restart.start_command(), cwd=folder, timeout=60)
    assert _read_when_there(marker) == "run"


def test_start_bat_restarts_itself_in_a_folder_with_and_and_percent(tmp_path):
    """start.bat's restart after an update (same line, see CLAUDE.md) – the very fragment of start.bat, in a
    folder with "&", "'" and "%"."""
    import re
    import subprocess
    with open(os.path.join(ROOT, "start.bat"), encoding="ascii") as fh:
        text = fh.read()
    again = re.search(r'cmd /d /c "[^&]*" %MODE%"', next(t for t in text.splitlines() if "DBDMS_UPDATED=1" in t)).group(0)
    mode = "\r\n".join(t for t in text.splitlines() if 'set "MODE=' in t)            # FSC-0038: the words it passes on
    folder = tmp_path / ODD_FOLDER
    folder.mkdir()
    (folder / "t.bat").write_text(
        '@echo off\r\nsetlocal\r\ncd /d "%~dp0"\r\n'
        'if defined DBDMS_AGAIN (echo again %*> "%~dp0again.txt"& exit /b 0)\r\n'
        f'{mode}\r\nset "DBDMS_AGAIN=1" & {again} & exit /b\r\n')
    env = {k: v for k, v in os.environ.items() if k != "DBDMS_AGAIN"}
    subprocess.run([_cmd(), "/c", r".\t.bat", "tray"], cwd=folder, env=env, timeout=60)
    assert _read_when_there(folder / "again.txt", wait=5) == "again tray"


def test_the_window_list_and_the_obs_lookup_work_on_windows():
    """1.8.47: before starting OBS the program looks for an open OBS window (EnumWindows, no process opened) and
    for obs64.exe (registry, Program Files) – both must run on a real Windows, with or without OBS installed."""
    from fogscout import capture, obsrec
    wins = capture.top_windows()
    assert wins and all(isinstance(t, str) and isinstance(c, str) for t, c in wins)
    assert isinstance(obsrec.obs_window_open(wins), bool)
    exe = obsrec.obs_exe()
    assert exe is None or (os.path.isabs(exe) and exe.endswith(obsrec.OBS_EXE))


def test_the_window_carries_relaunch_icon_name_and_command(root):
    """1.9.1 (user's screenshot: the Python icon on the taskbar after the rename): the main window tells the
    taskbar its icon, name and pin command itself, before any Start menu shortcut exists."""
    from fogscout import appid, autostart
    win, hwnd = _window(40, 40, 300, 200)
    try:
        assert appid.window_relaunch(hwnd) == (None, None, None)
        assert appid.set_window_relaunch(hwnd, autostart.relaunch_command(), r"C:\x\fogscout-2.ico", "Fog Scout")
        cmd, ico, name = appid.window_relaunch(hwnd)
        assert cmd == autostart.relaunch_command() and "start.bat" in cmd and ico == r"C:\x\fogscout-2.ico,0" and name == "Fog Scout"
    finally:
        win.close()
        pump()


def test_deleting_never_goes_through_a_junction_and_waits_for_an_open_file(tmp_path, dir_link):
    """1.33.5 (review S2): the recordings clean-up runs elevated – a junction "x" → another folder inside the
    recordings folder (no admin needed to make one) must not let an index line "x/<file>" delete outside it."""
    from fogscout import fsops
    rec, other = tmp_path / "rec", tmp_path / "other"
    rec.mkdir()
    other.mkdir()
    victim = other / "kernel.dll"
    victim.write_bytes(b"x")
    dir_link(other, rec / "x")
    with pytest.raises(fsops.NotInside):
        fsops.delete_inside(str(rec), str(rec / "x" / "kernel.dll"))
    assert victim.exists()
    mine = rec / "a.mp4"
    mine.write_bytes(b"x")
    held = open(mine, "rb")                     # a player: Python opens without FILE_SHARE_DELETE
    try:
        with pytest.raises(PermissionError):
            fsops.delete_inside(str(rec), str(mine))
    finally:
        held.close()
    fsops.delete_inside(str(rec), str(mine))
    assert not mine.exists()


def test_a_result_file_with_a_second_hard_link_is_not_written(tmp_path):
    """1.33.5 (review S6): the elevated helpers write their result only into a plain file with one name."""
    from fogscout import fsops, hostsedit
    victim = tmp_path / "hosts"
    victim.write_text("keep", encoding="utf-8")
    os.link(victim, tmp_path / "res.json")
    for opener in (fsops.open_plain_for_write, hostsedit._open_result):
        with pytest.raises(OSError):
            opener(str(tmp_path / "res.json"))
    assert victim.read_text(encoding="utf-8") == "keep"
    plain = tmp_path / "fogscout-region-abcd_123" / "result.json"
    plain.parent.mkdir()
    for opener, old in ((fsops.open_plain_for_write, "long old text"), (hostsedit._open_result, "")):
        plain.write_text(old, encoding="utf-8")
        with opener(str(plain)) as fh:
            fh.write("{}\n")
        assert plain.read_bytes() == b"{}\r\n"     # truncated; Python's text mode only (no second CRT layer)


@pytest.fixture
def helper_result_file(tmp_path):
    """The result file as regions.run_job makes it."""
    f = tmp_path / "fogscout-region-abcd_123" / "result.json"
    f.parent.mkdir()
    f.write_bytes(b"")
    return f


def test_the_real_folder_of_the_result_file_decides_not_a_junctions_name(tmp_path, helper_result_file, dir_link):
    """FSC-0003 (SEC-05): the real path of the opened file counts, not the text – both ways round. A junction in the path
    is followed (a redirected TEMP); one that only bears our name does not help."""
    from fogscout import hostsedit
    other, named, plain = tmp_path / "other", tmp_path / "fogscout-region-zzzzzzzz", tmp_path / "way"
    other.mkdir()
    victim = other / "result.json"
    victim.write_bytes(b"")                                    # that it is not opened to write: test_hostsedit.py
    for link, target in ((named, other), (plain, helper_result_file.parent)):
        dir_link(target, link)
    with pytest.raises(PermissionError):
        hostsedit._open_result(str(named / "result.json"))
    assert victim.read_bytes() == b""
    with pytest.raises(OSError):                               # the junction itself in the file's place
        hostsedit._open_result(str(named))
    hostsedit._open_result(str(plain / "result.json")).close()     # a redirected TEMP: still our own file


def test_the_helper_refuses_streams_devices_and_paths_that_are_not_local(tmp_path, helper_result_file):
    from fogscout import hostsedit
    ours = str(helper_result_file)
    with open(ours + ":hidden", "wb"):                          # empty: only its name is left to refuse
        pass
    victim = tmp_path / "victim.txt"
    victim.write_bytes(b"keep")
    with open(str(victim) + ":result.json", "wb"):
        pass
    for path in (ours + ":hidden", str(victim) + ":result.json", str(helper_result_file.parent), "NUL",
                 str(helper_result_file.parent / "NUL")):
        with pytest.raises(OSError):
            hostsedit._open_result(path)
    # refused by their text alone: every one of these would name our own file or be opened with administrator rights
    drive, rest = ours[0], ours[2:]
    for path in ("\\\\?\\" + ours, "\\\\.\\" + ours, "\\??\\" + ours, f"\\\\localhost\\{drive}$" + rest,
                 f"//localhost/{drive}$" + rest, "\\\\.\\pipe\\result.json", rest, "result.json", drive + ":result.json", ""):
        with pytest.raises(PermissionError, match="not a local path"):
            hostsedit._open_result(path)
    assert helper_result_file.read_bytes() == b"" and victim.read_bytes() == b"keep"
    for stream in (ours + ":hidden", str(victim) + ":result.json"):
        with open(stream, "rb") as fh:
            assert fh.read() == b""


@pytest.mark.parametrize("how", ["8.3", "upper", "dot and blank", "default stream"])
def test_other_spellings_of_the_own_result_file_are_the_same_file(how, helper_result_file):
    """The caller's TEMP is often an 8.3 path (C:\\Users\\LONGNA~1\\…): the real path decides, so it still works."""
    import ctypes
    from fogscout import hostsedit
    ours = str(helper_result_file)
    if how == "8.3":
        buf = ctypes.create_unicode_buffer(32768)
        n = ctypes.windll.kernel32.GetShortPathNameW(ctypes.c_wchar_p(str(helper_result_file.parent)), buf, len(buf))
        if not 0 < n < len(buf) or "~" not in os.path.basename(buf.value):
            pytest.skip("this drive makes no 8.3 names")
        path = os.path.join(buf.value, helper_result_file.name)
    else:
        path = {"upper": ours.upper(), "dot and blank": ours + ". ", "default stream": ours + "::$DATA"}[how]
    assert path != ours
    with hostsedit._open_result(path) as fh:
        fh.write("{}")
    assert helper_result_file.read_bytes() == b"{}"


def test_nobody_swaps_the_result_file_while_the_helper_has_it_open(helper_result_file):
    from fogscout import hostsedit
    ours = str(helper_result_file)
    with hostsedit._open_result(ours):
        for swap in (lambda: open(ours, "r+b"), lambda: os.remove(ours), lambda: os.rename(ours, ours + ".x"),
                     lambda: os.rename(helper_result_file.parent, str(helper_result_file.parent) + "x")):
            with pytest.raises(PermissionError):
                swap()
    with open(ours, "r+b"):                                    # somebody else is writing already: not opened at all
        with pytest.raises(PermissionError):
            hostsedit._open_result(ours)


def test_a_refused_result_file_is_not_left_open(tmp_path):
    from fogscout import hostsedit
    f = tmp_path / "foreign.json"
    f.write_bytes(b"keep")
    with pytest.raises(PermissionError):
        hostsedit._open_result(str(f))
    os.remove(f)                                               # a handle left open would refuse this


def test_the_staged_setup_cannot_be_changed_or_deleted_until_it_is_started(tmp_path):
    """1.34 (review S1): between the last check and ShellExecuteW nobody may write, rename or delete the copy –
    reading (and so starting) it stays possible."""
    import hashlib
    from fogscout import restart
    data = b"MZ setup" * 1000
    src = tmp_path / "cache" / "FogScout-Setup-1.34.exe"
    src.parent.mkdir()
    src.write_bytes(data)
    dest = tmp_path / "app" / "update"
    with restart.staged_setup(str(src), hashlib.sha256(data).hexdigest(), str(dest)) as staged:
        assert open(staged, "rb").read() == data
        with pytest.raises(PermissionError):
            open(staged, "r+b")
        with pytest.raises(PermissionError):
            os.remove(staged)
        with pytest.raises(PermissionError):
            os.rename(staged, staged + ".x")
    with open(staged, "r+b"):
        pass                                                   # free again once started
    os.remove(staged)


def test_a_layered_window_keeps_its_bitmap_while_its_size_stays(root):
    """1.34.1 (review P1): one memory DC + DIB per window, made again only for another size, freed with it; a fade
    pushes the same picture again without copying it."""
    from fogscout import overlay_win32 as ow
    hud = ow.HudWindow()
    rows = [[("CPU ", (210, 214, 224, 255)), ("62°C", (134, 239, 172, 255))]]
    hud.render(rows, 1440)
    hud.show_at(30, 30)
    pump()
    surf = hud._surface
    dc, data = surf._dc, surf._data
    assert dc and data is hud._data and not hud.last_error
    hud.set_fade(0.5)                                          # the same bytes: no copy, same bitmap
    assert surf._dc == dc and surf._data is data
    hud.render([[("CPU ", (210, 214, 224, 255)), ("62°C", (250, 204, 21, 255))]], 1440)   # same text, other colour
    hud.show_at(30, 30)
    assert surf._dc == dc and surf._data is hud._data         # same size, new pixels: copied into the same DIB
    hud.render(rows + rows, 1440)
    hud.show_at(30, 30)
    assert surf._size == hud.size and not hud.last_error      # another size: a new bitmap
    hud.destroy()
    assert surf._dc is None


def test_the_input_reader_loads_and_reads_nothing_for_a_window_not_in_front():
    """1.39: the real Windows look – user32 and XInput (System32) load; a window that is not the foreground window
    (here: none / a made-up handle) gives no state at all, so nothing typed elsewhere is ever seen."""
    from fogscout import inputs
    poll = inputs.Win32Poll()
    assert poll(0) is None and poll(0x7FFF0001) is None
    front = poll._user32.GetForegroundWindow()
    if front:                                           # the runner's own foreground window: a state, keys unheld
        st = poll(int(poll._user32.GetAncestor(front, 2) or front))
        assert st is None or isinstance(st, inputs.InputState)
    r = inputs.Reader(poll=poll)
    r.allow(None)
    r.look()
    assert r.state == inputs.EMPTY


def test_powershell_output_with_umlauts_comes_back(tmp_path):
    """1.57.69 (deep review WIN-01, reproduced on a German Windows): PowerShell wrote in the OEM code page, Python read
    ANSI – one "ü" and the whole output, the error message too, came back empty."""
    from fogscout.autostart import powershell
    assert powershell('Write-Output "Grüße äöü"') == (True, "Grüße äöü")
    ok, out = powershell('[Console]::Error.WriteLine("Zugriff verweigert: ü"); exit 1')
    assert not ok and out == "Zugriff verweigert: ü"


def test_the_player_decodes_with_media_foundation_and_never_loads_qts_ffmpeg(root, tmp_path):
    """1.57.109 (qt_media, docs/regeln/obs.md „ffmpeg nur aus imageio-ffmpeg“): the player above the tiles plays an
    H.264 recording with Windows' Media Foundation – QT_MEDIA_BACKEND is "windows" and none of Qt's FFmpeg DLLs are
    in this process afterwards. A runner without Media Foundation (Server without the feature) skips with the
    reason; the time to the first picture is printed (no limit – a shared runner)."""
    import subprocess
    from fogscout import obsrec, qt_media
    if qt_media.heap_bug():
        pytest.skip("this Qt can crash here (QTBUG-153557) – the program plays through ffmpeg")
    ff = obsrec.ffmpeg_exe()
    if ff is None:
        pytest.skip("imageio-ffmpeg not installed")
    video = str(tmp_path / "probe.mkv")
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", "testsrc=duration=3:size=1280x720:rate=60", "-f", "lavfi", "-i", "sine=duration=3",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", video], check=True, timeout=120)
    res = qt_media.probe(video)
    assert os.environ.get("QT_MEDIA_BACKEND") == "windows"
    assert qt_media.qt_ffmpeg_loaded() == []
    print("QtMultimedia (Media Foundation):", res)
    if not res["ok"]:
        pytest.skip(f"Media Foundation plays nothing here: {res['reason']}")
    assert res["first_ms"] is not None
    # 1.57.110: a jump while paused – Qt (Media Foundation) against the editor's ffmpeg read; printed only, it
    # decides whether the editor's scrubbing moves to Qt as well (on Linux both took ~270 ms)
    import statistics
    from PySide6.QtWidgets import QApplication
    from fogscout import clipedit
    view = qt_media.MediaView(to_height=540)
    got = []
    # the sink's own frames: MediaView hands pictures on only while it plays (a paused jump showed "None")
    view.sink.videoFrameChanged.connect(lambda f: got.append(time.perf_counter()))
    view.set_sound(False)
    view.open(video)
    view.play(0.0)
    end = time.perf_counter() + 5
    while time.perf_counter() < end and len(got) < 3:
        QApplication.processEvents()
    view.pause()
    qt_ms, ff_ms = [], []
    for k in range(5):
        at = 0.37 + k * 0.51
        n, t0 = len(got), time.perf_counter()
        view.player.setPosition(int(at * 1000))
        end = t0 + 3
        while time.perf_counter() < end and len(got) <= n:
            QApplication.processEvents()
        if len(got) > n:
            qt_ms.append((got[n] - t0) * 1000)
        t0 = time.perf_counter()
        clipedit.frame_at(video, at, clipedit.PREVIEW_H, ffmpeg=ff)
        ff_ms.append((time.perf_counter() - t0) * 1000)
    view.dispose()                                  # 1.57.137: deleted only once it let the file go
    print("paused jump -> picture, median ms: Qt", statistics.median(qt_ms) if qt_ms else None,   # ASCII: cp1252 console
          "| ffmpeg", round(statistics.median(ff_ms)))
    assert qt_media.qt_ffmpeg_loaded() == []


def test_windows_names_its_screens_from_the_left():
    """1.57.159 (map on another screen): EnumDisplayMonitors answers – at least one screen, each with a size, in
    the order the setting counts them (from the left, then from the top)."""
    from fogscout import capture
    screens = capture.monitors()
    assert screens and screens == sorted(screens)
    assert all(len(s) == 4 and s[2] > 0 and s[3] > 0 for s in screens)


def test_a_started_setup_is_ready_by_its_event_and_gone_by_its_end(monkeypatch):
    """1.57.201: "No" at the prompt ends the process that asked, without the event; the setup with its rights sets it."""
    import time
    from fogscout import launch, paths, restart
    monkeypatch.setattr(launch, "elevated", lambda: False)        # CI runs as administrator: the way of a normal start
    monkeypatch.setattr(restart, "SETUP_EVENT", f"Local\\FogScout.Test.{os.getpid()}")

    def wait_for(start, state):
        end = time.time() + 20
        while start.poll() != state and time.time() < end:
            time.sleep(0.05)
        return start.poll()
    ping = paths.system_exe("ping.exe")
    start = restart._shell_open(ping, ["-n", "1", "127.0.0.1"])
    assert wait_for(start, "gone") == "gone"
    start.close()
    start = restart._shell_open(ping, ["-n", "4", "127.0.0.1"])
    assert start.poll() == "wait"
    k32 = restart._kernel32()
    h = k32.OpenEventW(2, False, restart.SETUP_EVENT)             # EVENT_MODIFY_STATE, as installer/fogscout.iss
    assert h and k32.SetEvent(h)
    k32.CloseHandle(h)
    assert start.poll() == "ready" and wait_for(start, "ready") == "ready"
    start.close()
    assert restart._shell_open(ping + ".missing", []) is False


@pytest.mark.parametrize("answer", ["yes", "no"])
def test_the_update_waits_for_the_answer_with_the_real_event_loop(tmp_path, monkeypatch, answer):
    """1.57.201, found in the VM: every part had its test, but the program's event loop refused the call that waits
    for the answer. Here all of it is real except the setup (ping) and the prompt."""
    import contextlib
    import time
    from fogscout import app_settings, launch, paths, restart
    from fogscout.mainloop import MainLoop
    from fogscout.qt_app import application
    qapp = application()
    monkeypatch.setattr(launch, "elevated", lambda: False)
    monkeypatch.setattr(paths, "app_update_dir", lambda: None)
    monkeypatch.setattr(restart, "SETUP_EVENT", f"Local\\FogScout.TestLoop.{os.getpid()}")
    monkeypatch.setattr(restart, "setup_still_ours", lambda *a: True)
    monkeypatch.setattr(restart, "held_setup", lambda path, sha: contextlib.nullcontext(path))
    shell_open, ping = restart._shell_open, paths.system_exe("ping.exe")
    monkeypatch.setattr(restart, "_shell_open", lambda path, args: shell_open(
        ping, ["-n", "2" if answer == "no" else "20", "127.0.0.1"]))
    root, said, errors = MainLoop(qapp), [], []
    root.on_error = errors.append

    class App(app_settings.SettingsTab):
        def __init__(self):
            self.root, self.data_dir, self.qt = root, str(tmp_path), None
            self.upd_status = type("V", (), {"set": lambda _s, text: said.append(text)})()

        def _update_blocked(self):
            return ""

        def _quit_phase1(self, then):
            return True

        def _log(self, text, kind=""):
            if kind == "Fehler":
                root.quit()

        def quit(self):
            said.append("quit")
            root.quit()

    def yes():
        k32 = restart._kernel32()
        h = k32.OpenEventW(2, False, restart.SETUP_EVENT)
        k32.SetEvent(h)
        k32.CloseHandle(h)
    app, t0 = App(), time.time()
    app._release_install("setup.exe", "")
    assert app._upd_start is not None
    if answer == "yes":
        root.after(700, yes)
    limit = root.after(20000, root.quit)
    root.mainloop()
    root.after_cancel(limit)
    assert errors == [] and time.time() - t0 < 19 and app._upd_start is None
    assert (said[-1] == "quit") if answer == "yes" else ("setup.exe" in said[-1] and "quit" not in said)
