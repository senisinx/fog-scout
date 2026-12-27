"""FSC-0024, TASK-004: an update that breaks off halfway is taken back, or the program does not start; and only one
update runs at a time. Real git repositories in a temp folder, on Windows with the real start.bat – with a program and a
pip of its own, so neither Fog Scout nor anything from the network is ever started."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

import pytest
import test_update
from test_update import git, head, up, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = "update_pending.json"
_own_git_world = test_update._own_git_world                        # its fixture shields every git call here too
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
windows = pytest.mark.skipif(sys.platform != "win32", reason="start.bat and Windows' file locks")

OLD = {".gitignore": ".venv/\nstarted.txt\npip.txt\n__pycache__/\n", "aaa.py": "a = 1\n", "zzz.py": "z = 1\n",
       "gone.py": "g = 1\n", "own.py": "o = 1\n", "requirements.txt": "x==1\n",
       "fogscout/__init__.py": '__version__ = "1.0.0"\n',
       "fogscout/__main__.py": "import os, sys\nfrom . import __version__\n"
                               "open('started.txt', 'a').write(__version__ + ' ' + ' '.join(sys.argv[1:]) + '\\n')\n"}
NEW = {"aaa.py": "a = 2\n", "zzz.py": "z = 2\n", "requirements.txt": "x==2\n", "new/deep.py": "n = 2\n",
       "fogscout/__init__.py": '__version__ = "2.0.0"\n'}


def _read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8", newline="") as fh:
        return fh.read().replace("\r\n", "\n")


@pytest.fixture
def folder(tmp_path):
    """The user's clone at version 1.0.0; 2.0.0 is out. With the real start.bat and update.py in both."""
    origin, dev, user = tmp_path / "origin.git", tmp_path / "dev", tmp_path / "user"
    git(tmp_path, "init", "--bare", "-b", "main", str(origin))
    git(tmp_path, "clone", str(origin), str(dev))
    bat = _read("start.bat")
    for name, text in {**OLD, "start.bat": bat, "fogscout/update.py": _read("fogscout/update.py")}.items():
        write(dev / name, text)
    git(dev, "add", "-A")
    git(dev, "commit", "-m", "first")
    git(dev, "push", "origin", "HEAD:main")
    git(tmp_path, "clone", "-c", "core.autocrlf=true", str(origin), str(user))
    git(user, "config", "protocol.allow", "never")
    git(user, "config", "protocol.file.allow", "always")
    for name, text in {**NEW, "start.bat": bat.replace("@echo off\n", "@echo off\nrem new new new\n", 1)}.items():
        write(dev / name, text)
    (dev / "gone.py").unlink()
    git(dev, "add", "-A")
    git(dev, "commit", "-m", "second")
    git(dev, "push", "origin", "HEAD:main")
    (user / ".venv").mkdir()
    return user


def _state(user):
    """Everything the update must bring back: branch, commit, index, every file that is not ignored."""
    return (git(user, "symbolic-ref", "HEAD").stdout, head(user), git(user, "ls-files", "-s").stdout,
            git(user, "status", "--porcelain").stdout,
            {str(p.relative_to(user)): p.read_bytes() for p in user.rglob("*")
             if p.is_file() and not {".git", ".venv", "__pycache__"} & set(p.relative_to(user).parts)})


def _new_bytes(user, name):
    """``name`` of the new version, written as git writes it into this folder."""
    return subprocess.run(["git", "cat-file", "--filters", f"origin/main:{name}"], cwd=user, check=True,
                          capture_output=True).stdout


def _put_new(user, *names):
    git(user, "fetch", "origin")
    for name in names:
        (user / name).parent.mkdir(exist_ok=True)
        (user / name).write_bytes(_new_bytes(user, name))


def _breaks(monkeypatch, act, answer=(1, "broke off")):
    """git's merge does only ``act()``; ``answer`` = what it says, or an exception: the updater itself ends there."""
    real = up._git

    def broken(root, *args, **kw):
        if args[0] != "merge":
            return real(root, *args, **kw)
        act()
        if isinstance(answer, BaseException):
            raise answer
        return answer
    monkeypatch.setattr(up, "_git", broken)
    return lambda: monkeypatch.setattr(up, "_git", real)


def _as_the_merge(user, *args):
    """git with the index the update's own merge works on (.git/index is locked meanwhile, for everybody)."""
    subprocess.run(["git", *args], cwd=user, check=True, capture_output=True,
                   env=dict(os.environ, GIT_INDEX_FILE=str(user / ".git" / up.OWN_INDEX)))


def _index_too(user):
    _put_new(user, *NEW, "start.bat")
    (user / "gone.py").unlink()
    _as_the_merge(user, "add", "-A")


HALFWAY = {
    "one file": lambda user: _put_new(user, "aaa.py"),
    "only start.bat": lambda user: _put_new(user, "start.bat"),
    "only the packages": lambda user: _put_new(user, "requirements.txt"),
    "a new file": lambda user: _put_new(user, "new/deep.py"),
    "a file the update deletes": lambda user: (user / "gone.py").unlink(),
    "a file taken away and not written": lambda user: (user / "zzz.py").unlink(),
    "every file and the index": _index_too,
}


@pytest.mark.parametrize("what", HALFWAY)
def test_an_update_that_breaks_off_leaves_the_old_version_whole(folder, monkeypatch, what):
    before = _state(folder)
    works = _breaks(monkeypatch, lambda: HALFWAY[what](folder))
    code, msg = up.update(str(folder))
    assert code == 1 and "alter Stand wiederhergestellt" in msg and "broke off" in msg, msg
    assert _state(folder) == before and not (folder / "new").exists() and not (folder / ".venv" / NOTE).exists()
    works()
    assert up.update(str(folder))[0] == 3 and git(folder, "status", "--porcelain").stdout == ""     # and the next one works


@windows
def test_a_file_windows_holds_open_does_not_leave_two_versions(folder):
    """The case that was seen: aaa.py new, zzz.py and HEAD old, „alter Stand bleibt“ – and never an update again."""
    before = _state(folder)
    with open(folder / "zzz.py", "rb"):                                   # Python opens without FILE_SHARE_DELETE
        code, msg = up.update(str(folder))
    assert code == 1 and "alter Stand wiederhergestellt" in msg, msg
    assert _state(folder) == before
    assert up.update(str(folder))[0] == 3 and (folder / "zzz.py").read_text() == "z = 2\n"


OWN = {
    "in a file of the update": ("aaa.py", b"mine = 3\n"),
    "in another file": ("own.py", b"mine = 3\n"),
    "a file only the new version has": ("new/deep.py", b"n ="),            # also: git ended while it wrote it
}


@pytest.mark.parametrize("what", OWN)
def test_an_own_change_meanwhile_is_kept_and_the_program_does_not_start(folder, monkeypatch, what):
    name, text = OWN[what]

    def act():
        _put_new(folder, "zzz.py", "start.bat")
        (folder / name).parent.mkdir(exist_ok=True)
        (folder / name).write_bytes(text)
    works = _breaks(monkeypatch, act)
    code, msg = up.update(str(folder))
    assert code == 4 and "git stash" in msg, msg
    assert (folder / name).read_bytes() == text and (folder / "zzz.py").read_text() == "z = 1\n"
    works()
    code, msg = up.update(str(folder))                                    # not waved through as „eigene Änderungen“
    assert code == 4 and (folder / name).read_bytes() == text and head(folder) != head(folder.parent / "dev"), msg
    git(folder, "stash", "-u")                                            # as the instructions say
    assert up.update(str(folder))[0] == 3 and not (folder / ".venv" / NOTE).exists()


def test_a_file_that_was_there_before_the_update_is_never_deleted(folder, monkeypatch):
    """Own, untracked – and by chance the same as in the new version: git refuses the update, the file stays."""
    _put_new(folder, "new/deep.py")
    before = _state(folder)
    _breaks(monkeypatch, lambda: _put_new(folder, "aaa.py"))
    assert up.update(str(folder))[0] == 1 and _state(folder) == before


@pytest.mark.parametrize("name", ["new/deep.py", "fogscout/__init__.py"])
def test_nothing_is_touched_through_a_folder_that_leads_elsewhere(folder, tmp_path, monkeypatch, dir_link, name):
    """CR-001: a folder swapped for a junction – what lies behind it is not the program's, even with the same content."""
    other, own = tmp_path / "elsewhere", folder / os.path.dirname(name)

    def act():
        _put_new(folder, name)
        own.rename(other)
        dir_link(other, own)
    _breaks(monkeypatch, act)
    git(folder, "fetch", "origin")
    want = _new_bytes(folder, name)
    code, msg = up.update(str(folder))
    assert code == 4 and (other / os.path.basename(name)).read_bytes() == want, msg


@pytest.mark.parametrize("age", [-86400, 0, 86400])                       # the clock says nothing about it
def test_an_update_the_computer_cut_off_is_taken_back_at_the_next_start(folder, monkeypatch, age):
    """Switched off in the middle: nobody is left to tidy up, and both locks stay behind – ours and that of our git."""
    before = _state(folder)
    lock = folder / ".git" / "index.lock"

    def act():
        _put_new(folder, "aaa.py", "start.bat", "new/deep.py")
        (folder / ".git" / (up.OWN_INDEX + ".lock")).write_bytes(b"")
    _cut_off(folder, monkeypatch, act)
    assert lock.read_bytes() == up.MARK
    os.utime(lock, (time.time() + age,) * 2)
    write(folder / "settings.json", json.dumps({"auto_update": False}))     # also when no update is looked for
    git(folder, "config", "core.excludesFile", str(folder / ".git" / "ignored"))
    write(folder / ".git" / "ignored", "settings.json\n")
    code, msg = up.update(str(folder))
    (folder / "settings.json").unlink()
    assert code == 1 and "alter Stand wiederhergestellt" in msg, msg
    assert _state(folder) == before and not lock.exists() and not (folder / ".venv" / NOTE).exists()
    assert not list((folder / ".git").glob(up.OWN_INDEX + "*"))
    assert up.update(str(folder))[0] == 3 and git(folder, "status", "--porcelain").stdout == ""


def test_cut_off_on_another_branch_the_index_follows_as_well(folder, monkeypatch):
    def act():
        git(folder, "branch", "mine")
        git(folder, "symbolic-ref", "HEAD", "refs/heads/mine")
        _as_the_merge(folder, "merge", "--ff-only", "origin/main")
    _cut_off(folder, monkeypatch, act)
    code, msg = up.update(str(folder))
    assert code == 1 and "Zweig" in msg and git(folder, "status", "--porcelain").stdout == "", msg


@pytest.mark.parametrize("step", ["before the first file", "the index not taken over", "the note gone, not the lock"])
def test_cut_off_at_its_other_steps_an_update_heals_as_well(folder, monkeypatch, step):
    if step == "before the first file":
        _cut_off(folder, monkeypatch, lambda: None)
    elif step == "the index not taken over":
        _cut_off(folder, monkeypatch, lambda: _as_the_merge(folder, "merge", "--ff-only", "origin/main"))
        assert head(folder) == head(folder.parent / "dev") and git(folder, "status", "--porcelain").stdout
    else:
        (folder / ".git" / "index.lock").write_bytes(up.MARK)
    code, msg = up.update(str(folder))
    assert code == (0 if step == "the index not taken over" else 3), msg
    assert git(folder, "status", "--porcelain").stdout == "" and head(folder) == head(folder.parent / "dev")
    assert not (folder / ".git" / "index.lock").exists() and not (folder / ".venv" / NOTE).exists()
    assert not list((folder / ".git").glob(up.OWN_INDEX + "*"))


@pytest.mark.parametrize("updater", ["gone", "there"])
def test_nothing_is_tidied_up_while_the_git_of_the_update_still_runs(folder, monkeypatch, updater):
    """cmd\\git.exe ended, or the updater itself: the git behind it goes on writing."""
    running = []
    monkeypatch.setattr(up, "GIT_WAIT", 0.3)

    def act():
        _put_new(folder, "aaa.py")
        with open(folder / ".venv" / up.RUN_FILE, "r+b") as fh:
            if sys.platform != "win32":
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)              # it is the parent's file here, not the one handed on
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            running.append(subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], stdin=fh))
    try:
        if updater == "gone":
            _cut_off(folder, monkeypatch, act)
        else:
            works = _breaks(monkeypatch, act, (1, "timed out"))
            assert up.update(str(folder))[0] == 4
            works()
        code, msg = up.update(str(folder))
        assert code == 4 and "arbeitet noch" in msg and (folder / "aaa.py").read_text() == "a = 2\n", msg
        assert (folder / ".git" / "index.lock").read_bytes() == up.MARK
    finally:
        for p in running:
            p.kill()
            p.wait(30)
    assert up.update(str(folder))[0] == 3 and git(folder, "status", "--porcelain").stdout == ""


def test_no_other_git_changes_the_index_during_an_update(folder, monkeypatch):
    said = []

    def act():
        said.append(subprocess.run(["git", "add", "own.py"], cwd=folder, capture_output=True, text=True))
    _breaks(monkeypatch, act)
    assert up.update(str(folder))[0] == 1 and said[0].returncode != 0 and "index.lock" in said[0].stderr
    assert not (folder / ".git" / "index.lock").exists()


# ------------------------------------------------------------------ TASK-005: the lock of another git is never ours to take
@pytest.fixture
def commit(folder, tmp_path):
    """``commit()``: the user's own „git commit -a“ with the editor open – it keeps the index locked until that closes."""
    editor, stop, running = tmp_path / "editor.py", tmp_path / "stop", []
    editor.write_text("import os, time\nend = time.time() + 60\n"
                      f"while time.time() < end and not os.path.exists({str(stop)!r}):\n    time.sleep(0.05)\n",
                      encoding="utf-8")
    env = dict(os.environ, GIT_EDITOR=f'"{sys.executable.replace(os.sep, "/")}" "{editor.as_posix()}"')

    def go():
        p = subprocess.Popen(["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "commit", "-a",
                              "--allow-empty"], cwd=folder, env=env, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        running.append(p)
        end = time.time() + 30
        while not (folder / ".git" / "index.lock").exists():
            assert p.poll() is None and time.time() < end
            time.sleep(0.02)
        return p
    yield go
    stop.touch()
    for p in running:
        p.wait(60)


def _cut_off(folder, monkeypatch, act):
    """An update that the computer ended in the middle of git's merge, which had done ``act()`` by then: nothing of the
    updater runs any more, not even its last words."""
    with monkeypatch.context() as m:
        _breaks(m, act, KeyboardInterrupt())
        m.setattr(up, "_let_go", lambda root: None, raising=False)
        with pytest.raises(KeyboardInterrupt):
            up.update(str(folder))


@pytest.mark.parametrize("when", ["next start", "during the update"])
def test_a_git_that_is_still_working_keeps_its_lock(folder, monkeypatch, commit, when):
    """Seen by the lead: after 12 seconds the lock of a „git commit -a“ with an open editor was gone."""
    theirs = []
    if when == "next start":
        _cut_off(folder, monkeypatch, lambda: _put_new(folder, "aaa.py"))
        if (folder / ".git" / "index.lock").exists():                # our own, left behind: the user took it away by hand
            (folder / ".git" / "index.lock").unlink()
        theirs.append(commit())
    else:
        real = up._write_note
        monkeypatch.setattr(up, "_write_note", lambda *a: real(*a) and bool(theirs.append(commit()) or True))
    old = head(folder)
    code, msg = up.update(str(folder))
    assert (folder / ".git" / "index.lock").exists() and theirs[0].poll() is None and head(folder) == old, msg
    assert code == (4 if when == "next start" else 1) and "index.lock" in msg, msg


@pytest.mark.parametrize("age", [3600, 60, 0, -3600])
@pytest.mark.parametrize("what", ["nothing", "one file", "a new file"])
def test_a_lock_nobody_can_say_is_ours_stays_whatever_its_time(folder, monkeypatch, what, age):
    lock = folder / ".git" / "index.lock"
    _cut_off(folder, monkeypatch, lambda: HALFWAY.get(what, lambda _user: None)(folder))
    lock.write_bytes(b"")
    os.utime(lock, (time.time() - age,) * 2)
    before = _state(folder)
    code, msg = up.update(str(folder))
    assert lock.read_bytes() == b"" and _state(folder) == before and "index.lock" in msg, msg
    assert code == (1 if what == "nothing" else 4), msg               # one whole version starts, two never do
    assert (folder / ".venv" / NOTE).exists() == (what != "nothing")
    lock.unlink()
    assert up.update(str(folder))[0] == 3 and git(folder, "status", "--porcelain").stdout == ""


@pytest.mark.parametrize("note", ["", "{", "[]", '{"old": 1}'])
def test_a_note_nobody_can_read_stops_the_start_until_the_folder_is_clean(folder, note):
    write(folder / ".venv" / NOTE, note)
    (folder / "aaa.py").write_text("half")
    assert up.update(str(folder))[0] == 4 and (folder / "aaa.py").read_text() == "half"
    git(folder, "checkout", "--", "aaa.py")
    assert up.update(str(folder))[0] == 3 and not (folder / ".venv" / NOTE).exists()


def test_a_merge_that_ended_late_but_whole_is_an_update(folder, monkeypatch):
    """The time limit strikes after git had finished: what counts is the folder."""
    _breaks(monkeypatch, lambda: _as_the_merge(folder, "merge", "--ff-only", "origin/main"), (1, "timed out"))
    git(folder, "fetch", "origin")
    code, msg = up.update(str(folder))
    assert code == 3 and "1.0.0 → 2.0.0" in msg, msg


# ------------------------------------------------------------------ start.bat itself
@pytest.fixture
def start(folder):
    """``start(*args)`` runs start.bat of the folder → (exit code, output, versions started, pip calls)."""
    shutil.rmtree(folder / ".venv")
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(folder / ".venv")], check=True, timeout=100)
    write(folder / ".venv" / "Lib" / "site-packages" / "pip" / "__main__.py",
          f"import sys\nopen({str(folder / 'pip.txt')!r}, 'a').write(' '.join(sys.argv) + '\\n')\n")
    write(folder / ".venv" / "installed.ok", "ok\n")

    def go(*args):
        for name in ("started.txt", "pip.txt"):
            (folder / name).unlink(missing_ok=True)
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("DBDMS_")}
        cmd = os.path.join(os.environ["SystemRoot"], "System32", "cmd.exe")
        r = subprocess.run([cmd, "/d", "/c", r".\start.bat", *args], cwd=folder, env=dict(env, DBDMS_LANG="de"),
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=100, creationflags=0x08000000)
        end = time.time() + (10 if r.returncode == 0 else 2)
        while time.time() < end and not (folder / "started.txt").exists():
            time.sleep(0.05)
        time.sleep(0.2)
        said = [(folder / n).read_text().splitlines() if (folder / n).exists() else [] for n in ("started.txt", "pip.txt")]
        return (r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"), *said)
    return go


@windows
def test_start_bat_after_an_update_as_before(start, folder):
    code, out, started, pip = start("tray")
    assert code == 0 and started == ["2.0.0 --tray"] and len(pip) == 1, out
    code, out, started, pip = start()
    assert code == 0 and started == ["2.0.0 "] and not pip, out


@windows
def test_start_bat_starts_the_old_version_after_an_update_that_broke_off(start, folder):
    with open(folder / "zzz.py", "rb"):
        code, out, started, _pip = start()
    assert code == 0 and started == ["1.0.0 "] and "wiederhergestellt" in out, out
    assert git(folder, "status", "--porcelain").stdout == ""


@windows
@pytest.mark.parametrize("args", [(), ("tray",), ("debug",)])
def test_start_bat_starts_nothing_from_two_versions(start, folder, monkeypatch, args):
    def act():
        _put_new(folder, "requirements.txt", "start.bat")
        (folder / "aaa.py").write_bytes(b"half")
    _breaks(monkeypatch, act)
    assert up.update(str(folder))[0] == 4
    code, out, started, pip = start(*args)
    assert code == 4 and not started and not pip and "git stash" in out, out
    git(folder, "stash", "-u")
    code, out, started, _pip = start(*args)
    assert started and started[0].startswith("2.0.0"), out


@windows
@pytest.mark.parametrize("script", ["", "def broken(:\n"])
def test_start_bat_stops_also_when_the_updater_itself_is_half_written(start, folder, script):
    """update.py is one of the files an update writes: it may say nothing at all, or end with 1."""
    write(folder / ".venv" / NOTE, "{}")
    (folder / "fogscout" / "update.py").write_text(script)
    code, out, started, pip = start()
    assert code == 4 and not started and not pip and "git stash" in out, out


@windows
def test_start_bat_waits_for_a_key_before_its_window_closes(folder):
    line = next(t for t in _read("start.bat").splitlines() if "fogscout\\update.py\" &" in t)
    stop = line.index("pause")
    assert line.index("errorlevel 4") < stop < line.index("exit /b 4") < line.index("errorlevel 3")


# ------------------------------------------------------------------ two starts at once
FIRST = '''import importlib.util, os, sys, time
spec = importlib.util.spec_from_file_location("update", sys.argv[1]); up = importlib.util.module_from_spec(spec)
spec.loader.exec_module(up)
real, at = up._git, sys.argv[2]
def slow(root, *args, **kw):
    if args[0] == "merge" and at == "before": wait()
    answer = real(root, *args, **kw)
    if args[0] == "merge" and at == "after": wait()
    return answer
def wait():
    open(sys.argv[3], "w").close()
    while not os.path.exists(sys.argv[3] + ".go"): time.sleep(0.02)
up._git = slow
sys.exit(up.main([]))
'''


@pytest.fixture
def first(folder, tmp_path):
    """``first(at)``: a real first start that stands still right before or after git's merge → (process, let it go on)."""
    script, there, running = tmp_path / "first.py", tmp_path / "there", []
    script.write_text(FIRST, encoding="utf-8")

    def go(at):
        p = subprocess.Popen([sys.executable, str(script), str(folder / "fogscout" / "update.py"), at, str(there)],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        running.append(p)
        end = time.time() + 60
        while not there.exists():
            assert p.poll() is None and time.time() < end, p.communicate()[0]
            time.sleep(0.02)
        return p, (tmp_path / "there.go").touch
    yield go
    for p in running:
        p.kill()
        p.communicate()


def _second(folder):
    return subprocess.Popen([sys.executable, str(folder / "fogscout" / "update.py")], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, env=dict(os.environ, DBDMS_LANG="de", PYTHONIOENCODING="utf-8"))


@pytest.mark.parametrize("at", ["before", "after"])
def test_a_second_start_waits_and_begins_anew_when_start_bat_changed(folder, first, at):
    """„after“: the first one has replaced start.bat already when the second one begins – cmd of the second may have read
    the old one, but update.py sees only the new: that much stays open. „before“: it changes while the second waits."""
    one, go_on = first(at)
    old, two = head(folder), _second(folder)
    time.sleep(2)
    assert two.poll() is None, two.communicate()[0].decode("utf-8", "replace")        # waits …
    assert head(folder) == old                                                        # … and touches nothing
    go_on()
    out = two.communicate(timeout=60)[0].decode("utf-8", "replace")
    assert one.wait(60) == 3
    assert two.returncode == (3 if at == "before" else 0), out
    assert git(folder, "status", "--porcelain").stdout == "" and head(folder) == head(folder.parent / "dev")


def test_the_lock_ends_with_its_process(folder, first):
    one, _go_on = first("before")
    one.kill()
    one.wait(30)
    begun = time.time()
    two = _second(folder)
    out = two.communicate(timeout=60)[0].decode("utf-8", "replace")
    assert two.returncode == 3 and time.time() - begun < 30, out


def _module(folder):
    spec = importlib.util.spec_from_file_location("update_of_the_folder", folder / "fogscout" / "update.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod._harden_own_environment = lambda: []                            # it is this test's environment
    return mod


def test_a_start_that_waited_in_vain_starts_nothing_from_the_middle_of_an_update(folder, first, monkeypatch):
    one, _go_on = first("before")
    mod = _module(folder)
    monkeypatch.setattr(mod, "LOCK_WAIT", 1)
    before = _state(folder)
    assert mod.main([]) == 4 and _state(folder) == before
    ran = []
    monkeypatch.setattr(mod.subprocess, "run", lambda *a, **kw: ran.append(a))
    assert mod.main(["--deps"]) == 0 and not ran                           # nor two pips side by side


@pytest.mark.parametrize("what", ["changed", "unreadable", "gone"])
@pytest.mark.parametrize("ends", ["nothing new", "skipped", "crashed"])
def test_whatever_the_check_says_a_changed_start_bat_is_begun_anew(folder, monkeypatch, what, ends):
    mod = _module(folder)

    def other(root, *_a):
        bat = folder / "start.bat"
        bat.unlink()
        if what == "changed":
            bat.write_text("echo other\n")
        elif what == "unreadable":
            bat.mkdir()
        if ends == "crashed":
            raise RuntimeError("x")
        return (0, "") if ends == "nothing new" else (1, "x")
    monkeypatch.setattr(mod, "update", other)
    assert mod.main([]) == 3
