"""Dead by Daylight server regions (AWS GameLift): latency and region choice.

Idea as in "Make Your Choice" (independent implementation): DBD measures the
latency to every GameLift region and matchmakes only in regions that answer.
Server names of unwanted regions are pointed to 0.0.0.0 in the Windows hosts
file, so DBD cannot reach them and uses the chosen ones. The game itself is
not touched; the hosts file is a Windows system file (administrator rights,
Windows asks via UAC).

Latency: a normal ping (ICMP echo) to the region's GameLift service name
(``gamelift.<region>.amazonaws.com``), as Make Your Choice measures it – Windows
times the round trip itself (IcmpSendEcho), so a busy program (OCR) cannot add
to it. If it gets no answer, a small UDP packet to the region's ping beacon
(``gamelift-ping.<region>.api.aws``, port 7770) is used, timed here. Names are
resolved with the DNS server directly (ignoring the hosts file), so blocked
regions can be measured too.
"""
from __future__ import annotations

import concurrent.futures as cf
import os
import socket
import statistics
import struct
import sys
import time

from . import hostsedit
from .i18n import N_, _

IS_WIN = sys.platform == "win32"

# code, display name, group
REGIONS = [
    ("eu-central-1", N_("Frankfurt"), N_("Europa")),
    ("eu-west-1", N_("Irland"), N_("Europa")),
    ("eu-west-2", N_("London"), N_("Europa")),
    ("us-east-1", N_("USA Ost (N. Virginia)"), N_("Amerika")),
    ("us-east-2", N_("USA Ost (Ohio)"), N_("Amerika")),
    ("us-west-1", N_("USA West (N. Kalifornien)"), N_("Amerika")),
    ("us-west-2", N_("USA West (Oregon)"), N_("Amerika")),
    ("ca-central-1", N_("Kanada (Zentral)"), N_("Amerika")),
    ("sa-east-1", N_("Südamerika (São Paulo)"), N_("Amerika")),
    ("ap-northeast-1", N_("Tokio"), N_("Asien")),
    ("ap-northeast-2", N_("Seoul"), N_("Asien")),
    ("ap-south-1", N_("Mumbai"), N_("Asien")),
    ("ap-southeast-1", N_("Singapur"), N_("Asien")),
    ("ap-east-1", N_("Hongkong"), N_("Asien")),
    ("ap-southeast-2", N_("Sydney"), N_("Ozeanien")),
]                                         # names and groups are keys, shown with _()
GROUPS = [N_("Europa"), N_("Amerika"), N_("Asien"), N_("Ozeanien")]
STATES = [N_("frei"), N_("gesperrt"), N_("gesperrt (fremd)"), N_("umgeleitet (fremd)")]   # hosts state, shown with _()
NAMES = {c: n for c, n, _ in REGIONS}
BEACON_PORT = 7770

# the server-name list lives in hostsedit.py (the elevated helper must not trust anything else)
UNUSED = hostsedit.UNUSED                 # GameLift regions DBD does not use; blocked with every selection
ALL_CODES = hostsedit.ALL_CODES
MANAGED = hostsedit.MANAGED
hosts_for = hostsedit.hosts_for
block_list = hostsedit.block_list
assert [c for c, _, _ in REGIONS] == hostsedit.VISIBLE_CODES


# ------------------------------------------------------------------ state of the hosts file
def current_state(text: str | None = None) -> dict:
    """{code: "frei" | "gesperrt" | "gesperrt (fremd)" | "umgeleitet (fremd)"} + summary keys."""
    if text is None:
        try:
            text = hostsedit.read_text()
        except OSError as e:
            return {"error": str(e), "regions": {}, "own": False, "myc": False, "foreign": 0}
    a = hostsedit.analyse(text, MANAGED)
    regions = {}
    for code in ALL_CODES:
        hs = set(hosts_for(code))
        if hs & a["redirected_foreign"]:
            regions[code] = "umgeleitet (fremd)"
        elif hs & a["blocked_foreign"]:
            regions[code] = "gesperrt (fremd)"
        elif hs & a["blocked_own"]:
            regions[code] = "gesperrt"
        else:
            regions[code] = "frei"
    return {"regions": regions, "own": a["own"], "myc": a["myc"], "foreign": a["foreign_lines"]}


# ------------------------------------------------------------------ latency
if IS_WIN:
    import ctypes
    from ctypes import wintypes

    class _DNS_RECORD(ctypes.Structure):
        pass

    _DNS_RECORD._fields_ = [("pNext", ctypes.POINTER(_DNS_RECORD)), ("pName", ctypes.c_void_p),
                            ("wType", wintypes.WORD), ("wDataLength", wintypes.WORD), ("Flags", wintypes.DWORD),
                            ("dwTtl", wintypes.DWORD), ("dwReserved", wintypes.DWORD), ("IpAddress", wintypes.DWORD)]

    class _ICMP_ECHO_REPLY(ctypes.Structure):
        _fields_ = [("Address", wintypes.DWORD), ("Status", wintypes.ULONG), ("RoundTripTime", wintypes.ULONG),
                    ("DataSize", wintypes.USHORT), ("Reserved", wintypes.USHORT), ("Data", ctypes.c_void_p),
                    ("Ttl", ctypes.c_ubyte), ("Tos", ctypes.c_ubyte), ("OptFlags", ctypes.c_ubyte),
                    ("OptionsSize", ctypes.c_ubyte), ("OptionsData", ctypes.c_void_p)]


def resolve(name: str) -> list[str]:
    """IPv4 addresses from the DNS server, ignoring the hosts file (Windows)."""
    if IS_WIN:
        try:
            dns = ctypes.WinDLL("dnsapi")
            dns.DnsQuery_W.argtypes = [wintypes.LPCWSTR, wintypes.WORD, wintypes.DWORD, ctypes.c_void_p,
                                       ctypes.POINTER(ctypes.POINTER(_DNS_RECORD)), ctypes.c_void_p]
            dns.DnsQuery_W.restype = wintypes.LONG
            dns.DnsFree.argtypes = [ctypes.c_void_p, ctypes.c_int]
            res = ctypes.POINTER(_DNS_RECORD)()
            # DNS_QUERY_BYPASS_CACHE | DNS_QUERY_NO_HOSTS_FILE
            if dns.DnsQuery_W(name, 1, 0x8 | 0x40, None, ctypes.byref(res), None) == 0:
                ips, p = [], res
                try:
                    while p:
                        rec = p.contents
                        if rec.wType == 1:
                            ips.append(socket.inet_ntoa(struct.pack("<I", rec.IpAddress)))
                        p = rec.pNext
                finally:
                    dns.DnsFree(res, 1)
                ips = [ip for ip in dict.fromkeys(ips) if ip not in hostsedit.BLOCK_IPS]   # e.g. Pi-hole
                if ips:
                    return ips
        except Exception:
            pass
    try:
        ips = [ai[4][0] for ai in socket.getaddrinfo(name, None, socket.AF_INET, socket.SOCK_DGRAM)]
    except OSError:
        return []
    return [ip for ip in dict.fromkeys(ips) if ip not in hostsedit.BLOCK_IPS]


def udp_ping(ip: str, timeout: float = 1.0) -> float | None:
    """Round trip to a GameLift UDP ping beacon in ms (None = no answer)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(timeout)
            t0 = time.perf_counter()
            s.sendto(b"Fog Scout ping", (ip, BEACON_PORT))
            s.recvfrom(512)
            return (time.perf_counter() - t0) * 1000
    except OSError:
        return None


def icmp_ping(ip: str, timeout_ms: int = 1000) -> float | None:
    """Normal ping (ICMP echo) without administrator rights (Windows IcmpSendEcho)."""
    if not IS_WIN:
        return None
    try:
        ip_hlp = ctypes.WinDLL("iphlpapi")
        ip_hlp.IcmpCreateFile.restype = wintypes.HANDLE
        ip_hlp.IcmpSendEcho.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.WORD,
                                        ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD]
        ip_hlp.IcmpSendEcho.restype = wintypes.DWORD
        ip_hlp.IcmpCloseHandle.argtypes = [wintypes.HANDLE]
        h = ip_hlp.IcmpCreateFile()
        if not h or h == wintypes.HANDLE(-1).value:
            return None
        try:
            data = ctypes.create_string_buffer(b"FogScout", 8)
            buf = ctypes.create_string_buffer(ctypes.sizeof(_ICMP_ECHO_REPLY) + 64)
            addr = struct.unpack("<I", socket.inet_aton(ip))[0]
            if ip_hlp.IcmpSendEcho(h, addr, data, 8, None, buf, ctypes.sizeof(buf), timeout_ms) == 0:
                return None
            rep = _ICMP_ECHO_REPLY.from_buffer(buf)
            return float(rep.RoundTripTime) if rep.Status == 0 else None
        finally:
            ip_hlp.IcmpCloseHandle(h)
    except Exception:
        return None


def ping_once(code: str, ips: dict | None = None) -> tuple:
    """One latency sample of a region: (ms or None, "ICMP"|"UDP"|"", address). ICMP to the GameLift service
    name first (timed by Windows), else UDP to the ping beacon. ``ips``: cache {name: address}."""
    ips = {} if ips is None else ips
    for name, how, ping in ((hosts_for(code)[0], "ICMP", icmp_ping), (hosts_for(code)[1], "UDP", udp_ping)):
        ip = ips.get(name)
        if ip is None:
            found = resolve(name)
            ip = ips[name] = found[0] if found else ""
        if ip:
            t = ping(ip)
            if t is not None:
                return t, how, ip
    return None, "", ""


def measure(code: str, samples: int = 3) -> dict:
    """Latency of one region: {"ms": float|None, "how": "ICMP"|"UDP"|"", "ip": str} (median of the samples)."""
    ips, times, how, ip = {}, [], "", ""
    for i in range(samples):
        if i:
            time.sleep(0.35)                      # GameLift allows 3 pings/s per sender
        t, h, a = ping_once(code, ips)
        if t is not None:
            times.append(t)
            how, ip = how or h, ip or a
    if not times and not any(ips.values()):
        return {"ms": None, "how": "", "ip": "", "error": _("Name nicht auflösbar")}
    return {"ms": statistics.median(times) if times else None, "how": how, "ip": ip}


def measure_all(codes=None, workers: int = 8) -> dict:
    codes = list(codes or [c for c, _, _ in REGIONS])
    out = {}
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(measure, c): c for c in codes}
        for f in cf.as_completed(futs):
            try:
                out[futs[f]] = f.result()
            except Exception as e:  # pragma: no cover
                out[futs[f]] = {"ms": None, "how": "", "ip": "", "error": str(e)}
    return out


# ------------------------------------------------------------------ applying (UAC)
# FSC-0025: the helper answers with its exit code alone; these are the words for each. "unverändert" only where nothing
# was written. The number stays in the text: it is all there is to say about the cause.
OUTCOMES = {
    hostsedit.EXIT_USAGE: N_("Programm und Hilfsprogramm passen nicht zusammen. Bitte Fog Scout beenden und neu starten. "
                             "Die hosts-Datei ist unverändert (Code {code})."),
    hostsedit.EXIT_DENIED: N_("Windows verweigert den Zugriff auf die hosts-Datei (Virenschutz?). Sie ist unverändert "
                              "(Code {code})."),
    hostsedit.EXIT_MISSING: N_("Die hosts-Datei wurde nicht gefunden (Code {code})."),
    hostsedit.EXIT_IN_USE: N_("Ein anderes Programm benutzt die hosts-Datei gerade. Sie ist unverändert (Code {code})."),
    hostsedit.EXIT_BACKUP: N_("Die Sicherungskopie der hosts-Datei ist nicht gelungen. Die hosts-Datei ist unverändert "
                              "(Code {code})."),
    hostsedit.EXIT_BEFORE: N_("Fehler vor dem Schreiben. Die hosts-Datei ist unverändert (Code {code})."),
    hostsedit.EXIT_IN_THE_WAY: N_("Keine Sicherungskopie möglich: Neben der hosts-Datei liegt {name}, und das ist keine "
                                  "gewöhnliche Datei. Die hosts-Datei ist unverändert (Code {code})."),
    hostsedit.EXIT_NO_PLACE: N_("Keine Sicherungskopie möglich: Neben der hosts-Datei liegt {name}, und das ist keine "
                                "gewöhnliche Datei. Die hosts-Datei ist unverändert (Code {code})."),
    hostsedit.EXIT_MEANWHILE: N_("Ein anderes Programm hat die hosts-Datei gerade geändert. Bitte noch einmal anwenden. "
                                 "Fog Scout hat nichts geschrieben (Code {code})."),
    hostsedit.EXIT_WRITING: N_("Das Schreiben ist abgebrochen. Die hosts-Datei kann teilweise geändert sein (Code {code})."),
    hostsedit.EXIT_DIFFERS: N_("Die hosts-Datei wurde direkt nach dem Schreiben wieder verändert, vielleicht vom "
                               "Virenschutz oder einem anderen Programm (Code {code})."),
    hostsedit.EXIT_UNREAD: N_("Die hosts-Datei wurde geschrieben, ließ sich danach aber nicht prüfen (Code {code})."),
    hostsedit.EXIT_AFTER: N_("Fehler nach Beginn des Schreibens. Der Zustand der hosts-Datei ist unklar (Code {code})."),
}
WAIT_TIMEOUT, INFINITE = 0x102, 0xFFFFFFFF


def order(allowed) -> list[str]:
    """The three words for the helper (hostsedit.read_order): the ``allowed`` regions, None = release all."""
    if allowed is None:
        return [hostsedit.ORDER, "release", "all"]
    allowed = set(allowed)
    return [hostsedit.ORDER, "allow", ",".join(c for c in hostsedit.VISIBLE_CODES if c in allowed)]


def outcome(code) -> dict:
    """What a run of the helper came to: {"ok": True, "changed": bool} or {"ok": False, "error": text}. None = its end
    was not seen. A code that is not one of ours never says the file is unchanged."""
    if code in (hostsedit.EXIT_CHANGED, hostsedit.EXIT_SAME):
        return {"ok": True, "changed": code == hostsedit.EXIT_CHANGED}
    if code is None:
        return {"ok": False, "error": _("Das Ende des Hilfsprogramms war nicht festzustellen. Ob die hosts-Datei geändert "
                                        "wurde, ist unklar.")}
    if code not in OUTCOMES:
        return {"ok": False, "error": _("Das Hilfsprogramm endete unerwartet (Code {code}). Ob die hosts-Datei geändert "
                                        "wurde, ist unklar.", code=code)}
    name = "hosts" + (hostsedit.BACKUP_SUFFIX if code == hostsedit.EXIT_NO_PLACE else hostsedit.BACKUP_PART)
    return {"ok": False, "error": _(OUTCOMES[code], code=code, name=name)}


def run_job(allowed, hwnd: int | None = None, waiting=None, timeout: float = 90.0) -> dict:
    """Write the hosts file through the elevated helper (Windows asks for administrator rights): only the ``allowed``
    regions stay reachable, None = all of them. FSC-0025: the order is three words on the command line, the answer the
    exit code – no file lies between the two.

    ``waiting()`` is called once when the helper still works after ``timeout`` seconds. It is never ended – that could
    hit the middle of a write – and its real result is waited for (in the Server tab's own daemon thread)."""
    words = order(allowed)
    if not IS_WIN or _already_elevated():
        # 1.38.57 (security review): the program already has administrator rights ("Run as administrator", or UAC
        # is off) – the job runs here, without "runas": ShellExecute would look up how to run the helper in
        # HKCU\\Software\\Classes first, which any program of the user may change, and start that with our rights
        # (not Windows: tests only, on a copy)
        return outcome(hostsedit.main(["hostsedit.py", *words]))
    proc, err = start_elevated("hostsedit", words, hwnd)
    if err:
        return err
    k32 = _kernel32()
    try:
        ended = k32.WaitForSingleObject(proc, int(timeout * 1000))
        if ended == WAIT_TIMEOUT:
            if waiting:
                waiting()
            ended = k32.WaitForSingleObject(proc, INFINITE)
        return outcome(exit_code(proc) if ended == 0 else None)
    finally:
        k32.CloseHandle(proc)


def _already_elevated() -> bool:
    from .launch import elevated
    return elevated()


def _python_exe() -> str:
    exe = sys.executable
    d, name = os.path.split(exe)
    if name.lower() == "python.exe" and os.path.exists(os.path.join(d, "pythonw.exe")):
        return os.path.join(d, "pythonw.exe")      # no console window
    return exe


# 1.31 (.exe, stage 3): the helper that runs with administrator rights. From start.bat it is its own script
# (pythonw.exe -I -S hostsedit.py …); the packaged program has no loose .py files, so it starts itself with
# ``--helper <name>`` (__main__.run_helper) – only these names, the arguments are the words of order().
HELPERS = ("hostsedit",)


def helper_command(name: str, args) -> tuple[str, str]:
    """(file, parameters) for ShellExecuteEx: what Windows starts with administrator rights for helper ``name``."""
    if name not in HELPERS:
        raise ValueError(f"unknown helper: {name}")
    from .paths import frozen
    quoted = " ".join(f'"{a}"' for a in args)
    if frozen():
        return sys.executable, f"--helper {name} {quoted}".rstrip()
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    # -I -S: isolated, no site-packages / .pth files – the helper needs the standard library only
    return _python_exe(), f'-I -S "{script}" {quoted}'.rstrip()


def _kernel32():
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k32.WaitForSingleObject.restype = wintypes.DWORD
    k32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    k32.GetExitCodeProcess.restype = wintypes.BOOL
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    return k32


def exit_code(proc) -> int | None:
    """Exit code of a helper started with start_elevated (None = still running or unknown)."""
    k32 = _kernel32()
    if k32.WaitForSingleObject(proc, 0) != 0:
        return None
    c = wintypes.DWORD()
    return int(c.value) if k32.GetExitCodeProcess(proc, ctypes.byref(c)) else None


def close_handle(proc) -> None:
    if proc:
        _kernel32().CloseHandle(proc)


def start_elevated(helper, args, hwnd=None):
    """Start one of our helpers (a name of HELPERS) with "runas" (UAC prompt), without waiting.
    Returns (process handle, None) or (None, error dict); the caller closes the handle."""
    class SHELLEXECUTEINFOW(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("fMask", ctypes.c_ulong), ("hwnd", wintypes.HWND),
                    ("lpVerb", wintypes.LPCWSTR), ("lpFile", wintypes.LPCWSTR), ("lpParameters", wintypes.LPCWSTR),
                    ("lpDirectory", wintypes.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", wintypes.HINSTANCE),
                    ("lpIDList", ctypes.c_void_p), ("lpClass", wintypes.LPCWSTR), ("hkeyClass", wintypes.HKEY),
                    ("dwHotKey", wintypes.DWORD), ("hIconOrMonitor", wintypes.HANDLE), ("hProcess", wintypes.HANDLE)]

    shell = ctypes.WinDLL("shell32", use_last_error=True)
    shell.ShellExecuteExW.argtypes = [ctypes.POINTER(SHELLEXECUTEINFOW)]
    shell.ShellExecuteExW.restype = wintypes.BOOL
    sei = SHELLEXECUTEINFOW()
    sei.cbSize = ctypes.sizeof(SHELLEXECUTEINFOW)
    sei.fMask = 0x40 | 0x100                        # SEE_MASK_NOCLOSEPROCESS | SEE_MASK_NOASYNC
    sei.hwnd = hwnd or None                         # UAC prompt belongs to our window (comes to the front)
    sei.lpVerb = "runas"
    sei.lpFile, sei.lpParameters = helper_command(helper, args)
    sei.nShow = 0                                   # SW_HIDE
    if not shell.ShellExecuteExW(ctypes.byref(sei)):
        err = ctypes.get_last_error()
        if err == 1223:                             # ERROR_CANCELLED: user said no to UAC
            return None, {"ok": False, "cancelled": True, "error": _("Abgebrochen (keine Administratorrechte erteilt).")}
        return None, {"ok": False, "error": _("Start mit Administratorrechten fehlgeschlagen (Fehler {code}).", code=err)}
    if not sei.hProcess:
        return None, outcome(None)       # started, but nothing to watch it by
    return sei.hProcess, None


def myc_firewall_active() -> bool:
    """Firewall rules left by Make Your Choice's "Enforced" mode (they block regions on their own).
    Reading firewall rules needs no administrator rights."""
    if not IS_WIN:
        return False
    try:
        import subprocess
        from .paths import system_exe
        r = subprocess.run([system_exe("netsh.exe"), "advfirewall", "firewall", "show", "rule", "name=MakeYourChoice RegionLock 1"],
                           capture_output=True, timeout=8, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        out = r.stdout.decode("mbcs", errors="replace")
        return r.returncode == 0 and "MakeYourChoice RegionLock" in out
    except Exception:
        return False
