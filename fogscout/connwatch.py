"""Server tab: which game server DBD is connected to (like "Connected to" in Make Your Choice).

Program started as administrator: ``netwatch`` runs in a thread of this
process (no prompt). Otherwise the helper ``netwatch.py`` is started with
administrator rights (UAC). Either way it writes its result file, read here.
The game server is the busiest UDP partner on a public address whose
reverse DNS name is an AWS EC2 machine (GameLift runs on EC2); the region
is part of that name, e.g. ``ec2-3-120-1-2.eu-central-1.compute.amazonaws.com``.

1.11.6 (user's decision): only partners on DBD's own UDP ports count. Windows
lists which process owns each local UDP port (``GetExtendedUdpTable``); the
process id comes from the DBD window (``GetWindowThreadProcessId``, window
information like the title). Neither opens the game process – no
``OpenProcess``, no handle, nothing read from it. Without the window or the
table the busiest partner is taken as before.

Ping: while connected, the region is measured every few seconds like in the
Server tab (``regions.ping_once``: ICMP to ``gamelift.<region>.amazonaws.com``,
else the UDP ping beacon). The game server is never sent anything.
"""
from __future__ import annotations

import collections
import ctypes
import ipaddress
import json
import os
import re
import socket
import statistics
import sys
import tempfile
import threading
import time

from . import fsops, netwatch, regions
from .i18n import N_, _

IS_WIN = sys.platform == "win32"
MIN_PPS = 10.0         # a running match exchanges dozens of packets per second with its server
LOST_AFTER = 8.0       # no server traffic for this long -> not connected any more
TOUCH_EVERY = 5.0      # refresh the control file (the helper stops when it gets older than 20 s)
NO_DATA_AFTER = 8.0    # result file not updated for this long -> the helper is not working
RDNS_RETRY = 60.0      # look up an address again after this long if it gave no AWS region
PING_EVERY = 5.0       # one ping to the region's beacon this often while connected (GameLift allows 3/s)
PING_KEEP = 3          # shown value = median of the last pings (one slow packet does not jump the display)
STOP_JOIN_S = 5.0      # CR-011: a stopped in-process capture is waited for this long before a new one starts
PEAK_KEEP = 1800.0     # diagnostics: busiest partners of the last 30 min (the match is over when it is copied)
PEAK_MAX = 8
PORTS_EVERY = 2.0      # 1.11.6: DBD's UDP ports looked up again this often (a new match may open a new socket)
GAPS_KEPT = 500        # diagnostics: gaps of the server kept since the start
TEMP_PREFIXES = ("fogscout-net-", "fogscout-netres-")   # the control and result files of the capture (mkstemp)
STALE_TEMP_S = 3600.0  # 1.38.57: own temp files older than this are left over from a crash – removed at start()
UNKNOWN = "?"          # region of a game server that AWS does not tell (see AWS_GLOBAL_EC2)
# EC2 address ranges AWS publishes with region "GLOBAL" (ip-ranges.json, service EC2, as of 2026-10-09): machines
# there have no reverse DNS name, so the region cannot be read from the address. GameLift runs DBD servers in
# 54.115.0.0/16 (seen 2026-10). Bundled instead of downloaded: the server display opens no new connection.
AWS_GLOBAL_EC2 = tuple(ipaddress.ip_network(n) for n in (
    "3.4.8.0/24", "15.177.0.0/18", "15.193.32.0/19", "23.228.196.0/24", "23.228.197.0/24", "23.228.198.0/24",
    "31.220.247.0/24", "35.54.16.0/20", "40.168.224.0/24", "40.168.225.0/24", "40.168.226.0/24",
    "40.168.227.0/24", "40.168.228.0/24", "40.168.229.0/24", "40.168.230.0/24", "40.168.231.0/24",
    "54.25.32.0/19", "54.25.192.0/18", "54.115.0.0/16", "63.249.128.0/18", "63.249.192.0/19", "64.73.192.0/19",
    "159.248.232.0/21", "159.248.240.0/21", "216.39.168.0/21"))
_REGION_RE = re.compile(r"\.([a-z]{2}(?:-[a-z]+)+-\d)\.compute\.amazonaws\.com$")


def region_from_ptr(name: str) -> str | None:
    """AWS region code from an EC2 reverse DNS name, else None."""
    name = (name or "").lower().rstrip(".")
    if name.endswith(".compute-1.amazonaws.com"):          # us-east-1 has its own naming
        return "us-east-1"
    m = _REGION_RE.search(name)
    return m.group(1) if m else None


def pick_server(flows, region_of, ports=None) -> dict | None:
    """Busiest partner with enough traffic whose region is known. ``flows`` is sorted busiest first;
    ``region_of(ip)`` returns a region code, or None when not an AWS server / not resolved yet. ``ports``
    (1.11.6): DBD's own local UDP ports – only partners that talked to one of them count (no ports = DBD has no UDP
    socket = not in a match). 1.50.7 (user: "Rückfall weg"): ports unknown (None: no DBD window, its process or
    Windows' table not readable) or a flow without local ports (result file of an older helper) = no server – before,
    the busiest partner was taken and its address looked up by reverse DNS, which could be a voice chat or another
    program; the hard rule allows the lookup for the game server's address only. ``region_of`` is asked only for
    partners of DBD's ports (it starts the lookup)."""
    if ports is None:
        return None
    for f in flows:
        if f.get("pps", 0) < MIN_PPS:
            break
        if "lports" not in f or not set(f["lports"]) & ports:
            continue
        code = region_of(f["ip"])
        if code:
            return {**f, "region": code}
    return None


# ---------------------------------------------------------------- 1.11.6: DBD's own UDP ports
AF_INET6 = 23                  # Windows' value (socket.AF_INET6 differs between platforms)
UDP_TABLE_OWNER_PID = 1
ERROR_INSUFFICIENT_BUFFER = 122
ROW_SIZE = {socket.AF_INET: 12, AF_INET6: 28}   # MIB_UDPROW_OWNER_PID / MIB_UDP6ROW_OWNER_PID
PORT_AT = {socket.AF_INET: 4, AF_INET6: 20}     # offset of dwLocalPort in a row (dwOwningPid follows it)


def parse_udp_table(buf: bytes, family: int, pid: int) -> set:
    """Local ports owned by ``pid`` in a MIB_UDP(6)TABLE_OWNER_PID as GetExtendedUdpTable fills it: a DWORD count,
    then the rows; the port is the low word of dwLocalPort in network byte order. Pure, bounded by the buffer."""
    if len(buf) < 4:
        return set()
    size, at = ROW_SIZE[family], PORT_AT[family]
    n = min(int.from_bytes(buf[:4], "little"), (len(buf) - 4) // size)
    out = set()
    for i in range(n):
        row = 4 + i * size
        if int.from_bytes(buf[row + at + 4:row + at + 8], "little") == pid:
            out.add(int.from_bytes(buf[row + at:row + at + 2], "big"))
    return out


def window_pid(hwnd) -> int | None:
    """Process id of the window ``hwnd`` – window information (user32), the process is not opened."""
    if not IS_WIN or not hwnd:
        return None
    try:
        pid = ctypes.c_ulong(0)
        ctypes.windll.user32.GetWindowThreadProcessId(ctypes.c_void_p(int(hwnd)), ctypes.byref(pid))
        return int(pid.value) or None
    except Exception:
        return None


def udp_ports(pid: int) -> set | None:
    """Local UDP ports (IPv4 and IPv6) Windows lists for process ``pid`` (GetExtendedUdpTable, the same table as
    netstat -abno), None when the table cannot be read. Reads the system's table only, never the process."""
    if not IS_WIN or not pid:
        return None
    try:
        api = ctypes.windll.iphlpapi.GetExtendedUdpTable
        api.restype = ctypes.c_ulong
        api.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong), ctypes.c_int, ctypes.c_ulong,
                        ctypes.c_int, ctypes.c_ulong)
    except (AttributeError, OSError):
        return None
    out, read = set(), False
    for family in (socket.AF_INET, AF_INET6):
        size = ctypes.c_ulong(0)
        for _attempt in range(3):                  # the table may grow between the two calls
            buf = ctypes.create_string_buffer(max(size.value, 4))
            err = api(buf, ctypes.byref(size), 0, family, UDP_TABLE_OWNER_PID, 0)
            if err == 0:
                out |= parse_udp_table(buf.raw[:size.value or len(buf)], family, pid)
                read = True
                break
            if err != ERROR_INSUFFICIENT_BUFFER:
                break
    return out if read else None


def aws_global(ip: str) -> bool:
    """EC2 address whose region AWS does not publish (no reverse DNS name either)."""
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(a in n for n in AWS_GLOBAL_EC2)


def region_name(code: str) -> str:
    if code == UNKNOWN:
        return _("Global")                # 1.64.6 (user): AWS lists the range as EC2 "GLOBAL"
    return _(regions.NAMES.get(code, code))


def is_admin() -> bool:
    """This program runs with administrator rights (e.g. started via "Als Administrator ausführen")."""
    if not IS_WIN:
        return False
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


class IdlePause:
    """Pause the capture while DBD is not running (pure logic, testable).

    Only used when restarting costs nothing (program runs as administrator: capture thread
    in this process, no UAC prompt). Returns "pause" / "resume" / None per update."""
    AFTER = 30.0            # DBD gone this long -> pause

    def __init__(self):
        self.paused = False
        self._gone_since = None

    def update(self, t: float, game_running: bool, capturing: bool, can_pause: bool):
        if game_running:
            self._gone_since = None
            if self.paused:
                self.paused = False
                return "resume"
            return None
        self._gone_since = self._gone_since if self._gone_since is not None else t
        if capturing and can_pause and not self.paused and t - self._gone_since >= self.AFTER:
            self.paused = True
            return "pause"
        return None

    def reset(self):
        self.paused, self._gone_since = False, None


ENDED = {"stale": N_("Steuerdatei nicht mehr aufgefrischt"),     # netwatch.why_stop -> words (nothing else is shown)
         "unreadable": N_("Steuerdatei nicht lesbar")}


class Restart:
    """Start a capture again that ended by itself (pure logic, 1.57.111): it stayed off until the program's next
    start. Only where that is free (the thread of the administrator program – never a UAC prompt), after DELAYS
    and only while it is wanted (DBD runs); STABLE_S of running give the tries back."""
    DELAYS = (5.0, 15.0, 60.0)
    STABLE_S = 300.0

    def __init__(self):
        self.reset()

    def reset(self):
        self.tries, self._due, self._up = 0, None, None

    def ended(self, t: float, free: bool) -> float | None:
        """The capture ended (or its restart failed): seconds until the next try, None = none."""
        self._due = self._up = None
        if not free or self.tries >= len(self.DELAYS):
            return None
        delay = self.DELAYS[self.tries]
        self.tries += 1
        self._due = t + delay
        return delay

    def update(self, t: float, running: bool, wanted: bool) -> bool:
        """Once a second: True = start the capture now."""
        if running:
            self._due = None
            self._up = t if self._up is None else self._up
            if t - self._up >= self.STABLE_S:
                self.tries = 0
            return False
        self._up = None
        if self._due is None or not wanted or t < self._due:
            return False
        self._due = None
        return True


class ConnectionWatch:
    def __init__(self):
        self.proc = None               # helper process handle, or the capture thread when already admin
        self.control = self.result = None
        self.error = ""
        self.server = None             # {"ip", "port", "pps", "region", ...} while connected
        self.no_data = False
        self._seen = 0.0
        self._touched = 0.0
        self._started = 0.0
        self._rdns = {}                # ip -> (region code or "" = none/pending, time of the lookup)
        self._lock = threading.Lock()
        self.ping_ms = None            # latency to the connected region (median of the last pings)
        self._pings = collections.deque(maxlen=PING_KEEP)
        self._ping_region = None
        self._next_ping = 0.0
        self._pinging = False
        self._beacons = {}             # host name -> address (regions.ping_once cache)
        self._names = {}               # ip -> reverse DNS name or error (diagnostics only)
        self._stopped_thread = None    # CR-011: the in-process capture asked to stop (start waits for it)
        self._local = ""               # address of the captured interface (diagnostics only)
        self._result_t = 0.0
        self.peaks = {}                # ip -> busiest moment {"pps", "port", "sent", "recv", "t"} (diagnostics)
        self.ports = None              # 1.11.6: DBD's local UDP ports (None = unknown → busiest partner)
        self.poll_ms = {}              # 1.38.40: milliseconds of the parts of the last poll (the app's lag list)
        self.ports_why = "noch nicht gefragt"   # diagnostics: where the ports came from or why there are none
        self._ports_at = 0.0
        self._pid_of = (None, None)    # (hwnd, pid) – one lookup per DBD window
        self.quiet = None              # 1.11.9: seconds since the last packet from the server (None: no server)
        self._fresh = []               # gaps of the server (seconds) not handed out yet (take_gaps)
        self._gap_keys = collections.deque(maxlen=GAPS_KEPT)     # (ip, end) already counted (written 5× each)
        self.gaps = collections.deque(maxlen=GAPS_KEPT)          # (end, seconds) of the server's gaps (diagnosis)

    @property
    def running(self) -> bool:
        return self.proc is not None

    @property
    def in_process(self) -> bool:
        """Capture runs as a thread of this program (started as administrator): restarting is free."""
        return isinstance(self.proc, threading.Thread)

    # --------------------------------------------------------------- start/stop
    def start(self, hwnd=None) -> dict | None:
        """Start capturing. Returns an error dict or None. Without administrator rights Windows asks
        (UAC) and this blocks until the prompt is answered – call from a thread."""
        if self.running:
            return None
        if not IS_WIN:
            return {"error": _("Nur unter Windows verfügbar.")}
        old = self._stopped_thread
        if old is not None and old.is_alive():
            # CR-011 (code review): stop – start at once (as admin, in this process) ran two capture threads on
            # raw sockets; the stopped one ends at its next look at the control file (netwatch: every 2 s)
            old.join(STOP_JOIN_S)
        self._stopped_thread = None
        remove_stale_temp()
        fd, control = tempfile.mkstemp(prefix=TEMP_PREFIXES[0], suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"stop": False}, fh)
        fd, result = tempfile.mkstemp(prefix=TEMP_PREFIXES[1], suffix=".json")
        os.close(fd)
        if is_admin():
            proc = threading.Thread(target=netwatch.main, args=(["netwatch.py", control, result],),
                                    daemon=True, name="netwatch")
            proc.start()
        else:
            proc, err = regions.start_elevated("netwatch", [control, result], hwnd)
            if err:
                _remove(control, result)
                return err
        self.error, self.server, self.no_data = "", None, False
        self._started = self._touched = time.time()
        self.control, self.result = control, result
        self.proc = proc                         # last: poll() (UI thread) starts working from here on
        return None

    def stop(self) -> None:
        """Ask the capture to stop (it checks every 2 s) and forget it. 1.57.194: the control file is deleted – a
        missing one ends the capture (netwatch.why_stop "gone") – instead of first written again through whatever
        stands under its name in the temp folder (the program may run as administrator, the folder is the user's).
        Only when it cannot be deleted (held open for a moment) is "stop" written, and only into a plain file."""
        control = self.control
        if self.proc and not isinstance(self.proc, threading.Thread):
            regions.close_handle(self.proc)
        elif isinstance(self.proc, threading.Thread):
            self._stopped_thread = self.proc
        _remove(control, self.result)
        if control and os.path.exists(control) and not fsops.foreign_name(control):
            try:
                with open(control, "w", encoding="utf-8") as fh:
                    json.dump({"stop": True}, fh)
            except OSError:
                pass
        self.proc = self.control = self.result = None
        self.server = None
        self._update_ping(0.0)

    # --------------------------------------------------------------- polling
    def poll(self, now: float | None = None, game_hwnd=None) -> None:
        """Call about once a second from the UI thread. ``game_hwnd`` (1.11.6): the DBD window, for its ports."""
        self.poll_ms = {}
        if not self.running:
            return
        now = now or time.time()
        # 1.38.40 (user diagnosis: "Takt: verbindung" 1719 ms in the window thread right after the start): which
        # part holds it – the ports from Windows' table, the files of the capture or the evaluation
        t0 = time.perf_counter()
        self._update_ports(now, game_hwnd)
        t1 = time.perf_counter()
        if now - self._touched >= TOUCH_EVERY:
            try:                    # 1.57.194: os.utime follows a link – only our plain file is refreshed
                if not fsops.foreign_name(self.control):
                    os.utime(self.control)
            except OSError:
                pass
            self._touched = now
        t2 = time.perf_counter()
        self.poll_ms = {"Ports": (t1 - t0) * 1000, "Datei auffrischen": (t2 - t1) * 1000}     # 1.57.112: "Dateien"
        data = self._read()                                                                   # in three parts
        t2 = time.perf_counter()
        try:
            self._evaluate(now, data)
        finally:
            self.poll_ms["Auswertung"] = (time.perf_counter() - t2) * 1000

    def _evaluate(self, now: float, data) -> None:
        if isinstance(self.proc, threading.Thread):
            code = None if self.proc.is_alive() else 0
        else:
            code = regions.exit_code(self.proc)
        if code is not None:                     # capture ended by itself
            why = ENDED.get(str((data or {}).get("ended") or ""))
            self.error = (data or {}).get("error") or (_("Mitschnitt beendet ({reason}).", reason=_(why)) if why else
                                                       _("Mitschnitt beendet (Code {code}).", code=code))
            self.stop()
            return
        if not data or not data.get("ok"):
            self.no_data = now - self._started > NO_DATA_AFTER
            return
        self.no_data = now - float(data.get("t", 0)) > NO_DATA_AFTER
        self._local, self._result_t = str(data.get("local") or ""), float(data.get("t", 0))
        self._note_peaks(data.get("flows") or [], now)
        found = pick_server(data.get("flows") or [], self._region, self.ports)
        # No guess from the hosts file for UNKNOWN: in a friend's party their matchmaking picks the server
        # (1.41.5, user saw "Singapore" while playing on Frankfurt).
        if found:
            self.server, self._seen = found, now
            self._note_gaps(found, now, float(data.get("t", now)))
        elif self.server and now - self._seen > LOST_AFTER:
            self.server = None
        if not self.server:
            self.quiet = None
        elif not found:                         # kept, but nothing from it in the result: silent since then
            self.quiet = max(self.quiet or 0.0, now - self._seen)
        self._update_ping(now)

    # --------------------------------------------------------------- 1.11.9: receive gaps of the server
    def _note_gaps(self, flow, now: float, written: float) -> None:
        quiet = flow.get("quiet")
        self.quiet = None if quiet is None else float(quiet) + max(0.0, now - written)
        for end, secs in flow.get("gaps") or ():
            key = (flow["ip"], end)
            if key in self._gap_keys:
                continue                        # the helper lists a gap for WINDOW seconds
            self._gap_keys.append(key)
            self._fresh.append(float(secs))
            self.gaps.append((float(end), float(secs)))

    def take_gaps(self) -> list:
        """The server's receive gaps (seconds) since the last call – for the round in progress."""
        out, self._fresh = self._fresh, []
        return out

    def _update_ports(self, now: float, hwnd) -> None:
        """1.11.6: DBD's own UDP ports, looked up every PORTS_EVERY s while its window is there."""
        if not hwnd:
            self.ports, self.ports_why, self._pid_of = None, "kein DBD-Fenster – keine Anzeige", (None, None)
            return
        if now - self._ports_at < PORTS_EVERY and self._pid_of[0] == hwnd:
            return
        self._ports_at = now
        if self._pid_of[0] != hwnd:
            self._pid_of = (hwnd, window_pid(hwnd))
        pid = self._pid_of[1]
        ports = udp_ports(pid) if pid else None
        self.ports = ports
        if pid is None:
            self.ports_why = "Prozess des DBD-Fensters unbekannt – keine Anzeige"
        elif ports is None:
            self.ports_why = "Verbindungstabelle von Windows nicht lesbar – keine Anzeige"
        else:
            self.ports_why = f"{len(ports)} aus der Verbindungstabelle von Windows"

    # --------------------------------------------------------------- ping
    def _update_ping(self, now: float) -> None:
        region = self.server["region"] if self.server else None
        if region == UNKNOWN:
            region = None                            # no beacon to ping; the game server itself never gets a packet
        with self._lock:
            if region != self._ping_region:          # other region / no server: old values are void
                self._ping_region = region
                self._pings.clear()
                self.ping_ms = None
                self._next_ping = 0.0
            if region is None or self._pinging or now < self._next_ping:
                return
            self._pinging = True
            self._next_ping = now + PING_EVERY
        threading.Thread(target=self._ping, args=(region,), daemon=True, name="ping").start()

    def _ping(self, region: str) -> None:
        ms = None
        try:
            ms = regions.ping_once(region, self._beacons)[0]   # DNS server, ignores the hosts file
        except Exception:
            ms = None
        with self._lock:
            if region == self._ping_region and ms is not None:
                self._pings.append(ms)
                self.ping_ms = float(statistics.median(self._pings))
            self._pinging = False

    def _read(self):
        t0, text = time.perf_counter(), None
        try:
            with open(self.result, encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, ValueError, TypeError):
            pass                                 # not written yet / being written right now
        t1 = time.perf_counter()
        try:
            return None if text is None else json.loads(text)
        except ValueError:
            return None
        finally:
            self.poll_ms["Datei lesen"] = (t1 - t0) * 1000
            self.poll_ms["JSON"] = (time.perf_counter() - t1) * 1000

    def _region(self, ip: str) -> str | None:
        if aws_global(ip):
            return UNKNOWN                       # no reverse DNS name to look up
        now = time.time()
        with self._lock:
            code, t = self._rdns.get(ip, (None, 0.0))
            if code or (code == "" and now - t < RDNS_RETRY):
                return code or None              # known, or looked up (or pending) only recently
            self._rdns[ip] = ("", now)           # pending
        threading.Thread(target=self._lookup, args=(ip,), daemon=True, name="rdns").start()
        return None

    def _lookup(self, ip):
        try:
            name = socket.gethostbyaddr(ip)[0]
            code = region_from_ptr(name) or ""
        except OSError as e:
            name, code = f"({type(e).__name__}: {e})", ""
        with self._lock:
            self._rdns[ip] = (code, time.time())
            self._names[ip] = name

    # --------------------------------------------------------------- diagnostics
    def _note_peaks(self, flows, now: float) -> None:
        for f in flows:
            p = self.peaks.get(f["ip"])
            if p is None or f.get("pps", 0) >= p["pps"]:
                p = self.peaks[f["ip"]] = {k: f.get(k, 0) for k in ("pps", "port", "sent", "recv")} | {"t": now}
            p["seen"] = now
            if self.ports is not None and "lports" in f:     # 1.11.6: did it talk to one of DBD's ports?
                p["dbd"] = p.get("dbd", False) or bool(set(f["lports"]) & self.ports)
        old = [ip for ip, p in self.peaks.items() if now - p["seen"] > PEAK_KEEP]
        for ip in old:
            del self.peaks[ip]
        if len(self.peaks) > PEAK_MAX:
            for ip in sorted(self.peaks, key=lambda i: self.peaks[i]["pps"])[:len(self.peaks) - PEAK_MAX]:
                del self.peaks[ip]
            with self._lock:                  # CR-011: the lookup thread writes _names under the lock
                for ip in [i for i in self._names if i not in self.peaks]:
                    self._names.pop(ip, None)

    def diag_lines(self, now: float | None = None) -> list:
        """Diagnostics text (German, not translated): why no server is chosen. Addresses are masked –
        the text is saved as diagnose.txt, and the server address never goes to a file."""
        now = now or time.time()
        srv = self.server
        lines = [f"Verbunden mit: läuft={self.running} als_thread={self.in_process} keine_daten={self.no_data} "
                 f"fehler={self.error or '—'} server={srv['region'] if srv else '—'} ping={self.ping_ms} "
                 f"schnittstelle={_mask_local(self._local)} ergebnis_vor="
                 f"{f'{now - self._result_t:.0f} s' if self._result_t else '—'} (Server ab {MIN_PPS:.0f}/s + AWS-EC2-Name)",
                 f"  DBD-Ports: {self.ports_why}"]
        if self.gaps:                                                    # 1.11.9
            g = [s for _e, s in self.gaps]
            lines.append(f"  Aussetzer des Servers (Empfang ≥ {netwatch.STALL_S:.2f} s still) seit dem Start: {len(g)}, "
                         f"längster {max(g):.2f} s, letzter vor {now - self.gaps[-1][0]:.0f} s")
        if not self.peaks:
            lines.append("  Gegenstellen: keine (kein UDP-Verkehr mit öffentlichen Adressen gesehen)")
            return lines
        lines.append(f"  Gegenstellen (Spitze je Adresse, letzte {PEAK_KEEP / 60:.0f} min):")
        with self._lock:
            names, rdns = dict(self._names), dict(self._rdns)
        for ip, p in sorted(self.peaks.items(), key=lambda kv: -kv[1]["pps"]):
            code = (rdns.get(ip) or (None,))[0]
            name = names.get(ip)
            if aws_global(ip):
                code, name = "AWS EC2 GLOBAL (Region unbekannt)", "nicht gefragt"
            region = code or ("ausstehend" if name is None else "kein AWS-EC2-Name")
            owner = {True: " · DBD", False: " · nicht DBD"}.get(p.get("dbd"), "")
            lines.append(f"  {_mask_ip(ip)} Port {p['port']} · {p['pps']}/s ({p['sent']} gesendet/{p['recv']} "
                         f"empfangen in 5 s) vor {now - p['t']:.0f} s · rDNS {_mask_name(name) if name else '—'} → "
                         f"{region}{owner}")
        return lines

    # --------------------------------------------------------------- text
    def text(self) -> str:
        if not self.running:
            return _("Fehler: {error}", error=self.error) if self.error else ""
        if self.no_data:
            return _("keine Daten vom Mitschnitt")
        if self.server:
            ping = f" · {self.ping_ms:.0f} ms" if self.ping_ms is not None else ""
            return f"{region_name(self.server['region'])} ({self.server['ip']}){ping}"
        return _("Warte auf Match …")


def _mask_ip(ip: str) -> str:
    parts = ip.split(".")
    return ".".join(parts[:2] + ["x", "x"]) if len(parts) == 4 else "?"


def _mask_local(ip: str) -> str:
    """Private addresses as they are (they tell VPN/virtual adapters apart), public ones masked."""
    if not ip:
        return "—"
    try:
        private = ipaddress.ip_address(ip).is_private
    except ValueError:
        private = False
    return ip if private else _mask_ip(ip) + " (öffentlich)"


def _mask_name(name: str) -> str:
    """Reverse DNS name without the address in it (ec2-3-120-1-2.eu-… → ec2-….eu-…)."""
    return re.sub(r"\d{1,3}([-.])\d{1,3}\1\d{1,3}\1\d{1,3}", "…", name)


def remove_stale_temp(folder: str | None = None, now: float | None = None) -> int:
    """1.38.57 (security review): a crash leaves the capture's control/result files (the result names the game
    server's address) in the temp folder – remove our own older than STALE_TEMP_S: only regular files (never a
    link, never followed) named exactly like mkstemp's with our prefixes. Returns how many went."""
    folder = folder or tempfile.gettempdir()
    now = time.time() if now is None else now
    gone = 0
    if fsops.linked_root(folder):       # CR-001: never prune through a temp folder swapped for a junction
        return 0
    try:
        entries = list(os.scandir(folder))
    except OSError:
        return 0
    for e in entries:
        name = e.name
        if not (name.endswith(".json") and any(name.startswith(p) and len(name) > len(p) + 5 for p in TEMP_PREFIXES)):
            continue
        try:
            if e.is_symlink() or not e.is_file(follow_symlinks=False):
                continue
            if now - e.stat(follow_symlinks=False).st_mtime < STALE_TEMP_S:
                continue
        except OSError:
            continue
        try:
            fsops.delete_inside(folder, e.path)     # CR-001: no part a link, the file itself plain
            gone += 1
        except OSError:
            pass
    return gone


def _remove(*paths):
    """1.57.194: our capture files in the temp folder, deleted only as plain files inside it (fsops.delete_inside:
    no link, no junction on the way) – was a bare os.remove."""
    for p in paths:
        if p:
            try:
                fsops.delete_inside(os.path.dirname(p) or ".", p)
            except OSError:
                pass
