"""1.61.10: the time limit of a git call holds on Windows too, where git is a small program that starts the real one, and
that one starts another for https. A server on this PC that takes the connection and never says a word."""
import shutil
import socket
import threading
import time

import pytest
import test_update
from test_update import git, up
from test_update_broken import windows

_own_git_world = test_update._own_git_world                        # its fixture shields every git call here too
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
GIVE_UP = 25                                                       # s; only so that a failing test comes to an end


@pytest.fixture
def silent():
    """(port, came, left, let go): ``came`` = somebody is connected, ``left`` = the other side ended it, not this one."""
    came, left, free = threading.Event(), threading.Event(), threading.Event()
    server = socket.create_server(("127.0.0.1", 0))
    server.settimeout(GIVE_UP)

    def serve():
        try:
            conn, _addr = server.accept()
        except OSError:
            return
        with conn:
            came.set()
            conn.settimeout(0.2)
            for _ in range(GIVE_UP * 5):
                if free.is_set():
                    return
                try:
                    if not conn.recv(4096):
                        break
                except TimeoutError:
                    continue
                except OSError:
                    break
            else:
                return
            left.set()
    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    yield server.getsockname()[1], came, left, free
    free.set()
    server.close()
    thread.join(10)


def _fetch(folder, port):
    git(folder, "init", "-q")
    return up._git(str(folder), "fetch", "--quiet", f"https://127.0.0.1:{port}/x.git", timeout=8)


@windows
def test_a_silent_server_does_not_hold_the_start_and_no_git_stays_behind(tmp_path, silent):
    port, came, left, _free = silent
    code, said = _fetch(tmp_path, port)
    assert came.is_set() and code == 1 and "timed out" in said, said
    assert left.wait(10)                                           # the git that held the connection is gone as well


@windows
def test_the_limit_holds_even_when_the_git_behind_cannot_be_ended(tmp_path, monkeypatch, silent):
    port, came, left, _free = silent
    monkeypatch.setattr(up, "_end_tree", lambda pid: None)
    began = time.monotonic()
    code, said = _fetch(tmp_path, port)
    took = time.monotonic() - began
    assert came.is_set() and code == 1 and "timed out" in said and not left.is_set(), said
    assert took < 20                                               # 8 s for git, END_WAIT for its output; else GIVE_UP
