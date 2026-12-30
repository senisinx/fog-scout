"""FSC-0099: the recording's own process – what of it is no Windows call, and which Windows calls it may make at all.
Nothing here needs a graphics card, a sound device or Windows."""
import ast
import os
import subprocess
import sys

import pytest

from fogscout import ownproc, ownrec, recindex, wincom

PACKAGE = os.path.dirname(os.path.abspath(ownproc.__file__))
ROOT = os.path.dirname(PACKAGE)


# ------------------------------------------------------------------ pictures and sound in their places
def run_slots(times):
    s, places = ownproc.Slots(times[0]), []
    for t in times:
        place = s.place(t)
        if place is not None:
            s.take(place)
            places.append(place)
    return s, places


@pytest.mark.parametrize("shift", [0.0, 0.002, -0.002, 0.0083])
def test_a_game_at_sixty_pictures_a_second_loses_none(shift):
    """The pictures come now a little before, now a little after the line between two places."""
    s, places = run_slots([10.0] + [10.0 + shift + i / 60 + (0.0015 if i % 3 else -0.0015) for i in range(1, 600)])
    assert places[1:] == list(range(places[1], places[-1] + 1)) and s.used >= 599
    assert s.missing == (1 if shift > 0.005 else 0)            # half a place late from the second picture on: one hole, once


def test_a_faster_game_gives_one_picture_for_each_place():
    s, places = run_slots([5.0 + i / 160 for i in range(1600)])
    assert places == list(range(len(places))) and s.missing == 0
    assert abs(s.used - 600) <= 2


def test_what_did_not_come_is_counted_as_missing():
    s, places = run_slots([0.0, 1 / 60, 10 / 60, 11 / 60])
    assert places == [0, 1, 10, 11] and s.missing == 8 and s.used == 4
    assert s.place(5 / 60) is None                             # never backwards


def test_a_picture_that_was_not_written_is_not_counted():
    s = ownproc.Slots(0.0)
    s.take(s.place(0.0))
    assert s.place(1 / 60) == 1                                # the encoder was behind: no take
    s.take(s.place(2 / 60))
    assert (s.used, s.missing) == (2, 1)


def test_sound_is_put_where_it_belongs():
    slack = ownproc.SOUND_SLACK
    assert ownproc.fit_sound(4800, 4800, 480) == (0, 0)
    assert ownproc.fit_sound(4800, 4800 + slack, 480) == (0, 0)          # the clocks' own difference stays
    assert ownproc.fit_sound(4800, 9600, 480) == (4800, 0)                # nothing came for a while: silence
    assert ownproc.fit_sound(9600, 9000, 1000) == (0, 600)               # silence was there already: its start is cut
    assert ownproc.fit_sound(9600, 4800, 480) == (0, 480)
    assert ownproc.fit_sound(0, -100, 480) == (0, 100)                   # before the first picture
    assert ownproc.fit_sound(0, -4800, 480) == (0, 480)


def test_sizes_and_names():
    assert ownproc.megabits(1920, 1080) == 20 and ownproc.megabits(3440, 1440) == 40
    for name in (ownproc.PICTURE, *ownproc.TRACKS):                       # a part alone is no recording for the list
        assert not ownproc.part_path("x", name).endswith(tuple(recindex.VIDEO_EXTS))


@pytest.mark.parametrize("step, code, kind", [
    ("encoder", -2147467259, "encoder"), ("recording", -2147024784, "full"), ("folder", -2147024893, "folder"),
    ("recording", -2005270523, "card")])                                 # E_FAIL, disk full, path not found, device removed
def test_what_a_failed_call_means(step, code, kind):
    assert ownproc.trouble_of(step, wincom.ComError("Call", code)).kind == kind


def test_an_id_is_the_one_of_the_windows_sdk():
    assert bytes(wincom.guid("00000000-0000-0000-c000-000000000046").bytes) == bytes(8) + b"\xc0" + bytes(6) + b"\x46"
    assert wincom.iid("IUnknown") == wincom.guid("00000000-0000-0000-C000-000000000046")
    for interface, (_, places) in wincom.INTERFACES.items():
        assert wincom.iid(interface) and len(set(places.values())) == len(places)
    for name in wincom.MF:
        assert wincom.mf(name)


# ------------------------------------------------------------------ Discord's window
@pytest.fixture
def windows(monkeypatch):
    """{window: (title, process id)} instead of the desktop's; asked = the windows whose process was asked for."""
    there, asked = {}, []

    def following(_parent, after, cls, _title):
        assert cls == ownproc.DISCORD_CLASS
        return next((w for w in sorted(there) if w > (after or 0)), None)

    def text(window, buffer, _size):
        buffer.value = there[window][0]

    def process(window, out):
        asked.append(window)
        out._obj.value = there[window][1]
    monkeypatch.setattr(ownproc, "_next_window", following)
    monkeypatch.setattr(ownproc, "_window_text", text)
    monkeypatch.setattr(ownproc, "_window_process", process)
    return there, asked


def test_only_a_window_of_discord_is_asked_for_its_process(windows):
    there, asked = windows
    there.update({1: ("DeadByDaylight  ", 11), 2: ("Discord fans - Browser", 12), 3: ("#general | Friends - Discord", 13), 4: ("", 14)})
    assert ownproc.discord_pid() == 13 and asked == [3]
    del there[3]
    assert ownproc.discord_pid(13) == 0


def test_the_discord_that_is_known_stays_while_it_has_a_window(windows):
    there, _ = windows
    there.update({1: ("Discord", 21), 2: ("Friends - Discord PTB", 22)})
    assert ownproc.discord_pid() == 21 and ownproc.discord_pid(22) == 22


def test_without_a_track_of_its_own_discord_is_still_kept_out():
    clock = ownproc.Clock()
    pc, discord = ownproc.Track("pc", "", clock), ownproc.Track("discord", "", clock)
    assert pc.wanted() == (ownproc.ALL_BUT_PROCESS, os.getpid()) and discord.wanted() is None
    clock.discord = 77
    assert pc.wanted() == (ownproc.ALL_BUT_PROCESS, 77) and discord.wanted() == (ownproc.ONLY_PROCESS, 77)


# ------------------------------------------------------------------ the role
def test_the_role_loads_nothing_but_the_standard_library():
    """Started as Fog Scout starts it, told nothing: it ends. Then with the packages of this Python in reach: none is loaded."""
    p = subprocess.run([*ownrec.command()], cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    assert p.returncode == (0 if sys.platform == "win32" else 2) and not p.stdout
    p = subprocess.run([sys.executable, "-X", "importtime", "-m", "fogscout", "--own-recording"], cwd=ROOT, stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=120)
    loaded = {line.split("|")[-1].strip() for line in p.stderr.decode(errors="replace").splitlines() if line.startswith("import time:")}
    assert "fogscout.ownproc" in loaded
    assert not {m.split(".")[0] for m in loaded} & {"PySide6", "cv2", "numpy", "onnxruntime", "PIL", "mss"}


# ------------------------------------------------------------------ what it may ask of Windows
ALLOWED = {
    "kernel32": {"WaitForSingleObject", "CreateEventW", "SetEvent", "CloseHandle", "GetCurrentThread", "GetThreadPriority",
                 "SetThreadPriority", "SetPriorityClass"},
    "ntdll": {"NtGetNextThread"},
    "gdi32": {"D3DKMTSetProcessSchedulingPriorityClass"},
    "user32": {"IsWindow", "FindWindowExW", "GetWindowTextW", "GetWindowThreadProcessId"},
    "combase": {"RoInitialize", "RoGetActivationFactory", "WindowsCreateString"},
    "ole32": {"CoCreateInstance"},
    "d3d11": {"D3D11CreateDevice", "CreateDirect3D11DeviceFromDXGIDevice"},
    "mfplat": {"MFStartup", "MFCreateDXGIDeviceManager", "MFCreateVideoSampleAllocatorEx", "MFCreateMemoryBuffer", "MFCreateSample",
               "MFCreateAttributes", "MFCreateMediaType"},
    "mfreadwrite": {"MFCreateSinkWriterFromURL"},
    "mmdevapi": {"ActivateAudioInterfaceAsync"},
}
OTHERS_PROCESS = ("OpenProcess", "OpenThread", "NtOpenProcess", "NtOpenThread", "NtGetNextProcess", "ReadProcessMemory",
                  "CreateToolhelp32Snapshot", "EnumProcesses", "EnumProcessModules", "NtQuerySystemInformation", "NtQueryInformationProcess",
                  "WTSEnumerateProcessesW", "DuplicateHandle", "SetWindowsHookExW", "SetWinEventHook")


def text_of(name):
    with open(os.path.join(PACKAGE, name), encoding="utf-8") as fh:
        return fh.read()


def tree_of(name):
    return ast.parse(text_of(name))


def modules():
    return sorted(f for f in os.listdir(PACKAGE) if f.endswith(".py"))


def without_docs(tree):
    docs = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)}
    return [n for n in ast.walk(tree) if id(n) not in docs]


def names_in(node):
    """What this node names: a name, an attribute, or a text that is one."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
        return node.value if isinstance(node.value, str) else node.value.decode("latin-1")
    return ""


def test_every_windows_function_of_the_recording_is_on_this_list():
    found = {}
    for name in ("ownproc.py", "wincom.py"):
        for n in ast.walk(tree_of(name)):
            if not isinstance(n, ast.Call):
                continue
            called = names_in(n.func)
            if called == "function":
                library, function = n.args[0], n.args[1]
                assert isinstance(library, ast.Constant) and isinstance(function, ast.Constant), (name, n.lineno)
                found.setdefault(library.value, set()).add(function.value)
            elif called == "dll":                              # only function() itself asks for a library by a name it was given
                assert name == "wincom.py" and isinstance(n.args[0], ast.Name) and n.args[0].id == "library"
            assert called not in ("windll", "oledll", "LoadLibrary", "CDLL", "OleDLL", "PyDLL", "getattr"), (name, n.lineno)
    assert found == ALLOWED


def test_only_the_recording_uses_these_calls():
    for name in modules():
        if name in ("ownproc.py", "wincom.py") or "wincom" not in text_of(name):
            continue
        for n in ast.walk(tree_of(name)):
            if isinstance(n, ast.ImportFrom):
                assert "wincom" not in [n.module or "", *(a.name for a in n.names)], name
            elif isinstance(n, ast.Import):
                assert not any("wincom" in a.name for a in n.names), name


def test_no_other_process_is_opened_or_listed():
    for name in ("ownproc.py", "wincom.py", "ownrec.py"):
        assert not [(n.lineno, names_in(n)) for n in without_docs(tree_of(name)) if names_in(n) in OTHERS_PROCESS], name


def places_of(wanted):
    """(module, function) of every place that names ``wanted``."""
    out = []
    for name in modules():
        if wanted not in text_of(name):
            continue
        tree = tree_of(name)
        inside = {}
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for n in ast.walk(fn):
                    inside[id(n)] = fn.name
        out += [(name, inside.get(id(n), "")) for n in without_docs(tree) if names_in(n) == wanted]
    return out


def test_a_windows_process_id_is_asked_for_in_one_function_only():
    assert places_of("GetWindowThreadProcessId") == [("ownproc.py", "")]                       # where it is declared …
    assert places_of("_window_process") == [("ownproc.py", ""), ("ownproc.py", "discord_pid")]      # … and used
    tree = next(n for n in tree_of("ownproc.py").body if isinstance(n, ast.FunctionDef) and n.name == "discord_pid")
    asked = [n for n in ast.walk(tree) if isinstance(n, ast.If) and "_window_process" in {names_in(x) for x in ast.walk(n)}]
    assert len(asked) == 1 and names_in(asked[0].test.func.value) == "DISCORD_TITLE"           # only behind the look at its title


def test_only_threads_of_this_process_are_named():
    assert places_of("NtGetNextThread") == [("ownproc.py", "")]
    assert sorted(places_of("_next_thread")) == [("ownproc.py", ""), ("ownproc.py", "lift_driver_threads")]
    calls = [n for n in ast.walk(tree_of("ownproc.py")) if isinstance(n, ast.Call) and names_in(n.func) == "_next_thread"]
    assert [names_in(n.args[0]) for n in calls] == ["THIS_PROCESS"]
    assert ownproc.THIS_PROCESS == -1                                                          # the caller, whoever it is
    assert [p for p in places_of("THIS_PROCESS") if p[1] == ""] == [("ownproc.py", "")]        # set once
