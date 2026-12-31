"""1.32 (.exe, stage 4): take over the data of an existing start.bat installation – once, on request, as a copy.

The installer runs ``FogScout.exe --install-tasks`` (elevated) before it points the scheduled task "Fog Scout" at the
.exe. If that task ran start.bat until now, its working directory is the start.bat installation: ``record`` notes the
folder in the data folder. At the first start of the .exe without own settings, ``__main__`` asks once whether to copy
settings, rounds, match data, backups and own map pictures (``copy``); the original folder is only read, never changed
or deleted. Logs, caches and debug pictures stay behind (they are rebuilt). Asked once (``MARKER``) once answered with
"No" or copied completely; 1.33.1 (stability audit H-1): a copy that fails or breaks off is asked again at the next
start – every file arrives under a temp name and only then gets its name (never over an existing one), settings.json
last.
"""
from __future__ import annotations

import base64
import errno
import json
import os
import shutil
import sys

# settings.json last: pending() stops offering once it exists – a run that broke off earlier asks again (1.33.1)
FILES = ("rounds.jsonl", "official.jsonl")
QUEUE = "youtube_queue.json"                # ytupload.QUEUE_FILE: uploads still waiting (they stood in the settings before)
WAITING = "index_waiting.json"              # recindex.WAITING: entries still waiting for their index – the links in QUEUE need them
OBS_OWN = "obs_own.json"                    # obsown.FILE: which profile in OBS is ours, and which one it goes back to
LAST = "settings.json"
DIRS = ("backup", "user_maps")
SOURCE_FILE = "takeover-source.txt"         # written by --install-tasks: the start.bat folder
MARKER = "takeover-asked"                   # the question came once
BROKEN = "takeover-broken-off"          # a takeover stopped with an error (broken_off): offered again
# 1.38.57 (security review): bounds of the folder copy – far above a real installation (user_maps < 200 pictures,
# backup/ 28 copies); what lies beyond is not copied
MAX_FILES = 5000
MAX_BYTES = 2 * 1024 ** 3
FILE_ATTRIBUTE_REPARSE_POINT = 0x400


def _linked(path: str) -> bool:
    """1.38.57 (security review): a symlink, a directory junction or any other reparse point (Windows) – never
    followed by the copy, which reads with the installer's rights."""
    try:
        st = os.lstat(path)
    except OSError:
        return True
    if os.path.islink(path) or (hasattr(os.path, "isjunction") and os.path.isjunction(path)):
        return True
    return bool(getattr(st, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT)


def is_checkout(path) -> bool:
    """A start.bat installation with settings: start.bat, the program package (old or new name) and settings.json."""
    if not path or not os.path.isdir(path):
        return False
    return (os.path.isfile(os.path.join(path, "start.bat")) and os.path.isfile(os.path.join(path, "settings.json"))
            and (os.path.isdir(os.path.join(path, "fogscout")) or os.path.isdir(os.path.join(path, "dbdmapscout"))))


def task_folder_script(name: str) -> str:
    """PowerShell: the working directory of task ``name`` as Base64 of UTF-8 (any path survives the console)."""
    q = "'" + name.replace("'", "''") + "'"
    return (f"$t = Get-ScheduledTask -TaskName {q} -ErrorAction SilentlyContinue\n"
            "if ($t) { [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes([string]$t.Actions[0].WorkingDirectory)) }")


def task_folder(name: str, run=None) -> str | None:
    """The working directory of the scheduled task ``name`` (Windows; reading needs no rights), else None."""
    if sys.platform != "win32" and run is None:
        return None
    from .autostart import powershell
    return _folder_from(*(run or powershell)(task_folder_script(name)))


def link_folder(run=None) -> str | None:
    """1.57.196: the working directory of the Start menu shortcut (a checkout has no task any more), else None."""
    if sys.platform != "win32" and run is None:
        return None
    from .autostart import LINK_NAME, powershell
    script = (f"$lnk = Join-Path ([Environment]::GetFolderPath('Programs')) '{LINK_NAME}'\n"
              "if (Test-Path -LiteralPath $lnk) { $s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk); "
              "[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes([string]$s.WorkingDirectory)) }")
    return _folder_from(*(run or powershell)(script))


def _folder_from(ok: bool, out: str) -> str | None:
    if not ok or not out.strip():
        return None
    try:
        return base64.b64decode(out.strip().splitlines()[-1]).decode("utf-8") or None
    except (ValueError, UnicodeDecodeError):
        return None


def record(data_dir: str, folder) -> bool:
    """Note a start.bat installation to offer at the first start (only a real one, only if nothing was taken yet)."""
    if not is_checkout(folder) or os.path.exists(os.path.join(data_dir, MARKER)):
        return False
    os.makedirs(data_dir, exist_ok=True)
    from . import fsops
    fsops.write_atomic(os.path.join(data_dir, SOURCE_FILE), os.path.abspath(folder).encode("utf-8"))
    return True


def broken_off(data_dir: str) -> None:
    """1.57.174 (audit): the copy stopped with an error – the program starts with its defaults and writes them when it
    ends, and with settings of its own there the question never came again."""
    from . import fsops
    fsops.write_atomic(os.path.join(data_dir, BROKEN), b"1")


def make_room(data_dir: str) -> None:
    """Before the second try: the settings written since the first one aside, so the taken-over ones find their place."""
    from . import fsops
    own = os.path.join(data_dir, LAST)
    if os.path.exists(os.path.join(data_dir, BROKEN)) and os.path.isfile(own):
        aside, n = own + ".vor-uebernahme", 2
        while os.path.lexists(aside):
            aside, n = f"{own}.vor-uebernahme-{n}", n + 1
        fsops.create_exclusive(own, aside)


def pending(data_dir: str) -> str | None:
    """The start.bat folder to offer now – None once asked, when the .exe has its own settings, or none was noted."""
    if os.path.exists(os.path.join(data_dir, MARKER)) or (
            os.path.exists(os.path.join(data_dir, "settings.json"))
            and not os.path.exists(os.path.join(data_dir, BROKEN))):
        return None
    try:
        with open(os.path.join(data_dir, SOURCE_FILE), encoding="utf-8") as fh:
            folder = fh.read().strip()
    except OSError:
        return None
    if os.path.normcase(os.path.abspath(folder)) == os.path.normcase(os.path.abspath(data_dir)):
        return None
    return folder if is_checkout(folder) else None


def _copy_file(s: str, d: str) -> bool:
    """One file: copied beside the target under a temp name, then given its name only if that is still free
    (fsops.create_exclusive – never replaces). False when the target already exists."""
    from . import fsops
    if os.path.exists(d):
        return False
    tmp = fsops.tmp_name(d)
    try:
        shutil.copy2(s, tmp)
        fsops.create_exclusive(tmp, d)
    except FileExistsError:
        return False
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return True


def _key(line: str):
    """What makes a stored line the same one: its start (a corrected round keeps it), else the line itself."""
    try:
        d = json.loads(line)
        return (float(d["t"]), bool(d.get("lost")))
    except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError, RecursionError):
        return line


def _merge_lines(s: str, d: str) -> bool:
    """1.57.174: the second try after a broken one – the program ran in between and has rounds of its own: the lines of
    ``s`` that ``d`` lacks go in front of them (``d``'s own version of a round stays). True when some were added."""
    from . import fsops
    with open(s, encoding="utf-8", errors="replace") as fh:
        old = [x.rstrip("\r\n") for x in fh if x.strip()]
    with open(d, encoding="utf-8", errors="replace") as fh:
        own = [x.rstrip("\r\n") for x in fh if x.strip()]
    have = {_key(x) for x in own}
    new = [x for x in old if _key(x) not in have]
    if new:
        fsops.write_atomic(d, "".join(x + "\n" for x in new + own).encode("utf-8"))
    return bool(new)


def _raise(e: OSError):
    raise e


def copy(src: str, dst: str) -> list[str]:
    """Copy the files and folders worth keeping from ``src`` to ``dst`` – never over an existing file, never deleting
    anything, ``src`` only read; each file complete or not at all, settings.json last. A second run after a broken one
    adds only what is still missing. Returns the names that were copied (at least partly); raises OSError when
    something could not be read or written (the caller asks again at the next start)."""
    from . import fsops
    os.makedirs(dst, exist_ok=True)
    done, again = [], os.path.exists(os.path.join(dst, BROKEN))
    for name in FILES:
        s, d = os.path.join(src, name), os.path.join(dst, name)
        if os.path.isfile(s) and not _linked(s) and (_copy_file(s, d) or (again and _merge_lines(s, d))):
            done.append(name)
    seen, size = 0, 0
    for name in DIRS:
        top = os.path.join(src, name)
        if not os.path.isdir(top) or _linked(top):
            continue
        copied = False
        for base, dirs, files in os.walk(top, onerror=_raise):     # 1.57.174: a folder that cannot be listed for a
            # moment counted as empty, and the takeover as complete
            dirs[:] = [x for x in dirs if not _linked(os.path.join(base, x))]
            rel = os.path.relpath(base, src)
            # 1.57.190 (review ELEVATED-1, reproduced): the target too – backup/ or user_maps/ swapped for a junction
            # sent the copies, written with administrator rights, wherever it pointed
            if not fsops.plain_dir(os.path.join(dst, rel), len(rel.split(os.sep)) + 1):
                raise fsops.NotInside(errno.EPERM, "a link in the data folder", os.path.join(dst, rel))
            for f in files:
                s = os.path.join(base, f)
                if not os.path.isfile(s) or _linked(s):
                    continue
                seen += 1
                size += os.path.getsize(s)
                if seen > MAX_FILES or size > MAX_BYTES:
                    dirs[:] = []
                    break                                # 1.38.57: bounded – the rest stays behind
                if _copy_file(s, os.path.join(dst, rel, f)):
                    copied = True
        if copied:
            done.append(name + "/")
    for name in (WAITING, QUEUE, OBS_OWN):
        s = os.path.join(src, name)
        if os.path.isfile(s) and not _linked(s) and _copy_file(s, os.path.join(dst, name)):
            done.append(name)
    s = os.path.join(src, LAST)
    if os.path.isfile(s) and not _linked(s) and _copy_file(s, os.path.join(dst, LAST)):
        done.append(LAST)
    return done


def finish(data_dir: str) -> None:
    """The question was answered (either way): never again, the note is gone."""
    os.makedirs(data_dir, exist_ok=True)
    from . import fsops
    fsops.write_atomic(os.path.join(data_dir, MARKER), b"1")
    for name in (SOURCE_FILE, BROKEN):
        try:
            os.remove(os.path.join(data_dir, name))
        except OSError:
            pass
