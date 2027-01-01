"""Tests expect the German texts (the keys); the system language must not matter.

On Windows the tests must never reach the real hosts file: hostsedit.hosts_path() ignores
DBDMS_HOSTS_FILE there on purpose (security of the elevated helper), so any test that would end up
there fails at once instead of writing C:\\Windows\\System32\\drivers\\etc\\hosts.
"""
import ctypes
import functools
import gc
import importlib
import ipaddress
import os
import socket
import sys
import warnings
import threading
import weakref
import zlib

import pytest

importlib.import_module("fogscout")    # sets its OPENBLAS_*/OPENCV_* at import (on purpose): before any test, not in one
for _name in ("cv2", "PySide6"):      # their imports change PATH (Windows) / LD_LIBRARY_PATH: before any test, after
    try:                                # fogscout (its OPENCV_* must be set before cv2 loads); PySide6 = the package only
        importlib.import_module(_name)
    except ImportError:
        pass                            # missing or broken: the tests that need it skip, pytest_sessionstart says why

os.environ.setdefault("DBDMS_LANG", "de")
if sys.platform != "win32":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")      # Qt window tests without a display

WIN = sys.platform == "win32"
# ---- no test reaches the internet (FSC-0016, as in Fog Translate) ----
# Set once for the whole process and below everything else: a forgotten dummy, a thread, a counter-check with a gate
# switched off and ``monkeypatch.undo()`` are covered too. Only this PC itself is allowed (fake OBS, sign-in server).
NET_ATTEMPTS = []


class NoNetwork(OSError):
    """What the program sees – like a PC without a connection."""


def _this_pc(host) -> bool:
    if isinstance(host, (bytes, bytearray)):
        host = bytes(host).decode("ascii", "replace")
    if host in (None, "", "localhost"):
        return True
    try:
        return ipaddress.ip_address(str(host).split("%")[0]).is_loopback
    except ValueError:
        return False


def _refuse_network(what: str, host=""):
    NET_ATTEMPTS.append("%s %s (thread %s)" % (what, host, threading.current_thread().name))
    raise NoNetwork("no network in tests: %s %s" % (what, host))


def _lock_the_network():
    def method(name):
        real = getattr(socket.socket, name)

        def call(self, *args):
            if self.family in (socket.AF_INET, socket.AF_INET6) and not _this_pc(args[-1][0]):
                _refuse_network(name, args[-1][0])            # the address is last: sendto(data, [flags,] address)
            return real(self, *args)
        setattr(socket.socket, name, call)

    def lookup(name):
        real = getattr(socket, name)

        def call(host, *args, **kwargs):
            asked = host[0] if isinstance(host, tuple) else host
            if not _this_pc(asked):
                _refuse_network(name, asked)
            return real(host, *args, **kwargs)
        setattr(socket, name, call)
    for name in ("connect", "connect_ex", "sendto"):
        method(name)
    for name in ("getaddrinfo", "gethostbyname", "gethostbyname_ex", "gethostbyaddr", "getnameinfo"):
        lookup(name)
    if WIN:                                                     # regions.py asks DNS and pings past Python's sockets
        real_dll = ctypes.WinDLL

        class WinDLL(real_dll):
            def __getattr__(self, name):                        # DnsFlushResolverCache stays: only this PC
                if name.startswith(("DnsQuery", "IcmpSendEcho", "Icmp6SendEcho", "WinHttp", "Internet")):
                    _refuse_network("WinDLL", name)
                return super().__getattr__(name)
        ctypes.WinDLL = WinDLL
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "*"       # a proxy on this PC would be a way out


_lock_the_network()


def _region_unreachable(code, samples=3):
    """regions.measure on a PC without a connection. The tests that start the whole program (Linux) open the page
    Server, which measures every region: until this lock they really looked up and pinged GameLift."""
    return {"ms": None, "how": "", "ip": "", "error": "no network in tests"}


@pytest.fixture(autouse=True)
def _no_network():
    """A try fails the test, also when the program caught the error."""
    from fogscout import regions
    regions.measure = _region_unreachable                       # for good: its threads may outlive the test
    yield
    tried = NET_ATTEMPTS[:]
    NET_ATTEMPTS.clear()
    if tried:
        pytest.fail("the test tried to reach the network: " + "; ".join(tried), pytrace=False)


def pytest_addoption(parser):
    parser.addoption("--part", default="", metavar="N/OF",
                     help="only the tests of part N of OF (.github/workflows/tests.yml: one runner each)")


def in_part(nodeid: str, part: int, parts: int) -> bool:
    """Whether the test ``nodeid`` is in ``part`` (1 …) of ``parts``: by its name alone, so each test is in exactly one, whatever
    else a runner collects or in which order."""
    return zlib.crc32(nodeid.encode("utf-8")) % parts == part - 1


def pytest_configure(config):
    given = config.getoption("--part")
    n, _slash, of = given.partition("/")
    if given and not (n.isdecimal() and of.isdecimal() and 1 <= int(n) <= int(of)):
        raise pytest.UsageError(f"--part={given}: N/OF, for example 1/3")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--part"):
        n, of = map(int, config.getoption("--part").split("/"))
        others = [i for i in items if not in_part(i.nodeid, n, of)]
        items[:] = [i for i in items if in_part(i.nodeid, n, of)]
        config.hook.pytest_deselected(items=others)


def pytest_sessionfinish(session, exitstatus):
    """A thread that tried it after the last test."""
    # files left on the clipboard of the "offscreen" platform crash PySide 6.11.2 when Python ends, after the last test (five
    # lines without this program do). Never the clipboard of a real desktop; the program itself ends with os._exit
    widgets = sys.modules.get("PySide6.QtWidgets")
    app = widgets.QApplication.instance() if widgets else None
    if app is not None and app.platformName() == "offscreen":
        app.clipboard().clear()
    if NET_ATTEMPTS:
        print("\nnetwork tried after the last test: " + "; ".join(NET_ATTEMPTS))
        session.exitstatus = 1


def pytest_sessionstart(session):
    """Test review: PySide6 installed but its system libraries missing (libEGL, libxkbcommon … on a bare Linux) failed
    ~60 tests with an ImportError deep in a fixture, while others skipped – a half-green run that hides the Qt
    pages. Stop at once with the cause instead. Checked in a child process: nothing of Qt in the test process."""
    import importlib.util
    import subprocess
    if importlib.util.find_spec("PySide6") is None:
        return                                                 # no Qt at all: the Qt tests skip (importorskip)
    probe = subprocess.run([sys.executable, "-c", "import PySide6.QtWidgets"], capture_output=True, text=True,
                           timeout=120)
    if probe.returncode:
        last = (probe.stderr.strip().splitlines() or ["?"])[-1]
        pytest.exit("PySide6 is installed but does not load: " + last + "\nOn Linux install the libraries the CI "
                    "installs (.github/workflows/tests.yml, step \"Schriften … Bibliotheken für Qt\").", returncode=4)


_ENV_BEFORE = pytest.StashKey[dict]()


# set by others, not by a test: pytest per phase; PySide6's Qt modules when a test first imports them; qt_media once
# per process before QtMultimedia loads (Windows: put back, Qt would load its own FFmpeg in later tests)
NOT_A_TESTS_ENV = {"PYTEST_CURRENT_TEST", "PYSIDE6_OPTION_PYTHON_ENUM", "QT_MEDIA_BACKEND"}


def _environment():
    return {k: v for k, v in os.environ.items() if k not in NOT_A_TESTS_ENV}


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_setup(item):
    """Test review: a test that changes os.environ without undoing it (launch.harden_start_environment deletes
    PYTHON*, GIT_*, SSL_CERT_* …) steers every later test in the same process. Taken before any fixture (an
    autouse fixture would come after monkeypatch and see its changes still in place)."""
    item.stash[_ENV_BEFORE] = _environment()
    return (yield)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_teardown(item, nextitem):
    """… and compared after every fixture is torn down: the environment is put back and the test fails."""
    result = yield
    before = item.stash.get(_ENV_BEFORE, None)
    after = _environment()
    if before is not None and after != before:
        changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
        for k in after.keys() - before.keys():
            del os.environ[k]
        os.environ.update(before)
        pytest.fail("test left os.environ changed: " + ", ".join(changed))
    return result


@pytest.fixture(autouse=True)
def _never_the_real_data_folder(monkeypatch, tmp_path_factory):
    """1.18.1: the per-user data folder (rescue copies, hash cache, installation id, backup key) is a temp folder in
    every test; a test that would still reach the real one fails."""
    folder = tmp_path_factory.mktemp("fogscout-data")
    monkeypatch.setenv("DBDMS_DATA_DIR", str(folder))
    from fogscout import paths
    real = paths._qt_location

    def guarded():
        if not os.environ.get(paths.ENV):
            pytest.fail("test reached the real per-user data folder")
        return real()
    monkeypatch.setattr(paths, "_qt_location", guarded)
    yield
    # the program's one registry and hasher belong to this test's data folder: the next test gets new ones
    ps, fh = sys.modules.get("fogscout.projectsave"), sys.modules.get("fogscout.filehash")
    if ps is not None and ps._REGISTRY:
        ps._REGISTRY[0].wait_idle(10)
        ps._REGISTRY[0].stop()
        ps._REGISTRY.clear()
    if fh is not None and fh._HASHER:
        fh._HASHER[0].stop()
        fh._HASHER.clear()


@pytest.fixture(autouse=True)
def _the_text_zoom_of_the_start():
    """A test with a window at 150 % left its zoom to the next one, whose sizes were then others than it expects."""
    yield
    theme = sys.modules.get("fogscout.qt_theme")
    if theme is not None and theme.current_zoom() != 1.0:
        theme.set_dark(theme.current_dark(), 1.0)


@pytest.fixture(autouse=True)
def _the_language_of_the_start():
    """A program started in Russian (its ``ui_language``) left that to the next test, which then looked for German words."""
    lang = sys.modules.get("fogscout.i18n")
    before = lang.current() if lang is not None else None
    yield
    lang = sys.modules.get("fogscout.i18n")
    if lang is not None and lang.current() != (before or lang.resolve(os.environ["DBDMS_LANG"])):
        lang.set_language(before or os.environ["DBDMS_LANG"])


_PROGRAMS = weakref.WeakSet()           # every App made in this process (_the_program_of_a_test_goes)


def _note_programs(mod):
    first = mod.App.__init__
    if getattr(first, "noted", False):
        return

    @functools.wraps(first)
    def init(self, *args, **kw):
        _PROGRAMS.add(self)
        first(self, *args, **kw)
    init.noted = True
    mod.App.__init__ = init


@pytest.fixture(autouse=True)
def _the_program_of_a_test_goes():
    """31.12.2026: the window and the controls of a program that a test has ended stayed, 60 to 160 MB each – some hundred such
    tests in four processes were more than GitHub's Linux runner has: it was shut down at 91 to 99 %, without a word why."""
    if "fogscout.app" in sys.modules:
        _note_programs(sys.modules["fogscout.app"])
    yield
    mod = sys.modules.get("fogscout.app")
    if mod is None:
        return
    if not getattr(mod.App.__init__, "noted", False):          # imported in this test
        _note_programs(mod)
        _PROGRAMS.update(o for o in gc.get_objects() if type(o) is mod.App)
    ended = [app for app in _PROGRAMS if app.__dict__.get("_quitting")]
    for app in ended:
        import shiboken6
        win, loop = app.__dict__.get("qt"), app.__dict__.get("root")
        for job in list(getattr(loop, "_jobs", ())):
            loop.after_cancel(job)
        if isinstance(win, shiboken6.Object) and shiboken6.isValid(win):
            shiboken6.delete(win)
        for name in [n for n, v in app.__dict__.items() if n == "_qt_reg" or type(v).__module__.startswith(
                ("fogscout.uimodel", "fogscout.qt_", "PySide6", "PIL"))]:
            del app.__dict__[name]
        _PROGRAMS.discard(app)
    if ended:
        del ended[:]
        app = win = loop = None
        gc.collect()


@pytest.fixture(autouse=True)
def _never_the_real_hosts_file(monkeypatch):
    if WIN:
        from fogscout import hostsedit

        def refuse():
            pytest.fail("test reached the real hosts file")
        monkeypatch.setattr(hostsedit, "hosts_path", refuse)
        monkeypatch.setattr(hostsedit, "flush_dns", lambda: pytest.fail("test reached the real DNS cache"))
    yield


@pytest.fixture(autouse=True)
def _never_the_settings_of_obs(monkeypatch):
    """FSC-0100: %APPDATA%, where OBS keeps its settings: only obssetup asks for it, and a test gives it a folder of its
    own. A try fails the test, also from a thread and when the program caught the error."""
    from fogscout import paths
    real, asked = paths.known_folder, []

    def known_folder(name):
        if name == "RoamingAppData":
            asked.append(name)
            raise OSError("no settings of OBS in tests")
        return real(name)
    monkeypatch.setattr(paths, "known_folder", known_folder)
    yield
    if asked:
        pytest.fail("the test tried to reach the settings of OBS", pytrace=False)


@pytest.fixture(autouse=True)
def _never_the_real_download_folder(monkeypatch, tmp_path_factory):
    """FSC-0006: without the setting ``official_dir`` the program looks into the user's download folder, reads the
    userscript's files there and deletes them (StatsTab._official_tick -> official.take_downloads) – a test with a
    whole App and a tick did that to a real export lying there. In every test the download folder is an empty one of
    the test's own; every caller asks ``official.downloads_dir`` at the time of its call
    (test_own_downloads). The function itself: fixture ``real_downloads_dir``."""
    from fogscout import official
    own = []

    def downloads_dir() -> str:
        if not own:                                             # made when first asked for: few tests look there
            own.append(str(tmp_path_factory.mktemp("downloads")))
        return own[0]
    real = official.downloads_dir
    monkeypatch.setattr(official, "downloads_dir", downloads_dir)
    return real


@pytest.fixture
def real_downloads_dir(_never_the_real_download_folder):
    """``official.downloads_dir`` as the program has it – it only says where the folder is, a test never looks
    into it."""
    return _never_the_real_download_folder


_FAKE_MARK = b"FAKEDPAPI1"


def fake_cipher(data: bytes, encrypt: bool) -> bytes:
    """1.28: a reversible stand-in for DPAPI (spotify.CIPHER) – the tests outside Windows store secrets the way the
    program does on Windows; anything not made by it raises ValueError like CryptUnprotectData fails."""
    if encrypt:
        return _FAKE_MARK + bytes(b ^ 0x5A for b in data)
    if not data.startswith(_FAKE_MARK):
        raise ValueError("not ours")
    return bytes(b ^ 0x5A for b in data[len(_FAKE_MARK):])


@pytest.fixture(autouse=True)
def _a_cipher_like_dpapi(monkeypatch):
    """Outside Windows there is no DPAPI (spotify.CIPHER is None and protect() refuses); the tests get the fake one.
    Tests about a missing/failing cipher set spotify.CIPHER themselves. On Windows the real DPAPI is used."""
    from fogscout import spotify
    if spotify.CIPHER is None:
        monkeypatch.setattr(spotify, "CIPHER", fake_cipher)
    yield


@pytest.fixture(autouse=True)
def _claude_without_a_list_of_models(monkeypatch):
    """1.57.183: a service is asked for its models before the first request – in the tests
    there is no list (the fake openers answer requests only) and nothing learnt in an earlier test. test_askclaude
    brings lists itself."""
    from fogscout import askai

    def none(key):
        raise askai.AskError("net", "test")
    monkeypatch.setattr(askai, "_blocked", False)
    monkeypatch.setattr(askai, "_ending", False, raising=False)
    for name in askai.SERVICES:
        s = askai.service(name)
        monkeypatch.setattr(s.api, "available", none)
        monkeypatch.setattr(s, "choice", askai.Models(s))
        monkeypatch.setattr(s, "meter", askai.Meter(s.api))
        monkeypatch.setattr(s, "told", name == askai.DEFAULT_SERVICE)


@pytest.fixture(autouse=True)
def _no_real_windows_notifications(monkeypatch):
    """1.57.185: an App in a test (no game, tray icon on Windows) would show real notifications on this PC; it uses
    its own window instead. The tests of tray.Tray.notify switch this back on."""
    from fogscout import tray
    monkeypatch.setattr(tray, "windows_shows_notes", lambda: False)


@pytest.fixture(autouse=True)
def _tests_run_as_a_plain_user(monkeypatch):
    """1.38.21: GitHub's Windows runner is an administrator – launch.elevated() would send every open_url/open_path
    through explorer.exe (the real one) and the program start would drop variables from the test process. Tests
    that want the elevated path set it themselves (test_launch)."""
    from fogscout import launch
    monkeypatch.setattr(launch, "elevated", lambda: False)


@pytest.fixture(autouse=True)
def _tasks_of_one_known_account(monkeypatch):
    """1.57.191: the task names carry the account (autostart.task_name) – in every test the same one, "Saru", on
    Linux and on Windows; and the old shared tasks of the real account are never taken over (on a developer's PC that
    would remove a real task). The tests of take_over_legacy hold the real function and pass their own runner."""
    from fogscout import autostart
    monkeypatch.setattr(autostart, "process_user", lambda: "PC\\Saru")
    monkeypatch.setattr(autostart, "session_user", lambda: "PC\\Saru")      # the person at the screen: the same
    monkeypatch.setattr(autostart, "take_over_legacy", lambda user=None, run=None: False)


@pytest.fixture
def dir_link():
    """1.57.69: make ``link`` a directory link to ``target`` the way an unprivileged program can – a junction on
    Windows (no privilege, no developer mode), a symlink elsewhere. ``dir_link(target, link)``."""
    def make(target, link):
        if WIN:
            import _winapi
            _winapi.CreateJunction(os.path.abspath(str(target)), os.path.abspath(str(link)))
        else:
            os.symlink(str(target), str(link), target_is_directory=True)
    return make


@pytest.fixture
def file_link():
    """1.57.71: make ``link`` a symlink to the file ``target`` if this system lets the test (Windows: developer mode
    or the privilege) – True; False when it may not, the caller then checks what still can be checked. Before, seven
    tests failed on every Windows without developer mode instead of skipping that part."""
    def make(target, link) -> bool:
        try:
            os.symlink(str(target), str(link))
        except (OSError, NotImplementedError) as e:
            if WIN and getattr(e, "winerror", None) == 1314:          # ERROR_PRIVILEGE_NOT_HELD
                return False
            raise
        return True
    return make


@pytest.fixture(autouse=True)
def _no_question_stays_open_into_the_next_test(request):
    """FSC-0025 (CI): a question (qt_pages.MessageBox, modal for the whole program) that a test leaves open swallows every
    shortcut of the next test's window in the same worker – two tests of the picture editor failed that way. It is closed
    here, and the warning names the test that left it."""
    yield
    widgets = sys.modules.get("PySide6.QtWidgets")
    if widgets is None or not isinstance(widgets.QApplication.instance(), widgets.QApplication):
        return
    for _ in range(10):
        left = widgets.QApplication.activeModalWidget()
        if left is None:
            return
        warnings.warn(f"{request.node.nodeid} left {type(left).__name__} open: {left.windowTitle()!r}", stacklevel=1)
        left.hide()


@pytest.fixture(autouse=True)
def _no_mouse_button_stays_down_into_the_next_test(request):
    """CI, 29.12.2026: a double click without its release left the button down for Qt, and a side button of the mouse in the
    next test's window came with two buttons pressed, so it was not taken as "back". Released here, with the test's name."""
    yield
    widgets = sys.modules.get("PySide6.QtWidgets")
    if widgets is None or not isinstance(widgets.QApplication.instance(), widgets.QApplication):
        return
    from PySide6.QtCore import Qt
    down = [b for b in (Qt.LeftButton, Qt.RightButton, Qt.MiddleButton, Qt.BackButton, Qt.ForwardButton)
            if widgets.QApplication.mouseButtons() & b]
    if down:
        from PySide6.QtTest import QTest
        warnings.warn(f"{request.node.nodeid} left mouse buttons down: {down}", stacklevel=1)
        nobody = widgets.QWidget()
        for b in down:
            QTest.mouseRelease(nobody, b)


@pytest.fixture(autouse=True)
def _no_quit_waits_into_the_next_test():
    """1.57.110 (CI): a test that quits an App with an editor still unsaved leaves a waiting quit behind
    (app_recordings._quit_phase1, a timer); it fired in a later test of the same worker and stopped that test's
    clip save ("beim Beenden abgebrochen"). Each test's waiting quits end with it."""
    yield
    mod = sys.modules.get("fogscout.app_recordings")
    if mod is not None:
        for app in list(mod.DEFERRED):
            try:
                app._secure_drop()
            except Exception:                       # its window is gone already – the timer with it
                mod.DEFERRED.discard(app)


@pytest.fixture
def own_clipboard(monkeypatch):
    """1.57.149: under Windows the Qt tests run on the real platform (test_windows needs real windows), so a test
    that copies wrote the user's real clipboard – and failed when another program held it at that moment (seen
    once in a full run on the user's PC). There the clipboard of such a test is one of its own, in memory;
    elsewhere Qt's offscreen clipboard is in the process already and stays."""
    if not WIN:
        yield None
        return
    from PySide6.QtCore import QMimeData
    from PySide6.QtGui import QGuiApplication, QImage

    class Clipboard:
        def __init__(self):
            self.clear()

        def clear(self, *_a):
            self._image, self._mime, self._text = QImage(), None, ""

        def setImage(self, image, *_a):
            self._image = QImage(image)

        def image(self, *_a):
            return self._image

        def setText(self, text, *_a):
            self._text = str(text)

        def text(self, *_a):
            return self._text

        def setMimeData(self, data, *_a):
            self._mime = data

        def mimeData(self, *_a):
            return self._mime if self._mime is not None else QMimeData()

    board = Clipboard()
    monkeypatch.setattr(QGuiApplication, "clipboard", staticmethod(lambda: board))
    yield board
