"""FSC-0038: what an update does with files that are not its own, with one git had only begun to write, and what start.bat
and the texts say then. The same throwaway repositories as test_update_broken.py; start.bat only with its dummy program."""
import os
import re
import subprocess
import sys
import time

import pytest
import test_update
import test_update_broken
from test_update import git, head, up, write
from test_update_broken import NEW, NOTE, _breaks, _cut_off, _put_new, _read, _state, windows

_own_git_world = test_update._own_git_world                        # its fixture shields every git call here too
folder, start = test_update_broken.folder, test_update_broken.start                                 # the fixtures


def _free(folder) -> bool:
    """No update is open any more: neither the note nor our lock is left."""
    return not (folder / ".venv" / NOTE).exists() and not (folder / ".git" / "index.lock").exists()


def _same(a, b) -> bool:
    return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))


def _publish(folder, files=(), gone=(), chmod=()):
    """One more version on main."""
    dev = folder.parent / "dev"
    for name, text in dict(files).items():
        write(dev / name, text)
    for name in gone:
        (dev / name).unlink()
    git(dev, "add", "-A")
    for name in chmod:
        git(dev, "update-index", "--chmod=+x", name)
    git(dev, "commit", "-m", "next")
    git(dev, "push", "origin", "HEAD:main")


def _publish_names(folder, entries, gone=()):
    """A version with names or kinds of entries this disk could not hold: only in git, never in a folder."""
    dev = folder.parent / "dev"
    git(dev, "config", "core.ignorecase", "false")
    if gone:
        git(dev, "rm", "-q", "--cached", *gone)
    for n, (name, mode) in enumerate(entries):
        blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=dev, input=b"other %d\n" % n, check=True,
                              capture_output=True).stdout.decode().strip()
        git(dev, "update-index", "--add", "--cacheinfo", f"{mode},{head(dev) if mode == '160000' else blob},{name}")
    git(dev, "commit", "-m", "names")
    git(dev, "push", "origin", "HEAD:main")


def _calls(monkeypatch):
    real, seen = up._git, []
    monkeypatch.setattr(up, "_git", lambda root, *a, **kw: seen.append(a[0]) or real(root, *a, **kw))
    return seen


# ------------------------------------------------------------------ 1: looked at before anything is touched
@pytest.mark.parametrize("ignored", [True, False])
def test_a_file_in_the_way_stays_and_is_named(folder, monkeypatch, ignored):
    if ignored:
        write(folder / ".git" / "info" / "exclude", "new/\n")
    write(folder / "new" / "deep.py", "mine")
    before, seen = _state(folder), _calls(monkeypatch)
    for _ in range(2):
        code, msg = up.update(str(folder))
        assert code == 1 and "new/deep.py" in msg and "wegräumen" in msg, msg
        assert _state(folder) == before and _free(folder)
    assert "merge" not in seen and "hash-object" not in seen                       # not even read: it may be huge
    (folder / "new" / "deep.py").unlink()
    assert up.update(str(folder))[0] == 3


@pytest.mark.parametrize("mode", ["120000", "160000"])
def test_a_link_or_submodule_is_not_begun(folder, monkeypatch, mode):
    _publish_names(folder, [("lnk", mode)])
    before, seen = _state(folder), _calls(monkeypatch)
    code, msg = up.update(str(folder))
    assert code == 1 and "lnk" in msg and _state(folder) == before and _free(folder) and "merge" not in seen, msg


@pytest.mark.parametrize("name", ["x:foo.py", "x:/foo.py", "aux.foo.py"])
def test_a_name_windows_cannot_have_ends_the_update_and_does_not_hang(folder, name):
    dev = folder.parent / "dev"
    blob = git(dev, "rev-parse", "HEAD:own.py").stdout.strip()

    def tree(*lines):
        return subprocess.run(["git", "mktree"], cwd=dev, input=("\n".join(lines) + "\n").encode(), check=True,
                              capture_output=True).stdout.decode().strip()
    own = f"040000 tree {tree(f'100644 blob {blob}{chr(9)}foo.py')}\tx:" if "/" in name else f"100644 blob {blob}\t{name}"
    top = tree(*git(dev, "ls-tree", "HEAD").stdout.splitlines(), own)
    commit = git(dev, "commit-tree", top, "-p", "HEAD", "-m", "x").stdout.strip()
    git(dev, "push", "origin", commit + ":refs/heads/main")
    before = _state(folder)
    run = ("import os, sys, test_update as t\nt.up._run_merge = lambda *a: os._exit(8)\n"
           "code, msg = t.up.update(sys.argv[1])\nprint(ascii(msg))\nsys.exit(code if 'foo.py' in msg else 9)")
    r = subprocess.run([sys.executable, "-c", run, str(folder)], cwd=os.path.dirname(__file__), timeout=30,
                       capture_output=True, text=True)
    assert r.returncode == 1 and _state(folder) == before and _free(folder), r.stdout + r.stderr


@pytest.mark.parametrize("names", [("Aa.py", "aa.py"), ("qq", "QQ/x"), ("AAA.py",), ("dir/A.py", "Dir/a.py")])
def test_two_names_that_are_one_here_wait_for_the_next_version(folder, names):
    git(folder, "config", "core.ignorecase", "true")
    _publish_names(folder, [(n, "100644") for n in names])
    before = _state(folder)
    for _ in range(2):
        code, msg = up.update(str(folder))
        assert code == 1 and _state(folder) == before and _free(folder), msg
    _publish_names(folder, [], gone=names)
    assert up.update(str(folder))[0] == 3 and git(folder, "status", "--porcelain").stdout == ""


@pytest.mark.parametrize("new,gone", [("Own.py", ["own.py"]), ("own.py/z.py", ["own.py"]),
                                      ("fogscout", ["fogscout/__init__.py", "fogscout/__main__.py", "fogscout/update.py"])])
def test_what_the_update_takes_away_itself_is_not_in_its_way(folder, new, gone):
    _publish_names(folder, [(new, "100644")], gone)
    code, msg = up.update(str(folder))
    assert code == 3 and git(folder, "status", "--porcelain").stdout == "", msg


# ------------------------------------------------------------------ 2: looked at again before every try
@pytest.mark.parametrize("how,name,code", [("replace", "aaa.py", 4), ("remove", "new/deep.py", 4),
                                           ("remove", ".git/index.lock", None), ("replace", ".git/index", 4)])
def test_what_comes_between_two_tries_stays(folder, monkeypatch, how, name, code):
    """The first try fails (a virus scanner), and before the second something else is there: a file of the user's, or the
    lock of another git."""
    ours = name.startswith(".git")
    real, tries, index = getattr(os, how), [], folder / ".git" / "index"
    foreign, before = folder / ".git" / "index.lock" if ours else folder / name, index.read_bytes()

    def call(*args):
        if _same(args[-1], folder / name):
            tries.append(1)
            if len(tries) == 1:
                foreign.write_bytes(b"MINE")
                raise PermissionError(13, "in use")
        return real(*args)
    with monkeypatch.context() as m:
        if not ours:
            _breaks(m, lambda: _put_new(folder, name))
        m.setattr(os, how, call)
        got, msg = up.update(str(folder))
    assert tries and foreign.read_bytes() == b"MINE" and code in (None, got), msg
    if name == ".git/index":
        assert index.read_bytes() == before
    if name == "new/deep.py":                                             # the old version is whole beside it: next time
        assert up.update(str(folder))[0] == 1 and foreign.read_bytes() == b"MINE"


# ------------------------------------------------------------------ 3: the file git had only begun to write
def _until(folder, name, data):
    """As git leaves it: first what it deletes, then one file after the other by name; ``name`` only begun."""
    git(folder, "fetch", "origin")
    (folder / "gone.py").unlink(missing_ok=True)
    _put_new(folder, *(n for n in [*NEW, "start.bat"] if n < name))
    (folder / name).parent.mkdir(exist_ok=True)
    (folder / name).write_bytes(data)


@pytest.mark.parametrize("name,data", [("aaa.py", b""), ("zzz.py", b""), ("zzz.py", b"z ="), ("zzz.py", b"z = 2\r"),
                                       ("new/deep.py", b""), ("new/deep.py", b"n = 2\r"), ("requirements.txt", b"x")])
@pytest.mark.parametrize("locked_first", [False, True])
def test_the_file_git_had_begun_is_taken_back(folder, monkeypatch, name, data, locked_first):
    before = _state(folder)
    _cut_off(folder, monkeypatch, lambda: _until(folder, name, data))
    if locked_first:                                                     # the others are the proof: they must wait for it
        half = _state(folder)[4]
        with monkeypatch.context() as m:
            for how in ("remove", "replace"):
                def no(*args, real=getattr(os, how)):
                    if _same(args[-1], folder / name):
                        raise PermissionError(13, "in use")
                    return real(*args)
                m.setattr(os, how, no)
            m.setattr(up.time, "sleep", lambda s: None)
            assert up.update(str(folder))[0] == 4 and _state(folder)[4] == half
    code, msg = up._finish_earlier(str(folder))
    assert code == 1 and "wiederhergestellt" in msg and _state(folder) == before and _free(folder), msg
    assert up.update(str(folder))[0] == 3


ALL_BUT_ZZZ = [n for n in [*NEW, "start.bat"] if n != "zzz.py"]
NOT_GITS = {                                     # what is done by then, the file(s) with something else in them, exit code
    "an old one lies between": (["aaa.py"], {"zzz.py": b""}, 4),
    "an old one lies between, a new name": (["aaa.py"], {"new/deep.py": b""}, 1),
    "only the deleted one is done": (["gone.py"], {"zzz.py": b""}, 4),
    "two are empty": (["gone.py", "aaa.py", "fogscout/__init__.py", "new/deep.py"],
                      {"requirements.txt": b"", "zzz.py": b""}, 4),
    "a later one is done": (["gone.py", "zzz.py"], {"aaa.py": b""}, 4),
    "a later one is done, a new name": (["gone.py", "aaa.py", "fogscout/__init__.py", "zzz.py"], {"new/deep.py": b""}, 1),
    "nothing is done": ([], {"aaa.py": b""}, 4),
    "nothing is done, a new name": ([], {"new/deep.py": b""}, 1),
    "other words": (["gone.py", *ALL_BUT_ZZZ], {"zzz.py": b"q ="}, 4),
    "more than the new one": (["gone.py", *ALL_BUT_ZZZ], {"zzz.py": b"z = 2\r\nmine"}, 4),
}


@pytest.mark.parametrize("what", NOT_GITS)
def test_a_file_git_cannot_have_begun_stays(folder, monkeypatch, what):
    done, own, want = NOT_GITS[what]

    def act():
        _put_new(folder, *(n for n in done if n != "gone.py"))
        if "gone.py" in done:
            (folder / "gone.py").unlink()
        for name, data in own.items():
            (folder / name).parent.mkdir(exist_ok=True)
            (folder / name).write_bytes(data)
    _cut_off(folder, monkeypatch, act)
    for _ in range(2):                                       # the second start has less proof, never more
        code, msg = up._finish_earlier(str(folder)) or (0, "")
        assert {n: (folder / n).read_bytes() for n in own} == own and code in (want, 0), msg
        assert code == want or want == 1 and _free(folder)
    if want == 1:
        code, msg = up.update(str(folder))
        assert code == 1 and "new/deep.py" in msg and (folder / "new" / "deep.py").read_bytes() == b"", msg


@pytest.mark.parametrize("data", [b"", b"a"])
def test_a_file_shortened_right_before_the_merge_stays(folder, monkeypatch, data):
    real = up._run_merge
    monkeypatch.setattr(up, "_run_merge", lambda *a: ((folder / "aaa.py").write_bytes(data), real(*a))[1])
    assert up.update(str(folder))[0] == 4 and (folder / "aaa.py").read_bytes() == data


@pytest.mark.parametrize("before_it", ["the same bytes only", "the same bytes and a new one"])
def test_a_file_with_the_same_bytes_in_both_versions_says_nothing(folder, monkeypatch, before_it):
    """Only its mode changed: neither a proof that git was past it nor that git was not."""
    assert up.update(str(folder))[0] == 3
    proof = before_it != "the same bytes only"
    _publish(folder, {"zzz.py": "z = 3\n", **({"aaa.py": "a = 3\n"} if proof else {})}, chmod=["own.py"])
    before = _state(folder)

    def act():
        if proof:
            _put_new(folder, "aaa.py")
        (folder / "zzz.py").write_bytes(b"")
    _cut_off(folder, monkeypatch, act)
    code, msg = up._finish_earlier(str(folder))
    if proof:
        assert code == 1 and _state(folder) == before and _free(folder), msg
    else:
        assert code == 4 and (folder / "zzz.py").read_bytes() == b"", msg


@windows
@pytest.mark.parametrize("kind", ["new", "changed"])
def test_a_real_git_ended_while_it_writes_a_big_file(folder, kind):
    import ctypes
    big, text = folder / "mmm.txt", "0123456789 abcdefghijklmnopqrstuvwxyz\n" * 900_000
    if kind == "changed":
        _publish(folder, {"mmm.txt": "small\n"})
        assert up.update(str(folder))[0] == 3
    _publish(folder, {"aaa.py": "a = 4\n", "zzz.py": "z = 4\n", "mmm.txt": text})

    def size():
        try:
            return os.stat(big).st_size                      # git takes the old one away for a moment
        except OSError:
            return 0
    before, was, old = _state(folder), size(), head(folder)
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = ctypes.c_void_p
    run = ("import importlib.util as i, sys\nsys.stdin.readline()\ns = i.spec_from_file_location('u', sys.argv[1])\n"
           "u = i.module_from_spec(s)\ns.loader.exec_module(u)\nu.update(sys.argv[2])\n")
    for _ in range(5):
        job = ctypes.c_void_p(k.CreateJobObjectW(None, None))                # ends the git behind it as well
        python = getattr(sys, "_base_executable", None) or sys.executable
        p = subprocess.Popen([python, "-c", run, up.__file__, str(folder)],
                             stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        try:
            assert k.AssignProcessToJobObject(job, ctypes.c_void_p(int(p._handle)))
            p.stdin.write(b"go\n")
            p.stdin.close()
            end = time.monotonic() + 60
            while size() in (0, was) and p.poll() is None and time.monotonic() < end:
                pass
        finally:
            k.TerminateJobObject(job, 1)
            p.wait(30)
            k.CloseHandle(job)
        assert up._git_ended(str(folder))
        half = 0 < size() < len(text) + text.count("\n") and head(folder) == old
        result = up._finish_earlier(str(folder))
        if half:
            assert result and result[0] == 1 and _state(folder) == before and _free(folder), result
            return
        git(folder, "reset", "--hard", old)
    pytest.fail("never ended in the middle of the file")


@pytest.mark.parametrize("ignored", [True, False])
@pytest.mark.parametrize("data", [b"", b"n", b"foreign"])
def test_a_file_that_comes_after_the_look_stays(folder, monkeypatch, ignored, data):
    if ignored:
        write(folder / ".git" / "info" / "exclude", "new/\n")
    real, new, old = up._run_merge, folder / "new" / "deep.py", head(folder)

    def late(*args):
        new.parent.mkdir()
        new.write_bytes(data)
        return real(*args)
    monkeypatch.setattr(up, "_run_merge", late)
    code, msg = up.update(str(folder))
    assert code == 1 and new.read_bytes() == data and head(folder) == old and _free(folder), msg


# ------------------------------------------------------------------ 4: looking writes nothing
def test_looking_for_an_update_leaves_the_index_alone(folder):
    assert up.update(str(folder))[0] == 3
    for name in ("aaa.py", "own.py"):
        os.utime(folder / name, (1.6e9,) * 2)                             # only another time
    index = folder / ".git" / "index"
    before = index.read_bytes()
    assert up.update(str(folder))[0] == 0 and up.check(str(folder))[0] == "current" and index.read_bytes() == before
    _publish(folder, {"aaa.py": "a = 3\n"})
    assert up.check(str(folder))[2] and index.read_bytes() == before
    (folder / "own.py").write_text("o = 9\n")                             # a real change is still seen
    assert "eigene" in up.update(str(folder))[1] and not up.check(str(folder))[2]


# ------------------------------------------------------------------ 5: what start.bat was called with
@windows
@pytest.mark.parametrize("arg,args", [("Folder (1)", ""), ("a & echo XYZ", ""), ("tray", "--tray"), ("TRAY", "--tray"),
                                      ("debug", ""), ("Debug", "")])
def test_start_bat_takes_only_the_words_it_knows(start, folder, arg, args):
    for _ in ("with an update", "without one"):
        code, out, started, _pip = start(arg)
        assert code == 0 and started == ["2.0.0 " + args] and "XYZ" not in out, out
        if arg.lower() == "debug":                                        # it waits for a key: nobody else says that
            assert "Taste" in out or "key" in out, out


# ------------------------------------------------------------------ 6: the texts
def _said(text, *words):
    """``words`` in this order."""
    at = -1
    for word in words:
        at = text.find(word, at + 1)
        assert at >= 0, (word, text)


@windows
def test_a_lock_left_behind_by_another_git_says_how_to_get_rid_of_it(start, folder):
    lock = folder / ".git" / "index.lock"
    lock.write_bytes(b"")
    for _ in range(2):
        code, out, started, _pip = start()
        assert code == 0 and started == ["1.0.0 "] and lock.read_bytes() == b""
        _said(out, "keines mehr", "PC neu starten", ".git\\index.lock")                # the console has no umlauts here


def test_the_way_out_keeps_the_users_own_change(folder, tmp_path, monkeypatch):
    def act():
        _put_new(folder, "start.bat")
        (folder / "aaa.py").write_bytes(b"half")
        (folder / "own.py").write_bytes(b"mine = 1\r\n")
    _cut_off(folder, monkeypatch, act)
    code, msg = up.update(str(folder))
    assert code == 4
    _said(msg, "kopieren", "„git checkout HEAD -- .gitignore“", "„git stash -u“", "„git stash list“", "einzeln zurückkopieren", "Nicht „git stash pop“", "PC neu starten",
          "index.lock löschen")
    (tmp_path / "own.py").write_bytes((folder / "own.py").read_bytes())            # now word for word
    for command in _way_out(msg):
        git(folder, *command.split())
    assert up.update(str(folder))[0] == 3
    (folder / "own.py").write_bytes((tmp_path / "own.py").read_bytes())
    assert (folder / "aaa.py").read_text() == "a = 2\n" and (folder / "own.py").read_bytes() == b"mine = 1\r\n"
    assert git(folder, "status", "--porcelain").stdout.split() == ["M", "own.py"]


def _way_out(text):
    """The commands ``text`` tells the user to run, in its order, up to the one that puts everything aside."""
    commands = re.findall(r"[„“\"]git ([^„“”\"]+)[“”\"]", text)
    return commands[:commands.index("stash -u") + 1]


def _advice():
    """The advice as it is given: the updater's in both languages, then start.bat's, which has both in one line."""
    german = next(t for t in up.EN if "git stash -u" in t)
    line = next(t for t in _read("start.bat").splitlines() if "git stash -u" in t)
    at = line.index("Fog Scout does not start")
    return [german, up.EN[german], line[:at], line[at:]]


def test_the_way_out_is_the_same_wherever_it_is_said():
    ways = [_way_out(text) for text in _advice()]
    assert ways == [["checkout HEAD -- .gitignore", "stash -u"]] * 4
    assert all("git stash list" in text for text in _advice())


RUNTIME = ("settings.json", "rounds.jsonl", "official.jsonl", "youtube_queue.json", "fogscout.log", "user_maps/a.webp",
           "backup/rounds.jsonl", "cache/maps_dark/a.webp", "debug/a.png", "corpus/a.txt", ".venv/installed.ok",
           ".venv/Lib/site-packages/a/__init__.py")


@pytest.mark.parametrize("left", [None, b"", b"# Py", "zeros"], ids=["missing", "empty", "half", "zeros"])
def test_the_way_out_leaves_the_files_of_the_program_in_use(folder, monkeypatch, left):
    """Whatever became of .gitignore: who does word for word what the message says keeps the settings, rounds and packages."""
    _publish(folder, {".gitignore": _read(".gitignore")})
    assert up.update(str(folder))[0] == 3
    for n, name in enumerate(RUNTIME):
        write(folder / name, f"{n}\n")
    _publish(folder, {".gitignore": _read(".gitignore") + "more/\n"})

    class Off(BaseException):
        pass

    def off(root):
        raise Off
    with monkeypatch.context() as m:                                               # through, but for its last step
        m.setattr(up, "_drop_note", off)
        with pytest.raises(Off):
            up.update(str(folder))
    ignore = folder / ".gitignore"
    size = ignore.stat().st_size
    ignore.unlink()
    if left is not None:
        ignore.write_bytes(b"\0" * size if left == "zeros" else left)
    (folder / "own.py").write_bytes(b"mine = 1\r\n")
    before = {name: (folder / name).read_bytes() for name in RUNTIME}
    code, msg = up.update(str(folder))
    if left == "zeros":                                                            # nobody's work: written again
        assert code == 1 and "eigene Änderungen" in msg and not (folder / ".venv" / NOTE).exists(), msg
        assert ignore.stat().st_size == size and (folder / "own.py").read_bytes() == b"mine = 1\r\n"
        assert {name: (folder / name).read_bytes() for name in RUNTIME} == before
        return
    assert code == 4 and (folder / ".venv" / NOTE).exists(), msg
    for command in _way_out(msg):
        git(folder, *command.split())
    assert {name: (folder / name).read_bytes() for name in RUNTIME if (folder / name).exists()} == before
    assert git(folder, "stash", "list").stdout.count("\n") == 1                    # and what was put aside is there
    assert "mine = 1" in git(folder, "show", "stash@{0}:own.py").stdout
    assert up.update(str(folder))[0] == 0 and not (folder / ".venv" / NOTE).exists()


@windows
def test_the_way_out_is_said_also_when_the_updater_itself_is_half(start, folder, monkeypatch):
    _cut_off(folder, monkeypatch, lambda: (folder / "fogscout" / "update.py").write_bytes(b""))
    code, out, started, _pip = start()
    assert code == 4 and not started
    _said(out, "kopieren", "git stash -u", "PC neu starten", ".git\\index.lock", "copy", "git stash -u", "restart the PC",
          ".git\\index.lock")
    assert not (folder / ".git" / "index.lock").exists()                          # the copy beside the note let it go
    for command in _way_out(out):
        git(folder, *command.split())
    code, out, started, _pip = start()
    assert code == 0 and started == ["2.0.0 "], out


def test_a_half_new_file_of_an_ignored_name_does_not_stop_for_good(folder, monkeypatch):
    write(folder / ".git" / "info" / "exclude", "new/\n")
    _cut_off(folder, monkeypatch, lambda: _until(folder, "new/deep.py", b"n"))
    assert up.update(str(folder))[0] == 3 and git(folder, "status", "--porcelain").stdout == "" and _free(folder)


def test_the_documents_name_the_stop_and_the_files_of_an_open_update():
    for name, words in (("docs/HANDBUCH.de.md", ("mittendrin abgebrochen", "startet Fog Scout nicht")),
                        ("docs/MANUAL.md", ("broke off halfway", "does not start"))):
        text = " ".join(_read(name).split())
        assert all(w in text for w in words), name
    text = " ".join(_read("PRIVACY.md").split())
    for word in ("update_pending.json", "update_repair.py", "update.lock", "update_git.run", "update_status.txt", "fogscout-index",
                 "index.lock"):
        assert text.count(word) >= 2, word                                        # German and English
    assert "solange ein Update offen ist" in text and "while an update is open" in text


# ------------------------------------------------------------------ 7: what else can lie around in a git folder
LOCKS = ["HEAD.lock", "refs/heads/main.lock", "ORIG_HEAD.lock", "refs/remotes/origin/main.lock"]


@pytest.mark.parametrize("name", LOCKS)
def test_any_lock_left_behind_is_named_and_stays(folder, monkeypatch, name):
    lock = folder / ".git" / name
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_bytes(b"")
    before, seen = _state(folder), _calls(monkeypatch)
    for _ in range(2):
        code, msg = up.update(str(folder))
        assert code == 1 and lock.read_bytes() == b"" and _state(folder) == before and _free(folder), msg
        _said(msg, "„.git/" + name + "“", "Läuft keines mehr: PC neu starten", "löschen")
        assert str(folder) not in msg and "nicht erreichbar" not in msg, msg
    assert "merge" not in seen                                            # not written and taken back at every start
    lock.unlink()
    assert up.update(str(folder))[0] == 3


@pytest.mark.parametrize("flag", ["--skip-worktree", "--assume-unchanged"])
def test_a_change_git_was_told_to_overlook_does_not_stop_the_program(folder, monkeypatch, flag):
    git(folder, "update-index", flag, "aaa.py")
    (folder / "aaa.py").write_bytes(b"mine\r\n")
    before, seen = _state(folder), _calls(monkeypatch)
    for _ in range(2):
        code, msg = up.update(str(folder))
        assert code == 1 and "„aaa.py“" in msg and _state(folder) == before and _free(folder), msg
    assert "merge" not in seen


@pytest.mark.parametrize("flag", ["--skip-worktree", "--assume-unchanged"])
@pytest.mark.parametrize("name", ["own.py", "aaa.py"])
def test_such_a_file_the_update_leaves_alone_or_that_is_as_it_was_does_not_matter(folder, flag, name):
    git(folder, "update-index", flag, name)
    if name == "own.py":
        (folder / name).write_bytes(b"mine\r\n")
    code, msg = up.update(str(folder))
    assert code == 3 and (folder / "own.py").read_bytes() == (b"mine\r\n" if name == "own.py" else b"o = 1\r\n"), msg


@pytest.mark.parametrize("flag", ["--skip-worktree", "--assume-unchanged"])
def test_a_half_file_git_was_told_to_overlook_does_not_count_as_whole(folder, monkeypatch, flag):
    git(folder, "update-index", flag, "zzz.py")
    _cut_off(folder, monkeypatch, lambda: (git(folder, "fetch", "origin"), (folder / "zzz.py").write_bytes(b"z")))
    lock = folder / ".git" / "index.lock"
    ours = lock.read_bytes()
    for other in (True, False):                                           # with another git's lock it is only looked at
        lock.write_bytes(b"" if other else ours)
        assert up.update(str(folder))[0] == 4 and (folder / "zzz.py").read_bytes() == b"z"


def _other_line_ends(folder, value):
    """The setting changed long after the clone: git has not looked at the contents since, and takes them for unchanged."""
    for path in folder.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            os.utime(path, (1.6e9,) * 2)
    git(folder, "update-index", "--refresh")
    git(folder, "config", "core.autocrlf", value)
    assert git(folder, "status", "--porcelain").stdout == ""


@pytest.mark.parametrize("value", ["false", "input"])
@pytest.mark.parametrize("how", ["broke off", "cut off", "cut off in a file"])
def test_other_line_ends_since_the_clone_do_not_stop_the_program(folder, monkeypatch, value, how):
    _other_line_ends(folder, value)
    names = {str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file() and ".git" not in p.parts}
    if how == "broke off":
        works = _breaks(monkeypatch, lambda: _put_new(folder, "aaa.py", "new/deep.py"))
        code, msg = up.update(str(folder))
        works()
    else:
        _cut_off(folder, monkeypatch, lambda: _until(folder, "requirements.txt", b"x") if how == "cut off in a file" else
                 _put_new(folder, "aaa.py", "new/deep.py"))
        code, msg = up._finish_earlier(str(folder))
    assert code == 1 and "wiederhergestellt" in msg, msg
    assert (folder / "aaa.py").read_text() == "a = 1\n" and (folder / "zzz.py").read_text() == "z = 1\n"
    assert {str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file() and ".git" not in p.parts
            and ".venv" not in p.parts} == {n for n in names if not n.startswith(".venv")}
    assert git(folder, "status", "--porcelain").stdout == "" and _free(folder)
    assert up.update(str(folder))[0] == 3                                 # and the next one works
