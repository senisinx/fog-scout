"""Server-region selection through the Windows hosts file.

Used in two ways:

* imported by the program: reading and analysing the hosts file (no admin
  rights needed),
* started with administrator rights (Windows asks via UAC) to write it:
      pythonw.exe -I -S hostsedit.py <job.json> <result.json>

Only our own, clearly marked section is written, and only for Dead by
Daylight's GameLift server names (fixed list below – the job file cannot add
other names). Entries of other tools for the same servers (e.g. Make Your
Choice) are removed, because the first entry for a name wins and they would
otherwise override the selection. Before the first change the original file
is copied to ``hosts.fogscout-backup`` next to it (``hosts.dbdmapscout-backup`` from before 1.9 counts).

Only the standard library is used (the elevated helper runs isolated).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys

BEGIN = "# >>> Fog Scout: server regions (managed section, do not edit) >>>"
END = "# <<< Fog Scout: server regions <<<"
# 1.9: the section the program wrote until 1.8.91 under its old name – still ours, replaced on the next write
OLD_BEGIN = "# >>> DbD Map Scout: server regions (managed section, do not edit) >>>"
OLD_END = "# <<< DbD Map Scout: server regions <<<"
BACKUP_SUFFIX = ".fogscout-backup"
OLD_BACKUP_SUFFIX = ".dbdmapscout-backup"      # 1.9: the original from before the first change, if made then
MYC_MARK = "# --+ Make Your Choice +--"
BLOCK_IPS = {"0.0.0.0", "127.0.0.1", "::", "::1", "0:0:0:0:0:0:0:0"}

# GameLift regions Dead by Daylight plays on, and regions it does not use (blocked as well)
VISIBLE_CODES = ["eu-central-1", "eu-west-1", "eu-west-2", "us-east-1", "us-east-2", "us-west-1", "us-west-2",
                 "ca-central-1", "sa-east-1", "ap-northeast-1", "ap-northeast-2", "ap-south-1", "ap-southeast-1",
                 "ap-east-1", "ap-southeast-2"]
UNUSED = ["eu-north-1", "eu-west-3", "eu-south-1", "af-south-1", "me-south-1", "ap-northeast-3",
          "ap-southeast-5", "ap-southeast-7", "cn-north-1", "cn-northwest-1"]
ALL_CODES = VISIBLE_CODES + UNUSED


def hosts_for(code: str) -> list:
    """[service name, UDP ping beacon name] of a GameLift region."""
    if code == "ap-east-1":
        svc = "ec2.ap-east-1.amazonaws.com"
    elif code.startswith("cn-"):
        svc = f"gamelift.{code}.amazonaws.com.cn"
    else:
        svc = f"gamelift.{code}.amazonaws.com"
    return [svc, f"gamelift-ping.{code}.api.aws"]


MANAGED = [h for c in ALL_CODES for h in hosts_for(c)]
MANAGED_SET = frozenset(MANAGED)


def system_dir() -> str:
    """1.33.5 (review S5): C:\\Windows\\System32 from Windows (GetSystemDirectoryW), never from %SystemRoot% – a normal
    program could point that at its own folder, and this helper writes as administrator. Self-contained: the helper
    runs on its own (-I -S)."""
    if sys.platform == "win32":
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(32768)
            n = ctypes.WinDLL("kernel32").GetSystemDirectoryW(buf, len(buf))
            if 0 < n < len(buf):
                return buf.value
        except Exception:
            pass
    return r"C:\Windows\System32"


def hosts_path() -> str:
    override = os.environ.get("DBDMS_HOSTS_FILE")          # tests only, never on Windows (elevated helper!)
    if override and sys.platform != "win32":
        return override
    return os.path.join(system_dir(), "drivers", "etc", "hosts")


def read_text(path: str | None = None) -> str:
    """The hosts file as text. latin-1 maps every byte 1:1, so writing it back keeps
    whatever encoding the file had."""
    with open(path or hosts_path(), "rb") as fh:
        return fh.read().decode("latin-1")


# ------------------------------------------------------------------ parsing
def _lines(text: str) -> list:
    """Lines split at LF only (CR removed). str.splitlines would also split at bytes
    like 0x85 or 0x0c that can be part of legitimately encoded text."""
    lines = [l[:-1] if l.endswith("\r") else l for l in text.split("\n")]
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _entries(lines):
    """(index, ip, [names]) of every active (not commented) entry."""
    for i, raw in enumerate(lines):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 2:
            yield i, parts[0], [p.lower() for p in parts[1:]]


# red-team audit RS-008: the comment lines build() writes into the section – without the end marker only these (and
# blank lines, and entries of managed names only) belong to it; any other comment is the user's and stays
OWN_COMMENTS = ("# Written by Fog Scout", "# Written by DbD Map Scout", "# allowed: ")


def _ours(line: str) -> bool:
    """Blank, one of our own comments or an entry that only names managed servers."""
    text = line.strip()
    if text.startswith("#"):
        return text.startswith(OWN_COMMENTS)
    body = line.split("#", 1)[0].split()
    return not body or (len(body) >= 2 and all(p.lower() in MANAGED_SET for p in body[1:]))


def _section(lines, begin, end):
    """(first, last) index of a marked section. Without an end marker the section
    only extends over the directly following lines that belong to it."""
    try:
        a = next(i for i, l in enumerate(lines) if l.strip() == begin)
    except StopIteration:
        return None
    for j in range(a + 1, len(lines)):
        if lines[j].strip() == end:
            return a, j
    j = a
    while j + 1 < len(lines) and _ours(lines[j + 1]):
        j += 1
    return a, j


def _own_section(lines):
    """Our section: the current markers, else (1.9) the ones written under the old name."""
    return _section(lines, BEGIN, END) or _section(lines, OLD_BEGIN, OLD_END)


def analyse(text: str, managed=MANAGED) -> dict:
    """What the hosts file currently does with the managed server names."""
    managed = {m.lower() for m in managed}
    lines = _lines(text)
    own = _own_section(lines)
    myc = _section(lines, MYC_MARK, MYC_MARK)
    out = {"own": own is not None, "myc": myc is not None, "blocked_own": set(), "blocked_foreign": set(),
           "redirected_foreign": set(), "foreign_lines": 0}
    for i, ip, names in _entries(lines):
        hits = [n for n in names if n in managed]
        if not hits:
            continue
        if own and own[0] <= i <= own[1]:
            if ip in BLOCK_IPS:
                out["blocked_own"].update(hits)
            continue
        out["foreign_lines"] += 1
        (out["blocked_foreign"] if ip in BLOCK_IPS else out["redirected_foreign"]).update(hits)
    return out


def build(text: str, block, managed=MANAGED, remove_foreign: bool = True, note: str = "") -> str:
    """New hosts text: our section blocks exactly ``block`` (empty = no section)."""
    managed = {m.lower() for m in managed}
    lines = _lines(text)
    for begin, end in ((BEGIN, END), (OLD_BEGIN, OLD_END)):      # 1.9: an old-name section goes as well
        own = _section(lines, begin, end)
        if own:
            del lines[own[0]:own[1] + 1]
    if remove_foreign:
        myc = _section(lines, MYC_MARK, MYC_MARK)
        if myc:
            del lines[myc[0]:myc[1] + 1]
        keep = []
        for raw in lines:
            body, sep, comment = raw.partition("#")
            parts = body.split()
            if len(parts) >= 2 and any(p.lower() in managed for p in parts[1:]):
                rest = [p for p in parts[1:] if p.lower() not in managed]
                if not rest:
                    continue                                  # only our servers on this line -> drop it
                raw = " ".join([parts[0]] + rest) + (f" {sep}{comment}" if sep else "")
            keep.append(raw)
        lines = keep
    while lines and not lines[-1].strip():
        lines.pop()
    block = [b.lower() for b in block]
    if block:
        lines += ["", BEGIN,
                  "# Written by Fog Scout. Blocked names = Dead by Daylight does not use these server regions."]
        if note:
            lines.append(f"# {note}")
        lines += [f"0.0.0.0 {h}" for h in block]
        lines.append(END)
    return "\r\n".join(lines) + "\r\n"


# ------------------------------------------------------------------ writing (elevated)
def _set_readonly(path, on):
    if sys.platform != "win32":
        return False
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32")
    k.GetFileAttributesW.argtypes = [wintypes.LPCWSTR]
    k.GetFileAttributesW.restype = wintypes.DWORD
    k.SetFileAttributesW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD]
    k.SetFileAttributesW.restype = wintypes.BOOL
    attrs = k.GetFileAttributesW(path)
    if attrs == 0xFFFFFFFF:
        return False
    was = bool(attrs & 1)
    k.SetFileAttributesW(path, (attrs | 1) if on else (attrs & ~1))
    return was


def flush_dns() -> bool:
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        if ctypes.WinDLL("dnsapi").DnsFlushResolverCache():
            return True
    except Exception:
        pass
    try:
        import subprocess
        subprocess.run([os.path.join(system_dir(), "ipconfig.exe"), "/flushdns"], capture_output=True, timeout=15,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return True
    except Exception:
        return False


# 1.8.45: the helper runs as a standalone elevated script without the program's i18n – it answers in German and
# names the text with its values; regions.HELPER_TEXTS (same texts) shows them in the UI language
BAD_NAME = "Ungültiger Servername im Auftrag: {name}"
CHANGED_AFTER = ("Die hosts-Datei wurde direkt nach dem Schreiben wieder verändert (Virenschutz oder ein anderes "
                 "Programm?).")
NO_RIGHTS = "Keine Schreibrechte auf die hosts-Datei (Administratorrechte?)."


def _failed(text: str, **args) -> dict:
    return {"ok": False, "error": text.format(**args), "error_text": text, "error_args": args}


def apply_job(job: dict) -> dict:
    """job = {"block": [server names], "allowed": [region codes] (comment only), "remove_foreign": bool}"""
    block = [str(n).lower() for n in job.get("block", [])]
    bad = [n for n in block if n not in MANAGED_SET]
    if bad:
        return _failed(BAD_NAME, name=repr(bad[0]))
    allowed = [c for c in job.get("allowed", []) if c in ALL_CODES]
    note = ("allowed: " + ", ".join(allowed)) if allowed else ""
    path = hosts_path()
    text = read_text(path)
    new = build(text, block, MANAGED, bool(job.get("remove_foreign", True)), note)
    if new.replace("\r\n", "\n").rstrip() == text.replace("\r\n", "\n").rstrip():
        return {"ok": True, "changed": False, "backup": ""}          # nothing to do
    data = new.encode("latin-1")                                     # before the file is opened
    backup = path + BACKUP_SUFFIX
    if not os.path.exists(backup) and os.path.exists(path + OLD_BACKUP_SUFFIX):
        backup = path + OLD_BACKUP_SUFFIX           # 1.9: the original was saved under the old name
    elif not os.path.exists(backup):
        shutil.copy2(path, backup)
    was_ro = _set_readonly(path, False)
    try:
        # 1.50.5 (review): written over the old bytes and cut to length afterwards, then flushed to the disk –
        # "wb" emptied the file first, so a crash or a locked file right then left an empty hosts file
        with open(path, "r+b") as fh:
            fh.write(data)
            fh.truncate()
            fh.flush()
            os.fsync(fh.fileno())
    finally:
        if was_ro:
            _set_readonly(path, True)
    if read_text(path) != new:
        return _failed(CHANGED_AFTER)
    flushed = flush_dns()
    return {"ok": True, "changed": True, "backup": backup, "dns_flushed": flushed}


# FSC-0003 (SEC-05): where regions.run_job puts the two files – a new folder of its own (tempfile.mkdtemp: this prefix
# and eight characters) in whatever temporary folder the *caller* has; the helper may run as another account, so it
# cannot know that folder's path, only what its last two parts are called
WORK_PREFIX = "fogscout-region-"
JOB_NAME = "job.json"
RESULT_NAME = "result.json"
_WORK_DIR = re.compile(re.escape(WORK_PREFIX) + r"[a-z0-9_]{8}")


def _own_result(final: str) -> bool:
    """``final`` (the real path of the opened file) ends in ``fogscout-region-????????/result.json``, exactly."""
    folder, name = os.path.split(final)
    return name == RESULT_NAME and _WORK_DIR.fullmatch(os.path.basename(folder)) is not None


def _open_result(path: str):
    """1.33.5 (review S6): the result file the (normal) program created for this elevated helper – written only if
    it is still a plain file with one name, never through a link or a second hard link onto someone else's file.
    The checks of fsops.open_plain_for_write, kept in step with it (tests/test_elevated.py) – this script runs on its
    own (-I -S), it cannot import it.

    FSC-0003 (SEC-05): and only the file run_job made for this, as run_job made it: its real path ends in our folder
    and name (``_own_result``), and it is **empty**. The caller has the user's rights and may copy any name, so the
    name alone proves nothing; but a file without content has nothing to lose, and nothing is ever truncated here.
    Everything is asked of the open handle, which lets nobody else write, rename or delete the file meanwhile: a
    folder or link swapped before or after changes nothing. PermissionError otherwise, before the first byte."""
    if sys.platform == "win32":
        # before the open: only X:\… – opening a device, a pipe or a server's share as administrator is already an act
        if not re.match(r"[A-Za-z]:\\", path):
            raise PermissionError(13, "not a local path", path)
        import ctypes
        import msvcrt
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                                  wintypes.DWORD, wintypes.HANDLE]
        k.CreateFileW.restype = wintypes.HANDLE
        k.GetFileInformationByHandle.argtypes = [wintypes.HANDLE, wintypes.LPVOID]
        k.GetFinalPathNameByHandleW.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD]
        k.GetFinalPathNameByHandleW.restype = wintypes.DWORD
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        # GENERIC_WRITE | FILE_READ_ATTRIBUTES, share read, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT
        h = k.CreateFileW(path, 0x40000000 | 0x80, 0x1, None, 3, 0x00200000, None)
        if h in (None, -1, 2 ** 64 - 1, 2 ** 32 - 1):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            info = (wintypes.DWORD * 13)()        # BY_HANDLE_FILE_INFORMATION: [0] attributes, [8]/[9] size, [10] links
            if not k.GetFileInformationByHandle(h, info) or info[0] & 0x410 or info[10] != 1:
                raise PermissionError(13, "not a plain file", path)      # REPARSE_POINT | DIRECTORY, or a second name
            buf = ctypes.create_unicode_buffer(32768)
            # VOLUME_NAME_NONE: links, short names and case resolved, a stream still named; no drive letter needed
            n = k.GetFinalPathNameByHandleW(h, buf, len(buf), 0x4)
            if not 0 < n < len(buf) or not _own_result(buf.value) or info[8] or info[9]:
                raise PermissionError(13, "not our empty result file", path)
            fd = msvcrt.open_osfhandle(h, os.O_WRONLY)
        except BaseException:
            k.CloseHandle(h)
            raise
    else:
        import stat
        fd = os.open(path, os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0))
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            os.close(fd)
            raise PermissionError(13, "not a plain file", path)
        real = os.path.realpath(path)             # tests/CI only: no handle path here, so the entry is compared
        if st.st_size or not _own_result(real) or not os.path.samestat(st, os.lstat(real)):
            os.close(fd)
            raise PermissionError(13, "not our empty result file", path)
    return os.fdopen(fd, "w", encoding="utf-8")


def main(argv):
    if len(argv) != 3:
        print("usage: hostsedit.py <job.json> <result.json>")
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            job = json.load(fh)
        res = apply_job(job)
    except PermissionError:
        res = _failed(NO_RIGHTS)
    except Exception as e:  # report everything to the program
        res = {"ok": False, "error": f"{type(e).__name__}: {e}"}
    try:
        # the file was created by the (non-elevated) program; writing keeps its owner, so it can read it back
        with _open_result(argv[2]) as fh:
            json.dump(res, fh)
    except OSError:
        pass
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
