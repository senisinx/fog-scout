"""Update on start (fogscout/update.py) against real git repositories in a temp folder."""
import json
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import update as up  # noqa: E402

pytestmark = pytest.mark.skipif(up.shutil.which("git") is None, reason="git not installed")


def _alone(environ) -> dict:
    """``environ`` without any GIT_* (GIT_DIR, GIT_WORK_TREE, GIT_CONFIG_* … lead git elsewhere)."""
    return {k: v for k, v in environ.items() if not k.upper().startswith("GIT_")}


def git(cwd, *args, check=True):
    """git in ``cwd`` and nowhere else: nothing inherited, no address but a folder."""
    return subprocess.run(["git", *args], cwd=cwd, check=check, capture_output=True, text=True, encoding="utf-8",
                          env=dict(_alone(os.environ), GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                                   GIT_COMMITTER_EMAIL="t@t", GIT_ALLOW_PROTOCOL="file", GIT_TERMINAL_PROMPT="0",
                                   GIT_CEILING_DIRECTORIES=os.path.dirname(os.path.abspath(cwd))))


@pytest.fixture(autouse=True)
def _own_git_world(tmp_path, monkeypatch):
    """FSC-0024: also for update.py's own calls – no GIT_* from outside, a home folder of its own (no ~/.gitconfig)."""
    for key in set(os.environ) - set(_alone(os.environ)):
        monkeypatch.delenv(key)
    home = tmp_path / "home"
    home.mkdir()
    for key in ("HOME", "USERPROFILE", "XDG_CONFIG_HOME"):
        monkeypatch.setenv(key, str(home))
    for key in ("HOMEDRIVE", "HOMEPATH"):
        monkeypatch.delenv(key, raising=False)
    up._kept.clear()
    yield
    up._kept.clear()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


@pytest.fixture
def repos(tmp_path):
    """origin (the GitHub repository), dev (someone pushing there), user (the user's clone)."""
    origin, dev, user = tmp_path / "origin.git", tmp_path / "dev", tmp_path / "user"
    git(tmp_path, "init", "--bare", "-b", "main", str(origin))
    git(tmp_path, "clone", str(origin), str(dev))
    write(dev / "fogscout" / "__init__.py", '__version__ = "1.0.0"\n')
    write(dev / "start.bat", "echo old\n")
    git(dev, "add", "-A")
    git(dev, "commit", "-m", "first")
    git(dev, "push", "origin", "HEAD:main")
    git(tmp_path, "clone", str(origin), str(user))
    git(user, "config", "protocol.allow", "never")                   # update.py's calls too reach folders only
    git(user, "config", "protocol.file.allow", "always")

    def release(version="1.1.0", subject="Neue Funktion"):
        write(dev / "fogscout" / "__init__.py", f'__version__ = "{version}"\n')
        write(dev / "start.bat", f"echo {version}\n")
        git(dev, "commit", "-am", subject)
        git(dev, "push", "origin", "HEAD:main")
    return user, release


def head(repo):
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def test_a_git_folder_named_in_the_environment_is_never_touched(repos, monkeypatch):
    """FSC-0024: started from a git hook (or with GIT_DIR set by hand) the tests worked in that repository – with
    ``reset --hard`` among them. A stand-in for it: another clone."""
    user, _release = repos
    other = user.parent / "other"
    git(user.parent, "clone", str(user.parent / "origin.git"), str(other))
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    git(user, "commit", "--allow-empty", "-m", "only here")
    log = [(d / ".git" / "logs" / "HEAD").read_text(encoding="utf-8").count("only here") for d in (user, other)]
    assert log == [1, 0]
    assert head(user) != head(other) and head(user) == up._git(str(user), "rev-parse", "HEAD")[1]


def test_the_tests_reach_neither_the_users_git_settings_nor_a_network(repos):
    user, _release = repos
    home = os.path.realpath(os.path.expanduser("~"))
    assert os.path.commonpath([home, os.path.realpath(user.parent)]) == os.path.realpath(user.parent)
    assert not [k for k in os.environ if k.upper().startswith("GIT_")]
    for call in (lambda *a: git(user, *a, check=False).returncode, lambda *a: up._git(str(user), *a)[0]):
        assert call("ls-remote", "https://127.0.0.1:9/x.git") != 0
    assert "not allowed" in git(user, "ls-remote", "https://127.0.0.1:9/x.git", check=False).stderr
    assert "not allowed" in up._git(str(user), "ls-remote", "https://127.0.0.1:9/x.git")[1]


def test_nothing_new(repos):
    user, _ = repos
    assert up.update(str(user)) == (up.NOTHING, "")


def test_updates_fast_forward_and_reports_versions(repos):
    user, release = repos
    release("1.1.0", "Ping unter dem Standort")
    code, msg = up.update(str(user))
    assert code == up.UPDATED
    assert "1.0.0 → 1.1.0" in msg and "Ping unter dem Standort" in msg
    assert (user / "start.bat").read_text() == "echo 1.1.0\n"
    assert up.update(str(user))[0] == up.NOTHING                      # second start: up to date


def test_own_changes_are_never_overwritten(repos):
    user, release = repos
    release()
    write(user / "start.bat", "echo my own change\n")
    code, msg = up.update(str(user))
    assert code == up.SKIPPED and "eigene Änderungen" in msg
    assert (user / "start.bat").read_text() == "echo my own change\n"


def test_runtime_files_do_not_block(repos):
    user, release = repos
    release()
    write(user / "settings.json", "{}")                               # untracked (gitignored in the project)
    assert up.update(str(user))[0] == up.UPDATED


def test_other_branch_is_left_alone(repos):
    user, release = repos
    release()
    git(user, "switch", "-c", "test-branch")
    code, msg = up.update(str(user))
    assert code == up.SKIPPED and "test-branch" in msg


def test_local_commits_prevent_update(repos):
    user, release = repos
    release()
    write(user / "notes.txt", "x")
    git(user, "add", "notes.txt")
    git(user, "commit", "-m", "local")
    before = head(user)
    code, msg = up.update(str(user))
    assert code == up.SKIPPED and "eigene Commits" in msg and head(user) == before


def test_offline_starts_old_version(repos):
    user, release = repos
    release()
    git(user, "remote", "set-url", "origin", str(user.parent / "does-not-exist.git"))
    code, msg = up.update(str(user))
    assert code == up.SKIPPED and "nicht erreichbar" in msg


def test_can_be_switched_off(repos):
    user, release = repos
    release()
    write(user / "settings.json", json.dumps({"auto_update": False}))
    assert up.update(str(user))[0] == up.SKIPPED
    assert (user / "start.bat").read_text() == "echo old\n"


def test_no_update_while_the_settings_are_locked(repos, monkeypatch):
    """Whether updates are switched off is not known then."""
    user, release = repos
    release()
    write(user / "settings.json", json.dumps({"auto_update": False}))

    def locked(path, *a, **k):
        if str(path).endswith("settings.json"):
            raise PermissionError(13, "locked by a backup program")
        return open(path, *a, **k)
    monkeypatch.setattr(up, "open", locked, raising=False)
    code, msg = up.update(str(user))
    assert code == up.SKIPPED and "settings.json" in msg
    assert (user / "start.bat").read_text() == "echo old\n"
    monkeypatch.setattr(up, "open", open)
    (user / "settings.json").unlink()                               # no file yet: a first start looks
    assert up.update(str(user))[0] == up.UPDATED


def test_unpacked_copy_without_git(tmp_path):
    assert up.update(str(tmp_path))[0] == up.SKIPPED


# ------------------------------------------------------------------ packages
def test_packages_installed_only_when_requirements_change(tmp_path):
    root, venv = tmp_path, tmp_path / ".venv"
    venv.mkdir()
    write(root / "requirements.txt", "numpy\n")
    write(root / "requirements-extra.txt", "windows-capture==2.0.1\n")
    calls = []
    run = lambda args: calls.append(args) or 0                      # noqa: E731
    up.sync_packages(str(root), str(venv), run)
    assert len(calls) == 2
    assert "--no-deps" in calls[1] and "--no-deps" not in calls[0]  # extra package never pulls opencv-python
    assert all("--only-binary=:all:" in c for c in calls)            # 1.12.3: no setup.py run as administrator
    up.sync_packages(str(root), str(venv), run)
    assert len(calls) == 2                                           # unchanged: nothing to do
    write(root / "requirements.txt", "numpy\nnew-package\n")
    up.sync_packages(str(root), str(venv), run)
    assert len(calls) == 3 and calls[2][-1].endswith("requirements.txt")


def test_a_note_about_the_packages_that_is_no_text_counts_as_none(tmp_path):
    """1.61.11: it ended every look at the packages with an error – none was ever installed again."""
    root, venv = tmp_path, tmp_path / ".venv"
    venv.mkdir()
    write(root / "requirements.txt", "numpy\n")
    (venv / "requirements.txt.sha256").write_bytes(b"\xff\xfe\x00bad")
    calls = []
    for _ in range(2):
        up.sync_packages(str(root), str(venv), lambda args: calls.append(args) or 0)
    assert len(calls) == 1                                           # installed once, and the note is good again


def test_a_note_that_cannot_be_written_does_not_stop_the_other_packages(tmp_path):
    root, venv = tmp_path, tmp_path / ".venv"
    (venv / "requirements.txt.sha256").mkdir(parents=True)
    write(root / "requirements.txt", "numpy\n")
    write(root / "requirements-extra.txt", "windows-capture==2.0.1\n")
    calls = []
    msgs = up.sync_packages(str(root), str(venv), lambda args: calls.append(args) or 0)
    assert len(calls) == len(msgs) == 2


def test_failed_install_is_retried_next_start(tmp_path):
    root, venv = tmp_path, tmp_path / ".venv"
    venv.mkdir()
    write(root / "requirements.txt", "numpy\n")
    msgs = up.sync_packages(str(root), str(venv), lambda args: 1)
    assert "nicht installiert" in msgs[0]
    calls = []
    up.sync_packages(str(root), str(venv), lambda args: calls.append(args) or 0)
    assert len(calls) == 1


def test_run_as_script_like_start_bat(repos):
    """start.bat runs `python fogscout\\update.py`: standalone, exit code 3 after an update, status for the log."""
    user, release = repos
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout", "update.py")
    script = user / "fogscout" / "update.py"
    script.write_text(open(src, encoding="utf-8").read(), encoding="utf-8")   # untracked copy: does not block
    (user / ".venv").mkdir()
    release("2.0.0", "Große Änderung")
    r = subprocess.run([sys.executable, str(script)], capture_output=True)
    assert r.returncode == up.UPDATED
    status = (user / ".venv" / up.STATUS_FILE).read_text(encoding="utf-8")
    assert "1.0.0 → 2.0.0" in status and "Große Änderung" in status
    r = subprocess.run([sys.executable, str(script)], capture_output=True)
    assert r.returncode == up.NOTHING                                   # restarted start.bat: nothing more to do


# ------------------------------------------------------------------ "Nach Updates suchen" button
def test_check_changes_nothing(repos):
    user, release = repos
    state, msg, can = up.check(str(user))
    assert state == "current" and "1.0.0" in msg and not can
    release("1.2.0", "Knopf für Updates")
    before = head(user)
    state, msg, can = up.check(str(user))
    assert state == "available" and can and "1.0.0 → 1.2.0" in msg and "Knopf für Updates" in msg
    assert head(user) == before and (user / "start.bat").read_text() == "echo old\n"     # only looked


def test_check_reports_own_changes(repos):
    user, release = repos
    release()
    write(user / "start.bat", "echo mine\n")
    state, msg, can = up.check(str(user))
    assert state == "available" and not can and "eigene Änderungen" in msg


def test_check_says_what_stands_in_the_way_of_the_update(repos):
    """1.61.11: it said "available" with the button to install, and the start then skipped the update."""
    user, release = repos
    write(user.parent / "dev" / "new.py", "theirs\n")
    git(user.parent / "dev", "add", "-A")
    release()
    write(user / "new.py", "mine\n")
    state, msg, can = up.check(str(user))
    assert state == "available" and not can and "new.py" in msg and "wegräumen" in msg
    assert (user / "new.py").read_text() == "mine\n"
    (user / "new.py").unlink()
    assert up.check(str(user))[::2] == ("available", True)


def test_check_other_branch(repos):
    user, _ = repos
    git(user, "switch", "-c", "test-branch")
    assert up.check(str(user))[0] == "error"


def test_button_update_works_even_if_start_update_is_off(repos, monkeypatch):
    user, release = repos
    release()
    write(user / "settings.json", json.dumps({"auto_update": False}))
    assert up.update(str(user))[0] == up.SKIPPED
    monkeypatch.setenv("DBDMS_FORCE_UPDATE", "1")                    # set by "Aktualisieren und neu starten"
    assert up.update(str(user))[0] == up.UPDATED


def test_the_version_of_a_revision_before_the_rename_is_read(repos):
    """1.9: up to 1.8.91 the package was dbdmapscout/ – the update message names both versions across the rename."""
    user, _release = repos
    dev = user.parent / "dev"
    git(dev, "mv", "fogscout", "dbdmapscout")
    write(dev / "dbdmapscout" / "__init__.py", '__version__ = "1.8.91"\n')
    git(dev, "commit", "-am", "old layout")
    git(dev, "push", "origin", "HEAD:main")
    assert up._version(str(user), "HEAD") == "1.0.0"
    git(user, "fetch", "origin", "main")
    assert up._version(str(user), "origin/main") == "1.8.91"
    assert up._version(str(user), "HEAD~9") == "?"


def remote_url(repo):
    return git(repo, "config", "--get", "remote.origin.url").stdout.strip()


@pytest.mark.parametrize("old", ["https://github.com/{}/fog-scout.git", "https://github.com/{}/fog-scout",
                                 "https://github.com/{}/dbd-map-scout.git", "git@github.com:{}/fog-scout.git"])
def test_a_clone_from_the_old_account_is_moved_to_the_new_address(repos, old):
    """1.46.6 (user: the old account name should disappear everywhere): an origin under the old GitHub name is set
    to REPO_URL before the fetch – the update itself runs on as before."""
    user, release = repos
    real = remote_url(user)
    old = old.format(up.OLD_OWNER.capitalize() if old.endswith("scout") else up.OLD_OWNER)   # also other letter case
    git(user, "remote", "set-url", "origin", old)
    git(user, "config", f"url.{real}.insteadOf", up.REPO_URL)        # the new address leads to the test origin
    release("1.1.0")
    assert up.update(str(user))[0] == up.UPDATED
    assert remote_url(user) == up.REPO_URL


@pytest.mark.parametrize("other", ["https://github.com/someone/fog-scout.git", "https://github.com/senisinx/fog-scout",
                                   "https://example.com/{}/fog-scout.git", "https://github.com/{}/fog-scout.git.evil"])
def test_any_other_origin_is_left_alone(repos, other):
    user, _release = repos
    other = other.format(up.OLD_OWNER)
    git(user, "remote", "set-url", "origin", other)
    assert up._move_origin(str(user)) is False
    assert remote_url(user) == other


def test_git_runs_without_hooks_fsmonitor_or_user_config(tmp_path, monkeypatch):
    """1.38.21 (audit SEC-2): start.bat runs update.py as administrator in a folder the user writes to, and git reads
    the user's global config (core.fsmonitor = any command, hooks path) and GIT_* variables from HKCU\\Environment.
    Every git call now disables hooks, the fsmonitor command and credential helpers on the command line (which beats
    every config file – the system/global config itself stays: Git for Windows keeps core.autocrlf there) and drops
    GIT_*/SSL_CERT_*/PYTHON* from the environment – proxies stay."""
    seen = {}

    class Done:
        returncode, stdout, stderr = 0, "ok", ""

    def fake_run(exe, args, timeout, **kw):
        args = [exe, *args]
        seen["args"], seen["env"] = args, kw["env"]
        return Done()
    monkeypatch.setattr(up, "_run", fake_run)
    monkeypatch.setenv("GIT_SSL_CAINFO", "C:/evil/ca.pem")
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", "'core.fsmonitor=evil.exe'")
    monkeypatch.setenv("SSL_CERT_FILE", "C:/evil/ca.pem")
    monkeypatch.setenv("PYTHONPATH", "C:/evil")
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy:3128")
    up._kept.clear()
    assert up._git(str(tmp_path), "fetch", "origin") == (0, "ok")
    args, env = seen["args"], seen["env"]
    assert os.path.basename(args[0]).lower().startswith("git") and args[-2:] == ["fetch", "origin"]
    assert "core.fsmonitor=false" in args and any(a.startswith("core.hooksPath=") for a in args)
    hooks = next(a for a in args if a.startswith("core.hooksPath=")).split("=", 1)[1]
    assert hooks == up._no_hooks() and not hooks.startswith(str(tmp_path))     # 1.55.4: never in the user's folder
    assert "credential.helper=" in args and "http.sslVerify=true" in args
    # 1.38.57: the user's global config is off (any program of the user writes it), the system config stays
    assert "GIT_CONFIG_NOSYSTEM" not in env and env["GIT_CONFIG_GLOBAL"] == "/dev/null"
    assert "core.autocrlf=ok" not in args                          # only true/false/input pass
    assert env["GIT_TERMINAL_PROMPT"] == "0" and env["HTTPS_PROXY"] == "http://proxy:3128"
    assert not any(k in env for k in ("GIT_SSL_CAINFO", "GIT_CONFIG_PARAMETERS", "SSL_CERT_FILE", "PYTHONPATH"))


def test_a_hook_planted_in_the_program_folder_never_runs(repos):
    """1.55.4 (audit SEC-3): core.hooksPath pointed to <root>/.venv/no-hooks – a folder the user writes to, so a hook
    planted there ran as administrator on the update's merge. Now it points to a place that can never hold one
    (Linux: the null device; Windows: a missing folder below System32)."""
    user, release = repos
    marker = user / "hook-ran"
    hook = f"#!/bin/sh\necho ran >> '{marker.as_posix()}'\n"
    for folder in (user / ".venv" / "no-hooks", user / ".git" / "hooks"):
        for name in ("post-merge", "pre-commit", "reference-transaction"):
            write(folder / name, hook)
            os.chmod(folder / name, 0o755)
    release("1.1.0")
    assert up.update(str(user))[0] == up.UPDATED
    assert up._git(str(user), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty", "-m", "x")[0] == 0
    assert not marker.exists()
    if sys.platform != "win32":                       # the planted hook itself is runnable: plain git runs it
        git(user, "commit", "--allow-empty", "-m", "y")
        assert marker.exists()
    if sys.platform == "win32":
        assert up._no_hooks().lower().endswith("\\system32\\fogscout-no-hooks")
    else:
        assert up._no_hooks() == os.devnull


def test_only_line_endings_and_safe_folders_come_from_the_global_git_config(tmp_path, monkeypatch):
    """1.38.57 (security review): of the user's global git config only core.autocrlf/core.eol (fixed values) and
    safe.directory are passed on – read with ``git config --get-all``, never an url.insteadOf, filter or askpass."""
    answers = {"core.autocrlf": "true\n", "core.eol": "evil\n", "safe.directory": "C:/Spiele/fog-scout\n*\n"}
    seen = []

    class R:
        def __init__(self, out):
            self.returncode, self.stdout, self.stderr = (0 if out else 1), out, ""

    def fake_run(exe, args, timeout, **kw):
        args = [exe, *args]
        seen.append(args)
        if args[1:3] == ["config", "--global"]:
            assert "GIT_CONFIG_GLOBAL" not in kw["env"]           # the read itself sees the user's file
            return R(answers.get(args[-1], ""))
        return R("ok")
    monkeypatch.setattr(up, "_run", fake_run)
    up._kept.clear()
    up._git(str(tmp_path), "status")
    args = seen[-1]
    pairs = [args[i + 1] for i, a in enumerate(args[:-1]) if a == "-c"]
    assert "core.autocrlf=true" in pairs and not any(p.startswith("core.eol=") for p in pairs)
    assert "safe.directory=C:/Spiele/fog-scout" in pairs and "safe.directory=*" in pairs
    up._git(str(tmp_path), "status")                                 # read once per run
    assert sum(1 for a in seen if a[1:3] == ["config", "--global"]) == len(up.GLOBAL_KEEP)
    up._kept.clear()


def test_packages_come_only_from_pypi_with_their_hashes(tmp_path):
    """1.38.57: pip as administrator – isolated from pip.ini/PIP_*, PyPI only, every file checked by its hash."""
    calls = []
    root, venv = tmp_path, tmp_path / ".venv"
    venv.mkdir()
    (root / "requirements.txt").write_text("numpy==1\n", encoding="utf-8")
    up.sync_packages(str(root), str(venv), run=lambda a: calls.append(a) or 0)
    assert calls and all("--isolated" in c and "--require-hashes" in c for c in calls)
    assert all(c[c.index("--index-url") + 1] == "https://pypi.org/simple" for c in calls)


def test_pip_ignores_the_users_python_and_openssl_variables(tmp_path, monkeypatch):
    """1.55.4 (audit SEC-2): pip ran as administrator as ``python -m pip`` with the user's environment – a sitecustomize
    on PYTHONPATH ran with it (confirmed). Now ``-I`` and the cleaned environment (no PYTHON*/OPENSSL_*/
    SSLKEYLOGFILE/GIT_*; proxies stay)."""
    seen = []

    class Done:
        returncode = 1

    monkeypatch.setattr(up.subprocess, "run", lambda args, **kw: seen.append((args, kw.get("env"))) or Done())
    for k, v in (("PYTHONPATH", "C:/evil"), ("OPENSSL_CONF", "C:/evil/o.cnf"), ("SSLKEYLOGFILE", "C:/keys.log"),
                 ("HTTPS_PROXY", "http://proxy:3128")):
        monkeypatch.setenv(k, v)
    root, venv = tmp_path, tmp_path / ".venv"
    venv.mkdir()
    (root / "requirements.txt").write_text("numpy==1\n", encoding="utf-8")
    up.sync_packages(str(root), str(venv))
    (args, env), = seen
    assert args[:4] == [sys.executable, "-I", "-m", "pip"]
    assert env is not None and env["HTTPS_PROXY"] == "http://proxy:3128"
    assert not any(k.upper() in ("PYTHONPATH", "OPENSSL_CONF", "SSLKEYLOGFILE") for k in env)


# ------------------------------------------------------------------ FSC-0024: only the commit that was checked
@pytest.fixture
def between(monkeypatch):
    """``between(step, act)``: ``act()`` runs once, right before update.py's first git call that contains ``step`` –
    what another program does in the same folder while the update is on its way."""
    real = up._git

    def arm(step, act):
        left = [act]

        def wrapped(root, *args, **kw):
            if step in args and left:
                left.pop()()
            return real(root, *args, **kw)
        monkeypatch.setattr(up, "_git", wrapped)
        return left
    return arm


@pytest.mark.parametrize("step", ["merge-base", "merge"])
def test_a_second_fetch_in_between_installs_nothing_that_was_not_checked(repos, between, step):
    user, release = repos
    release("1.1.0", "checked")
    checked = head(user.parent / "dev")

    def other():
        release("6.6.6", "never looked at")
        git(user, "fetch", "origin", "main")
    left = between(step, other)
    before = head(user)
    code, msg = up.update(str(user))
    assert not left, "the second fetch did not happen"
    assert (code, head(user)) in ((up.UPDATED, checked), (up.SKIPPED, before)), msg
    assert "6.6.6" not in msg and "never looked at" not in msg
    assert "6.6.6" not in (user / "start.bat").read_text()


def test_the_check_speaks_of_the_commit_it_fetched(repos, between):
    """„Nach Updates suchen“: another branch fetched in between is not what the answer is about."""
    user, release = repos
    release("1.1.0", "checked")
    dev = user.parent / "dev"

    def other():
        git(dev, "switch", "--orphan", "apart")
        write(dev / "else.txt", "x")
        git(dev, "add", "-A")
        git(dev, "commit", "-m", "apart")
        git(dev, "push", "origin", "HEAD:apart")
        git(user, "fetch", "origin", "apart")
    left = between("merge-base", other)
    state, msg, can = up.check(str(user))
    assert not left and state == "available" and can and "1.0.0 → 1.1.0" in msg, msg


def _move_on(user, name):
    """A new commit on main without the index, which the update keeps locked („git commit“ is turned away meanwhile)."""
    new = git(user, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", name).stdout.strip()
    git(user, "update-ref", "refs/heads/main", new)


def _own_change(user):
    write(user / "fogscout" / "own.py", "mine = 2\n")


def _older_head(user):
    git(user, "reset", "--hard", "HEAD~1")


FOLDER_CHANGES = {
    "another branch": lambda user: git(user, "switch", "-c", "mine"),
    "no branch": lambda user: git(user, "switch", "--detach"),
    "own change": _own_change,
    "own change, staged": lambda user: (_own_change(user), git(user, "add", "-A")),
    "another commit": _older_head,
}


@pytest.mark.parametrize("what", FOLDER_CHANGES)
def test_a_folder_that_changed_during_the_check_is_left_alone(repos, between, what):
    """The branch, the commit and own changes are asked again right before the merge. The own change is in a file the
    update does not touch: git itself would have merged around it."""
    user, release = repos
    dev = user.parent / "dev"
    write(dev / "fogscout" / "own.py", "mine = 1\n")
    git(dev, "add", "-A")
    release("1.0.1", "before")
    assert up.update(str(user))[0] == up.UPDATED
    release("1.1.0", "checked")
    after = {}

    def change():
        FOLDER_CHANGES[what](user)
        after.update(head=head(user), own=(user / "fogscout" / "own.py").exists()
                     and (user / "fogscout" / "own.py").read_text())
    left = between("merge-base", change)
    code, msg = up.update(str(user))
    assert not left and code == up.SKIPPED and msg.startswith("Update übersprungen"), msg
    assert head(user) == after["head"]
    assert ((user / "fogscout" / "own.py").exists() and (user / "fogscout" / "own.py").read_text()) == after["own"]
    assert "1.1.0" not in (user / "start.bat").read_text()


@pytest.mark.parametrize("answer", [(128, "fatal: ambiguous argument"), (0, ""), (0, "refs/x"), (0, "1234abc")])
def test_a_fetched_commit_without_a_full_id_is_an_error(repos, monkeypatch, answer):
    user, release = repos
    release()
    before, real, asked = head(user), up._git, []

    def broken(root, *args, **kw):
        if args[0] == "rev-parse" and any("refs/fogscout/" in a for a in args):
            asked.append(args)
            return answer
        return real(root, *args, **kw)
    monkeypatch.setattr(up, "_git", broken)
    code, msg = up.update(str(user))
    assert code == up.SKIPPED and msg.startswith("Update übersprungen") and head(user) == before, msg
    assert up.check(str(user))[0] == "error"
    assert len(asked) == 2                                              # exactly once per question


def _refs(repo):
    return git(repo, "for-each-ref", "--format=%(refname)").stdout.split()


def test_a_fetch_right_after_the_own_one_does_not_change_what_was_fetched(repos, between):
    """git's one note of the last fetch (FETCH_HEAD) belongs to everyone: another program fetching develop between the
    fetch and the look at it had develop installed. The update fetches into a name of its own, new for every run."""
    user, release = repos
    release("1.1.0", "checked")
    dev = user.parent / "dev"
    checked = head(dev)

    def other():
        git(dev, "switch", "-c", "develop")
        write(dev / "start.bat", "echo develop\n")
        git(dev, "commit", "-am", "not released")
        git(dev, "push", "origin", "develop")
        git(user, "fetch", "origin", "develop")
    left = between("--verify", other)
    code, msg = up.update(str(user))
    assert not left and code == 3 and head(user) == checked, msg
    assert (user / "start.bat").read_text() == "echo 1.1.0\n"


def test_only_the_branch_main_is_fetched_not_a_tag_of_that_name(repos):
    user, release = repos
    release("1.1.0", "checked")
    dev = user.parent / "dev"
    checked = head(dev)
    git(dev, "commit", "--allow-empty", "-m", "a tag")
    git(dev, "tag", "main")
    git(dev, "push", "origin", "refs/tags/main")
    assert up.update(str(user))[0] == 3 and head(user) == checked
    assert not [r for r in _refs(user) if r.startswith("refs/tags/")]


def test_the_name_of_the_fetched_state_is_new_each_time_and_gone_afterwards(repos, monkeypatch):
    user, release = repos
    release()
    before, real, names = _refs(user), up._git, []

    def seen(root, *args, **kw):
        if args[0] == "fetch":
            names.append(args[-1])
        return real(root, *args, **kw)
    monkeypatch.setattr(up, "_git", seen)
    assert up.check(str(user))[0] == "available" and up.check(str(user))[0] == "available" and _refs(user) == before
    assert up.update(str(user))[0] == 3 and _refs(user) == before
    assert len(set(names)) == 3 and all(n.startswith("+refs/heads/main:refs/fogscout/") for n in names)
    git(user, "remote", "set-url", "origin", str(user.parent / "does-not-exist.git"))
    assert up.update(str(user))[0] == 1 and _refs(user) == before
    with open(up.__file__, encoding="utf-8") as fh:
        assert "FETCH_HEAD" not in fh.read()


# ---- FSC-0024: the merge itself – what is said afterwards is what the folder shows (3 = whole at the new version, 4 =
# nobody knows: nothing may start). What is taken back after a merge that broke off: test_update_broken.py
@pytest.mark.parametrize("what", ["another branch", "no branch"])
def test_another_branch_moved_on_by_the_merge_is_not_told_as_the_update(repos, between, what):
    user, release = repos
    release()
    old = head(user)
    left = between("merge", lambda: FOLDER_CHANGES[what](user))
    code, msg = up.update(str(user))
    assert not left and code == 4 and git(user, "rev-parse", "refs/heads/main").stdout.strip() == old    # TASK-004: was 3
    assert "installiert:" not in msg and "nicht auf dem geprüften Stand" in msg, msg
    code, msg = up.update(str(user))                                    # whole, on a branch of the user's own: no reason
    assert code == 1 and "Zweig" in msg, msg                             # to hold the start any longer


def test_main_moved_on_right_after_the_merge_is_told(repos, monkeypatch):
    user, release = repos
    release()
    real = up._git

    def merge_and_more(root, *args, **kw):
        answer = real(root, *args, **kw)
        if args[0] == "merge":
            _move_on(user, "someone else")
        return answer
    monkeypatch.setattr(up, "_git", merge_and_more)
    code, msg = up.update(str(user))
    assert code == 4 and "nicht auf dem geprüften Stand" in msg, msg


def _broken_merge(monkeypatch, act):
    """The merge does ``act()`` and is then ended by the time limit, as subprocess tells it."""
    real, limits = up._git, []

    def broken(root, *args, **kw):
        if args[0] == "merge":
            limits.append(kw.get("timeout", 15))
            act()
            return 1, "Command 'git merge' timed out"
        return real(root, *args, **kw)
    monkeypatch.setattr(up, "_git", broken)
    return limits


@pytest.mark.parametrize("what, ends", [("start.bat", 1), ("start.bat gone", 1), ("HEAD", 4)])
def test_a_merge_that_broke_off_after_it_changed_the_folder_never_counts_as_an_update(repos, monkeypatch, what, ends):
    """TASK-004: before, 3 – start.bat began anew and started the program from the middle of the update."""
    user, release = repos
    release()
    acts = {"start.bat": lambda: write(user / "start.bat", "echo 1.1.0\n"), "start.bat gone": (user / "start.bat").unlink,
            "HEAD": lambda: _move_on(user, "moved")}
    _broken_merge(monkeypatch, acts[what])
    code, msg = up.update(str(user))
    assert code == ends and "timed out" in msg and "alter Stand bleibt" not in msg, msg
    assert (user / "start.bat").read_text() == "echo old\n"


def test_a_merge_that_failed_without_changing_anything_stays_as_before(repos, monkeypatch):
    user, release = repos
    release()
    before = head(user)
    limits = _broken_merge(monkeypatch, lambda: None)
    code, msg = up.update(str(user))
    assert code == 1 and msg.startswith("Update fehlgeschlagen, alter Stand bleibt") and head(user) == before
    assert limits == [up.MERGE_TIMEOUT] and up.MERGE_TIMEOUT >= 300      # a slow disk must not be what breaks it off


def test_the_exit_codes_are_the_numbers_start_bat_knows():
    assert (up.NOTHING, up.SKIPPED, up.UPDATED, up.BROKEN) == (0, 1, 3, 4)
    with open(os.path.join(os.path.dirname(os.path.dirname(up.__file__)), "start.bat"), encoding="utf-8") as fh:
        line = next(t for t in fh if 'fogscout\\update.py" & ' in t)
    line = line[line.index('fogscout\\update.py" & '):]                        # before it: the copy beside the note
    assert line.index("if errorlevel 4 ") < line.index(up.NOTE_FILE) < line.index("else if errorlevel 3 (")   # "at least"
