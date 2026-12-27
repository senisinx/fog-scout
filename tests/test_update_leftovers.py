"""FSC-0038: what an update does with files that are not its own, with one git had only begun to write, and what start.bat
and the texts say then. The same throwaway repositories as test_update_broken.py; start.bat only with its dummy program."""
import os
import subprocess
import sys

import pytest
import test_update
from test_update import git, head, up, write
from test_update_broken import NEW, NOTE, _breaks, _cut_off, _put_new, _read, _state, folder, start, windows  # noqa: F401

_own_git_world = test_update._own_git_world                        # its fixture shields every git call here too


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


@pytest.mark.parametrize("name", ["x:foo.py", "x:/foo.py"])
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
