"""FSC-0043: what an update left is judged by the content of its files and put right by a copy of the updater that lies
beside the note. The same throwaway repositories as test_update_broken.py; start.bat only with its dummy program and pip."""
import ctypes
import os
import shutil
import subprocess
import sys
import time

import pytest
import test_update
import test_update_broken
from test_update import git, head, up, write
from test_update_broken import (HALFWAY, NEW, NOTE, _as_the_merge, _breaks, _cut_off, _module, _new_bytes, _put_new, _read,
                                _state, windows)
from test_update_leftovers import RUNTIME, _free, _other_line_ends, _publish, _until, _way_out

_own_git_world = test_update._own_git_world                        # its fixture shields every git call here too
folder, start = test_update_broken.folder, test_update_broken.start                                 # the fixtures
pytestmark = test_update_broken.pytestmark
HELPER = "update_repair.py"
TOLD = "alter Stand wiederhergestellt"


def _put(folder, name, data):
    path = folder / name
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(data)


def _zeros(path, size=None):
    """Nothing but zeros, with the time (and the size) git remembers: as a power cut leaves a file."""
    s = path.stat()
    path.write_bytes(bytes(s.st_size if size is None else size))
    os.utime(path, ns=(s.st_atime_ns, s.st_mtime_ns))


def _came(folder, monkeypatch, then=lambda: None, index=False):
    """The update got to its end, only the note was not taken away yet; ``then()``, and everything went off. ``index``: the
    new one had taken its place, too."""
    _cut_off(folder, monkeypatch, lambda: (_as_the_merge(folder, "merge", "--ff-only", "origin/main"), then()))
    if index:
        os.replace(folder / ".git" / up.OWN_INDEX, folder / ".git" / "index")
        (folder / ".git" / "index.lock").unlink()
    assert head(folder) == head(folder.parent / "dev") and (folder / ".venv" / NOTE).exists()


def _is_new(folder, *names):
    for name in names or [*NEW, "start.bat"]:
        assert (folder / name).read_bytes() == _new_bytes(folder, name), name
    return head(folder) == head(folder.parent / "dev")


def _stops(folder):
    answer = up._finish_earlier(str(folder))
    return answer is not None and answer[0] == 4 and (folder / ".venv" / NOTE).exists()


def _whole(folder):
    """The next start finds nothing to say, and nothing of the update is left."""
    return up._finish_earlier(str(folder)) is None and _free(folder) and not (folder / ".venv" / HELPER).exists()


# ------------------------------------------------------------------ 1: how git is asked
def test_what_git_reads_and_says_may_both_be_long(folder):
    root = str(folder)
    code, blob = up._git(root, "hash-object", "-w", "--stdin", raw=True, data=b"0123456789abcdef\n" * 20_000)
    assert code == 0
    code, out = up._git(root, "cat-file", "--batch", raw=True, data=blob + (b"0" * 40 + b"\n") * 5_000 + blob)
    assert code == 0 and out.count(b" missing\n") == 5_000 and out.count(b"0123456789abcdef\n") == 40_000
    assert up._git(root, "hash-object", "--stdin", raw=True, data=b"")[0] == 0


def test_git_writes_with_one_process_whatever_is_set(folder, monkeypatch, tmp_path):
    _publish(folder, {"many/%03d.py" % i: "x = %d\n" % i for i in range(150)})
    git(folder, "config", "checkout.workers", "4")
    git(folder, "config", "checkout.thresholdForParallelism", "1")
    monkeypatch.setattr(up, "_clean_environment", lambda env: dict(env, GIT_TRACE=str(tmp_path / "trace.txt")))
    assert up.update(str(folder))[0] == 3
    said = (tmp_path / "trace.txt").read_text(encoding="utf-8", errors="replace")
    assert "merge" in said and "checkout--worker" not in said


def test_the_repair_loads_nothing_from_elsewhere(folder, monkeypatch):
    """A clone without all contents would ask GitHub for one, also at a start without a network."""
    _came(folder, monkeypatch, lambda: _zeros(folder / "aaa.py"))
    seen, real = [], up._run

    def run(exe, args, timeout, **kw):
        if {"cat-file", "hash-object"} & set(args):
            seen.append((kw["env"].get("GIT_NO_LAZY_FETCH"), len(kw["env"].get("GIT_ATTR_SOURCE", ""))))
        return real(exe, args, timeout, **kw)
    monkeypatch.setattr(up, "_run", run)
    assert _whole(folder) and seen and set(seen) == {("1", 40)}


# ------------------------------------------------------------------ 2: the contents
NAMES = {"a b.py": b"a\nb\n", "ä ö/ü.py": b"1\n", "crlf.bat": b"x\ny\n", "lf.sh": b"x\ny\n", "empty.txt": b"",
         "no_end.txt": b"x", "raw.bin": bytes(range(256)) + b"\r\n-0 missing\n", "said.txt": b"0" * 40 + b" missing\n"}


def _many(folder):
    dev = folder.parent / "dev"
    for name, data in NAMES.items():
        _put(dev, name, data)
    _publish(folder, {".gitattributes": "*.bin -text\n*.bat text eol=crlf\n*.sh text eol=lf\n"})
    old = head(dev)
    for name, data in NAMES.items():
        _put(dev, name, data + b"2\n")
    _publish(folder, {".gitattributes": "*.bin -text\n*.bat text eol=lf\n*.sh text eol=crlf\n"})
    git(folder, "fetch", "origin")
    return {"old": old, "new": head(dev), "branch": "main", "no_dirs": []}


def test_all_contents_from_one_git_are_those_it_gives_one_by_one(folder):
    root, note = str(folder), _many(folder)
    known = up._known(root, note, up._changed_files(root, note["old"], note["new"]))
    for what in ("old", "new"):
        assert set(known[what]) == {*NAMES, ".gitattributes"}
        for path, data in known[what].items():
            assert data == up._content(root, note, what, path, {}), (what, path)
    assert b"\r\n" in known["old"]["crlf.bat"] and b"\r\n" not in known["new"]["crlf.bat"]


@pytest.mark.parametrize("wrong", [lambda out: out[:-9], lambda out: out + b"x", lambda out: out.replace(b" missing", b""),
                                   lambda out: b"x" + out])
def test_an_answer_that_is_not_exactly_as_expected_is_not_used(folder, monkeypatch, wrong):
    before, real, root = _state(folder), up._git, str(folder)
    _cut_off(folder, monkeypatch, lambda: _put_new(folder, "aaa.py", "new/deep.py"))
    new = head(folder.parent / "dev")
    wanted = [(path, new_id) for path, _old, new_id in up._changed_files(root, "HEAD", new) if new_id]
    assert len(up._contents(root, new, wanted)) == len(wanted)

    def odd(root, *args, **kw):
        code, out = real(root, *args, **kw)
        return (code, wrong(out)) if args[0] == "cat-file" and kw.get("data") else (code, out)
    monkeypatch.setattr(up, "_git", odd)
    assert up._contents(root, new, wanted) == {}
    assert TOLD in up._finish_earlier(root)[1] and _state(folder) == before         # each asked for alone


# ------------------------------------------------------------------ 3: back to the old version
@pytest.mark.parametrize("size", [1, 3, 7, 99])
def test_zeros_are_nobodys_work_and_the_old_version_comes_back(folder, monkeypatch, size):
    before = _state(folder)
    _cut_off(folder, monkeypatch, lambda: (_put_new(folder, "aaa.py", "new/deep.py", "requirements.txt"),
                                           _put(folder, "zzz.py", bytes(size)), _zeros(folder / "new/deep.py")))
    code, msg = up._finish_earlier(str(folder))
    assert code == 1 and TOLD in msg and _state(folder) == before and _free(folder), msg


def test_the_file_git_was_ended_in_is_known_behind_files_of_zeros(folder, monkeypatch):
    before = _state(folder)
    _cut_off(folder, monkeypatch, lambda: (_until(folder, "zzz.py", b"z ="), _zeros(folder / "aaa.py")))
    code, msg = up._finish_earlier(str(folder))
    assert code == 1 and TOLD in msg and _state(folder) == before and _free(folder), msg


@pytest.mark.parametrize("more,stays", [(-3, True), (0, False), (90, True)])
def test_a_new_file_of_zeros_goes_only_with_the_length_git_gives_it(folder, monkeypatch, more, stays):
    """HEAD is the old version: another length says that somebody else made it."""
    git(folder, "fetch", "origin")
    mine = bytes(len(_new_bytes(folder, "new/deep.py")) + more)
    _cut_off(folder, monkeypatch, lambda: _put(folder, "new/deep.py", mine))
    assert (up._finish_earlier(str(folder)) or (1,))[0] == 1 and _free(folder)
    assert (folder / "new" / "deep.py").exists() == stays == (folder / "new").exists()
    assert not stays or (folder / "new" / "deep.py").read_bytes() == mine


@pytest.mark.parametrize("name", ["ue.py", "\u00fc.py", "a b.py"])
def test_other_line_ends_since_the_clone_are_no_change_whatever_the_name(folder, monkeypatch, name):
    _publish(folder, {name: "u = 1\n"})
    assert up.update(str(folder))[0] == 3
    _publish(folder, {name: "u = 2\n", "aaa.py": "a = 3\n"})
    _other_line_ends(folder, "false")
    git(folder, "fetch", "origin")
    mine = (folder / name).read_bytes()
    _cut_off(folder, monkeypatch, lambda: _put(folder, "aaa.py", _new_bytes(folder, "aaa.py")))
    code, msg = up._finish_earlier(str(folder))
    assert code == 1 and TOLD in msg and _free(folder) and (folder / name).read_bytes() == mine, msg
    assert git(folder, "status", "--porcelain").stdout == "" and up.update(str(folder))[0] == 3


@pytest.mark.parametrize("name", ["aaa.py", "new/deep.py"])
def test_what_is_saved_right_before_the_way_back_stays(folder, monkeypatch, name):
    """After the look at all files, before the change of this one."""
    _cut_off(folder, monkeypatch, lambda: _put_new(folder, name))
    real = up._half_written
    monkeypatch.setattr(up, "_half_written", lambda *a: (_put(folder, name, b"MINE\r\n"), real(*a))[1])
    assert _stops(folder) and (folder / name).read_bytes() == b"MINE\r\n"


def test_the_way_back_asks_git_no_more_often_for_more_files(folder, monkeypatch):
    names = ["many/%02d.py" % i for i in range(40)]
    _publish(folder, dict.fromkeys(names, "x = 1\n"))
    assert up.update(str(folder))[0] == 3
    _publish(folder, dict.fromkeys(names, "x = 2\n"))
    before, asked, real = _state(folder), [], up._git
    _cut_off(folder, monkeypatch, lambda: _put_new(folder, *names[:-1]))
    monkeypatch.setattr(up, "_git", lambda root, *a, **kw: asked.append(a[0]) or real(root, *a, **kw))
    assert up._finish_earlier(str(folder))[0] == 1 and _state(folder) == before
    assert len(asked) < 25, asked


@pytest.mark.parametrize("ours", ["update_pending.json.file", HELPER, "update_pending.json.tmp", "update_git.run"])
def test_a_file_of_ours_is_always_a_new_one(folder, monkeypatch, ours):
    """One that lies there may be another name of somebody's file: its content stays."""
    mine = folder.parent / "mine.txt"
    mine.write_bytes(b"MINE")
    os.link(mine, folder / ".venv" / ours)
    if ours.endswith(".file"):
        _cut_off(folder, monkeypatch, lambda: _put_new(folder, "aaa.py"))
        assert up._finish_earlier(str(folder))[0] == 1
    else:
        assert up.update(str(folder))[0] == 3
    assert mine.read_bytes() == b"MINE"


@windows
def test_a_new_file_held_open_on_the_way_back_keeps_the_note(folder, monkeypatch):
    before, held, k = _state(folder), [], ctypes.WinDLL("kernel32")
    k.CreateFileW.restype = ctypes.c_void_p

    def act():
        _put_new(folder, "aaa.py", "new/deep.py")
        held.append(k.CreateFileW(str(folder / "new" / "deep.py"), 0x80000000, 0, None, 3, 0, None))    # nobody else may
    works = _breaks(monkeypatch, act)
    try:
        assert up.update(str(folder))[0] == 4 and (folder / ".venv" / NOTE).exists()
    finally:
        k.CloseHandle(ctypes.c_void_p(held[0]))
    works()
    code, msg = up._finish_earlier(str(folder))
    assert code == 1 and TOLD in msg and _state(folder) == before and _free(folder), msg
    assert up.update(str(folder))[0] == 3


# ------------------------------------------------------------------ 4: the new version is there: is each file as it has it?
@pytest.mark.parametrize("index", [True, False])
@pytest.mark.parametrize("names", [["aaa.py"], ["zzz.py", "new/deep.py", "fogscout/__init__.py"], ["start.bat"]])
@pytest.mark.parametrize("own", [False, True])
def test_a_file_of_zeros_is_written_again(folder, monkeypatch, names, own, index):
    _came(folder, monkeypatch, lambda: [_zeros(folder / n) for n in names], index)
    if own:
        _put(folder, "own.py", b"MINE\r\n")
    assert _whole(folder) and _is_new(folder)
    assert git(folder, "status", "--porcelain").stdout == (" M own.py\n" if own else "")
    assert (folder / "own.py").read_bytes() == (b"MINE\r\n" if own else b"o = 1\r\n")


@pytest.mark.parametrize("size", [1, 3, 99])
def test_zeros_of_another_length_are_written_again(folder, monkeypatch, size):
    _came(folder, monkeypatch, lambda: _zeros(folder / "zzz.py", size))
    assert _whole(folder) and _is_new(folder)


@pytest.mark.parametrize("flag", ["", "--skip-worktree", "--assume-unchanged"])
@pytest.mark.parametrize("what", ["gone", "begun", "empty", "the old one", "zeros", "zeros at its end"])
def test_a_file_that_did_not_arrive_is_seen_whatever_git_says(folder, monkeypatch, flag, what):
    old = (folder / "aaa.py").read_bytes()
    _came(folder, monkeypatch, index=True)
    if flag:
        git(folder, "update-index", flag, "aaa.py")
    s = (folder / "aaa.py").stat()
    if what == "gone":
        (folder / "aaa.py").unlink()
    else:
        _put(folder, "aaa.py", {"begun": b"a =", "empty": b"", "the old one": old, "zeros": bytes(7),
                                "zeros at its end": b"a =" + bytes(s.st_size - 3)}[what])
        os.utime(folder / "aaa.py", ns=(s.st_atime_ns, s.st_mtime_ns))
    if what != "zeros":
        assert _stops(folder)
        git(folder, "stash")                                               # the way out in the message
    assert _whole(folder) and _is_new(folder)


@pytest.mark.parametrize("flag", ["--skip-worktree", "--assume-unchanged"])
def test_an_own_content_git_was_told_not_to_look_at_stays_and_says_nothing_against_it(folder, monkeypatch, flag):
    _came(folder, monkeypatch, index=True)
    git(folder, "update-index", flag, "aaa.py")
    _put(folder, "aaa.py", b"MINE\r\n")
    assert _whole(folder) and (folder / "aaa.py").read_bytes() == b"MINE\r\n"


def test_an_own_text_is_left_and_nothing_starts(folder, monkeypatch):
    _came(folder, monkeypatch, lambda: (_zeros(folder / "zzz.py"), _put(folder, "aaa.py", b"MINE\r\n")))
    for _ in range(2):
        assert _stops(folder) and (folder / "aaa.py").read_bytes() == b"MINE\r\n"
    assert _is_new(folder, "zzz.py")


def test_what_is_saved_into_a_file_of_zeros_right_before_it_is_written_stays(folder, monkeypatch):
    _came(folder, monkeypatch, lambda: _zeros(folder / "aaa.py"))
    real = up._patiently

    def saved(act, still=lambda: True):
        if (folder / "aaa.py").read_bytes()[:1] == b"\0" and (folder / ".venv" / (NOTE + ".file")).exists():
            _put(folder, "aaa.py", b"MINE\r\n")
        return real(act, still)
    monkeypatch.setattr(up, "_patiently", saved)
    assert _stops(folder) and (folder / "aaa.py").read_bytes() == b"MINE\r\n"


def test_while_another_git_has_the_index_nothing_is_written(folder, monkeypatch):
    _came(folder, monkeypatch, lambda: _zeros(folder / "aaa.py"), index=True)
    (folder / ".git" / "index.lock").write_bytes(b"")
    assert _stops(folder) and not (folder / "aaa.py").read_bytes().strip(b"\0")
    (folder / ".git" / "index.lock").unlink()
    assert _whole(folder) and _is_new(folder)


def test_a_file_that_is_zeros_in_the_new_version_is_not_written(folder, monkeypatch):
    (folder.parent / "dev" / "blank.bin").write_bytes(bytes(40))
    _publish(folder)
    _came(folder, monkeypatch)
    before = (folder / "blank.bin").stat().st_mtime_ns
    assert _whole(folder) and (folder / "blank.bin").stat().st_mtime_ns == before


def test_the_content_is_looked_at_before_the_note_goes(folder, monkeypatch):
    """git's own update, whole by its status – and a file of zeros."""
    real = up._take_index

    def then(root):
        done = real(root)
        monkeypatch.setattr(up, "_take_index", real)
        _zeros(folder / "aaa.py")
        return done
    monkeypatch.setattr(up, "_take_index", then)
    assert up.update(str(folder))[0] == 3 and _is_new(folder) and _free(folder)


def test_without_a_list_of_its_files_nothing_is_whole(folder, monkeypatch):
    _came(folder, monkeypatch)
    with monkeypatch.context() as m:
        m.setattr(up, "_changed_files", lambda *a: None)
        assert _stops(folder)
    assert _whole(folder)


def test_a_file_nobody_can_read_right_now_is_no_damage(folder, monkeypatch):
    """A virus scanner has it: it is only looked at again, a moment later or at the next start."""
    _came(folder, monkeypatch)
    real, tries = up._read, []

    def held(until):
        def read(root, path, most):
            if path == "aaa.py":
                tries.append(1)
                if len(tries) < until:
                    raise PermissionError(13, "open elsewhere")
            return real(root, path, most)
        return read
    monkeypatch.setattr(up.time, "sleep", lambda s: None)
    monkeypatch.setattr(up, "_read", held(10 ** 6))
    assert _stops(folder)
    tries.clear()
    monkeypatch.setattr(up, "_read", held(3))
    assert _whole(folder) and len(tries) >= 3


def test_another_file_saved_during_the_update_does_not_stop_it(folder, monkeypatch):
    real = up._run_merge
    monkeypatch.setattr(up, "_run_merge", lambda *a: (_put(folder, "own.py", b"MINE\r\n"), real(*a))[1])
    assert up.update(str(folder))[0] == 3 and _is_new(folder) and _free(folder)
    assert (folder / "own.py").read_bytes() == b"MINE\r\n" and git(folder, "status", "--porcelain").stdout == " M own.py\n"


def test_a_folder_with_only_some_files_heals_as_well(folder, monkeypatch):
    """git sparse-checkout: which files are left out stands only in the index of the merge."""
    _publish(folder, {"docs/a.txt": "1\n"})
    assert up.update(str(folder))[0] == 3
    git(folder, "sparse-checkout", "set", "fogscout", "new")
    _publish(folder, {"docs/a.txt": "2\n", "docs/b.txt": "2\n", "aaa.py": "a = 4\n"})

    class Off(BaseException):
        pass

    def off(root):
        raise Off
    with monkeypatch.context() as m:
        m.setattr(up, "_take_index", off)
        m.setattr(up, "_let_go", lambda root: None)
        with pytest.raises(Off):
            up.update(str(folder))
    assert head(folder) == head(folder.parent / "dev") and (folder / ".venv" / NOTE).exists()
    assert _whole(folder) and _is_new(folder, "aaa.py") and not (folder / "docs").exists()
    assert git(folder, "status", "--porcelain").stdout == ""


@windows
@pytest.mark.parametrize("how", ["for a moment", "all the time"])
def test_a_file_the_update_takes_away_while_it_is_open(folder, monkeypatch, how):
    """git only warns. Once it is free it goes; a file nobody lets go of keeps no update from being one."""
    held, real = open(folder / "gone.py", "rb"), up._git_ended
    if how == "for a moment":
        monkeypatch.setattr(up, "_git_ended", lambda root: held.close() or real(root))
    try:
        assert up.update(str(folder))[0] == 3 and _is_new(folder) and _free(folder)
        assert (folder / "gone.py").exists() == (how == "all the time")
    finally:
        held.close()


def test_a_file_the_update_took_away_stays_when_somebody_makes_it_anew(folder, monkeypatch):
    old = (folder / "gone.py").read_bytes()
    _came(folder, monkeypatch, lambda: _put(folder, "gone.py", old))
    real = up._indexed
    monkeypatch.setattr(up, "_indexed", lambda *a: (_put(folder, "gone.py", b"MINE\r\n"), real(*a))[1])
    assert _whole(folder) and _is_new(folder) and (folder / "gone.py").read_bytes() == b"MINE\r\n"


@pytest.fixture
def synced(folder, monkeypatch):
    """Which files are brought to the disk, and when the note goes."""
    seen, fsync, drop = [], os.fsync, up._drop_note

    def noted(fd):
        s = os.fstat(fd)
        seen.extend(p.relative_to(folder).as_posix() for p in folder.rglob("*")
                    if p.is_file() and (p.stat().st_ino, p.stat().st_dev) == (s.st_ino, s.st_dev))
        fsync(fd)
    monkeypatch.setattr(os, "fsync", noted)
    monkeypatch.setattr(up, "_drop_note", lambda root: seen.append("the note goes") or drop(root))
    return seen


@pytest.mark.parametrize("way", ["the update", "the repair"])
def test_what_the_update_wrote_is_on_the_disk_before_the_note_goes(folder, monkeypatch, synced, way):
    if way == "the repair":
        _came(folder, monkeypatch)
        synced.clear()
        assert _whole(folder)
    else:
        assert up.update(str(folder))[0] == 3
    before = synced[:synced.index("the note goes")]
    assert {*NEW, "start.bat", ".git/HEAD", ".git/refs/heads/main", ".git/" + up.OWN_INDEX} <= set(before)
    if way == "the update":
        first = [before.index(name) for name in (".venv/" + HELPER, ".venv/" + NOTE + ".tmp", "aaa.py")]
        assert first == sorted(first)


def test_what_cannot_be_brought_to_the_disk_keeps_the_note(folder, monkeypatch):
    _came(folder, monkeypatch)
    inode, real = (folder / "zzz.py").stat().st_ino, os.fsync

    def full(fd):
        if os.fstat(fd).st_ino == inode:
            raise OSError(5, "the disk")
        real(fd)
    with monkeypatch.context() as m:
        m.setattr(os, "fsync", full)
        assert _stops(folder)
    assert _whole(folder) and _is_new(folder)


@windows
@pytest.mark.parametrize("how", ["read-only", "held open"])
def test_a_file_that_cannot_be_written_to_does_not_keep_the_program_from_starting(folder, monkeypatch, how):
    _came(folder, monkeypatch)
    path, held, k = folder / "zzz.py", None, ctypes.WinDLL("kernel32")
    k.CreateFileW.restype = ctypes.c_void_p
    if how == "read-only":
        os.chmod(path, 0o444)
    else:
        held = k.CreateFileW(str(path), 0x80000000, 1, None, 3, 0, None)                    # others may only read it
    try:
        with pytest.raises(PermissionError):
            open(path, "r+b")
        assert _whole(folder) and _is_new(folder)
    finally:
        if held:
            k.CloseHandle(ctypes.c_void_p(held))
        os.chmod(path, 0o666)


# ------------------------------------------------------------------ 5: the copy of the updater beside the note
def test_the_copy_is_there_as_long_as_the_note(folder, monkeypatch):
    seen, real = [], up._run_merge

    def merge(*a):
        seen.append(((folder / ".venv" / HELPER).read_bytes(), (folder / ".venv" / NOTE).exists()))
        return real(*a)
    monkeypatch.setattr(up, "_run_merge", merge)
    assert up.update(str(folder))[0] == 3
    with open(up.__file__, "rb") as fh:
        assert seen == [(fh.read(), True)]
    assert _free(folder) and not (folder / ".venv" / HELPER).exists()


def test_without_the_copy_no_update_begins(folder, monkeypatch):
    before, merged = _state(folder), []
    (folder / ".venv" / HELPER).mkdir()
    monkeypatch.setattr(up, "_run_merge", lambda *a: merged.append(1))
    assert up.update(str(folder))[0] == 1 and not merged and _state(folder) == before and _free(folder)


UPDATER = "fogscout/update.py"


@windows
@pytest.mark.parametrize("data", ["zeros", "empty", "half"])
@pytest.mark.parametrize("came", [True, False])
def test_start_bat_repairs_a_folder_whose_own_updater_is_damaged(start, folder, monkeypatch, data, came):
    """The new version there: what is not nothing but zeros could be the user's, and the way out in the message is left."""
    _publish(folder, {UPDATER: _read(UPDATER) + "# 3\n"})
    git(folder, "fetch", "origin")
    new = _new_bytes(folder, UPDATER)
    left = {"zeros": bytes(len(new)), "empty": b"", "half": new[:len(new) // 2]}[data]
    if came:
        _came(folder, monkeypatch, lambda: _put(folder, UPDATER, left))
    else:
        _cut_off(folder, monkeypatch, lambda: (_put_new(folder, ".gitignore", "aaa.py", "fogscout/__init__.py"),
                                               (folder / "gone.py").unlink(), _put(folder, UPDATER, left)))
    code, out, started, _pip = start("tray")
    if came and data != "zeros":
        assert code == 4 and not started and (folder / UPDATER).read_bytes() == left, out
        for command in _way_out(out):
            git(folder, *command.split())
        code, out, started, _pip = start("tray")
    assert code == 0 and started == ["2.0.0 --tray"] and _is_new(folder, UPDATER, *NEW, "start.bat") and _free(folder), out


@windows
@pytest.mark.parametrize("copy", [None, b"", bytes(300), b"raise SystemExit(1)\n"])
def test_a_damaged_copy_does_not_keep_the_updater_from_its_work(start, folder, monkeypatch, copy):
    _came(folder, monkeypatch, lambda: _zeros(folder / "aaa.py"))
    (folder / ".venv").mkdir(exist_ok=True)
    helper = folder / ".venv" / HELPER
    helper.unlink(missing_ok=True) if copy is None else helper.write_bytes(copy)
    code, out, started, _pip = start("tray")
    assert code == 0 and started == ["2.0.0 --tray"] and _is_new(folder) and _free(folder), out


@windows
def test_start_bat_goes_on_when_the_copy_puts_start_bat_itself_back(start, folder, monkeypatch):
    """cmd reads on in the file it has begun, whatever is in it by then."""
    _publish(folder, {UPDATER: _read(UPDATER) + "# 3\n",
                      "start.bat": _read("start.bat").replace("@echo off\n", "@echo off\n" + "rem new new new\n" * 40, 1)})
    old = (folder / "start.bat").read_bytes()
    _cut_off(folder, monkeypatch, lambda: (_put_new(folder, *NEW, UPDATER, "start.bat"), (folder / "gone.py").unlink(),
                                           _zeros(folder / UPDATER)))
    assert len((folder / "start.bat").read_bytes()) > len(old) + 600
    code, out, started, _pip = start("tray")
    assert code == 0 and started == ["2.0.0 --tray"] and _free(folder) and out.count("Suche nach Updates") == 1, out
    assert not any(word in out for word in ("nicht erkannt", "nicht gefunden", "not recognized", "falsch geschrieben")), out


@windows
@pytest.mark.parametrize("off", [True, False])
def test_the_copy_works_also_when_no_update_is_looked_for(start, folder, monkeypatch, off):
    _cut_off(folder, monkeypatch, lambda: _put_new(folder, "aaa.py", "start.bat"))
    if off:
        write(folder / ".git" / "info" / "exclude", "settings.json\n")
        write(folder / "settings.json", '{"auto_update": false}')
    code, out, started, _pip = start("tray")
    assert code == 0 and started == [("1.0.0" if off else "2.0.0") + " --tray"] and _free(folder), out


def test_the_copy_waits_for_the_start_that_is_at_it(folder):
    """That one may be writing the updater in the folder right now; the copy is whole."""
    shutil.copy(up.__file__, folder / ".venv" / HELPER)
    write(folder / ".venv" / NOTE, "{}")
    before = _state(folder)
    with up._lock(str(folder), str(folder / ".venv")):
        p = subprocess.Popen([sys.executable, str(folder / ".venv" / HELPER), "--repair"], stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, env=dict(os.environ, DBDMS_LANG="de", PYTHONIOENCODING="utf-8"))
        time.sleep(2)
        assert p.poll() is None and _state(folder) == before
        (folder / ".venv" / NOTE).unlink()
    out = p.communicate(timeout=30)[0].decode("utf-8", "replace")
    assert p.returncode == 0 and "warte" in out and "Traceback" not in out and _state(folder) == before, out


def test_where_there_can_be_no_lock_the_copy_does_nothing(folder, monkeypatch):
    mod = _module(folder)
    write(folder / ".venv" / NOTE, "{}")
    (folder / ".venv" / up.LOCK_FILE).mkdir()
    monkeypatch.setattr(mod, "_finish_earlier", None)
    assert mod.main(["--repair"]) == 0 and (folder / ".venv" / NOTE).exists()


# ------------------------------------------------------------------ 6: no packages for files of two versions
@pytest.mark.parametrize("lock", [True, False])
def test_with_a_note_the_packages_wait(folder, monkeypatch, lock):
    mod, ran, shown = _module(folder), [], []
    monkeypatch.setattr(mod, "sync_packages", lambda *a: ran.append(1) or [])
    monkeypatch.setattr(mod, "_show_console", lambda: shown.append(1))            # its window may be minimised
    if not lock:
        def none(*a):
            raise OSError(13, "no such file here")
        monkeypatch.setattr(mod, "_lock", none)
    assert mod.main(["--deps"]) == 0 and ran == [1] and not shown
    write(folder / ".venv" / NOTE, "{}")
    assert mod.main(["--deps"]) == 4 and ran == [1] and shown


@windows
@pytest.mark.parametrize("copy", [False, True])
def test_start_bat_starts_nothing_when_the_note_comes_after_its_first_look(start, folder, copy):
    """DBDMS_UPDATED: the start.bat that a finished update began anew – and meanwhile another start is at the next one."""
    write(folder / ".venv" / NOTE, "{}")
    if copy:
        write(folder / ".venv" / HELPER, "raise SystemExit(1)\n")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("DBDMS_")}
    cmd = os.path.join(os.environ["SystemRoot"], "System32", "cmd.exe")
    r = subprocess.run([cmd, "/d", "/c", r".\start.bat"], cwd=folder, env=dict(env, DBDMS_LANG="de", DBDMS_UPDATED="1"),
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=100, creationflags=0x08000000)
    out = r.stdout.decode("utf-8", "replace")
    assert r.returncode == 4 and "noch einmal starten" in out and "start again" in out, out
    assert not (folder / "started.txt").exists() and not (folder / "pip.txt").exists()


# ------------------------------------------------------------------ 7: the files of the program in use
def _in_use(folder):
    """The real .gitignore, and what the program writes – none of it is git's."""
    _publish(folder, {".gitignore": _read(".gitignore")})
    assert up.update(str(folder))[0] == 3
    for n, name in enumerate([*RUNTIME, "fogscout-korpus.zip"]):
        write(folder / name, f"{n}\n")
    _publish(folder, {**{k: v.replace("2", "3") for k, v in NEW.items()}, "own.py": "o = 3\n"})
    return {name: (folder / name).read_bytes() for name in [*RUNTIME, "fogscout-korpus.zip"]}


@pytest.mark.parametrize("what", ["whole", "one file", "a new file", "every file", "zeros in the new version"])
def test_the_updater_changes_no_file_of_the_program_in_use(folder, monkeypatch, what):
    mine = _in_use(folder)
    assert git(folder, "status", "--porcelain").stdout == ""
    if what == "zeros in the new version":
        _came(folder, monkeypatch, lambda: _zeros(folder / "aaa.py"))
    elif what != "whole":
        _cut_off(folder, monkeypatch, lambda: HALFWAY[what](folder) if what in HALFWAY else _put_new(folder, *NEW))
    for _ in range(2):
        up.update(str(folder))
        assert {name: (folder / name).read_bytes() for name in mine} == mine
    assert head(folder) == head(folder.parent / "dev") and git(folder, "status", "--porcelain").stdout == ""


def test_a_gitignore_of_zeros_is_written_again(folder, monkeypatch):
    mine = _in_use(folder)
    _publish(folder, {".gitignore": _read(".gitignore") + "more/\n"})
    _came(folder, monkeypatch, lambda: _zeros(folder / ".gitignore"))
    assert up.update(str(folder)) == (0, "") and _is_new(folder, ".gitignore") and _free(folder)
    assert git(folder, "status", "--porcelain").stdout == ""
    assert {name: (folder / name).read_bytes() for name in mine} == mine


def test_git_has_no_file_that_gitignore_names():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.exists(os.path.join(root, ".git")):
        pytest.skip("no clone")
    r = subprocess.run(["git", "ls-files", "-c", "-i", "--exclude-standard"], cwd=root, capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout == ""
    assert "fogscout-korpus.zip" in _read(".gitignore").splitlines()


def test_the_privacy_page_names_the_copy():
    assert _read("PRIVACY.md").count(HELPER) == 2                                  # German and English


# ------------------------------------------------------------------ 8: names, links, other branches, cmd
def _names(folder):
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*")
                  if p.is_file() and not {".git", ".venv", "__pycache__"} & set(p.relative_to(folder).parts))


@pytest.mark.parametrize("old,new", [("own.py", "Own.py"), ("docs", "Docs")], ids=["file", "folder"])
def test_a_name_that_changed_only_its_case_since_is_there(folder, old, new):
    """Over two releases, and the user leaves the one between out."""
    dev = folder.parent / "dev"
    _publish(folder, {"docs/a.txt": "1\n", "docs/b.txt": "1\n"})
    assert up.update(str(folder))[0] == 3
    git(dev, "mv", old, "between")
    _publish(folder)
    git(dev, "mv", "between", new)
    _publish(folder)
    assert up.update(str(folder))[0] == 3
    assert _names(folder) == sorted(git(folder, "ls-files", "-z").stdout.strip("\0").split("\0"))
    assert git(folder, "status", "--porcelain").stdout == "" and up.update(str(folder))[0] == 0


def test_what_is_saved_while_git_compares_stays(folder, monkeypatch):
    _came(folder, monkeypatch, lambda: _put(folder, "gone.py", b"g = 1\n"))        # other line ends: git has to compare
    real, times = up._git, []

    def saved(root, *args, **kw):
        out = real(root, *args, **kw)
        if args[0] == "hash-object" and "--path=gone.py" in args:
            times.append(1)
            _put(folder, "gone.py", b"MINE\r\n")
        return out
    monkeypatch.setattr(up, "_git", saved)
    assert _whole(folder) and times and (folder / "gone.py").read_bytes() == b"MINE\r\n"


@pytest.mark.parametrize("where", [["switch", "-c", "mine"], ["checkout", "--detach"]], ids=["branch", "detached"])
@pytest.mark.parametrize("index", [True, False])
def test_on_another_branch_no_file_is_changed(folder, monkeypatch, where, index):
    old = (folder / "gone.py").read_bytes()
    _came(folder, monkeypatch, index=index)
    if index:
        git(folder, *where)
    else:                                                          # its index waits still, only HEAD goes elsewhere
        git(folder, "branch", "mine")
        (folder / ".git" / "HEAD").write_text("ref: refs/heads/mine\n" if where[0] == "switch" else head(folder) + "\n")
    _put(folder, "gone.py", old)
    assert _whole(folder) and _is_new(folder) and (folder / "gone.py").read_bytes() == old


def test_zeros_on_another_branch_stay_and_the_way_out_helps(folder, monkeypatch):
    _came(folder, monkeypatch, index=True)
    git(folder, "switch", "-c", "mine")
    _zeros(folder / "aaa.py")
    code, msg = up._finish_earlier(str(folder))
    assert code == 4 and not (folder / "aaa.py").read_bytes().strip(b"\0")
    for command in _way_out(msg):
        git(folder, *command.split())
    assert _whole(folder) and _is_new(folder)


@pytest.mark.parametrize("text", [b"b =", b""])
@pytest.mark.parametrize("more", [-3, 90, 0])
def test_only_zeros_of_the_length_git_gives_say_how_far_it_came(folder, monkeypatch, text, more):
    assert up.update(str(folder))[0] == 3
    _publish(folder, {"a.bin": "a = 1234567\n", "b.txt": "b = 1234567\n"})
    _cut_off(folder, monkeypatch, lambda: None)
    _put(folder, "a.bin", bytes(len(_new_bytes(folder, "a.bin")) + more))
    _put(folder, "b.txt", text)
    up._finish_earlier(str(folder))
    assert ((folder / "a.bin").exists(), (folder / "b.txt").exists()) == (bool(more), bool(more))


def _junction(at, to):
    subprocess.run(["cmd", "/c", "mklink", "/J", str(at), str(to)], check=True, capture_output=True)


@windows
@pytest.mark.parametrize("lang", ["de", "en"])
@pytest.mark.parametrize("name", ["docs/in/a.txt", "docs/in/b.txt"], ids=["changed file", "new file"])
def test_a_folder_that_is_a_link_is_named_and_the_program_starts(folder, monkeypatch, name, lang):
    monkeypatch.setattr(up, "_lang", lang)
    _publish(folder, {"docs/in/a.txt": "1\n"})
    assert up.update(str(folder))[0] == 3
    away = folder.parent / "elsewhere"
    (folder / "docs").rename(away)
    _junction(folder / "docs", away)
    try:
        _publish(folder, {name: "2\n"})
        before, at = {p.name: p.read_bytes() for p in (away / "in").iterdir()}, head(folder)
        for _ in range(2):
            code, msg = up.update(str(folder))
            assert code == 1 and {"de": "Der Ordner „docs“", "en": "the folder “docs”"}[lang] in msg and "\n" not in msg, msg
        state, msg, can = up.check(str(folder))
        assert state == "available" and not can and "docs" in msg
        assert head(folder) == at and _free(folder) and {p.name: p.read_bytes() for p in (away / "in").iterdir()} == before
    finally:
        os.rmdir(folder / "docs")                                                  # only the link
    away.rename(folder / "docs")                                                   # what the message says
    assert up.update(str(folder))[0] == 3 and (folder / name).read_text() == "2\n"


@windows
def test_nothing_is_written_through_a_link_in_the_place_of_a_new_folder(folder):
    outside = folder.parent / "outside"
    outside.mkdir()
    _junction(folder / "new", outside)
    try:
        code, msg = up.update(str(folder))
        assert code == 1 and "„new“" in msg and not list(outside.iterdir()) and _free(folder), msg
    finally:
        os.rmdir(folder / "new")
    assert up.update(str(folder))[0] == 3


@windows
def test_a_link_the_update_has_nothing_to_do_with_does_not_matter(folder):
    outside = folder.parent / "outside"
    outside.mkdir()
    write(folder / ".git" / "info" / "exclude", "user_maps\n")
    _junction(folder / "user_maps", outside)
    try:
        assert up.update(str(folder))[0] == 3
    finally:
        os.rmdir(folder / "user_maps")


@windows
@pytest.mark.parametrize("more", [3, 10, 20, 40, 80])
def test_start_bat_begins_anew_when_the_copy_changed_it_and_the_note_stays(start, folder, monkeypatch, more):
    text = _read("start.bat").replace("@echo off\n", "@echo off\n" + "rem new new new\n" * more, 1)
    _publish(folder, {"start.bat": text + "rem end\n"})
    _cut_off(folder, monkeypatch, lambda: (_put_new(folder, *NEW, "start.bat"), (folder / "gone.py").unlink()))
    write(folder / ".git" / "info" / "exclude", "settings.json\n")
    write(folder / "settings.json", '{"auto_update": false}')
    helper = folder / ".venv" / HELPER
    whole = helper.read_text(encoding="utf-8")
    write(helper, whole.replace('\nif __name__ == "__main__":', '\n_drop_note = lambda root: False\nif __name__ == "__main__":'))
    code, out, started, pip = start("tray")
    assert (code, started, len(pip)) == (0, ["1.0.0 --tray"], 1), out
    assert not any(word in out for word in ("nicht erkannt", "nicht gefunden", "not recognized", "falsch geschrieben")), out


@windows
@pytest.mark.parametrize("what", ["start.bat", "aaa.py", "nothing"])
def test_the_copy_says_whether_it_changed_start_bat(folder, monkeypatch, what):
    _cut_off(folder, monkeypatch, lambda: _put_new(folder, *([what] if what != "nothing" else [])))
    r = subprocess.run([sys.executable, "-I", str(folder / ".venv" / HELPER), "--repair"], capture_output=True, timeout=100)
    assert r.returncode == (3 if what == "start.bat" else 0) and _free(folder), r


@windows
def test_the_copy_takes_no_module_from_beside_it(start, folder, monkeypatch):
    _cut_off(folder, monkeypatch, lambda: _put_new(folder, "aaa.py"))
    write(folder / ".venv" / "json.py", "raise SystemExit(0)\n")
    code, out, started, _pip = start("tray")
    assert code == 0 and started == ["2.0.0 --tray"] and TOLD not in out, out      # the copy did it, not the updater


@windows
def test_start_bat_starts_nothing_when_the_packages_were_left_out(start, folder):
    """--deps answers 4, and right after that the other start is through."""
    text = _read(UPDATER)
    write(folder / UPDATER, text.replace('\nif __name__ == "__main__":',
                                         '\n_show_console = lambda: os.remove(os.path.join(".venv", NOTE_FILE))\nif __name__ == "__main__":'))
    write(folder / ".venv" / NOTE, "{}")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("DBDMS_")}
    cmd = os.path.join(os.environ["SystemRoot"], "System32", "cmd.exe")
    r = subprocess.run([cmd, "/d", "/c", r".\start.bat"], cwd=folder, env=dict(env, DBDMS_LANG="de", DBDMS_UPDATED="1"),
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=100, creationflags=0x08000000)
    out = r.stdout.decode("utf-8", "replace")
    assert r.returncode == 4 and "noch einmal starten" in out and not (folder / ".venv" / NOTE).exists(), out
    assert not (folder / "started.txt").exists() and not (folder / "pip.txt").exists()


def _no_python(venv):
    (venv / "Scripts" / "python.exe").rename(venv / "away.exe")


CANNOT_START = {
    "no python.exe": _no_python,
    "no Scripts": lambda venv: (venv / "Scripts").rename(venv / "Away"),
    "no program": lambda venv: (_no_python(venv), (venv / "Scripts" / "python.exe").write_bytes(b"MZ no program")),
    "a folder": lambda venv: (_no_python(venv), (venv / "Scripts" / "python.exe").mkdir()),
    "no pyvenv.cfg": lambda venv: (venv / "pyvenv.cfg").unlink(),
    "its Python is gone": lambda venv: write(venv / "pyvenv.cfg", "home = C:\\nowhere\nversion = 3.14.0\n"),
}


@windows
@pytest.mark.parametrize("what", CANNOT_START)
def test_start_bat_says_what_to_do_when_the_copy_cannot_be_started(start, folder, monkeypatch, what):
    _cut_off(folder, monkeypatch, lambda: _put_new(folder, "aaa.py"))
    again, text = r'cmd /d /c "".\%~nx0" %MODE%"', (folder / "start.bat").read_text(encoding="utf-8")
    assert text.count(again) == 3
    write(folder / "start.bat", text.replace(again, "echo AGAIN"))            # begun anew it would come here once more
    CANNOT_START[what](folder / ".venv")
    code, out, started, pip = start("tray")
    assert code == 4 and "AGAIN" not in out and "git stash" in out and not started and not pip, out


@windows
def test_start_bat_goes_on_when_only_the_case_of_its_name_changed(start, folder, monkeypatch):
    """The copy needs a second look for it, and the updater after it does that."""
    dev = folder.parent / "dev"
    assert up.update(str(folder))[0] == 3
    git(dev, "mv", "start.bat", "between.bat")
    _publish(folder)
    git(dev, "mv", "between.bat", "Start.bat")
    _publish(folder)
    _cut_off(folder, monkeypatch, lambda: None)
    code, out, started, _pip = start("tray")
    assert code == 0 and started == ["2.0.0 --tray"] and (folder / "start.bat").exists(), out
    assert not any(word in out for word in ("nicht gefunden", "falsch geschrieben", "cannot be found", "not recognized")), out


def _new_case(folder, text=None):
    """Two versions on: start.bat has another case in its name, and perhaps another content."""
    dev = folder.parent / "dev"
    git(dev, "mv", "start.bat", "between.bat")
    _publish(folder)
    git(dev, "mv", "between.bat", "Start.bat")
    if text:
        write(dev / "Start.bat", text)
    _publish(folder)


@windows
def test_the_old_version_is_whole_again_when_the_case_of_a_name_changed(folder, monkeypatch):
    assert up.update(str(folder))[0] == 3
    old, text = head(folder), (folder / "start.bat").read_bytes()
    _new_case(folder)
    _breaks(monkeypatch, lambda: None)
    up.update(str(folder))
    assert (folder / "start.bat").read_bytes() == text
    assert head(folder) == old and _free(folder) and git(folder, "status", "--porcelain").stdout == ""


@windows
def test_start_bat_is_there_after_an_update_that_could_not_write_a_file(start, folder):
    """The case of its name changed, and another program has a file of the update open; the next start gets it all."""
    assert up.update(str(folder))[0] == 3
    _new_case(folder, _read("start.bat") + "rem end\n")
    _publish(folder, {"zzz.py": "z = 3\n"})
    with open(folder / "zzz.py", "rb"):
        start("tray")
    assert (folder / "start.bat").exists()
    code, out, started, _pip = start("tray")
    assert code == 0 and started == ["2.0.0 --tray"], out


def _in_a_job(folder, seconds):
    """start.bat, ended with all it started after ``seconds`` → (exit code or None, output)"""
    k, nt = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
    k.CreateJobObjectW.restype = ctypes.c_void_p
    job, info = ctypes.c_void_p(k.CreateJobObjectW(None, None)), (ctypes.c_byte * 144)()
    ctypes.c_uint32.from_buffer(info, 16).value = 0x2000                       # KILL_ON_JOB_CLOSE
    assert k.SetInformationJobObject(job, 9, ctypes.byref(info), 144)
    env = {n: v for n, v in os.environ.items() if not n.upper().startswith("DBDMS_")}
    cmd = os.path.join(os.environ["SystemRoot"], "System32", "cmd.exe")
    with open(folder.parent / "out.txt", "wb") as out:
        p = subprocess.Popen([cmd, "/d", "/c", r".\start.bat", "tray"], cwd=folder, env=dict(env, DBDMS_LANG="de"),
                             stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, creationflags=0x08000000 | 4)
        assert k.AssignProcessToJobObject(job, ctypes.c_void_p(int(p._handle)))
        nt.NtResumeProcess(ctypes.c_void_p(int(p._handle)))
        try:
            code = p.wait(seconds)
        except subprocess.TimeoutExpired:
            code = None
        end = time.time() + 10                                                 # the program leaves its trace only then
        while code == 0 and time.time() < end and not (folder / "started.txt").exists():
            time.sleep(0.05)
        time.sleep(0.2)
        k.TerminateJobObject(job, 1)
        k.CloseHandle(job)
        p.wait(20)
    return code, (folder.parent / "out.txt").read_text(encoding="utf-8", errors="replace")


HELD = """
_real_open, _held = open, []
def open(path, *args, **kw):
    if str(path).endswith("start.bat") and len(_held) < {times}:
        _held.append(1)
        raise PermissionError(path)
    return _real_open(path, *args, **kw)
"""
ANOTHER_START = """
_real_lock = _lock
def _lock(root, venv, wait=None):
    with open(os.path.join(root, "..", "old.bat"), "rb") as old, open(os.path.join(root, "start.bat"), "wb") as fh:
        fh.write(old.read())
    return _real_lock(root, venv, wait)
"""
KEEPS_THE_NOTE = "\n_drop_note = lambda root: False\n"


def _new_start_bat(folder, monkeypatch, more, *extra):
    """The update broke off with a start.bat longer at its beginning in place; the copy behaves as ``extra`` says."""
    shutil.copy(folder / "start.bat", folder.parent / "old.bat")
    text = _read("start.bat").replace("@echo off\n", "@echo off\n" + "rem new new new\n" * more, 1)
    _publish(folder, {"start.bat": text + "rem end\n"})
    _cut_off(folder, monkeypatch, lambda: (_put_new(folder, *NEW, "start.bat"), (folder / "gone.py").unlink()))
    write(folder / ".git" / "info" / "exclude", "settings.json\n")
    write(folder / "settings.json", '{"auto_update": false}')
    text, main = (folder / ".venv" / HELPER).read_text(encoding="utf-8"), '\nif __name__ == "__main__":'
    assert text.count(main) == 1
    write(folder / ".venv" / HELPER, text.replace(main, "".join(extra) + main))


@windows
@pytest.mark.parametrize("more", [10, 40, 80])
@pytest.mark.parametrize("what", ["held for a moment", "changed by another start"])
def test_start_bat_begins_anew_when_the_copy_took_it_back(start, folder, monkeypatch, what, more):
    extra = HELD.replace("{times}", "1") if what == "held for a moment" else ANOTHER_START
    _new_start_bat(folder, monkeypatch, more, extra, KEEPS_THE_NOTE)
    code, out = _in_a_job(folder, 60)
    assert code == 0 and (folder / "started.txt").read_text().splitlines() == ["1.0.0 --tray"], out[-600:]
    assert not any(word in out for word in ("nicht erkannt", "nicht gefunden", "not recognized", "falsch geschrieben")), out


@windows
@pytest.mark.parametrize("keeps", [False, True])
def test_start_bat_comes_to_an_end_when_the_copy_can_never_read_it(start, folder, monkeypatch, keeps):
    """Then it cannot say whether it changed it, and beginning anew each time would never end."""
    _cut_off(folder, monkeypatch, lambda: _put_new(folder, "aaa.py"))
    helper, main = folder / ".venv" / HELPER, '\nif __name__ == "__main__":'
    text = helper.read_text(encoding="utf-8")
    assert text.count(main) == 1
    write(helper, text.replace(main, HELD.replace("{times}", "10 ** 9") + (KEEPS_THE_NOTE if keeps else "") + main))
    code, out = _in_a_job(folder, 60)
    assert code == 0 and (folder / "started.txt").exists(), (code, len(out.splitlines()), out[:600])
