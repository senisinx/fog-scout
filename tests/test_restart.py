"""Restart after "Aktualisieren und neu starten": wait for the program to end, then start.bat."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import restart  # noqa: E402

ROOT = r"C:\Users\Player\Desktop\fog-scout"


def test_start_command_runs_start_bat_minimised():
    cmd = restart.start_command()
    # 1.8.45: start.bat from the working directory – the folder ("&", "%") never on cmd's command line
    assert cmd.endswith(' /d /c start "" /min ' + cmd.split(' /d ', 1)[0] + ' /d /c .\\start.bat')   # 1.38.57: /d


def test_the_helper_starts_in_the_program_folder(monkeypatch):
    calls = []
    monkeypatch.setattr(restart.subprocess, "Popen", lambda cmd, **kw: calls.append((cmd, kw["cwd"])))
    assert restart.wait_and_start(r"C:\Spiele & Tools\fog-scout", running=lambda: False)
    assert calls == [(restart.start_command(), r"C:\Spiele & Tools\fog-scout")]


def test_helper_is_the_program_itself():
    assert restart.helper_args("pythonw.exe") == ["pythonw.exe", "-m", "fogscout", "--restart"]


def test_waits_until_the_program_has_ended(monkeypatch):
    monkeypatch.setattr(restart.time, "sleep", lambda s: None)
    monkeypatch.setenv("DBDMS_UPDATED", "1")          # the program was started by start.bat after an update
    states = iter([True, True, False])
    started = []
    assert restart.wait_and_start(ROOT, running=lambda: next(states), run=lambda cmd, env: started.append(env))
    assert len(started) == 1 and started[0]["DBDMS_FORCE_UPDATE"] == "1"     # installs even if start update is off
    assert "DBDMS_UPDATED" not in started[0]                                  # else start.bat skips the update


def test_never_starts_a_second_copy(monkeypatch):
    monkeypatch.setattr(restart.time, "sleep", lambda s: None)
    clock = iter(range(0, 1000, 5))
    monkeypatch.setattr(restart.time, "time", lambda: next(clock))
    started = []
    told = []
    assert not restart.wait_and_start(ROOT, timeout=30, running=lambda: True, run=lambda c, e: started.append(c),
                                      stuck=lambda: told.append(1))
    assert started == [] and told == [1]          # 1.65.1: says so instead of silently giving up


def test_plain_restart_does_not_force_the_update(monkeypatch):
    """Switching Tk ↔ Qt restarts without pulling updates the user switched off."""
    monkeypatch.setenv("DBDMS_FORCE_UPDATE", "1")
    started = []
    assert restart.helper_args("p.exe", update=False)[-1] == "--no-update"
    assert restart.wait_and_start(ROOT, running=lambda: False, run=lambda cmd, env: started.append(env), update=False)
    assert "DBDMS_FORCE_UPDATE" not in started[0]


def test_the_end_skips_the_libraries_own_clean_up():
    """FSC-0145: ExitProcess (os._exit on Windows) ran it with the other threads gone, and it crashed now and then."""
    import subprocess
    code = ("import os, sys, threading, time; sys.path.insert(0, sys.argv[1]); from fogscout import restart\n"
            "real = os._exit\n"
            "def told(code): print('os._exit', flush=True); real(code)\n"
            "os._exit = told\n"
            "threading.Thread(target=time.sleep, args=(60,)).start()\n"
            "print('saved', flush=True); restart.end_now(7)")
    p = subprocess.run([sys.executable, "-c", code, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],
                       capture_output=True, text=True, timeout=50)
    assert p.returncode == 7, p.stderr
    assert p.stdout.split() == (["saved"] if sys.platform == "win32" else ["saved", "os._exit"])


def test_the_program_ends_only_through_end_now():
    """… and only this very process: the one call has the handle every process has for itself."""
    import re
    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout")
    exits, ends = [], []
    for name in sorted(os.listdir(folder)):
        if name.endswith(".py"):
            with open(os.path.join(folder, name), encoding="utf-8") as fh:
                text = fh.read()
            exits += [name] * len(re.findall(r"^\s*[^#\n]*\bos\._exit\b", text, re.M)) if name != "restart.py" else []
            ends += re.findall(r"^.*TerminateProcess.*$", text, re.M)
    assert set(exits) == {"ownproc.py"}            # the recording's own process: no Qt in it
    assert len(ends) == 1, ends
    with open(os.path.join(folder, "restart.py"), encoding="utf-8") as fh:
        assert "end(ctypes.c_void_p(-1), code)" in fh.read()
