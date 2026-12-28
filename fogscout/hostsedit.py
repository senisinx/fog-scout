"""Server-region selection through the Windows hosts file.

Used in two ways:

* imported by the program: reading and analysing the hosts file (no admin
  rights needed),
* started with administrator rights (Windows asks via UAC) to write it:
      pythonw.exe -I -S hostsedit.py v2 allow eu-central-1,eu-west-1
      pythonw.exe -I -S hostsedit.py v2 release all

Only our own, clearly marked section is written, and only for Dead by
Daylight's GameLift server names (fixed list below – an order names regions
that stay allowed, never a server or a file). Entries of other tools for the same servers (e.g. Make Your
Choice) are removed, because the first entry for a name wins and they would
otherwise override the selection. Before the first change the original file
is copied to ``hosts.fogscout-backup`` next to it (``hosts.dbdmapscout-backup`` from before 1.9 counts).

The exit code alone says what happened (``EXIT_*``, FSC-0025); regions.outcome has the words for it.

Only the standard library is used (the elevated helper runs isolated).
"""
from __future__ import annotations

import os
import stat
import sys

BEGIN = "# >>> Fog Scout: server regions (managed section, do not edit) >>>"
END = "# <<< Fog Scout: server regions <<<"
# 1.9: the section the program wrote until 1.8.91 under its old name – still ours, replaced on the next write
OLD_BEGIN = "# >>> DbD Map Scout: server regions (managed section, do not edit) >>>"
OLD_END = "# <<< DbD Map Scout: server regions <<<"
BACKUP_SUFFIX = ".fogscout-backup"
OLD_BACKUP_SUFFIX = ".dbdmapscout-backup"      # 1.9: the original from before the first change, if made then
BACKUP_PART = BACKUP_SUFFIX + ".part"          # FSC-0025: the backup while it is written – never counts as one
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


def block_list(allowed) -> list:
    """Server names to block so that only the ``allowed`` regions stay reachable."""
    allowed = set(allowed)
    return [h for c in ALL_CODES if c not in allowed for h in hosts_for(c)]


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
    return _bytes(path or hosts_path()).decode("latin-1")


def _bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


# ------------------------------------------------------------------ parsing
def _lines(text: str) -> list:
    """Lines split at LF only (CR removed). str.splitlines would also split at bytes
    like 0x85 or 0x0c that can be part of legitimately encoded text."""
    lines = [l[:-1] if l.endswith("\r") else l for l in text.split("\n")]
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _fields(text: str) -> list:
    """What stands between spaces and tabs. FSC-0025 (review): str.split would also split at 0x85, 0xa0 and 0x1c–0x1f,
    which are part of a name here ("Åland" in UTF-8, read as latin-1); str.strip the same, so _bare."""
    return [x for x in text.replace("\t", " ").split(" ") if x]


def _bare(text: str) -> str:
    return text.strip(" \t")


def _entries(lines):
    """(index, ip, [names]) of every active (not commented) entry."""
    for i, raw in enumerate(lines):
        line = _bare(raw.split("#", 1)[0])
        if not line:
            continue
        parts = _fields(line)
        if len(parts) >= 2:
            yield i, parts[0], [p.lower() for p in parts[1:]]


# red-team audit RS-008: the comment lines build() writes into the section – without the end marker only these (and
# blank lines, and entries of managed names only) belong to it; any other comment is the user's and stays
OWN_COMMENTS = ("# Written by Fog Scout", "# Written by DbD Map Scout", "# allowed: ")
MYC_COMMENTS = ("# Edited by Make Your Choice",)       # its heading; it also lists allowed servers, a bare name each


def _ours(line: str) -> bool:
    """Blank, one of our own comments or an entry that only names managed servers."""
    text = _bare(line)
    if text.startswith("#"):
        return text.startswith(OWN_COMMENTS)
    body = _fields(line.split("#", 1)[0])
    return not body or (len(body) >= 2 and all(p.lower() in MANAGED_SET for p in body[1:]))


def _section(lines, begin, end, start=0):
    """(first, last) index of the first marked section from ``start`` on. Without an end marker the section
    only extends over the directly following lines that belong to it."""
    a = next((i for i in range(start, len(lines)) if _bare(lines[i]) == begin), None)
    if a is None:
        return None
    for j in range(a + 1, len(lines)):
        if _bare(lines[j]) == end:
            return a, j
    j = a
    while j + 1 < len(lines) and _ours(lines[j + 1]):
        j += 1
    return a, j


def _own_sections(lines) -> list:
    """Every section of ours: with the current markers and (1.9) with the ones written under the old name. More than one
    only when somebody copied it (1.61.11: the others counted as foreign, and stayed)."""
    out = []
    for begin, end in ((BEGIN, END), (OLD_BEGIN, OLD_END)):
        found = _section(lines, begin, end)
        while found:
            out.append(found)
            found = _section(lines, begin, end, found[1] + 1)
    return out


def _without(raw: str, managed):
    """An entry without the managed names, as it is when it has none; None when nothing is left of it."""
    body, sep, comment = raw.partition("#")
    parts = _fields(body)
    if len(parts) < 2 or not any(p.lower() in managed for p in parts[1:]):
        return raw
    rest = [p for p in parts[1:] if p.lower() not in managed]
    return " ".join([parts[0]] + rest) + (f" {sep}{comment}" if sep else "") if rest else None


def _unmark(lines, begin, end, managed, known, names=False):
    """Takes every such section out of ``lines``: its marks, blank lines, comments that start with one of ``known`` (``names``:
    or are just a managed name), and entries of managed names. FSC-0025 (review): whatever else stands between the marks
    is somebody's own and stays, in its order – also a comment we are not sure of."""
    found = _section(lines, begin, end)
    while found:                                             # each time at least its first mark goes
        first, last = found
        inside = [_without(raw, managed) for raw in lines[first:last + 1]
                  if _bare(raw) not in ("", begin, end) and not _bare(raw).startswith(known)
                  and not (names and _bare(_bare(raw).removeprefix("#")).lower() in managed)]
        lines[first:last + 1] = [raw for raw in inside if raw is not None]
        found = _section(lines, begin, end)


def analyse(text: str, managed=MANAGED) -> dict:
    """What the hosts file currently does with the managed server names."""
    managed = {m.lower() for m in managed}
    lines = _lines(text)
    own = _own_sections(lines)
    myc = _section(lines, MYC_MARK, MYC_MARK)
    out = {"own": bool(own), "myc": myc is not None, "blocked_own": set(), "blocked_foreign": set(),
           "redirected_foreign": set(), "foreign_lines": 0}
    for i, ip, names in _entries(lines):
        hits = [n for n in names if n in managed]
        if not hits:
            continue
        if ip in BLOCK_IPS and any(first <= i <= last for first, last in own):
            out["blocked_own"].update(hits)
            continue                                         # another address there is not from us: said as foreign
        out["foreign_lines"] += 1
        (out["blocked_foreign"] if ip in BLOCK_IPS else out["redirected_foreign"]).update(hits)
    return out


def build(text: str, block, managed=MANAGED, remove_foreign: bool = True, note: str = "") -> str:
    """New hosts text: our section blocks exactly ``block`` (empty = no section)."""
    managed = {m.lower() for m in managed}
    lines = _lines(text)
    for begin, end in ((BEGIN, END), (OLD_BEGIN, OLD_END)):      # 1.9: an old-name section goes as well
        _unmark(lines, begin, end, managed, OWN_COMMENTS)
    if remove_foreign:
        _unmark(lines, MYC_MARK, MYC_MARK, managed, MYC_COMMENTS, names=True)
        lines = [raw for raw in (_without(x, managed) for x in lines) if raw is not None]
    while lines and not _bare(lines[-1]):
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
def _set_readonly(path, on) -> bool:
    """Sets or takes the read-only mark; whether it was there. OSError when Windows refuses (FSC-0025)."""
    if sys.platform != "win32":
        return False
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetFileAttributesW.argtypes = [wintypes.LPCWSTR]
    k.GetFileAttributesW.restype = wintypes.DWORD
    k.SetFileAttributesW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD]
    k.SetFileAttributesW.restype = wintypes.BOOL
    attrs = k.GetFileAttributesW(path)
    if attrs == 0xFFFFFFFF:
        raise ctypes.WinError(ctypes.get_last_error())
    was = bool(attrs & 1)
    if was != on and not k.SetFileAttributesW(path, (attrs | 1) if on else (attrs & ~1)):
        raise ctypes.WinError(ctypes.get_last_error())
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


# FSC-0025: the exit code is the helper's whole answer – there is no result file. Neither success is 0 (what any other
# program ends with) nor 1 (what Python ends with after an exception). 2 and the twenties: the hosts file is as it was.
# The thirties: writing had begun.
EXIT_USAGE, EXIT_CHANGED, EXIT_SAME = 2, 10, 11
EXIT_DENIED, EXIT_MISSING, EXIT_IN_USE, EXIT_BACKUP, EXIT_BEFORE = 20, 21, 22, 23, 24
EXIT_IN_THE_WAY, EXIT_MEANWHILE, EXIT_NO_PLACE = 25, 26, 27
EXIT_WRITING, EXIT_DIFFERS, EXIT_UNREAD, EXIT_AFTER = 30, 31, 32, 39
ORDER = "v2"                           # the form of the order; another form gets another word, so old and new part here


def read_order(words):
    """The allowed regions of ``v2 allow <codes>``, None for ``v2 release all``. ValueError for anything else: every
    word is compared as it is, the codes in the table's order, none twice, not all (that is a release)."""
    if len(words) == 3 and words[0] == ORDER:
        if words[1:] == ["release", "all"]:
            return None
        codes = words[2].split(",")
        if words[1] == "allow" and len(codes) < len(VISIBLE_CODES) and codes == [c for c in VISIBLE_CODES if c in codes]:
            return codes
    raise ValueError("not an order")


def _before(e: Exception) -> int:
    """The code for ``e`` as long as nothing was written."""
    if getattr(e, "winerror", None) in (32, 33):       # in use, locked – Python makes a PermissionError of these too
        return EXIT_IN_USE
    if isinstance(e, FileNotFoundError):
        return EXIT_MISSING
    return EXIT_DENIED if isinstance(e, PermissionError) else EXIT_BEFORE


class _InTheWay(Exception):
    """Something that is no plain file has the name BACKUP_PART or BACKUP_SUFFIX (the path)."""


def _back_up(path: str, data: bytes):
    """``data`` (the file before the first change) next to it, once; the _mark of the file this run made, else None.
    FSC-0025: written under another name, read again and only then renamed – what broke off halfway never counts as the
    original. A rest of that is replaced, but only a plain file with one name: never through a link or junction, nor one
    that has a second name elsewhere."""
    backup, part = path + BACKUP_SUFFIX, path + BACKUP_PART
    if os.path.isfile(backup) or os.path.isfile(path + OLD_BACKUP_SUFFIX):       # 1.9: made under the old name
        return None
    if os.path.lexists(backup):                        # a folder is no backup
        raise _InTheWay(backup)
    if os.path.lexists(part):
        st = os.lstat(part)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or getattr(st, "st_file_attributes", 0) & 0x400:
            raise _InTheWay(part)                      # 0x400: any other kind of reparse point
        os.remove(part)
    fh = open(part, "xb")                              # x: a new file, never one that is there
    try:
        with fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
            mark = _mark(os.fstat(fh.fileno()))        # it keeps this number under its next name
        with open(part, "rb") as fh:
            if fh.read() != data:
                raise OSError("the copy differs")
        if os.path.lexists(backup):                    # Windows refuses by itself, other systems would replace it
            raise FileExistsError(backup)
        os.rename(part, backup)
        return mark
    except Exception:
        try:
            os.remove(part)
        except OSError:
            pass
        raise


def _take_back(path: str, data: bytes, mark) -> None:
    """The backup this run made goes again – only that very file with those bytes, never one somebody put there since."""
    backup = path + BACKUP_SUFFIX
    try:
        if _mark(os.lstat(backup)) == mark and _bytes(backup) == data:
            os.remove(backup)
    except OSError:
        pass                                           # it stays; nothing was written, that is still the answer


def _mark(st) -> tuple:
    return stat.S_IFMT(st.st_mode), st.st_dev, st.st_ino


def _write(path: str, old: bytes, new: str) -> int:
    """``new`` into the file, if ``old`` is still what is in it."""
    begun, code, was_ro = False, EXIT_CHANGED, _set_readonly(path, False)
    try:
        # 1.50.5 (review): written over the old bytes and cut to length afterwards, then flushed to the disk –
        # "wb" emptied the file first, so a crash or a locked file right then left an empty hosts file
        with open(path, "r+b") as fh:
            data = new.encode("latin-1")
            if fh.read() == old:                       # through the same open file as the write
                fh.seek(0)
                begun = True                           # before the first write, not after it
                fh.write(data)
                fh.truncate()
                fh.flush()
                os.fsync(fh.fileno())
            else:
                code = EXIT_MEANWHILE
    except Exception as e:
        code = (EXIT_WRITING if isinstance(e, OSError) else EXIT_AFTER) if begun else _before(e)
    if was_ro:
        try:
            _set_readonly(path, True)
        except Exception:
            code = EXIT_AFTER if code == EXIT_CHANGED else code        # what went wrong before says more
    if code != EXIT_CHANGED:
        return code
    try:
        return EXIT_CHANGED if read_text(path) == new else EXIT_DIFFERS
    except Exception:
        return EXIT_UNREAD


def apply(allowed, remove_foreign: bool = True) -> int:
    """Blocks every region but ``allowed`` (None = our section goes); what came of it as an exit code. ``remove_foreign``
    is not part of an order: only the uninstaller, which calls this itself, leaves other programs' entries."""
    try:
        path = hosts_path()
        text = read_text(path)
        old = text.encode("latin-1")
        block = [] if allowed is None else block_list(allowed)
        new = build(text, block, MANAGED, remove_foreign, "allowed: " + ", ".join(allowed) if block else "")
        if new.replace("\r\n", "\n").rstrip(" \t\n") == text.replace("\r\n", "\n").rstrip(" \t\n"):
            return EXIT_SAME                           # nothing to do
        # FSC-0025 (review): what another program saved since it was read would be gone – looked at before the backup and
        # again right before the write. No second try by itself: whoever asked decides on what is there now
        if _bytes(path) != old:
            return EXIT_MEANWHILE
        try:
            made = _back_up(path, old)
        except _InTheWay as e:
            return EXIT_NO_PLACE if e.args[0] == path + BACKUP_SUFFIX else EXIT_IN_THE_WAY
        except Exception:
            return EXIT_BACKUP
        try:
            code = _write(path, old, new)
        except Exception as e:                         # it answers with a code once it has begun
            code = _before(e)
        if made and code < EXIT_WRITING and code != EXIT_CHANGED:
            _take_back(path, old, made)                # nothing written: with what others saved since, it is no original
    except Exception as e:
        return _before(e)
    if code == EXIT_CHANGED or code >= EXIT_WRITING:   # whatever is in it now, Windows should look again
        flush_dns()
    return code


def main(argv) -> int:
    try:
        allowed = read_order(list(argv[1:]))
    except ValueError:
        return EXIT_USAGE                              # and no file was even looked for
    return apply(allowed)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
