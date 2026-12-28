"""1.33.5 (review S2/S4/S5/S6): Fog Scout ran elevated through its task until 1.57.196, and its helper for the hosts
file, the setup and a start as administrator still do – so a normal program of the same user must
not be able to steer what it deletes, writes, starts or loads – no links out of the recordings folder, no written
file that is really another file, no Windows folder or program taken from the environment or found through PATH."""
import ast
import os
import pathlib
import re
import sys

import pytest

from fogscout import fsops, hostsedit, obsrec, paths

PKG = pathlib.Path(__file__).resolve().parent.parent / "fogscout"
posix_links = pytest.mark.skipif(sys.platform == "win32", reason="symlinks need a privilege on Windows; "
                                                                  "the Windows path is covered in test_windows.py")


# ---- S2: deleting only inside the folder
def test_a_plain_file_inside_is_deleted(tmp_path):
    (tmp_path / "Farming").mkdir()
    f = tmp_path / "Farming" / "a.mp4"
    f.write_bytes(b"x")
    fsops.delete_inside(str(tmp_path), str(f))
    assert not f.exists()
    with pytest.raises(FileNotFoundError):                      # like os.remove
        fsops.delete_inside(str(tmp_path), str(f))


def test_nothing_outside_the_folder_is_deleted(tmp_path):
    rec, other = tmp_path / "rec", tmp_path / "other"
    rec.mkdir()
    other.mkdir()
    victim = other / "important.dll"
    victim.write_bytes(b"x")
    for path in (str(victim), str(rec / ".." / "other" / "important.dll"), str(rec)):
        with pytest.raises(fsops.NotInside):
            fsops.delete_inside(str(rec), path)
    assert victim.exists()


@posix_links
def test_a_link_in_the_path_is_never_followed(tmp_path):
    """The attack: a junction "x" → C:\\Windows\\System32 inside the recordings folder and an index line "x/<file>"."""
    rec, system = tmp_path / "rec", tmp_path / "system32"
    rec.mkdir()
    system.mkdir()
    victim = system / "kernel.dll"
    victim.write_bytes(b"x")
    (rec / "x").symlink_to(system, target_is_directory=True)
    (rec / "link.mp4").symlink_to(victim)
    for path in (rec / "x" / "kernel.dll", rec / "link.mp4"):
        with pytest.raises(fsops.NotInside):
            fsops.delete_inside(str(rec), str(path))
    assert victim.exists() and (rec / "link.mp4").is_symlink()


@posix_links
def test_farming_cleanup_does_not_delete_through_a_linked_folder(tmp_path):
    rec, system = tmp_path / "rec", tmp_path / "system32"
    rec.mkdir()
    system.mkdir()
    victim = system / "kernel.dll"
    victim.write_bytes(b"x")
    (rec / "Farming").symlink_to(system, target_is_directory=True)
    entry = obsrec.Recording(file="Farming/kernel.dll", t=0.0, farming=True)
    left, deleted = obsrec.prune_farming(str(rec), [entry], days=1, now=10 * 86400)
    assert victim.exists() and deleted == []


# ---- S6: a file that is there is written in place (the log, the crash file); the admin helper has no such file (FSC-0025)
def test_a_plain_file_is_written_in_place(tmp_path):
    f = tmp_path / "result.json"
    f.write_text("old and longer", encoding="utf-8")
    with fsops.open_plain_for_write(str(f)) as fh:
        fh.write("{}")
    assert f.read_text(encoding="utf-8") == "{}"
    f.unlink()
    with pytest.raises(FileNotFoundError):                       # never created again
        fsops.open_plain_for_write(str(f))


def test_a_second_hard_link_is_refused(tmp_path):
    victim, f = tmp_path / "victim", tmp_path / "result.json"
    victim.write_bytes(b"keep")
    os.link(victim, f)
    with pytest.raises(OSError):
        fsops.open_plain_for_write(str(f))
    assert victim.read_bytes() == b"keep"
    victim.unlink()                                              # one name again
    fsops.open_plain_for_write(str(f)).close()


@posix_links
def test_a_file_that_is_really_another_file_is_not_written(tmp_path):
    victim = tmp_path / "hosts"
    victim.write_text("keep", encoding="utf-8")
    (tmp_path / "link.json").symlink_to(victim)
    with pytest.raises(OSError):
        fsops.open_plain_for_write(str(tmp_path / "link.json"))
    assert victim.read_text(encoding="utf-8") == "keep"


# ---- S4/S5: Windows' own folders and programs
def test_windows_folders_come_from_windows_not_the_environment(monkeypatch):
    monkeypatch.setenv("SystemRoot", "/tmp/evil")
    monkeypatch.setenv("ProgramFiles", "/tmp/evil")
    monkeypatch.setenv("COMSPEC", "/tmp/evil/cmd.exe")
    assert "evil" not in paths.system_dir() and "evil" not in paths.windows_dir()
    assert "evil" not in paths.system_exe("cmd.exe") and paths.system_exe("cmd.exe").endswith("cmd.exe")
    assert "evil" not in hostsedit.system_dir()
    if sys.platform != "win32":                              # on Windows the tests never touch the real hosts file
        monkeypatch.delenv("DBDMS_HOSTS_FILE", raising=False)
        assert "evil" not in hostsedit.hosts_path()
    from fogscout import autostart, restart
    assert "evil" not in restart.start_command() and "evil" not in autostart.relaunch_command()
    assert "evil" not in autostart.task_script(os.getcwd(), "Fog Scout")
    assert "evil" not in autostart.shortcut_script(os.getcwd(), "")
    if sys.platform != "win32":
        assert paths.known_folder("ProgramFiles") == "" and paths.known_folder("nope") == ""


def test_openssl_and_key_log_variables_are_dropped_for_the_elevated_program_and_the_updater():
    """1.55.4 (audit SEC-1): OPENSSL_CONF lets OpenSSL load a provider DLL into the elevated process (OPENSSL_MODULES/
    OPENSSL_ENGINES say where from), SSLKEYLOGFILE makes every TLS context append its keys to a file of the user's
    choosing – both were kept. Now gone from the program's start and from update.py (its own process and git/pip)."""
    from fogscout import launch, update
    env = {"OPENSSL_CONF": "C:/evil/o.cnf", "openssl_modules": "C:/evil", "OPENSSL_ENGINES": "C:/evil",
           "SSLKEYLOGFILE": "C:/Users/x/keys.log", "HTTPS_PROXY": "http://proxy:3128", "PATH": "C:/Windows"}
    kept = {"HTTPS_PROXY": "http://proxy:3128", "PATH": "C:/Windows"}
    assert launch.clean_elevated_environment(env, "") == kept
    assert update._clean_environment(env) == kept


def _tls_max(code: str, conf: str, extra_env=None) -> str:
    """The highest TLS version a context of a child Python allows after ``code`` ran, with OPENSSL_CONF = ``conf``."""
    import subprocess
    env = dict(os.environ, OPENSSL_CONF=conf, **(extra_env or {}))
    probe = (f"import sys; sys.path.insert(0, {str(PKG.parent)!r})\n{code}\n"
             "import ssl; print(ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT).maximum_version.name)")
    r = subprocess.run([sys.executable, "-c", probe], env=env, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip().splitlines()[-1]


@pytest.mark.skipif(sys.platform == "win32", reason="the elevated start is simulated; the probe config is POSIX-tested")
def test_the_program_and_the_updater_clean_their_own_process_before_openssl_reads_its_config(tmp_path):
    """1.55.4 (audit SEC-1): OpenSSL reads OPENSSL_CONF once, when hashlib or ssl is first imported – dropping it for the
    children is not enough. Measured with a config that caps TLS at 1.2: harden_start_environment imported paths
    (secrets → hashlib) before cleaning, so the elevated program had already loaded the user's config; update.py
    imported hashlib at the top. Both now clean first."""
    conf = tmp_path / "o.cnf"
    conf.write_text("openssl_conf = init\n[init]\nssl_conf = ssl\n[ssl]\nsystem_default = sys\n[sys]\n"
                    "MaxProtocol = TLSv1.2\n", encoding="ascii")
    if _tls_max("", str(conf)) != "TLSv1_2":
        pytest.skip("this OpenSSL does not apply the probe config")
    assert _tls_max("from fogscout import launch\nlaunch.elevated = lambda: True\n"
                    "launch.harden_start_environment()", str(conf)) == "MAXIMUM_SUPPORTED"
    assert _tls_max("from fogscout import update\nupdate.sync_packages = lambda root, venv: []\n"
                    "update.main(['--deps'])", str(conf)) == "MAXIMUM_SUPPORTED"
    # nothing before main() of the program loads OpenSSL: the start module itself imports no hashlib/ssl
    import subprocess
    r = subprocess.run([sys.executable, "-E", "-c", f"import sys; sys.path.insert(0, {str(PKG.parent)!r})\n"
                        "import fogscout.__main__\nprint(sorted(m for m in ('_hashlib', '_ssl') if m in sys.modules))"],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0 and r.stdout.strip() == "[]", (r.stdout, r.stderr)


ENV_NAMES = ("SystemRoot", "windir", "ProgramFiles", "ProgramW6432", "COMSPEC", "ProgramData")


def test_no_module_takes_a_windows_folder_from_the_environment():
    bad = []
    for f in sorted(PKG.glob("*.py")):
        text = f.read_text(encoding="utf-8")
        for name in ENV_NAMES:
            for m in re.finditer(r'environ(?:\.get)?[\[(]\s*"' + name + '"', text):
                bad.append(f"{f.name}:{text[:m.start()].count(chr(10)) + 1} {name}")
            if "$env:" + name in text:
                bad.append(f"{f.name} $env:{name}")
    assert bad == []


BARE_OK = {("update.py", "git")}          # start.bat mode only: git comes from the user's PATH on purpose


def test_programs_are_started_by_their_full_path():
    """subprocess with a bare program name searches the current folder and PATH – as administrator."""
    bad = []
    for f in sorted(PKG.glob("*.py")):
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "subprocess"
                    and node.args and isinstance(node.args[0], ast.List) and node.args[0].elts):
                continue
            first = node.args[0].elts[0]
            if isinstance(first, ast.Constant) and isinstance(first.value, str) \
                    and (f.name, first.value) not in BARE_OK:
                bad.append(f"{f.name}:{node.lineno} {first.value}")
    assert bad == []


# V-003 (code review): the guard above sees only a literal list – a command built elsewhere, a shell, os.system and
# friends passed it. Those are now named: no shell at all, no os.system/popen/exec/spawn, and a subprocess call
# whose command is not a literal list only in these reviewed wrappers (their callers hand them full paths).
DYNAMIC_COMMANDS = {
    ("clipedit", "_run_cancellable"), ("clipedit", "run"),   # ffmpeg (ffmpeg_exe: imageio-ffmpeg's full path)
    ("encoders", "_run"), ("obsrec", "_run"), ("obsrec", "_run_until"),   # the same ffmpeg
    ("qt_clip", "run"), ("qt_clip", "run_out"),                # … and here
    ("launch", "start_program"),                               # OBS by the full path the user chose
    ("launch", "_through_users_shell"),                        # explorer's full path + the one quoted target (1.57.171)
    ("restart", "spawn_helper"), ("restart", "wait_and_start"),   # sys.executable / helper_args (full paths)
    ("restart", "_shell_open"),                                # the checked setup copy, executable= its full path
    ("update", "sync_packages"),                               # sys.executable -I -m pip
}
NO_SHELL_CALLS = {"os.system", "os.popen", "os.execv", "os.execve", "os.execl", "os.execle", "os.execlp",
                  "os.execlpe", "os.execvp", "os.execvpe", "os.spawnl", "os.spawnle", "os.spawnlp", "os.spawnlpe",
                  "os.spawnv", "os.spawnve", "os.spawnvp", "os.spawnvpe", "os.posix_spawn", "os.posix_spawnp"}


def test_no_shell_and_every_built_command_is_a_reviewed_wrapper():
    shells, raw, dynamic = [], [], set()
    for f in sorted(PKG.glob("*.py")):
        tree = ast.parse(f.read_text(encoding="utf-8"))

        def visit(node, func, mod=f.stem):
            for child in ast.iter_child_nodes(node):
                fn = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else func
                if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute) \
                        and isinstance(child.func.value, ast.Name):
                    name = f"{child.func.value.id}.{child.func.attr}"
                    if name in NO_SHELL_CALLS:
                        raw.append(f"{mod}:{child.lineno} {name}")
                    if child.func.value.id == "subprocess":
                        if any(k.arg == "shell" and not (isinstance(k.value, ast.Constant) and k.value.value is False)
                               for k in child.keywords):
                            shells.append(f"{mod}:{child.lineno}")
                        if child.func.attr in ("run", "Popen", "call", "check_call", "check_output") \
                                and not (child.args and isinstance(child.args[0], ast.List)):
                            dynamic.add((mod, fn))
                visit(child, fn, mod)
        visit(tree, None)
    assert shells == [] and raw == []
    assert dynamic - DYNAMIC_COMMANDS == set()
    assert DYNAMIC_COMMANDS - dynamic == set(), "a reviewed wrapper no longer builds a command – take it off"
