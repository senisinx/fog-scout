"""1.38.25 (project review, M16): three of CLAUDE.md's hard rules were culture, not code – no input to the game, no
network in detection and overlay, every event the threads post has a handler. These keep them."""
import ast
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PKG = ROOT / "fogscout"

# Win32 calls that send input or messages to another window / process, and the Python packages that wrap them.
# fogscout never uses them (CLAUDE.md "Harte Regeln": keine Eingaben, kein PrintWindow, kein Prozesszugriff).
# 1.57.192: families – each name also with its A/W ending (SendMessageA, SetWindowsHookExA, PostThreadMessageW …);
# found as attribute, bare name, getattr(dll, "…") and dll["…"]. Before, "PostThreadMessage\b" missed the W form.
INPUT_APIS = ("SendInput", "keybd_event", "mouse_event", "PrintWindow", "SetWindowsHookEx", "SetWinEventHook",
              "PostMessage", "SendMessage", "SendMessageTimeout", "SendMessageCallback", "SendNotifyMessage",
              "PostThreadMessage", "SendDlgItemMessage", "BroadcastSystemMessage", "BroadcastSystemMessageEx",
              "SetCursorPos", "BlockInput", "GetKeyboardState", "SetKeyboardState", "ToUnicode", "ToUnicodeEx",
              "ToAscii", "ToAsciiEx", "RegisterRawInputDevices", "GetRawInputData", "GetRawInputBuffer",
              "WriteProcessMemory", "ReadProcessMemory", "OpenProcess", "NtOpenProcess", "CreateRemoteThread",
              "CreateRemoteThreadEx", "VirtualAllocEx")
INPUT_API = re.compile(r"^(" + "|".join(INPUT_APIS) + r")[AW]?$")
# what CLAUDE.md allows: the hotkey thread wakes itself (its own thread id, never another program's) …
ALLOWED_POSTS = {("hotkeys.py", "user32.PostThreadMessageW(self._tid,"), ("hotkeys.py", "user32.PostThreadMessageW.argtypes")}
# … the input card's passive reading only in inputs.py, and the one getattr on a DLL with a name from a variable
READ_APIS = ("GetAsyncKeyState", "XInputGetState")
DYNAMIC_DLL_GETATTR = {("paths.py", "getattr(ctypes.WinDLL('kernel32'), fn)")}
INPUT_PACKAGES = ("pyautogui", "pynput", "pydirectinput", "keyboard", "mouse", "pywinauto")

# Detection and overlay never reach the network (CLAUDE.md: "Map-Erkennung und Overlay bauen keine Internetverbindung
# auf"); these modules, with everything they import, must stay away from the socket/HTTP layers.
OFFLINE_MODULES = ("worker", "detector", "ocr", "catalog", "textnorm", "matchend", "matchstart", "lobby",
                   "bloodpoints", "capture", "wincapture", "overlay", "overlay_win32", "overlay_qt", "layout", "skin",
                   "app_place", "preview", "mapimage", "mapstyle")
NETWORK = {"urllib", "socket", "http", "ssl", "webbrowser", "requests", "net", "ftplib", "smtplib", "asyncio"}


def _sources():
    return sorted(p for p in PKG.glob("*.py"))


_DLL = re.compile(r"WinDLL|windll|CDLL|LoadLibrary|user32|kernel32|ntdll")


def _api_names(tree):
    """(line, name) of every name the code could reach a Win32 function by: attributes, bare names, constant
    getattr(…, "Name") and x["Name"]; plus ("getattr", source) for a getattr on a DLL with a name not written out."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            yield node.lineno, node.attr
        elif isinstance(node, ast.Name):
            yield node.lineno, node.id
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
            yield node.lineno, node.slice.value
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "getattr" \
                and len(node.args) >= 2:
            name = node.args[1]
            if isinstance(name, ast.Constant) and isinstance(name.value, str):
                yield node.lineno, name.value
            elif _DLL.search(ast.unparse(node.args[0])):
                yield node.lineno, ("getattr", ast.unparse(node))


def test_no_input_or_window_message_api_is_called():
    """Nothing in the package simulates input or sends a window message; no input package is imported."""
    bad, allowed = [], set()
    for path in _sources():
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                if any(n.split(".")[0] in INPUT_PACKAGES for n in names):
                    bad.append(f"{path.name}:{node.lineno} import {names}")
        for n, name in _api_names(tree):
            if isinstance(name, tuple):
                if (path.name, name[1]) not in DYNAMIC_DLL_GETATTR:
                    bad.append(f"{path.name}:{n} {name[1]}")
                continue
            if name in READ_APIS and path.name != "inputs.py":
                bad.append(f"{path.name}:{n} {name}")
            if not INPUT_API.match(name):
                continue
            ok = [a for a in ALLOWED_POSTS if a[0] == path.name and a[1] in lines[n - 1]]
            if ok:
                allowed.update(ok)
            else:
                bad.append(f"{path.name}:{n} {lines[n - 1].strip()}")
    assert bad == []
    assert allowed == ALLOWED_POSTS                       # the exceptions are still the code they describe


def test_the_input_guard_sees_every_way_of_reaching_an_api():
    """1.57.192: the guard itself – A/W forms, getattr and index, a getattr on a DLL by a variable."""
    code = ("u = ctypes.WinDLL('user32')\nu.SendMessageA(1)\nu.SetWindowsHookExA(1)\ngetattr(u, 'SetCursorPos')(1)\n"
            "u['RegisterRawInputDevices']\nk = ctypes.windll.user32.GetKeyboardState\ngetattr(ctypes.windll.user32, name)\n"
            "u.SendNotifyMessageW(1)\nu.PostThreadMessageW(tid, 1, 0, 0)\n")
    names = [name for _n, name in _api_names(ast.parse(code))]
    for api in ("SendMessageA", "SetWindowsHookExA", "SetCursorPos", "RegisterRawInputDevices", "GetKeyboardState",
                "SendNotifyMessageW", "PostThreadMessageW"):
        assert api in names and INPUT_API.match(api), api
    assert ("getattr", "getattr(ctypes.windll.user32, name)") in names
    assert not INPUT_API.match("SendMessageX") and not INPUT_API.match("GetAsyncKeyState")


def _imports(path: pathlib.Path) -> set:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:                                            # from . import x / from .x import y
                out.update([node.module.split(".")[0]] if node.module else [a.name for a in node.names])
            elif node.module:
                out.add(node.module.split(".")[0])
    return out


def test_detection_and_overlay_never_reach_the_network():
    """Transitively: a module of the detection or the overlay must not import (or import something that imports)
    the socket/HTTP layers – not even lazily inside a function."""
    graph = {p.stem: _imports(p) for p in _sources()}
    missing = [m for m in OFFLINE_MODULES if m not in graph]
    assert missing == [], missing                                     # a renamed module needs this list updated
    hits = {}
    for start in OFFLINE_MODULES:
        seen, todo = set(), [start]
        while todo:
            m = todo.pop()
            if m in seen:
                continue
            seen.add(m)
            for dep in graph.get(m, ()):
                if dep in NETWORK:
                    hits.setdefault(start, set()).add(f"{m} -> {dep}")
                elif dep in graph and dep not in seen:
                    todo.append(dep)
    assert hits == {}


def _string_constants(func: ast.FunctionDef) -> set:
    return {n.value for n in ast.walk(func) if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def test_every_event_a_thread_posts_has_a_handler():
    """Every ``events.put(("kind", …))`` in the app and every ``self.post("kind", …)`` of the detection worker is
    named in App._dispatch or App._event – an unknown kind would fall through silently."""
    posted = {}
    for path in _sources():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            attr, owner = node.func.attr, node.func.value
            if attr == "put" and isinstance(owner, ast.Attribute) and owner.attr == "events" and node.args:
                first = node.args[0]
                if isinstance(first, ast.Tuple) and first.elts and isinstance(first.elts[0], ast.Constant):
                    posted.setdefault(first.elts[0].value, set()).add(path.name)
            if (attr == "post" and path.name == "worker.py" and node.args and isinstance(node.args[0], ast.Constant)
                    and isinstance(owner, ast.Name) and owner.id == "self"):
                posted.setdefault(node.args[0].value, set()).add(path.name)
    assert len(posted) >= 30, sorted(posted)                          # the scan found the real calls
    app = ast.parse((PKG / "app.py").read_text(encoding="utf-8"))
    handled = set()
    for node in ast.walk(app):
        if isinstance(node, ast.FunctionDef) and node.name in ("_dispatch", "_event"):
            handled |= _string_constants(node)
    unhandled = {k: sorted(v) for k, v in posted.items() if k not in handled}
    assert unhandled == {}


# CR-004 (code review): the palette posted "palette_ask_stats", App._qt_event did not name it – it fell through to the
# no-op branch and the palette waited on "Claude denkt nach …" forever. Every action a window posts is named there.
QT_FALLTHROUGH = {"palette_closed"}       # only refreshes the window (the else branch), on purpose


def test_every_action_a_window_posts_has_a_branch_in_qt_event():
    app_qt = ast.parse((PKG / "app_qt.py").read_text(encoding="utf-8"))
    handled = set()
    for node in ast.walk(app_qt):
        if isinstance(node, ast.FunctionDef) and node.name == "_qt_event":
            handled |= _string_constants(node)
    posted = {}
    for path in sorted(PKG.glob("qt_*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in ("_post", "post") and node.args):
                continue
            first = node.args[0]
            for v in (first.body, first.orelse) if isinstance(first, ast.IfExp) else (first,):
                if isinstance(v, ast.Constant) and isinstance(v.value, str):
                    posted.setdefault(v.value, set()).add(path.name)
    assert "palette_ask_stats" in posted                              # the scan found the real calls
    assert {k: sorted(v) for k, v in posted.items() if k not in handled | QT_FALLTHROUGH} == {}


def test_a_free_statistics_question_reaches_the_palette_handler():
    from types import SimpleNamespace
    from fogscout import app_qt
    seen = []
    s = SimpleNamespace(_palette_event=lambda action, arg: seen.append((action, arg)),
                        _qt_refresh=lambda force=False: None)
    app_qt.QtShell._qt_event(s, "palette_ask_stats", "Wie läuft die Nurse?")
    assert seen == [("palette_ask_stats", "Wie läuft die Nurse?")]


def _plain_slots(sources: dict) -> list:
    """(file, class, method) for every bound method of a class without a Qt base that is a slot (``connect``) or a single
    shot's target. A mixin of a Qt class counts as one."""
    classes, uses = {}, []

    def walk(node, cls, name):
        for x in ast.iter_child_nodes(node):
            inner = cls
            if isinstance(x, ast.ClassDef):
                classes.setdefault(x.name, set()).update(ast.unparse(b).split(".")[-1] for b in x.bases)
                inner = x.name
            elif isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr in ("connect", "singleShot"):
                uses.extend((name, cls, a.attr) for a in x.args if isinstance(a, ast.Attribute)
                            and isinstance(a.value, ast.Name) and a.value.id == "self" and cls)
            walk(x, inner, name)
    for name, source in sources.items():
        walk(ast.parse(source), None, name)
    qt = {c for c, bases in classes.items() if any(re.match(r"Q[A-Z]", b) for b in bases)}
    while True:
        more = {c for c, bases in classes.items() if bases & qt} | {b for c in qt for b in classes[c] if b in classes}
        if more <= qt:
            return [u for u in uses if u[1] not in qt]
        qt |= more


def test_a_single_call_later_makes_no_timer_of_its_own():
    """FSC-0080: PySide 6.11.2 crashed now and then when Qt deleted the timer of a QTimer.singleShot – qt_common.later has one
    that stays."""
    calls = [(p.name, x.lineno) for p in _sources() for x in ast.walk(ast.parse(p.read_text(encoding="utf-8")))
             if isinstance(x, ast.Attribute) and x.attr == "singleShot"]
    assert calls == []


def test_no_method_of_a_plain_object_is_a_slot():
    """FSC-0045: PySide (6.11.2) disconnects such a slot in whichever thread lets go of the object last, without the GIL –
    with the window's thread at work in Qt the program freezes or crashes. A method of a Qt object, a lambda or a plain
    function is not affected."""
    plain = "class Hold:\n def __init__(self, win):\n  self.timer = QTimer(win)\n  self.timer.timeout.connect(self._tick)\n"
    assert _plain_slots({"a.py": plain}) == [("a.py", "Hold", "_tick")]
    mixin = "class Mix:\n def a(self):\n  b.clicked.connect(self.x)\nclass Base(QWidget): pass\nclass Win(Mix, Base): pass\n"
    assert _plain_slots({"a.py": mixin}) == []
    assert _plain_slots({p.name: p.read_text(encoding="utf-8") for p in _sources()}) == []
