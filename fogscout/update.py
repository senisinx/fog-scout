"""Update on start: pull the newest state from GitHub and keep the packages in step.

Run by start.bat with the program's Python, before the program starts:

    python fogscout\\update.py            update check; the exit code says what start.bat does:
        0, 1  go on (nothing new; skipped, or taken back)
        3     begin anew: the new version is there whole, or start.bat is another file than when this began
        4     stop, start nothing: the program files are not certain to be of one version
    python fogscout\\update.py --deps     install packages if requirements*.txt changed since last time; 4 as above
    python .venv\\update_repair.py --repair     a copy of this file, there as long as the note below: only tidy up; 3 =
                                         start.bat is another file than before, 0 = anything else

Standard library only (it runs before anything else and must not depend on the packages).
Only safe updates: on branch main, no own changes to tracked files, fast-forward only.
Anything else (offline, other branch, local commits, git missing, option off) -> skip
quietly and start the version that is there. Only this launcher step talks to GitHub;
the program itself (detection, overlay) still opens no internet connection.

FSC-0024: an update that breaks off is taken back: .venv\\update_pending.json says from before the merge until the
folder is checked which versions are involved; while it is there, the next start tidies up before anything else. What an
update left is judged by the content of its files (``_look``), and only files it brings or takes away are ever changed.
Meanwhile git's own lock on the folder (.git\\index.lock) is one this script made, with its name in it (MARK): only that
one is ever removed, never the lock of another git.
Only one start at a time looks, installs or runs pip here (.venv\\update.lock, a lock of the system: it ends with its
process); another one waits up to LOCK_WAIT seconds and then leaves everything as it is.

The result is left in .venv\\update_status.txt for the program to show in its log.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

UPDATED, NOTHING, SKIPPED = 3, 0, 1
BROKEN = 4                  # the folder is not one whole version, or nobody knows: start.bat starts nothing
FETCH_TIMEOUT = 25          # s; offline or a hanging credential prompt must not block the start
END_WAIT = 5                # s for a git that was ended to let go of its output
# FSC-0024: s for the merge. It only writes files that are here already: nothing to wait for but the disk and the virus
# scanner, and breaking it off halfway is the worst outcome – so far beyond any slow disk; it only ends a git that hangs.
MERGE_TIMEOUT = 600
STATUS_FILE = "update_status.txt"
REPAIR_FILE = "update_repair.py"        # this file, for start.bat: the one in the folder may be damaged
NOTE_FILE = "update_pending.json"       # start.bat looks for this name too
LOCK_FILE = "update.lock"
LOCK_WAIT = 60              # s; longer than a look at GitHub takes (FETCH_TIMEOUT)
MARK = b"Fog Scout update\n"            # what .git/index.lock says while an update is at work (git's own never say that)
OWN_INDEX = "fogscout-index"            # in .git: the index git's merge works on meanwhile
RUN_FILE = "update_git.run"             # in .venv: held open by the git of the merge for as long as it runs
GIT_WAIT = 10               # s for a git that outlived its updater to come to its end
REQUIREMENTS = (("requirements.txt", False), ("requirements-extra.txt", True))   # (file, --no-deps)

# Own small translation table: this script runs before the program and may not import it.
EN = {
    "Update-Prüfung ist ausgeschaltet.": "Update check is switched off.",
    "Keine Update-Prüfung: settings.json ist gerade gesperrt.": "No update check: settings.json is locked right now.",
    "Update übersprungen: git ist nicht installiert.": "Update skipped: git is not installed.",
    "Update übersprungen: kein Git-Ordner (entpackte Kopie).": "Update skipped: not a git folder (unpacked copy).",
    "Update übersprungen: {reason}": "Update skipped: {reason}",
    "Update übersprungen: Der geholte Stand liess sich nicht bestimmen.":
        "Update skipped: the fetched version could not be identified.",
    "Update übersprungen: Der Stand des Ordners hat sich während der Prüfung geändert.":
        "Update skipped: the folder changed during the check.",
    "Update übersprungen: Zweig „{current}“ statt „{branch}“.":
        "Update skipped: branch “{current}” instead of “{branch}”.",
    "Update übersprungen: eigene Änderungen an Programmdateien.":
        "Update skipped: own changes to program files.",
    "Update übersprungen: GitHub nicht erreichbar": "Update skipped: GitHub not reachable",
    "Update übersprungen: eigene Commits auf main (kein reines Nachziehen möglich).":
        "Update skipped: own commits on main (a plain fast-forward is not possible).",
    "Update fehlgeschlagen, alter Stand bleibt: {error}": "Update failed, the old version stays: {error}",
    "Update fehlgeschlagen, alter Stand wiederhergestellt: {error}": "Update failed, the old version is back: {error}",
    "das Einspielen wurde unterbrochen": "installing it was interrupted",
    "Ein anderer Start sucht oder installiert gerade ein Update – warte ...":
        "Another start is looking for or installing an update – waiting ...",
    "Update übersprungen: Ein anderer Start ist noch dabei.": "Update skipped: another start is still at it.",
    "Ein anderer Start spielt gerade ein Update ein und ist noch nicht fertig. Bitte warten und Fog Scout danach noch "
    "einmal starten.":
        "Another start is installing an update and is not done yet. Please wait, then start Fog Scout again.",
    "Pakete nicht geprüft: Ein anderer Start ist noch dabei.": "Packages not checked: another start is still at it.",
    "Update übersprungen: In den Ordner .venv lässt sich nicht schreiben.":
        "Update skipped: the folder .venv cannot be written to.",
    "Update unvollständig ({error}). Die Programmdateien sind nicht sicher von einer einzigen Version, darum startet Fog "
    "Scout nicht. Angefasst wird nur, was vom Update stammt; im Zweifel bleibt eine Datei liegen.\n"
    "  1. Programme schliessen, die Dateien dieses Ordners offen haben, und Fog Scout noch einmal starten.\n"
    "  2. Bleibt die Meldung: Zuerst eigene Dateien anderswohin kopieren. Dann im Programmordner „git checkout HEAD "
    "-- .gitignore“ und danach „git stash -u“ ausführen. Das legt alle Änderungen beiseite; „git stash list“ zeigt, dass "
    "sie noch da sind. Fog Scout starten und die eigenen Dateien einzeln zurückkopieren. Nicht „git stash pop“: Das holt "
    "auch halbe Dateien des Updates zurück.\n"
    "  3. Meldet git „index.lock“: andere git-Programme schliessen oder PC neu starten, dann .git\\index.lock löschen "
    "und Schritt 2.":
        "Update incomplete ({error}). The program files are not certain to be of one single version, so Fog Scout does "
        "not start. Only what came from the update is touched; in doubt a file stays.\n"
        "  1. Close programs that have files of this folder open and start Fog Scout again.\n"
        "  2. If this message stays: first copy your own files elsewhere. Then run “git checkout HEAD -- .gitignore” and "
        "after it “git stash -u” in the program folder. That puts all changes aside; “git stash list” shows that they are "
        "still there. Start Fog Scout and copy your own files back one by one. Not “git stash pop”: that brings back half "
        "files of the update too.\n"
        "  3. If git says “index.lock”: close other git programs or restart the PC, then delete .git\\index.lock and do "
        "step 2.",
    "Update übersprungen: Im Programmordner arbeitet gerade ein anderes Git-Programm (.git\\index.lock). Läuft keines "
    "mehr: PC neu starten, dann die Datei .git\\index.lock löschen.":
        "Update skipped: another git program is at work in the program folder (.git\\index.lock). If none runs any more: "
        "restart the PC, then delete the file .git\\index.lock.",
    "Update übersprungen: Es bringt „{name}“, und etwas mit diesem Namen liegt schon im Programmordner. Bitte wegräumen "
    "oder umbenennen, dann Fog Scout noch einmal starten.":
        "Update skipped: it brings “{name}”, and something of that name is in the program folder already. Please move it "
        "away or rename it, then start Fog Scout again.",
    "Update übersprungen: Im Programmordner arbeitet gerade ein anderes Git-Programm („{name}“). Läuft keines mehr: PC neu "
    "starten, dann diese Datei löschen.":
        "Update skipped: another git program is at work in the program folder (“{name}”). If none runs any more: restart the "
        "PC, then delete that file.",
    "Update übersprungen: Der Ordner „{name}“ im Programmordner ist eine Verknüpfung zu einem anderen Ordner, und durch "
    "eine Verknüpfung schreibt das Update nichts. Fog Scout läuft in der alten Version weiter. Für Updates bitte die "
    "Verknüpfung entfernen und den echten Ordner mit seinem Inhalt an diese Stelle legen, dann Fog Scout noch einmal starten.":
        "Update skipped: the folder “{name}” in the program folder is a link to another folder, and the update writes nothing "
        "through a link. Fog Scout goes on in the old version. To get updates, please remove the link and put the real folder "
        "with its contents in its place, then start Fog Scout again.",
    "Update übersprungen: „{name}“ hat eigene Änderungen, die git nicht beachten soll (skip-worktree oder "
    "assume-unchanged).":
        "Update skipped: “{name}” has changes of your own that git was told to overlook (skip-worktree or assume-unchanged).",
    "das git des Updates arbeitet noch": "the git of the update is still at work",
    "der Ordner steht nicht auf dem geprüften Stand von „{branch}“":
        "the folder is not at the checked version of “{branch}”",
    "Update installiert: {old} → {new}": "Update installed: {old} → {new}",
    "Update installiert.": "Update installed.",
    "Installiere Pakete aus {name} ...": "Installing packages from {name} ...",
    "Pakete aus {name} installiert.": "Packages from {name} installed.",
    "Pakete aus {name} konnten nicht installiert werden (Internet?) – nächster Start versucht es wieder.":
        "Packages from {name} could not be installed (internet?) – the next start tries again.",
    "Suche nach Updates ...": "Looking for updates ...",
    "Update-Prüfung fehlgeschlagen: {error}": "Update check failed: {error}",
    "Kein Update – Version {version} ist aktuell.": "No update – version {version} is up to date.",
    "Update verfügbar: {old} → {new}": "Update available: {old} → {new}",
    "Wird nicht installiert: eigene Änderungen an Programmdateien.":
        "Will not be installed: own changes to program files.",
}
_lang = None


def _language(root) -> str:
    """Same choice as the program: settings.json "ui_language", "auto" = Windows language."""
    env = os.environ.get("DBDMS_LANG")
    if env in ("de", "en"):
        return env
    try:
        with open(os.path.join(root, "settings.json"), encoding="utf-8") as fh:
            setting = json.load(fh).get("ui_language", "auto")
    except (OSError, ValueError, AttributeError):
        setting = "auto"
    if setting in ("de", "en"):
        return setting
    if setting != "auto":                    # 1.47: the other languages of the program – this script speaks English
        return "en"
    try:
        if sys.platform == "win32":
            import ctypes
            return "de" if (ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF) == 0x07 else "en"
        import locale
        return "de" if (locale.getlocale()[0] or os.environ.get("LANG", "")).lower().startswith("de") else "en"
    except Exception:
        return "en"


def _t(root, text, **kw) -> str:
    global _lang
    if _lang is None:
        _lang = _language(root)
    out = EN.get(text, text) if _lang == "en" else text
    return out.format(**kw) if kw else out


# 1.38.21 (audit SEC-2): as fogscout/launch.py – this script runs as administrator from start.bat. 1.55.4 (audit
# SEC-1): also OPENSSL_* (OPENSSL_CONF loads a provider DLL into the process) and SSLKEYLOGFILE (TLS keys to a file).
# 1.57.174: also .NET's (COR_PROFILER_PATH names a DLL .NET programs load).
UNSAFE_PREFIXES = ("SSL_CERT_", "PYTHON", "GIT_", "OPENSSL_", "COR_", "CORECLR_", "COMPLUS_", "DOTNET_")
UNSAFE_NAMES = ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSLKEYLOGFILE")


def _clean_environment(environ) -> dict:
    """``environ`` without the variables a program of the user may set (HKCU\\Environment) to steer git or the
    certificates it trusts. Proxies stay."""
    return {k: v for k, v in environ.items()
            if not (k.upper().startswith(UNSAFE_PREFIXES) or k.upper() in UNSAFE_NAMES)}


def _harden_own_environment() -> list:
    """1.55.4 (audit SEC-1): the same variables out of this process itself, first thing in ``main`` – ``-E`` only
    covers PYTHON*, but OpenSSL reads OPENSSL_CONF when hashlib is first imported (``_digest``; it is imported
    there, not at the top, for this reason). Returns the names dropped."""
    gone = sorted(k for k in os.environ if k not in _clean_environment(os.environ))
    for key in gone:
        del os.environ[key]
    return gone


def _git_exe() -> str | None:
    """1.38.57 (security review): git as administrator – on Windows Git for Windows from its machine-wide entry
    (HKLM, only administrators write it), so a git.exe somewhere earlier on the user's PATH is not taken. Else
    the PATH (Linux, or git installed some other way)."""
    if sys.platform == "win32":
        try:
            import winreg
        except ImportError:
            winreg = None
        for view in ((winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY) if winreg else ()):
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\GitForWindows", 0,
                                    winreg.KEY_READ | view) as key:
                    base = winreg.QueryValueEx(key, "InstallPath")[0]
            except OSError:
                continue
            exe = os.path.join(str(base), "cmd", "git.exe")
            if os.path.isfile(exe):
                return exe
    return shutil.which("git")


# 1.38.57: the only values taken over from the user's global git config (read, never run) – the line endings Git
# for Windows sets and the folders the user marked safe. Everything else in it is ignored.
GLOBAL_KEEP = {"core.autocrlf": ("true", "false", "input"), "core.eol": ("lf", "crlf", "native"),
               "safe.directory": None}
_kept: dict = {}


def _system_dir() -> str:
    """System32 from GetSystemDirectoryW, never from the environment."""
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(32768)
        n = ctypes.windll.kernel32.GetSystemDirectoryW(buf, len(buf))
        if 0 < n < len(buf) and os.path.isabs(buf.value):
            return buf.value
    except Exception:
        pass
    return r"C:\Windows\System32"


def _end_tree(pid) -> None:
    """Windows: the process and all it started. Has to come before the process itself ends: it is the way to the others."""
    try:
        subprocess.run([os.path.join(_system_dir(), "taskkill.exe"), "/T", "/F", "/PID", str(pid)], timeout=10,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        pass


def _run(exe, args, timeout, **kw):
    """``subprocess.run`` with its output caught, whose time limit holds on Windows. 1.61.10: cmd\\git.exe only starts the
    real git, and that one git-remote-https; ``run`` ends the first and then waits, without a limit, for the output the
    others still hold open – a silent server held the start of the program for as long as it liked."""
    if sys.platform != "win32":
        return subprocess.run([exe, *args], capture_output=True, timeout=timeout, **kw)
    p = subprocess.Popen([exe, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), **kw)
    try:
        out, err = p.communicate(timeout=timeout)
    except BaseException as e:
        if isinstance(e, subprocess.TimeoutExpired):
            _end_tree(p.pid)
        p.kill()
        try:
            p.communicate(timeout=END_WAIT)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass                                             # one of them lives on: its output is no longer waited for
        raise
    return subprocess.CompletedProcess(p.args, p.returncode, out, err)


def _global_settings(exe, env) -> list:
    """``-c key=value`` for GLOBAL_KEEP from the user's global config (``git config --global --get-all``)."""
    if exe in _kept:
        return _kept[exe]
    out = []
    for key, allowed in GLOBAL_KEEP.items():
        try:
            r = _run(exe, ["config", "--global", "--get-all", key], 10, text=True, encoding="utf-8", errors="replace",
                     env=env)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if r.returncode != 0:
            continue
        for value in (r.stdout or "").splitlines()[:20]:
            value = value.strip()
            if value and "\0" not in value and (allowed is None or value.lower() in allowed):
                out += ["-c", f"{key}={value}"]
    _kept[exe] = out
    return out


def _git(root, *args, timeout=15, raw=False, index=None, stdin=None, rules="", data=None):
    """(exit code, what git said); ``raw``: its output as the bytes it is, for the content of a file; ``index``: the file
    to work on instead of .git/index (its lock is then beside that one); ``rules``: the commit whose .gitattributes count
    instead of those in the folder – and nothing this clone does not have is fetched; ``data``: what git gets to read."""
    # 1.38.21: git runs as administrator in a folder the user writes to – the settings that make git run a program
    # (hooks, the fsmonitor command, a credential helper) are overridden on the command line, which beats every
    # config file. 1.38.57 (security review): the user's global config (%USERPROFILE%\.gitconfig – any program of
    # the user writes it) is switched off entirely (GIT_CONFIG_GLOBAL): there url.…insteadOf, a smudge filter, an
    # askpass program or http.sslVerify=false would steer the administrator's git. The system config stays (Git for
    # Windows keeps core.autocrlf there; switching it off made every file count as changed – the Windows CI showed
    # it), and of the global one only GLOBAL_KEEP is passed on.
    exe = _git_exe() or "git"
    env = dict(_clean_environment(os.environ), GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")   # never wait for a password
    kept = _global_settings(exe, env)
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"         # Git for Windows maps it to nul
    if index:
        env["GIT_INDEX_FILE"] = os.path.abspath(index)
    if rules:
        env["GIT_ATTR_SOURCE"], env["GIT_NO_LAZY_FETCH"] = rules, "1"
    given = None
    # one worker: ``_half_written`` goes by the order git writes in
    hard = ["-c", "core.fsmonitor=false", "-c", "diff.autoRefreshIndex=false", "-c", "checkout.workers=1",
            "-c", "core.hooksPath=" + _no_hooks(), "-c", "credential.helper=", "-c", "http.sslVerify=true", *kept]
    try:
        if data is not None:                       # from a file: a pipe that is full can hold up both sides
            given = tempfile.TemporaryFile()
            given.write(data)
            given.seek(0)
        text = {} if raw else {"text": True, "encoding": "utf-8", "errors": "replace"}
        r = _run(exe, [*hard, *args], timeout, cwd=root, env=env, stdin=given or stdin, **text)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    finally:
        if given:
            given.close()
    if raw:
        return r.returncode, r.stdout
    return r.returncode, (r.stdout or r.stderr).strip()


def _no_hooks() -> str:
    """1.55.4 (audit SEC-3): where git looks for hooks – a place that can never hold one. Before it was
    <root>/.venv/no-hooks, inside the folder the user writes to: a hook planted there ran as administrator. Linux:
    os.devnull (a device, never a folder). Windows: a folder below System32 that does not exist and only
    administrators could create ("nul" is no safe choice there: git would take it as a folder relative to the
    checkout); System32 from GetSystemDirectoryW, never from the environment."""
    if sys.platform == "win32":
        return os.path.join(_system_dir(), "fogscout-no-hooks")
    return os.devnull


def _enabled(root) -> bool | None:
    """None: the file is there but cannot be read right now (another program holds it) – the choice is not known."""
    if os.environ.get("DBDMS_FORCE_UPDATE") == "1":       # "Aktualisieren und neu starten" in the program
        return True
    try:
        with open(os.path.join(root, "settings.json"), encoding="utf-8") as fh:
            return bool(json.load(fh).get("auto_update", True))
    except PermissionError:
        return None
    except (OSError, ValueError, AttributeError):
        return True


def _version(root, rev) -> str:
    for package in ("fogscout", "dbdmapscout"):            # 1.9: revisions up to 1.8.91 carry the old package
        code, text = _git(root, "show", f"{rev}:{package}/__init__.py")
        m = re.search(r'__version__\s*=\s*"([^"]+)"', text) if code == 0 else None
        if m:
            return m.group(1)
    return "?"


def _repo_problem(root, branch):
    """Why this folder cannot be updated (message), or None."""
    if _git_exe() is None:
        return _t(root, "Update übersprungen: git ist nicht installiert.")
    if not os.path.isdir(os.path.join(root, ".git")):
        return _t(root, "Update übersprungen: kein Git-Ordner (entpackte Kopie).")
    code, current = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if code != 0:
        return _t(root, "Update übersprungen: {reason}", reason=current)
    if current != branch:
        return _t(root, "Update übersprungen: Zweig „{current}“ statt „{branch}“.", current=current, branch=branch)
    return None


# 1.46.6 (user: the old account name should disappear everywhere): clones made before the GitHub account was renamed
# still fetch through GitHub's redirect from the old name – which would end if someone took that name. Exactly
# those origin addresses (also the repository's name before 1.9) are moved to REPO_URL; a fork or any other
# address is left alone.
REPO_URL = "https://github.com/senisinx/fog-scout.git"
OLD_OWNER = "sarujansa"                                # the account's name before 1.46.5 – the only place left
OLD_ORIGIN = re.compile(r"(?i)^(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                        + OLD_OWNER + r"/(?:fog-scout|dbd-map-scout)(?:\.git)?/?$")


def _move_origin(root) -> bool:
    """Point origin from the old account to REPO_URL (only the local .git/config changes). True if moved."""
    code, url = _git(root, "config", "--local", "--get", "remote.origin.url")   # as stored, no insteadOf
    if code != 0 or not OLD_ORIGIN.match(url.strip()):
        return False
    return _git(root, "remote", "set-url", "origin", REPO_URL)[0] == 0


# no name for a file on Windows (a drive, a stream, a device, …), git's own folder, or a sign git's answer could not show
NO_NAME = re.compile(r'''(?ix) ^$ | [\x00-\x1f\\:*?"<>|\ufffd] | [.\ ]$
    | ^(?: \.git | git~1 )$ | ^(?: con | prn | aux | nul | conin\$ | conout\$ | (?:com|lpt)[0-9¹²³] )(?:\ *\..*)?$''')
FULL_ID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")


def _other_lock(root, *names) -> str:
    """What to say about the first of these locks of git that is there – at work or left behind, never ours –, "" = none."""
    for name in names:
        if os.path.lexists(os.path.join(root, ".git", name)):
            return _t(root, "Update übersprungen: Im Programmordner arbeitet gerade ein anderes Git-Programm („{name}“). Läuft "
                            "keines mehr: PC neu starten, dann diese Datei löschen.", name=".git/" + name)
    return ""


def _fetch(root, branch):
    """git fetch; returns (old, new, None) or (None, None, message). FSC-0024: ``new`` is the full id of the fetched
    commit. Fetched is exactly the branch (not a tag of its name), into a name no other run uses: git's own note of the
    last fetch belongs to every program that fetches in this folder. The name is gone again afterwards; the commit
    stays (git clears away what has no name only after two weeks)."""
    _move_origin(root)
    _, old = _git(root, "rev-parse", "HEAD")
    ref = f"refs/fogscout/update-{os.getpid()}-{os.urandom(8).hex()}"
    try:
        code, out = _git(root, "fetch", "--quiet", "--no-tags", "origin", f"+refs/heads/{branch}:{ref}",
                         timeout=FETCH_TIMEOUT)
        if code != 0:
            locked = _other_lock(root, f"refs/remotes/origin/{branch}.lock")
            if locked:
                return None, None, locked
            return None, None, _t(root, "Update übersprungen: GitHub nicht erreichbar") + (
                f" ({out.splitlines()[-1]})" if out else ".")
        code, new = _git(root, "rev-parse", "--verify", ref + "^{commit}")
    finally:
        _git(root, "update-ref", "-d", ref)
    if code != 0 or not FULL_ID.fullmatch(new) or not FULL_ID.fullmatch(old):
        return None, None, _t(root, "Update übersprungen: Der geholte Stand liess sich nicht bestimmen.")
    return old, new, None


def _folder_problem(root, branch, old):
    """FSC-0024: right before the merge – why this folder is not the one that was checked any more, or None."""
    problem = _repo_problem(root, branch)
    if problem:
        return problem
    if _git(root, "rev-parse", "HEAD") != (0, old):
        return _t(root, "Update übersprungen: Der Stand des Ordners hat sich während der Prüfung geändert.")
    if not _clean(root):
        return _t(root, "Update übersprungen: eigene Änderungen an Programmdateien.")
    return None


# ------------------------------------------------------------------ FSC-0024: one start at a time
def _lock(root, venv, wait=None):
    """The open lock file (closing it, or the end of the process however it comes, gives it back), or None when another
    start kept it for ``wait`` seconds. OSError: there can be no such file."""
    fh = open(os.path.join(venv, LOCK_FILE), "a+b")
    end, told = time.monotonic() + (LOCK_WAIT if wait is None else wait), False
    while True:
        try:
            if sys.platform == "win32":
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fh
        except OSError:
            if time.monotonic() >= end:
                fh.close()
                return None
        if not told:
            print(_t(root, "Ein anderer Start sucht oder installiert gerade ein Update – warte ..."), flush=True)
            told = True
        time.sleep(0.2)


def _start_bat(root):
    for pause in (0.1, 0.3, 0.6, 0):                         # another program may hold it for a moment
        try:
            with open(os.path.join(root, "start.bat"), "rb") as fh:
                return fh.read()
        except FileNotFoundError:
            break
        except OSError:
            time.sleep(pause)
    return None


# ------------------------------------------------------------------ FSC-0024: an update that broke off
# git writes the files of the new version one after the other and only then moves HEAD: when it cannot write one (another
# program has it open) or is ended, the folder holds two versions. Taken back is only what the update itself did: a file
# with exactly the content of the new version, or one that is missing although the folder was clean right before. No
# "reset --hard", no "clean": whatever else is there may be the user's.
def _clean(root) -> bool:
    """Files and index as in HEAD (files git does not know do not count)."""
    return all(_git(root, "diff", *args, "--quiet", "HEAD", timeout=60)[0] == 0 for args in ((), ("--cached",)))


def _at(root, branch, commit) -> bool:
    return (_git(root, "symbolic-ref", "--quiet", "HEAD") == (0, f"refs/heads/{branch}")
            and _git(root, "rev-parse", "HEAD") == (0, commit))


def _changed_files(root: str, old: str, new: str):
    """[(path, its id in old, its id in new)] – "" where the version has no such file, "?" for a link or submodule; None:
    git could not say, or a name is no UTF-8 (as bytes: nothing in a name is taken for a line end or replaced)."""
    code, out = _git(root, "diff-tree", "-r", "-z", "--raw", "--no-abbrev", "--no-renames", old, new, raw=True, timeout=60)
    if code != 0:
        return None
    if not out:
        return []
    try:
        parts, files = out.decode("utf-8").split("\0"), []
    except UnicodeDecodeError:
        return None
    for info, path in zip(parts[::2], parts[1::2]):
        modes, ids = info.lstrip(":").split()[:2], info.split()[2:4]
        if len(ids) != 2 or not all(FULL_ID.fullmatch(i) for i in ids) or not path:
            return None
        if any(m not in ("000000", "100644", "100755") for m in modes):          # a link, a submodule: not ours to redo
            ids = ["?", "?"]
        files.append((path, *("" if not i.strip("0") else i for i in ids)))
    return files


def _same_names(root, commit) -> str:
    """A name of ``commit`` that is another one's on this disk ("A.py" and "a.py", "a" and "A/x"), "" = none."""
    if _git(root, "config", "--type=bool", "core.ignorecase") != (0, "true"):
        return ""
    code, out = _git(root, "ls-tree", "-r", "-z", "--name-only", commit, timeout=60)
    if code != 0:
        return "?"
    spelt = {}
    for name in filter(None, out.split("\0")):
        for at in [i for i, c in enumerate(name) if c == "/"] + [len(name)]:
            here = (name[:at], at == len(name))
            if spelt.setdefault(here[0].lower(), here) != here:
                return name
    return ""


def _new_dirs(files) -> set:
    """The folders the files only the new version has lie in."""
    return {path[:at] for path, old_id, _new in files if not old_id for at, char in enumerate(path) if char == "/"}


def _in_the_way(root, files) -> list:
    """New files whose place is taken – not by what the update itself takes away (another spelling, file or folder)."""
    gone = {p.lower() for p, _old, new_id in files if not new_id}
    for p in list(gone):
        gone.update(p[:i] for i, c in enumerate(p) if c == "/")
    return [p for p, old_id, _new in files if not old_id and p.lower() not in gone
            and os.path.lexists(os.path.join(root, p))]


def _overlooked(root, files) -> str:
    """A file of the update with changes git was told not to look at: its merge would refuse, "" = none."""
    code, out = _git(root, "ls-files", "-v", "-z", timeout=60)                    # "H name" = an ordinary one
    marked = {e[2:] for e in out.split("\0") if e and not e.startswith("H ")} if code == 0 else set()
    return next((p for p, old_id, _new in files if p in marked and _content_id(root, p) not in ("", old_id)), "")


def _note_path(root):
    return os.path.join(root, ".venv", NOTE_FILE)


def _repair_path(root):
    return os.path.join(root, ".venv", REPAIR_FILE)


def _write_note(root, note) -> bool:
    """The note – and before it this very file beside it: it loads nothing of the program, so it can put back a damaged
    update.py too (start.bat takes it when there is a note)."""
    path = _note_path(root)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(os.path.abspath(__file__), "rb") as fh:
            _on_disk(_repair_path(root), fh.read())
        _on_disk(path + ".tmp", json.dumps(note).encode())
        os.replace(path + ".tmp", path)
        return True
    except OSError:
        return False


def _read_note(root):
    """What the note says; None: there is none; {}: there is one, but it cannot be used."""
    try:
        with open(_note_path(root), encoding="utf-8") as fh:
            note = json.load(fh)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        return {}
    good = (isinstance(note, dict)
            and all(isinstance(note.get(k), str) and FULL_ID.fullmatch(note[k]) for k in ("old", "new"))
            and isinstance(note.get("branch"), str)
            and isinstance(note.get("no_dirs"), list) and all(isinstance(x, str) for x in note["no_dirs"]))
    return note if good else {}


def _patiently(act, still=lambda: True) -> bool:
    """``act()``, a few times: a virus scanner holds a file just written for a moment. ``still()`` right before each."""
    for pause in (0.1, 0.3, 0.6, 1, 0):
        try:
            if not still():
                return False
            act()
            return True
        except FileNotFoundError:
            return False
        except OSError:
            time.sleep(pause)
    return False


def _drop_note(root) -> bool:
    """The note, then the copy: one without the other does nothing."""
    gone = _patiently(lambda: os.remove(_note_path(root))) or not os.path.lexists(_note_path(root))
    if gone:
        _patiently(lambda: os.remove(_repair_path(root)))
    return gone


def _content_id(root, path):
    """The id git would give the file as it is now (line endings turned back as for a commit); "" = no file there,
    "?" = something else, or it cannot be read, or its folder is a link or junction: what lies behind it is not ours."""
    full = os.path.join(root, path)
    here = os.path.join(os.path.realpath(root), os.path.dirname(path))
    if os.path.normcase(os.path.realpath(os.path.dirname(full))) != os.path.normcase(os.path.normpath(here)):
        return "?"
    if not os.path.lexists(full):
        return ""
    if os.path.islink(full) or not os.path.isfile(full):
        return "?"
    code, out = _git(root, "hash-object", f"--path={path}", full)
    return out if code == 0 and FULL_ID.fullmatch(out) else "?"


def _fresh(path: str):
    """A file of ours to write, always a new one: one that is there may be another name of somebody's file."""
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
    return open(path, "xb")


def _on_disk(path: str, data: bytes) -> None:
    """A file of ours with this content, on the disk before anything that follows."""
    with _fresh(path) as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())


def _inside(root: str, path: str) -> bool:
    """``path`` lies in the program folder as written: not outside, not in .git, not behind a link or junction."""
    parts = path.split("/")
    if any(NO_NAME.search(p) for p in parts):
        return False
    here = os.path.join(os.path.realpath(root), *parts[:-1])
    real = os.path.realpath(os.path.join(root, *parts[:-1]))
    return os.path.normcase(real) == os.path.normcase(here)


def _linked(root: str, files) -> str:
    """The folder of the program that is a link or junction and has files of the update behind it, "" = none."""
    for path in (f[0] for f in files):
        if not _inside(root, path):
            return next((path[:i] for i, c in enumerate(path) if c == "/" and not _inside(root, path[:i] + "/x")), path)
    return ""


def _read(root: str, path: str, most: int):
    """The bytes of the file as it is now, one more than ``most`` at the utmost; None = there is none. OSError: it cannot be
    read, is no file, or is not ours to touch."""
    full = os.path.join(root, path)
    if not _inside(root, path) or os.path.islink(full):
        raise OSError(path)
    if not os.path.lexists(full):
        return None
    if not os.path.isfile(full):
        raise OSError(path)
    try:
        with open(full, "rb") as fh:
            return fh.read(most + 1)
    except FileNotFoundError:
        return None


def _contents(root: str, commit: str, wanted) -> dict:
    """{path: its content in ``commit`` as git would write it here} for ``wanted``, [(path, id)], all from one git; {} when
    its answer is not exactly that (then each is asked for alone). The size it tells is the one before the line ends are
    changed, so a word nobody can know is asked for after each file, and git says that it has no such thing."""
    if not wanted:
        return {}
    word = os.urandom(24).hex()
    asked = "".join("%s %s\n%s%d -\n" % (known_id, path, word, i) for i, (path, known_id) in enumerate(wanted))
    code, out = _git(root, "cat-file", "--batch=%(objectname)", "--filters", raw=True, rules=commit, data=asked.encode(),
                     timeout=60)
    if code != 0:
        return {}
    found, at = {}, 0
    for i, (path, known_id) in enumerate(wanted):
        head, end = b"%s\n" % known_id.encode(), b"\n%s%d missing\n" % (word.encode(), i)
        stop = out.find(end, at + len(head))
        if not out.startswith(head, at) or stop < 0:
            return {}
        found[path], at = out[at + len(head):stop], stop + len(end)
    return found if at == len(out) else {}


def _known(root: str, note: dict, files) -> dict:
    """The contents of ``files`` in both versions, for ``_content``."""
    files = [f for f in files if "?" not in f[1:] and _inside(root, f[0])]
    return {what: _contents(root, note[what], [(f[0], f[i]) for f in files if f[i]]) for i, what in ((1, "old"), (2, "new"))}


def _content(root: str, note: dict, what: str, path: str, known: dict):
    """The file as git would write it for the version ``what``; None: git does not say."""
    if path in known.get(what, ()):
        return known[what][path]
    code, out = _git(root, "cat-file", "--filters", "%s:%s" % (note[what], path), raw=True, rules=note[what])
    return out if code == 0 else None


def _look(root: str, note: dict, path: str, old_id: str, new_id: str, known: dict):
    """(what is there, its bytes when it may be the update's) – all from one reading of the file: "old" | "new" (whole, by
    what git would write or, with other line ends, by its id) | "same" (whole, but it is the same in both) | "begun" (the
    first bytes of the new one, or none yet) | "zeros" (nothing else, as after a power cut: nobody's work; not where the
    update only deletes) | "gone" | "other" | "?" (nobody can say). Each version is compared by its own .gitattributes,
    whatever lies in the folder by now."""
    if "?" in (old_id, new_id) or not _inside(root, path):
        return "?", None
    if not os.path.lexists(os.path.join(root, path)):
        return "gone", None                                  # before git is asked for a content it may not have
    whole = {}
    for what, there in (("old", old_id), ("new", new_id)):
        out = _content(root, note, what, path, known) if there else None
        if out is not None:
            whole[what] = out
    other = "other" if len(whole) == bool(old_id) + bool(new_id) else "?"    # not compared with each: nobody can say
    most = 2 * max(map(len, whole.values()), default=0) + 1024               # with other line ends; more is another file
    try:
        data = _read(root, path, most)
    except OSError:
        return "?", None
    if data is None:
        return "gone", None
    if len(data) > most:
        return other, None
    fits = [what for what in whole if data == whole[what]]
    for what in () if fits else whole:
        code, out = _git(root, "hash-object", "--stdin", "--path=" + path, raw=True, rules=note[what], data=data)
        if code != 0:
            other = "?"
        elif out.strip().decode("ascii", "replace") == {"old": old_id, "new": new_id}[what]:
            fits.append(what)
    if fits:
        return ("same", None) if len(fits) == 2 or whole.get("old") == whole.get("new") else (fits[0], data)
    if new_id and data and not data.strip(b"\0") and other == "other":
        return "zeros", data
    return ("begun", data) if "new" in whole and whole["new"].startswith(data) else (other, None)


def _half_written(files, looks):
    """Which of ``files`` (in the order git works in) git was ended in, or None. It deletes first, then writes one after the
    other: all before that one is through, at least one file, and nothing behind it has begun. A file that is the "same" in
    both versions says nothing. Anything else leaves a doubt – also when git could not write one before it (held open) and
    was ended later: then it stays."""
    through = [what in ("new", "zeros") if new_id else what == "gone"
               for (_path, _old, new_id), (what, _data) in zip(files, looks)]
    waiting = [what in ("old", "same") or what == "gone" and not old_id
               for (_path, old_id, _new), (what, _data) in zip(files, looks)]
    for i, (what, _data) in enumerate(looks):
        before = [done for done, (other, _data) in zip(through[:i], looks) if other != "same"]
        if what == "begun" and before and all(before) and all(waiting[i + 1:]):
            return i
    return None


def _set(root: str, path: str, data: bytes, still, missing: bool = False) -> bool:
    """The file gets this content in one step, while ``still()``; ``missing``: only where there is none."""
    full, new_file = os.path.join(root, path), _note_path(root) + ".file"
    try:
        _on_disk(new_file, data)                             # the note goes after it
        os.makedirs(os.path.dirname(full), exist_ok=True)
    except OSError:
        return False
    # a missing one: rename never replaces a file on Windows
    done = _patiently(lambda: os.rename(new_file, full) if missing else os.replace(new_file, full), still)
    if not done:
        _patiently(lambda: os.remove(new_file))
    return done


def _put_back(root: str, note: dict, path: str, old_id: str, what: str, seen, known: dict) -> bool:
    """One file as the old version has it. False = it is not. ``what``, ``seen``: from ``_look``; it is looked at again before
    every try to change it."""
    if what in ("old", "same"):
        return True
    if what == "?":                                          # nobody can say: the next start. But what lies behind a link
        return not old_id and not _inside(root, path)        # is not the update's, and not in its way back
    if what in ("begun", "other"):                           # in doubt it stays; one only the new version has does no
        return not old_id                                    # harm: the old one is whole beside it
    full = os.path.join(root, path)

    def still():
        return _read(root, path, len(seen or b"")) == seen
    if not old_id:
        return what == "gone" or _patiently(lambda: os.remove(full), still)
    data = _content(root, note, "old", path, known)
    return data is not None and _set(root, path, data, still, what == "gone")


# TASK-005: git locks its index with .git/index.lock, and an ended git leaves the file behind. Whose it is, neither its age
# nor its time can say (a "git commit" with its editor open holds it for hours). So the update makes that file itself, with
# MARK in it, and git's merge works on a copy of the index, with a lock of its own beside that. A lock with MARK is ours for
# certain; any other one stays, whatever happens. Nobody else changes the index meanwhile, and .git/index itself stays the
# old one until the merge is through.
def _index_lock(root):
    return os.path.join(root, ".git", "index.lock")


def _marked(root) -> bool:
    try:
        with open(_index_lock(root), "rb") as fh:
            return fh.read(len(MARK) + 1) == MARK
    except OSError:
        return False


def _hold(root) -> bool:
    """git's lock on the index is ours now, or still is (an update that broke off); False: another git has it. Only with
    the lock of ``_lock`` held, so there is no second updater. The file appears whole or not at all, and never over one."""
    if _marked(root):
        return True
    lock = _index_lock(root)
    new = os.path.join(root, ".git", OWN_INDEX + ".mark")
    try:
        _on_disk(new, MARK)
        if sys.platform == "win32":
            os.rename(new, lock)                             # never replaces a file there
        else:
            os.link(new, lock)
    except OSError:
        pass
    try:
        os.remove(new)
    except OSError:
        pass
    return _marked(root)


def _let_go(root) -> None:
    if _marked(root):
        _patiently(lambda: os.remove(_index_lock(root)), lambda: _marked(root))


def _run_path(root):
    return os.path.join(root, ".venv", RUN_FILE)


def _run_merge(root, new):
    """git's merge on the copy of the index. It gets RUN_FILE as its input, which it never reads: Windows does not let
    anybody delete a file that is open, so ``_git_ended`` sees whether it – or the git behind cmd\\git.exe, which goes on
    when only that one is ended – still runs, even when this updater does not any more."""
    index = os.path.join(root, ".git", OWN_INDEX)
    try:
        shutil.copy2(os.path.join(root, ".git", "index"), index)         # with its time: git compares files with it
        with _fresh(_run_path(root)) as fh:
            if sys.platform != "win32":
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return _git(root, "merge", "--ff-only", "--quiet", "--no-overwrite-ignore", new, timeout=MERGE_TIMEOUT,
                        index=index, stdin=fh)
    except OSError as e:
        return 1, str(e)


def _git_ended(root) -> bool:
    """No git of a merge of ours runs any more. In doubt (the file cannot be deleted) it still does."""
    path, end = _run_path(root), time.monotonic() + GIT_WAIT
    while True:
        try:
            if sys.platform != "win32":
                import fcntl
                with open(path, "rb") as fh:
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            os.remove(path)
            return True
        except FileNotFoundError:
            return True
        except OSError:
            if time.monotonic() >= end:
                return False
        time.sleep(0.1)


def _take_index(root: str) -> bool:
    """The copy becomes the index (in one step, as git does it) – while it is locked by us, not by another git."""
    def act():
        with open(os.path.join(root, ".git", OWN_INDEX), "r+b") as fh:
            os.fsync(fh.fileno())
        os.replace(os.path.join(root, ".git", OWN_INDEX), os.path.join(root, ".git", "index"))
    return _patiently(act, lambda: _marked(root))


def _settle(root: str, note: dict, paths) -> bool:
    """What git wrote is on the disk, not only in Windows' memory: once the note is gone, nothing tells of a power cut. One
    that cannot be opened for writing (read-only, or held open for longer) is left out: else nothing would ever start."""
    left = [os.path.join(root, p) for p in [*paths, ".git/HEAD", ".git/refs/heads/" + note["branch"]]]
    for pause in (0.1, 0.3, 0.6, 1, 0):
        held = []
        for path in left:
            try:
                with open(path, "r+b") as fh:                # nothing is written: its time stays
                    os.fsync(fh.fileno())
            except FileNotFoundError:
                pass
            except PermissionError:
                held.append(path)
            except OSError:
                return False
        left = held
        if not left:
            break
        time.sleep(pause)
    return True


def _drop_index(root) -> None:
    """The copy and the lock beside it, which an ended git leaves behind."""
    for end in ("", ".lock"):
        _patiently(lambda: os.remove(os.path.join(root, ".git", OWN_INDEX + end)))


def _index(root, *args) -> None:
    """git ``args`` on a copy of the index, which then takes its place: .git/index itself is locked, by us."""
    index = os.path.join(root, ".git", OWN_INDEX)
    _drop_index(root)
    try:
        shutil.copy2(os.path.join(root, ".git", "index"), index)
    except OSError:
        return
    if _git(root, *args, timeout=60, index=index)[0] == 0 or args[0] == "update-index":     # 1 there: some file differs
        _take_index(root)
    _drop_index(root)


def _forget_sizes(root, paths) -> None:
    """After another core.autocrlf a file put back has another size than the index says, and git then calls it changed
    without a look at what is in it: these entries anew, without a size."""
    if not paths or _git(root, "diff-files", "--quiet")[0] == 0:
        return
    for n in range(0, len(paths), 100):                      # a command line has an end
        code, out = _git(root, "ls-files", "-s", "-z", "--", *(":(literal)" + p for p in paths[n:n + 100]))
        entries = [e.split("\t", 1) for e in out.split("\0") if e] if code == 0 else []
        if entries:
            _index(root, "update-index", *(x for info, path in entries
                                           for x in ("--cacheinfo", ",".join([*info.split()[:2], path]))))
    _index(root, "update-index", "-q", "--refresh")


def _as_written(root) -> set:
    """Files git has not seen change since it wrote them (.git/index is the old one until an update is through); one it was
    told to overlook proves nothing."""
    code, out = _git(root, "ls-files", "-v", "-z", raw=True, timeout=60)
    bad, changed = _git(root, "diff-files", "--name-only", "-z", raw=True, timeout=60)
    if code != 0 or bad != 0:
        return set()
    return {n[2:] for n in _names(out) if n.startswith("H ")} - set(_names(changed))


def _names(out: bytes) -> list:
    """git's answer with -z; a name that is no UTF-8 is still one."""
    return out.decode("utf-8", "surrogateescape").split("\0")


def _restore(root: str, note: dict, again: bool = True):
    """Back to the old version of ``note``, with the index held: (is the folder exactly that now?, was there anything to
    take back?)"""
    old, branch = note["old"], note["branch"]
    files = _changed_files(root, old, note["new"]) if _at(root, branch, old) else None
    if files is None:                                        # moved on or switched: not for us to turn back
        return False, False
    files.sort(key=lambda f: (bool(f[2]), f[0].encode()))    # as git works: what goes, then what comes, by its name
    known = _known(root, note, files)
    looks = [_look(root, note, *f, known) for f in files]
    looks = [("other", None) if what == "zeros" and not f[1]             # git gives a new file another length: somebody
             and len(data) != len(_content(root, note, "new", f[0], known) or b"") else (what, data)     # else made it
             for f, (what, data) in zip(files, looks)]
    if any(f[1] and what == "other" for f, (what, _data) in zip(files, looks)):        # other line ends since the clone
        kept = _as_written(root)
        looks = [("old", None) if f[1] and look[0] == "other" and f[0] in kept else look for f, look in zip(files, looks)]
    changed = any(what in ("new", "begun", "zeros") or what == "gone" and f[1] for f, (what, _data) in zip(files, looks))
    half = _half_written(files, looks)
    if half is not None:                                     # first of all: the others are what says that it is git's
        if not _put_back(root, note, *files[half][:2], "new", looks[half][1], known):
            return False, False
        looks[half] = ("old", None)
    done = [_put_back(root, note, path, old_id, *look, known) for (path, old_id, _new), look in zip(files, looks)]
    for name in sorted(_new_dirs(files) & set(note["no_dirs"]), key=len, reverse=True):
        if _inside(root, name + "/x"):
            try:
                os.rmdir(os.path.join(root, name))           # only an empty one
            except OSError:
                pass
    _index(root, "update-index", "-q", "--refresh")
    _forget_sizes(root, [f[0] for i, (f, (what, _data), back) in enumerate(zip(files, looks, done))
                         if back and f[1] and (what not in ("old", "same") or i == half)])
    whole = False not in done and _clean(root) and _at(root, branch, old)
    if not whole and changed and again and {f[0].lower() for f in files if not f[1]} & {f[0].lower() for f in files if f[1]}:
        return _restore(root, note, False)[0], True          # a name with only its case changed: the old one is written now
    return whole, changed


def _untouched(root: str, note: dict) -> bool:
    """The folder is whole at the old version, and no new file came: git's merge had not begun to write, or all of it is taken
    back. By git's status, and by the files themselves: a file git was told not to look at (skip-worktree) is in no status.
    There an own content stays, and says nothing against it – what is, or may be, the update's does."""
    files = _changed_files(root, note["old"], note["new"]) if _at(root, note["branch"], note["old"]) else None
    known = _known(root, note, files or [])
    return (files is not None and _clean(root)
            and not any(os.path.lexists(os.path.join(root, path)) for path, old_id, _new in files if not old_id)
            and all(_look(root, note, *f, known)[0] in ("old", "same", "other") for f in files if f[1]))


def _marked_files(root: str) -> dict:
    """{file git was told not to look at: "S" (skip-worktree) or a small letter (assume-unchanged)}"""
    code, out = _git(root, "ls-files", "-v", "-z", raw=True, timeout=60)
    return {x[2:]: x[:1] for x in _names(out) if x[:1] == "S" or x[:1].islower()} if code == 0 else {}


def _indexed(root: str, path: str) -> bool:
    """The index has the file, or git does not say."""
    code, out = _git(root, "ls-files", "-z", "--", ":(literal)" + path, raw=True)
    return code != 0 or path in _names(out)


def _damaged(root, path) -> bool:
    """A Python file with a zero in it: Python loads none, so it is nobody's own version of it."""
    try:
        return path.endswith(".py") and b"\0" in (_read(root, path, 1 << 24) or b"")
    except OSError:
        return True


def _arrived(root: str, note: dict, held: bool) -> bool:
    """HEAD is the new version: are the files of the update as it has them? By their content – after a power cut a file may
    be nothing but zeros, with the size and time git remembers. Such a one is written again; any other content may be
    somebody's. Files the update has nothing to do with do not count. Only on the note's own branch a file is changed."""
    every = _changed_files(root, note["old"], note["new"])
    if every is None:
        return False
    files = [f for f in every if f[2]]                       # one it deletes may stay – but not in the index
    known = _known(root, note, files)
    for pause in (0.1, 0.3, 0.6, 1, 0):
        looks = {f[0]: _look(root, note, *f, known) for f in files}
        if "?" not in (what for what, _data in looks.values()):
            break
        time.sleep(pause)                                    # perhaps only held open right now
    else:
        return False                                         # the next time
    ours = held and _at(root, note["branch"], note["new"])
    came = {f[0].lower() for f in files}                     # a name with only its case changed is the new file here
    for path, old_id, new_id in every if ours else ():       # one held open while git took it away: git only warns
        full = os.path.join(root, path)

        def still():
            what, seen = _look(root, note, path, old_id, "", {})
            return what == "old" and _read(root, path, len(seen)) == seen        # git took its time to compare
        if not new_id and path.lower() not in came and os.path.lexists(full) and not _indexed(root, path):
            _patiently(lambda: os.remove(full), still)
    zeros = {path: seen for path, (what, seen) in looks.items() if what == "zeros" and ours}
    for path, seen in zeros.items():
        data = _content(root, note, "new", path, known)
        if data is None or not _set(root, path, data, lambda: _read(root, path, len(seen)) == seen):
            return False
    if zeros:
        _index(root, "update-index", "-q", "--refresh")
    strange = {path: what for path, (what, _data) in looks.items() if what not in ("new", "same") and path not in zeros}
    if strange:                                              # an own content git was told not to look at may stay, and in a
        told = _marked_files(root)                           # sparse checkout a file git leaves out may be missing
        sparse = "gone" if _git(root, "config", "--type=bool", "--get", "core.sparseCheckout") == (0, "true") else ""
        strange = {p for p, what in strange.items() if not (p in told and what == "other" and not _damaged(root, p)
                                                            or told.get(p) == "S" and what == sparse)}
    if strange:
        if held and _clean(root):                            # else git, and the way out in the message, would never see it
            _index(root, "read-tree", "HEAD")
            _index(root, "update-index", "-q", "--refresh")
        return False
    code, out = _git(root, "diff-index", "--cached", "--name-only", "-z", "HEAD", raw=True)
    if code != 0 or {f[0] for f in every} & set(_names(out)):
        return False
    return _settle(root, note, looks)


def _broken(root, error):
    return BROKEN, _t(root, "Update unvollständig ({error}). Die Programmdateien sind nicht sicher von einer einzigen "
                            "Version, darum startet Fog Scout nicht. Angefasst wird nur, was vom Update stammt; im "
                            "Zweifel bleibt eine Datei liegen.\n"
                            "  1. Programme schliessen, die Dateien dieses Ordners offen haben, und Fog Scout noch "
                            "einmal starten.\n"
                            "  2. Bleibt die Meldung: Zuerst eigene Dateien anderswohin kopieren. Dann im "
                            "Programmordner „git checkout HEAD -- .gitignore“ und danach „git stash -u“ ausführen. "
                            "Das legt alle Änderungen beiseite; „git stash list“ zeigt, dass sie noch da sind. Fog "
                            "Scout starten und die eigenen Dateien einzeln zurückkopieren. Nicht „git stash pop“: Das "
                            "holt auch halbe Dateien des Updates zurück.\n"
                            "  3. Meldet git „index.lock“: andere git-Programme schliessen oder PC neu starten, dann "
                            ".git\\index.lock löschen und Schritt 2.", error=error)


def _finish_earlier(root):
    """An earlier update that never got to its end: (exit code, message) – BROKEN = still not whole –, or None when there
    is none, or the folder is in order again (someone tidied up, or it had come through after all)."""
    note = _read_note(root)
    if note is None:
        if _marked(root) and _git_ended(root):               # it ended between its last two steps
            _let_go(root)
        return None
    if not _git_ended(root):                                 # nothing is touched under its hands, its lock least of all
        return _broken(root, _t(root, "das git des Updates arbeitet noch"))
    held = _hold(root)
    try:
        return _tidy(root, note, held)
    finally:
        if held:
            _let_go(root)


def _tidy(root, note, held):
    """``_finish_earlier`` with the index held – or not, when another git has it: then only looked at."""
    why = _t(root, "das Einspielen wurde unterbrochen")
    code, at = _git(root, "rev-parse", "HEAD")
    if code != 0 or not FULL_ID.fullmatch(at):
        return _broken(root, why)
    if not note or at != note["old"]:
        if (note and held and at == note["new"]
                and _git(root, "diff", "--cached", "--quiet", note["old"], timeout=60)[0] == 0):
            # ended after the last file, before the index took its place: that of the merge, if it is whole, else a new one
            own = os.path.join(root, ".git", OWN_INDEX)
            if _git(root, "diff-index", "--cached", "--quiet", at, timeout=60, index=own)[0] != 0 or not _take_index(root):
                _index(root, "read-tree", at)
            _index(root, "update-index", "-q", "--refresh")
        whole = _arrived(root, note, held) if note and at == note["new"] else _clean(root)
        return None if whole and _drop_note(root) else _broken(root, why)
    whole, changed = _restore(root, note) if held else (_untouched(root, note), False)
    if not whole and _git(root, "symbolic-ref", "--quiet", "HEAD") != (0, f"refs/heads/{note['branch']}"):
        whole = _clean(root)                                 # the user works on a branch of their own there
    if not whole or not _drop_note(root):
        return _broken(root, why)
    if not changed:
        return None
    return SKIPPED, _t(root, "Update fehlgeschlagen, alter Stand wiederhergestellt: {error}", error=why)


def _obstacle(root, new, files) -> str:
    """Why this update cannot be installed over the folder as it is, "" = nothing in its way. Only looks."""
    odd = [p for p, *ids in files if "?" in ids or any(map(NO_NAME.search, p.split("/")))]
    odd = odd or [_same_names(root, new)]
    if odd[0]:                                               # could not be written here, or not be taken back
        return _t(root, "Update fehlgeschlagen, alter Stand bleibt: {error}", error=repr(odd[0]))
    link = _linked(root, files)
    if link:                                                 # git would write through it, and nobody could take that back
        return _t(root, "Update übersprungen: Der Ordner „{name}“ im Programmordner ist eine Verknüpfung zu einem anderen "
                        "Ordner, und durch eine Verknüpfung schreibt das Update nichts. Fog Scout läuft in der alten "
                        "Version weiter. Für Updates bitte die Verknüpfung entfernen und den echten Ordner mit seinem "
                        "Inhalt an diese Stelle legen, dann Fog Scout noch einmal starten.", name=link)
    taken = _in_the_way(root, files)
    if taken:
        return _t(root, "Update übersprungen: Es bringt „{name}“, und etwas mit diesem Namen liegt schon im "
                        "Programmordner. Bitte wegräumen oder umbenennen, dann Fog Scout noch einmal starten.", name=taken[0])
    mine = _overlooked(root, files)
    if mine:
        return _t(root, "Update übersprungen: „{name}“ hat eigene Änderungen, die git nicht beachten soll "
                        "(skip-worktree oder assume-unchanged).", name=mine)
    return ""


def _merge(root, branch, old, new):
    """FSC-0024: fast-forward to ``new``; (exit code, message) when that is not simply done, else None. What counts is
    the folder afterwards, not what git says: whole at ``new`` = done; else back to ``old``; else BROKEN."""
    files = _changed_files(root, old, new)
    if files is None:
        return SKIPPED, _t(root, "Update übersprungen: Der geholte Stand liess sich nicht bestimmen.")
    obstacle = _obstacle(root, new, files)
    if obstacle:
        return SKIPPED, obstacle
    locked = _other_lock(root, "HEAD.lock", f"refs/heads/{branch}.lock", "ORIG_HEAD.lock")
    if locked:                                               # git would see it only after it wrote every file
        return SKIPPED, locked
    dirs = {p[:i] for p, old_id, _new in files if not old_id for i, c in enumerate(p) if c == "/"}
    note = {"old": old, "new": new, "branch": branch,
            "no_dirs": sorted(d for d in dirs if not os.path.lexists(os.path.join(root, d)))}
    if not _write_note(root, note):
        return SKIPPED, _t(root, "Update übersprungen: In den Ordner .venv lässt sich nicht schreiben.")
    if not _hold(root):
        problem = _t(root, "Update übersprungen: Im Programmordner arbeitet gerade ein anderes Git-Programm "
                           "(.git\\index.lock). Läuft keines mehr: PC neu starten, dann die Datei .git\\index.lock löschen.")
        return (SKIPPED, problem) if _drop_note(root) else _broken(root, problem)
    try:
        return _merge_held(root, branch, note)
    finally:
        if not os.path.lexists(_run_path(root)):             # else its git still runs: the lock stays with it
            _let_go(root)


def _merge_held(root, branch, note):
    old, new = note["old"], note["new"]
    problem = _folder_problem(root, branch, old)
    if problem:
        return (SKIPPED, problem) if _drop_note(root) else _broken(root, problem)
    _drop_index(root)
    code, out = _run_merge(root, new)
    if not _git_ended(root):
        return _broken(root, _t(root, "das git des Updates arbeitet noch"))
    if _git(root, "rev-parse", "HEAD") == (0, new):          # whatever the branch: the index belongs to this commit
        _take_index(root)
        if _at(root, branch, new) and _arrived(root, note, True):
            return None if _drop_note(root) else _broken(root, NOTE_FILE)
    _drop_index(root)
    if code == 0:
        out = _t(root, "der Ordner steht nicht auf dem geprüften Stand von „{branch}“", branch=branch)
    whole, changed = _restore(root, note)
    if not whole or not _drop_note(root):
        return _broken(root, out)
    if changed:
        return SKIPPED, _t(root, "Update fehlgeschlagen, alter Stand wiederhergestellt: {error}", error=out)
    return SKIPPED, _t(root, "Update fehlgeschlagen, alter Stand bleibt: {error}", error=out)


def _changes(root, old, new):
    _, log = _git(root, "log", "--format=%s", f"{old}..{new}")
    changes = [line for line in log.splitlines() if line and not line.startswith("Merge pull request")]
    return "".join(f"\n  • {c}" for c in changes[:12])


def check(root: str, branch: str = "main"):
    """"Nach Updates suchen" in the program: fetch and compare. No file of the program changes; the git folder does
    (.git: what was fetched, and an origin still under the old account name is set to REPO_URL).
    Returns (state, message, can_apply) with state "current" | "available" | "error"."""
    problem = _repo_problem(root, branch)
    if problem:
        return "error", problem, False
    old, new, problem = _fetch(root, branch)
    if problem:
        return "error", problem, False
    if new == old:
        return "current", _t(root, "Kein Update – Version {version} ist aktuell.", version=_version(root, old)), False
    if _git(root, "merge-base", "--is-ancestor", old, new)[0] != 0:
        return "error", _t(root, "Update übersprungen: eigene Commits auf main (kein reines Nachziehen möglich)."), False
    msg = _t(root, "Update verfügbar: {old} → {new}", old=_version(root, old), new=_version(root, new))
    try:
        msg += _changes(root, old, new)
    except Exception:
        pass
    if _git(root, "diff", "--quiet", "HEAD")[0] != 0:
        return "available", msg + "\n" + _t(root, "Wird nicht installiert: eigene Änderungen an Programmdateien."), False
    obstacle = _obstacle(root, new, _changed_files(root, old, new) or [])
    if obstacle:                                             # said here already, not only after the restart
        return "available", msg + "\n" + obstacle, False
    return "available", msg, True


def update(root: str, branch: str = "main"):
    """Returns (exit code, message for the log). An earlier update that broke off comes first, whatever the settings say."""
    earlier = _finish_earlier(root)
    if earlier and earlier[0] == BROKEN:
        return earlier
    code, msg = _update(root, branch)
    if earlier:
        return code or earlier[0], "\n".join(m for m in (earlier[1], msg) if m)
    return code, msg


def _update(root, branch):
    enabled = _enabled(root)
    if not enabled:
        return SKIPPED, _t(root, "Keine Update-Prüfung: settings.json ist gerade gesperrt." if enabled is None
                           else "Update-Prüfung ist ausgeschaltet.")
    problem = _repo_problem(root, branch)
    if problem:
        return SKIPPED, problem
    if _git(root, "diff", "--quiet", "HEAD")[0] != 0:
        return SKIPPED, _t(root, "Update übersprungen: eigene Änderungen an Programmdateien.")
    old, new, problem = _fetch(root, branch)
    if problem:
        return SKIPPED, problem
    if new == old:
        return NOTHING, ""
    if _git(root, "merge-base", "--is-ancestor", old, new)[0] != 0:
        return SKIPPED, _t(root, "Update übersprungen: eigene Commits auf main (kein reines Nachziehen möglich).")
    ended = _merge(root, branch, old, new)
    if ended:
        return ended
    # whole at the new version, start.bat maybe another file: whatever happens below, report UPDATED so that it
    # restarts itself instead of reading on in its changed file
    try:
        msg = _t(root, "Update installiert: {old} → {new}", old=_version(root, old), new=_version(root, new))
        msg += _changes(root, old, new)
    except Exception:
        msg = _t(root, "Update installiert.")
    return UPDATED, msg


# ------------------------------------------------------------------ packages
def _digest(path) -> str | None:
    import hashlib                                  # 1.55.4: not at the top – see _harden_own_environment
    try:
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


def sync_packages(root: str, venv: str, run=None) -> list:
    """pip install for every requirements file that changed since it was last installed.
    Returns messages. ``run(args) -> exit code`` can be replaced in tests."""
    # 1.55.4 (audit SEC-2): pip runs as administrator – without the user's PYTHON*/OPENSSL_*/SSLKEYLOGFILE (``-I``
    # ignores PYTHON* and the current folder; a sitecustomize on PYTHONPATH ran as administrator before)
    run = run or (lambda args: subprocess.run(args, env=_clean_environment(os.environ)).returncode)
    msgs = []
    for name, no_deps in REQUIREMENTS:
        digest = _digest(os.path.join(root, name))
        if digest is None:
            continue
        stamp = os.path.join(venv, name + ".sha256")
        try:
            with open(stamp, encoding="utf-8") as fh:
                if fh.read().strip() == digest:
                    continue
        except (OSError, ValueError):                # ValueError: not even text – as if there were none
            pass
        print(_t(root, "Installiere Pakete aus {name} ...", name=name))
        # 1.12.3: wheels only – pip never builds a source package here (its setup.py would run as administrator);
        # every pinned package has wheels for Windows and Python 3.12–3.14
        # 1.38.57 (security review): isolated (no pip.ini, no PIP_* of the user – they could name another index),
        # only PyPI, and only files whose SHA-256 is in the requirements file (tools/hash_requirements.py)
        args = [sys.executable, "-I", "-m", "pip", "install", "--disable-pip-version-check", "--isolated",
                "--index-url", "https://pypi.org/simple", "--only-binary=:all:", "--require-hashes", "-r",
                os.path.join(root, name)]
        if no_deps:
            args.insert(-2, "--no-deps")
        if run(args) == 0:
            try:
                with open(stamp, "w", encoding="utf-8") as fh:
                    fh.write(digest)
            except OSError:
                pass                                 # installed all the same; the next start does it once more
            msgs.append(_t(root, "Pakete aus {name} installiert.", name=name))
        else:
            msgs.append(_t(root, "Pakete aus {name} konnten nicht installiert werden (Internet?) – nächster Start "
                                 "versucht es wieder.", name=name))
    return msgs


def _write_status(venv: str, lines) -> None:
    lines = [line for line in lines if line]
    if not lines:
        return
    try:
        with open(os.path.join(venv, STATUS_FILE), "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    except OSError:
        pass


def _alone(root, venv):
    """``update`` with the lock held: (exit code, message). Whatever comes out of it, 3 when start.bat is not the file it
    was at the beginning, or cannot be read: cmd would read on in it at the old place. 4 is above that – start.bat ends
    in the line it has read."""
    before, lock = _start_bat(root), None
    try:
        try:
            lock = _lock(root, venv)
        except OSError:
            code, msg = SKIPPED, _t(root, "Update übersprungen: In den Ordner .venv lässt sich nicht schreiben.")
        else:
            if lock:
                code, msg = update(root)
            elif os.path.lexists(_note_path(root)):          # the other one is in the middle of it
                return BROKEN, _t(root, "Ein anderer Start spielt gerade ein Update ein und ist noch nicht fertig. Bitte "
                                        "warten und Fog Scout danach noch einmal starten.")
            else:
                code, msg = SKIPPED, _t(root, "Update übersprungen: Ein anderer Start ist noch dabei.")
    except Exception as e:                          # never block the start …
        code, msg = SKIPPED, _t(root, "Update-Prüfung fehlgeschlagen: {error}", error=f"{type(e).__name__}: {e}")
    try:
        if code != BROKEN and os.path.lexists(_note_path(root)):         # … except from the middle of an update
            return _broken(root, msg)
        if code != BROKEN and (before is None or _start_bat(root) != before):
            code = UPDATED
        return code, msg
    finally:
        if lock:
            lock.close()


def _packages(root, venv) -> list:
    """``sync_packages`` with the lock held: no two pips in one .venv, and none for files of two versions."""
    try:
        lock = _lock(root, venv)
    except OSError:                                 # no lock to be had: as before there was one
        return [] if os.path.lexists(_note_path(root)) else sync_packages(root, venv)
    if not lock:
        return [_t(root, "Pakete nicht geprüft: Ein anderer Start ist noch dabei.")]
    with lock:
        return [] if os.path.lexists(_note_path(root)) else sync_packages(root, venv)


def _show_console() -> None:
    """start.bat's window is minimised (shortcut, start with Windows): bring it up, it has something to say."""
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.kernel32.GetConsoleWindow.restype = ctypes.c_void_p
            window = ctypes.windll.kernel32.GetConsoleWindow()
            if window:
                ctypes.windll.user32.ShowWindow(ctypes.c_void_p(window), 9)             # SW_RESTORE
        except Exception:
            pass


def main(argv) -> int:
    for stream in (sys.stdout, sys.stderr):          # umlauts on an old console code page must not crash
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    _harden_own_environment()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    venv = os.path.join(root, ".venv")
    if "--repair" in argv:                           # the copy beside the note: only finish what broke off. What there is
        before = _start_bat(root)                    # to say about it, says the updater after it: the note is still there.
        try:                                         # start.bat is read before the wait: cmd is in this one already
            lock = _lock(root, venv)
        except OSError:
            lock = None
        if lock:
            with lock:
                _finish_earlier(root)
        now = _start_bat(root)                       # cmd must not read on in another one; where there is none (yet),
        return UPDATED if None not in (before, now) and now != before else 0       # the updater after it goes on
    if "--deps" in argv:
        _write_status(venv, _packages(root, venv))
        if not os.path.lexists(_note_path(root)):
            return 0
        _show_console()
        return BROKEN
    print(_t(root, "Suche nach Updates ..."))
    code, msg = _alone(root, venv)
    if code == BROKEN:
        _show_console()
    if msg:
        print(msg)
    _write_status(venv, [msg])
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
