"""System values for the HUD line at the top of a black bar: CPU/GPU temperature, load, VRAM, RAM.

Sources (no driver of our own, nothing about the game process):
- CPU load / RAM: GetSystemTimes / GlobalMemoryStatusEx (plain Windows functions).
- Busiest CPU core (FSC-0074): the times per processor of NtQuerySystemInformation – that one class only
  (CORE_TIMES); the same function would list processes.
- Other graphics cards (FSC-0074): temperature and power share from D3DKMTQueryAdapterInfo (gdi32 of System32), the
  values the Task Manager shows. A driver may answer without any (0): then there is none.
- NVIDIA GPU: nvml.dll, installed with the NVIDIA driver (System32). Only device values (temperature,
  load, memory, power) – never the process lists NVML also offers.
- CPU temperature: Windows has no driver-free way. Read from HWiNFO's shared memory when the user runs
  HWiNFO with "Shared Memory Support" on (HWiNFO publishes its sensors there for other programs). HWiNFO is an
  extra: what it measures comes before the values of Windows, without it the fields only it can fill are not there.
  WinRing0/LibreHardwareMonitor would load a kernel driver: ruled out (anti-cheat, blocked driver).
"""
from __future__ import annotations

import ctypes
import os
import re
import struct
import sys
import threading
import time
from dataclasses import dataclass, replace

from .i18n import _

IS_WIN = sys.platform == "win32"
POLL_EVERY = 1.0             # seconds between two readings
HWINFO_MAP = "Global\\HWiNFO_SENS_SM2"
HWINFO_SIGS = (0x53695748, 0x48576953)     # "HWiS" (either byte order); "DEAD" = HWiNFO stopped sharing
HWINFO_HEADER = struct.Struct("<IIIqIIIIII")   # signature … number of readings (pack 1, 44 bytes)
HWINFO_READING = struct.Struct("<III128s128s16sdddd")
HWINFO_SENSOR = struct.Struct("<II128s")    # id, instance, original name (user name and UTF-8 copy follow)
HWINFO_STALE = 10.0          # HWiNFO's last poll older than this: values are not current any more
HWINFO_MAX = 16 << 20        # sanity limit for the shared memory size
TEMP, POWER, USAGE = 1, 5, 7  # SENSOR_TYPE_*
# HWiNFO labels of the CPU temperature, best first (Intel, AMD, fallbacks)
CPU_LABELS = ("cpu package", "cpu (tctl/tdie)", "cpu die (average)", "cpu (tctl)", "cpu tdie", "cpu (tdie)",
              "core max", "cpu")
GPU_LABELS = ("gpu temperature",)
HOT_LABELS = ("gpu hot spot temperature", "gpu hotspot temperature", "gpu hot spot")
MEM_LABELS = ("gpu memory junction temperature", "gpu memory temperature")
# 1.2.1 (HWiNFO Pro: sharing stays on): CPU power, busiest thread, thermal throttling – only from sensors whose
# name starts with "CPU" (the GPU sensors have readings with similar names)
CPU_POWER_LABELS = ("cpu package power", "cpu ppt", "package power")
CORE_MAX_LABELS = ("max cpu/thread usage",)                 # HWiNFO's own maximum over all threads (any sensor)
CORE_USAGE = re.compile(r"^(?:[pe]-)?core\s*#?\d+(?:\s*t\d+)?\s+usage$")   # per thread, if the maximum is missing
# Yes/No readings that mean "slowed down because of heat" (Intel DTS / limit reasons, AMD HTC/PROCHOT). Power limit
# readings ("Power Limit Exceeded", PL1/PL2) are left out: under full load that is the normal state, like the
# GPU's power cap – it would be a permanent warning.
CPU_THROTTLE_WORDS = ("thermal throttling", "prochot", "thermal event", "critical temperature")
# 1.2.2 (user's decision): frame rate as HWiNFO measures it – PresentMon (Windows events, no hook) or RivaTuner, read
# only from HWiNFO's shared memory like every other value. HWiNFO averages it per second; 0 = no 3D picture.
FPS_LABELS = ("framerate (presented)", "framerate (displayed)", "framerate")
# 1.8.59 (user: "FPS ist immer null"): a frame rate under another label ("FPS", "Framerate [Avg]") counts after the
# listed ones; lows, frame times and minima/maxima never do. Every frame reading is kept for the diagnosis.
FPS_WORDS = ("framerate", "fps")
FPS_NOT = ("low", "%", "time", "min", "max")
FPS_ROWS_KEPT = 8
FPS_LOW_SHARE = 0.01        # "FPS low" of a round = the slowest 1 % of its seconds (not a per-frame 1 % low)
# thresholds (°C): green up to the first, amber up to the second, red above
CPU_WARM, CPU_HOT = 80, 90
GPU_WARM, GPU_HOT = 75, 85
SPOT_WARM, SPOT_HOT = 95, 105    # GPU hot spot and memory junction run 10–20 °C above the core
# NVML clock event reasons: only these mean "slowed down because of a problem". SW power cap (0x4) is the
# normal state of a boosting card under full load – showing it would be a permanent warning.
THROTTLE_THERMAL = 0x20 | 0x40   # SW / HW thermal slowdown
THROTTLE_HW = 0x08 | 0x80        # HW slowdown / power brake (power supply, external signal)


@dataclass
class Snapshot:
    cpu_load: float | None = None      # %
    cpu_temp: float | None = None      # °C (HWiNFO)
    gpu_name: str = ""
    gpu_load: float | None = None      # %
    gpu_temp: float | None = None      # °C
    gpu_power: float | None = None     # W (NVIDIA)
    gpu_share: float | None = None     # % of the card's power limit (Windows, cards without a value in W)
    gpu_hot: float | None = None       # °C hot spot (HWiNFO)
    gpu_mem: float | None = None       # °C memory junction (HWiNFO)
    throttle: str = ""                 # "" | "thermal" | "hw" (NVML clock event reasons)
    cpu_power: float | None = None     # W package power (HWiNFO)
    core_max: float | None = None      # % load of the busiest thread (HWiNFO, else Windows): DBD runs on few cores
    cpu_throttle: str = ""             # "" | "thermal" (HWiNFO Yes/No readings of the CPU)
    fps: float | None = None           # frames per second, HWiNFO's average over the last second
    vram_used: float | None = None     # GB
    vram_total: float | None = None
    ram_used: float | None = None      # GB
    ram_total: float | None = None
    hwinfo: bool = False               # HWiNFO shared memory was readable and current
    t: float = 0.0


# ------------------------------------------------------------------ HWiNFO
def _cstr(raw: bytes) -> str:
    return raw.split(b"\0", 1)[0].decode("cp1252", "replace").strip()


def parse_hwinfo(buf: bytes, now: float | None = None) -> dict | None:
    """Values from a copy of HWiNFO's shared memory: {"cpu_temp", "gpu_temp", "gpu_hot", "gpu_mem", "cpu_power",
    "core_max", "cpu_throttle"} or None (not HWiNFO, sharing stopped, stale)."""
    if len(buf) < HWINFO_HEADER.size:
        return None
    sig, _ver, _rev, poll, s_off, s_size, s_num, r_off, r_size, r_num = HWINFO_HEADER.unpack_from(buf)
    if sig not in HWINFO_SIGS or r_size < HWINFO_READING.size:
        return None
    now = time.time() if now is None else now
    if poll and abs(now - poll) > HWINFO_STALE:
        return None
    cpu_sensors = set()
    if s_size >= HWINFO_SENSOR.size:
        for i in range(s_num):
            at = s_off + i * s_size
            if at + HWINFO_SENSOR.size > len(buf):
                break
            if _cstr(HWINFO_SENSOR.unpack_from(buf, at)[2]).lower().startswith("cpu"):
                cpu_sensors.add(i)
    temps, cpu, usage, threads, throttled, fps, other_fps, fps_rows = {}, {}, {}, [], False, {}, [], []
    for i in range(r_num):
        at = r_off + i * r_size
        if at + HWINFO_READING.size > len(buf):
            break
        kind, sensor, _rid, label, _user, unit, value, *_ = HWINFO_READING.unpack_from(buf, at)
        name = _cstr(label).lower()
        if ("fram" in name or "fps" in name) and len(fps_rows) < FPS_ROWS_KEPT:
            fps_rows.append(f"{_cstr(label)}={value:g}")
        if name in FPS_LABELS:
            if 0 < value < 1000:                          # 0 = no 3D picture (or HWiNFO's every-other-zero)
                fps.setdefault(name, value)
        elif any(w in name for w in FPS_WORDS) and not any(w in name for w in FPS_NOT):
            if 0 < value < 1000:
                other_fps.append(value)
        elif kind == TEMP:
            if "f" in _cstr(unit).lower():
                value = (value - 32) * 5 / 9              # user switched HWiNFO to Fahrenheit
            temps.setdefault(name, value)                 # first sensor with that label wins
        elif kind == USAGE and name in CORE_MAX_LABELS:
            usage.setdefault(name, value)
        elif sensor in cpu_sensors:
            if kind == POWER:
                cpu.setdefault(name, value)
            elif kind == USAGE and CORE_USAGE.match(name):
                threads.append(value)
            elif any(w in name for w in CPU_THROTTLE_WORDS) and value >= 0.5:      # Yes = 1
                throttled = True
    core_max = next((usage[k] for k in CORE_MAX_LABELS if k in usage), max(threads, default=None))
    power = next((cpu[k] for k in CPU_POWER_LABELS if k in cpu and 0 < cpu[k] < 1000), None)
    return {"cpu_temp": _pick(temps, CPU_LABELS), "gpu_temp": _pick(temps, GPU_LABELS),
            "gpu_hot": _pick(temps, HOT_LABELS), "gpu_mem": _pick(temps, MEM_LABELS),
            "cpu_power": None if power is None else float(power),
            "core_max": None if core_max is None else max(0.0, min(100.0, float(core_max))),
            "cpu_throttle": "thermal" if throttled else "",
            "fps": next((float(fps[k]) for k in FPS_LABELS if k in fps),
                        float(other_fps[0]) if other_fps else None),
            "fps_rows": tuple(fps_rows)}


def _pick(temps: dict, labels) -> float | None:
    for want in labels:
        if want in temps and 0 < temps[want] < 150:
            return float(temps[want])
    return None


_KERNEL = None


def _kernel32():
    """kernel32 with the file mapping functions declared (once, not every second)."""
    global _KERNEL
    if _KERNEL is None:
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.OpenFileMappingW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
        k.OpenFileMappingW.restype = wintypes.HANDLE
        k.MapViewOfFile.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD,
                                    ctypes.c_size_t]
        k.MapViewOfFile.restype = ctypes.c_void_p
        k.UnmapViewOfFile.argtypes = [ctypes.c_void_p]
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        k.VirtualQuery.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
        k.VirtualQuery.restype = ctypes.c_size_t
        _KERNEL = k
    return _KERNEL


def _mapped_size(k, view) -> int:
    """CR-017: the bytes mapped from ``view`` on (VirtualQuery: the region's size), 0 when unknown."""
    class MBI(ctypes.Structure):                     # MEMORY_BASIC_INFORMATION (PartitionId only in 64 bit)
        _fields_ = [("BaseAddress", ctypes.c_void_p), ("AllocationBase", ctypes.c_void_p),
                    ("AllocationProtect", ctypes.c_uint32)] + \
                   ([("PartitionId", ctypes.c_uint16)] if ctypes.sizeof(ctypes.c_void_p) == 8 else []) + \
                   [("RegionSize", ctypes.c_size_t), ("State", ctypes.c_uint32), ("Protect", ctypes.c_uint32),
                    ("Type", ctypes.c_uint32)]
    mbi = MBI()
    if not k.VirtualQuery(view, ctypes.byref(mbi), ctypes.sizeof(mbi)):
        return 0
    return int(mbi.RegionSize) - (int(view) - int(mbi.BaseAddress or 0))


def hwinfo_shares() -> bool:
    """HWiNFO shares its sensors right now (only asked whether the memory is there; True where nobody can tell)."""
    if not IS_WIN:
        return True
    k = _kernel32()
    h = k.OpenFileMappingW(0x0004, False, HWINFO_MAP)
    if h:
        k.CloseHandle(h)
    return bool(h)


def read_hwinfo() -> bytes | None:
    """Copy of HWiNFO's shared memory, or None when HWiNFO does not share its sensors right now."""
    if not IS_WIN:
        return None
    k = _kernel32()
    h = k.OpenFileMappingW(0x0004, False, HWINFO_MAP)    # FILE_MAP_READ; fails when HWiNFO does not share
    if not h:
        return None
    try:
        view = k.MapViewOfFile(h, 0x0004, 0, 0, 0)
        if not view:
            return None
        try:
            mapped = _mapped_size(k, view)
            if mapped < HWINFO_HEADER.size:
                return None
            head = ctypes.string_at(view, HWINFO_HEADER.size)
            f = HWINFO_HEADER.unpack(head)
            size = max(f[4] + f[5] * f[6], f[7] + f[8] * f[9])
            # CR-017 (code review): the size the header names is read only when the mapping really is that big –
            # a header saying more than is mapped read past the end (an access violation in our process)
            if f[0] not in HWINFO_SIGS or not HWINFO_HEADER.size <= size <= min(HWINFO_MAX, mapped):
                return None
            return ctypes.string_at(view, size)
        finally:
            k.UnmapViewOfFile(view)
    finally:
        k.CloseHandle(h)


# ------------------------------------------------------------------ NVIDIA
class Nvml:
    """NVIDIA GPU values through nvml.dll from the driver (System32 only: the program runs as admin,
    a DLL from the current folder must never be loaded)."""

    def __init__(self):
        self.lib = self.dev = self._reasons = None
        self.name = ""
        self.error = ""
        if not IS_WIN:
            self.error = "nur Windows"
            return
        from .paths import known_folder, system_exe
        # 1.33.5 (review S5): folders from Windows, never from %SystemRoot%/%ProgramFiles% – a normal program could
        # point those at its own nvml.dll, and this process runs as administrator
        program_files = known_folder("ProgramFiles")
        paths = [system_exe("nvml.dll")] + ([os.path.join(program_files, "NVIDIA Corporation", "NVSMI", "nvml.dll")]
                                            if program_files else [])
        path = next((p for p in paths if os.path.isfile(p)), None)
        if path is None:
            self.error = "nvml.dll nicht gefunden (keine NVIDIA-Karte?)"
            return
        try:
            lib = ctypes.CDLL(path)
            if lib.nvmlInit_v2() != 0:
                self.error = "nvmlInit fehlgeschlagen"
                return
            dev = ctypes.c_void_p()
            if lib.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(dev)) != 0:
                self.error = "keine NVIDIA-Karte"
                lib.nvmlShutdown()                   # CR-017: the init above is ended again
                return
            buf = ctypes.create_string_buffer(96)
            if lib.nvmlDeviceGetName(dev, buf, 96) == 0:
                self.name = buf.value.decode("utf-8", "replace")
            self.lib, self.dev = lib, dev
            # new name first; older drivers only know …ThrottleReasons
            for fn in ("nvmlDeviceGetCurrentClocksEventReasons", "nvmlDeviceGetCurrentClocksThrottleReasons"):
                try:
                    self._reasons = getattr(lib, fn)
                    break
                except AttributeError:
                    continue
        except (OSError, AttributeError) as e:
            self.error = f"{type(e).__name__}: {e}"

    def read(self, snap: Snapshot) -> None:
        if self.lib is None:
            return
        lib, dev, u = self.lib, self.dev, ctypes.c_uint()
        snap.gpu_name = self.name
        if lib.nvmlDeviceGetTemperature(dev, 0, ctypes.byref(u)) == 0:         # NVML_TEMPERATURE_GPU
            snap.gpu_temp = float(u.value)

        class Util(ctypes.Structure):
            _fields_ = [("gpu", ctypes.c_uint), ("memory", ctypes.c_uint)]

        class Mem(ctypes.Structure):
            _fields_ = [("total", ctypes.c_ulonglong), ("free", ctypes.c_ulonglong), ("used", ctypes.c_ulonglong)]
        util, mem = Util(), Mem()
        if lib.nvmlDeviceGetUtilizationRates(dev, ctypes.byref(util)) == 0:
            snap.gpu_load = float(util.gpu)
        if lib.nvmlDeviceGetMemoryInfo(dev, ctypes.byref(mem)) == 0 and mem.total:
            snap.vram_used, snap.vram_total = mem.used / 2 ** 30, mem.total / 2 ** 30
        if lib.nvmlDeviceGetPowerUsage(dev, ctypes.byref(u)) == 0:              # milliwatts
            snap.gpu_power = u.value / 1000
        bits = ctypes.c_ulonglong()
        if self._reasons is not None and self._reasons(dev, ctypes.byref(bits)) == 0:
            snap.throttle = throttle_kind(bits.value)

    def close(self):
        if self.lib is not None:
            try:
                self.lib.nvmlShutdown()
            except Exception:
                pass
            self.lib = None


def throttle_kind(bits: int) -> str:
    """NVML clock event reasons -> "thermal" | "hw" | "" (no slowdown worth a warning)."""
    if bits & THROTTLE_THERMAL:
        return "thermal"
    if bits & THROTTLE_HW:
        return "hw"
    return ""


# ------------------------------------------------------------------ other graphics cards (FSC-0074)
class _Luid(ctypes.Structure):
    _fields_ = [("low", ctypes.c_uint32), ("high", ctypes.c_int32)]


class _Adapter(ctypes.Structure):                    # D3DKMT_ADAPTERINFO
    _fields_ = [("handle", ctypes.c_uint32), ("luid", _Luid), ("sources", ctypes.c_uint32), ("moves", ctypes.c_int32)]


class _Adapters(ctypes.Structure):                   # D3DKMT_ENUMADAPTERS (MAX_ENUM_ADAPTERS = 16)
    _fields_ = [("count", ctypes.c_uint32), ("list", _Adapter * 16)]


class _Query(ctypes.Structure):                      # D3DKMT_QUERYADAPTERINFO
    _fields_ = [("handle", ctypes.c_uint32), ("type", ctypes.c_uint32), ("data", ctypes.c_void_p), ("size", ctypes.c_uint32)]


class _CardName(ctypes.Structure):                   # D3DKMT_ADAPTERREGISTRYINFO
    _fields_ = [(n, ctypes.c_wchar * 260) for n in ("name", "bios", "dac", "chip")]


class _CardMemory(ctypes.Structure):                 # D3DKMT_SEGMENTSIZEINFO
    _fields_ = [(n, ctypes.c_uint64) for n in ("own", "own_system", "shared")]


class _CardValues(ctypes.Structure):                 # D3DKMT_ADAPTER_PERFDATA
    _fields_ = [("index", ctypes.c_uint32), ("memory_hz", ctypes.c_uint64), ("memory_max", ctypes.c_uint64),
                ("memory_oc", ctypes.c_uint64), ("memory_bytes", ctypes.c_uint64), ("pcie_bytes", ctypes.c_uint64),
                ("fan", ctypes.c_uint32), ("power", ctypes.c_uint32), ("temperature", ctypes.c_uint32),
                ("state", ctypes.c_uint8)]           # power and temperature in tenths (%, °C)


class _Close(ctypes.Structure):
    _fields_ = [("handle", ctypes.c_uint32)]


CARD_MEMORY, CARD_NAME, CARD_TYPE, CARD_VALUES = 3, 8, 15, 62       # KMTQAITYPE_*
SOFTWARE_CARD = 0x4                                                 # D3DKMT_ADAPTERTYPE.SoftwareDevice


class WindowsGpu:
    """Temperature and power share of a graphics card as Windows knows them (WDDM 2.4 drivers) – for a PC without an
    NVIDIA card. Device values only. With several cards the one with the most memory of its own that has values; once
    one had some, never one below it (a card asleep for a moment would let the values jump)."""

    def __init__(self, dll=None):
        self.dll, self.error, self.name = dll, "", ""
        self.cards = None                            # [(handle, name)], the most memory first; None = not looked yet
        self.best = None
        if dll is None and IS_WIN:
            from .paths import system_exe
            try:
                self.dll = ctypes.WinDLL(system_exe("gdi32.dll"))
            except OSError as e:
                self.error = type(e).__name__

    def _ask(self, handle, kind, into) -> bool:
        q = _Query(handle, kind, ctypes.cast(ctypes.byref(into), ctypes.c_void_p), ctypes.sizeof(into))
        return self.dll.D3DKMTQueryAdapterInfo(ctypes.byref(q)) == 0

    def _look(self):
        self.close()
        found, seen = [], _Adapters()
        if self.dll.D3DKMTEnumAdapters(ctypes.byref(seen)) == 0:
            for a in seen.list[:min(seen.count, len(seen.list))]:
                kind, name, memory = ctypes.c_uint32(), _CardName(), _CardMemory()
                if not self._ask(a.handle, CARD_TYPE, kind) or kind.value & SOFTWARE_CARD:
                    self.dll.D3DKMTCloseAdapter(ctypes.byref(_Close(a.handle)))
                    continue
                self._ask(a.handle, CARD_NAME, name)
                self._ask(a.handle, CARD_MEMORY, memory)
                found.append((memory.own, a.handle, name.name.strip()))
        found.sort(key=lambda c: -c[0])
        self.cards = [(handle, name) for _own, handle, name in found]
        self.name = self.cards[0][1] if self.cards else ""

    def read(self, snap: Snapshot) -> None:
        if self.dll is None:
            return
        if self.cards is None:
            self._look()
        for i, (handle, name) in enumerate(self.cards if self.best is None else self.cards[:self.best + 1]):
            v = _CardValues()
            if not self._ask(handle, CARD_VALUES, v):
                if i == self.best:                   # the driver started anew: its handles are no good any more
                    self.close()
                    return
                continue
            temp, share = v.temperature / 10, v.power / 10
            if 0 < temp < 150:                       # 0 with "success": the driver has no values (Intel Arc 140V)
                self.best, self.name = i, name
                if snap.gpu_temp is None:
                    snap.gpu_temp = temp
                if snap.gpu_power is None and 0 < share <= 200:
                    snap.gpu_share = share
                break
        snap.gpu_name = snap.gpu_name or self.name

    def close(self):
        for handle, _name in self.cards or ():
            self.dll.D3DKMTCloseAdapter(ctypes.byref(_Close(handle)))
        self.cards = self.best = None


def card_names() -> list:
    """The names of the graphics cards, the one with the most memory of its own first; [] when Windows does not tell."""
    gpu = WindowsGpu()
    try:
        if gpu.dll is not None:
            gpu._look()
        return [name for _handle, name in gpu.cards or ()]
    finally:
        gpu.close()


# ------------------------------------------------------------------ CPU, RAM
def cpu_load(prev, now_times):
    """CPU load in % between two (idle, kernel, user) readings of GetSystemTimes (kernel includes idle)."""
    if not prev:
        return None
    idle, kernel, user = (b - a for a, b in zip(prev, now_times))
    total = kernel + user
    return max(0.0, min(100.0, 100.0 * (1 - idle / total))) if total > 0 else None


def _system_times():
    from ctypes import wintypes
    i, k, u = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
    if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u)):
        return None
    return tuple((f.dwHighDateTime << 32) | f.dwLowDateTime for f in (i, k, u))


CORE_TIMES = 8               # SystemProcessorPerformanceInformation – never another class (5 would be the process list)
MAX_CORES = 256


class _CoreTimes(ctypes.Structure):
    _fields_ = [(n, ctypes.c_int64) for n in ("idle", "kernel", "user", "dpc", "interrupt")] + [("count", ctypes.c_uint32)]


def _core_times():
    """(idle, kernel, user) of every processor so far, as _system_times for all of them; None when not told."""
    from .paths import system_exe
    global _NTDLL
    if _NTDLL is None:
        _NTDLL = ctypes.WinDLL(system_exe("ntdll.dll"))
    buf, size = (_CoreTimes * MAX_CORES)(), ctypes.c_uint32()
    if _NTDLL.NtQuerySystemInformation(CORE_TIMES, buf, ctypes.sizeof(buf), ctypes.byref(size)) != 0:
        return None
    return tuple((c.idle, c.kernel, c.user) for c in buf[:size.value // ctypes.sizeof(_CoreTimes)])


_NTDLL = None


def busiest_core(prev, now_times):
    """Load in % of the processor that did most between two readings of _core_times."""
    if not prev or not now_times or len(prev) != len(now_times):
        return None
    return max((v for v in map(cpu_load, prev, now_times) if v is not None), default=None)


def _memory():
    class MemStatus(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = MemStatus()
    m.dwLength = ctypes.sizeof(m)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        return None
    return (m.ullTotalPhys - m.ullAvailPhys) / 2 ** 30, m.ullTotalPhys / 2 ** 30


# ------------------------------------------------------------------ display
WHITE = (255, 255, 255, 255)
DIM = (150, 156, 170, 255)       # labels and separators: grey, the values stand out
GOOD, WARM, HOT = (134, 239, 172, 255), (251, 191, 36, 255), (248, 113, 113, 255)


def temp_colour(t: float, warm: float, hot: float):
    return GOOD if t <= warm else WARM if t <= hot else HOT


HUD_ROW_KEYS = ("cpu", "gpu", "spot", "vram", "ram", "fps", "core", "power")     # rows the user may switch off (1.2.8)
HUD_ROWS_OFF = ("fps", "core", "power")      # shown only when switched on (the FPS: an extra wish, HWiNFO only)
HUD_EXTRAS = {"core": "core_max", "power": "cpu_power"}      # FSC-0074: these two boxes count for every view (sysview)
FPS_LABEL = "FPS "           # its label – overlay_render.FIXED_DIGITS measures its value as three digits


# FSC-0074 (user: "Falls Angaben fehlen sollen die ausgeblendet werden damit nicht geister felder drin sind"): the fields
# of the card and what of a Snapshot fills them. A field is there while its value is – and for a while longer, so that
# a value missing for a moment moves nothing.
FIELDS = {**{k: (k,) for k in ("cpu_temp", "cpu_load", "cpu_power", "core_max", "gpu_temp", "gpu_load", "gpu_hot", "gpu_mem",
                               "fps")},
          "vram": ("vram_used", "vram_total"), "ram": ("ram_used", "ram_total")}
HOLD_VALUE_S = 5.0           # a missing value: the last one is shown this long …
HOLD_PLACE_S = 60.0          # … then its place stays empty until here (or the next round), then the field is gone


def fields_of(s: Snapshot) -> frozenset:
    """The fields ``s`` has values for."""
    return frozenset(f for f, keys in FIELDS.items() if all(getattr(s, k) is not None for k in keys))


class Places:
    """Which fields the system values have now, for every view and the charts alike (``view``)."""

    def __init__(self):
        self.seen = {}               # field -> (time of its last reading, the values of it)
        self.t, self.round, self.last = 0.0, None, (Snapshot(), frozenset())

    def view(self, snap: Snapshot, round_=None) -> tuple:
        """(``snap`` with the values missing for a moment filled in, the fields that have a place). ``round_``: what tells
        one round from another (None between rounds)."""
        new_round = round_ is not None and round_ != self.round
        self.round = round_ if round_ is not None else self.round
        if snap.t == self.t and not new_round:
            return self.last
        if snap.t < self.t:                          # the clock was set back
            self.seen = {}
        self.t = snap.t
        for f in fields_of(snap):
            self.seen[f] = (snap.t, {k: getattr(snap, k) for k in FIELDS[f]})
        keep = HOLD_VALUE_S if new_round else HOLD_PLACE_S
        self.seen = {f: v for f, v in self.seen.items() if snap.t - v[0] <= keep}
        fill = {k: v for t, values in self.seen.values() if t < snap.t and snap.t - t <= HOLD_VALUE_S
                for k, v in values.items()}
        self.last = (replace(snap, **fill) if fill else snap), frozenset(self.seen)
        return self.last


def hud_rows(s: Snapshot, shown=None, kept=()) -> list:
    """Rows for the HUD: [[(text, colour), ...], ...]; only values that were read. The GPU's power is not in the
    overlay (1.65.2, user's wish) – it is still recorded for the statistics. ``shown`` (1.2.8): {row key: bool}
    – rows switched off are left out (those in HUD_ROWS_OFF unless switched on); the throttling warnings always
    show. The FPS row (last) only when HWiNFO delivers frames per second (``s.fps``), as a whole number – the
    card keeps the width of three digits (overlay_render.FIXED_DIGITS). ``kept`` (Places): fields with a place – a row
    whose values are all missing for the moment stays with its name alone."""
    shown = shown or {}
    rows = []

    def on(key):
        return shown.get(key, key not in HUD_ROWS_OFF)

    def empty(name):
        rows.append([(name, DIM), ("", WHITE)])
    for key, name, temp, load, warm, hot in (
            ("cpu", "CPU", s.cpu_temp, s.cpu_load, CPU_WARM, CPU_HOT),
            ("gpu", "GPU", s.gpu_temp, s.gpu_load, GPU_WARM, GPU_HOT)):
        if not on(key):
            continue
        segs = []
        if temp is not None:
            segs.append((f"{temp:.0f}°C", temp_colour(temp, warm, hot)))
        if load is not None:
            segs.append((f"{load:.0f} %", WHITE))
        if segs:
            row = [(name + " ", DIM)]
            for i, seg in enumerate(segs):
                row += ([(" · ", DIM)] if i else []) + [seg]
            rows.append(row)
        elif {f"{key}_temp", f"{key}_load"} & set(kept):
            empty(name + " ")
    if on("power") and (s.cpu_power is not None or "cpu_power" in kept):      # its own row: a tile has no room for it
        rows.append([("CPU ", DIM), ("" if s.cpu_power is None else f"{s.cpu_power:.0f} W", WHITE)])
    if on("core") and (s.core_max is not None or "core_max" in kept):
        rows.append([(_("KERN MAX") + " ", DIM), ("" if s.core_max is None else f"{s.core_max:.0f} %", WHITE)])
    spots = [(name, t) for name, t, field in (("HOTSPOT", s.gpu_hot, "gpu_hot"), ("MEM", s.gpu_mem, "gpu_mem"))
             if t is not None or field in kept]
    if spots and on("spot"):                                   # hot spot / memory junction: only with HWiNFO
        row = []
        for i, (name, t) in enumerate(spots):
            row += ([(" · ", DIM)] if i else []) + [(name + " ", DIM),
                                                   ("", WHITE) if t is None else
                                                   (f"{t:.0f}°C", temp_colour(t, SPOT_WARM, SPOT_HOT))]
        rows.append(row)
    if s.cpu_throttle:
        rows.append([(_("CPU DROSSELT (TEMP.)"), HOT)])
    if s.throttle:
        rows.append([(_("GPU DROSSELT (TEMP.)") if s.throttle == "thermal" else
                      _("GPU DROSSELT (HW)"), HOT)])
    for key, name, used, total in (("vram", "VRAM", s.vram_used, s.vram_total),
                                   ("ram", "RAM", s.ram_used, s.ram_total)):
        if used is not None and total and on(key):
            rows.append([(name + " ", DIM), (f"{used:.1f} / {total:.0f} GB", WHITE)])
        elif key in kept and on(key):
            empty(name + " ")
    if on("fps") and (s.fps is not None or "fps" in kept):
        rows.append([(FPS_LABEL, DIM), ("" if s.fps is None else f"{max(0.0, s.fps):.0f}", WHITE)])
    return rows


# ------------------------------------------------------------------ per round (tab Statistik)
SYS_KEYS = ("cpu_temp", "gpu_temp", "cpu_load", "gpu_load", "gpu_power", "vram_used", "ram_used", "gpu_hot",
            "gpu_mem", "cpu_power", "core_max", "fps")
MIN_SAMPLES = 10             # fewer readings in a round (HUD switched on late, HWiNFO started late): not stored


class SysRecorder:
    """Collects the readings of one round (one per snapshot) -> average and maximum per value."""

    def __init__(self):
        self.values = {k: [] for k in SYS_KEYS}
        self.throttled = 0                           # readings (≈ seconds) with a thermal / hardware slowdown
        self.cpu_throttled = 0                       # the same for the CPU (HWiNFO)
        self.readings = 0
        self.hw_readings = 0                         # readings with HWiNFO: only then is "CPU not throttled" known
        self._last_t = None

    def add(self, snap: Snapshot) -> None:
        if not snap.t or snap.t == self._last_t:
            return                                   # same reading as last time (the UI ticks faster)
        self._last_t = snap.t
        self.readings += 1
        self.throttled += bool(snap.throttle)
        if snap.hwinfo:
            self.hw_readings += 1
            self.cpu_throttled += bool(snap.cpu_throttle)
        for k in SYS_KEYS:
            v = getattr(snap, k)
            if v is not None:
                self.values[k].append(float(v))

    def summary(self) -> dict | None:
        """{"gpu_temp": average, "gpu_temp_max": maximum, …} for values with enough readings, else None."""
        out = {}
        for k, vs in self.values.items():
            if len(vs) >= MIN_SAMPLES:
                out[k] = round(sum(vs) / len(vs), 1)
                out[k + "_max"] = round(max(vs), 1)
        if out and self.readings >= MIN_SAMPLES:
            out["throttle_s"] = float(self.throttled * POLL_EVERY)
        fps = sorted(self.values["fps"])
        if len(fps) >= MIN_SAMPLES:
            out["fps_low"] = round(fps[int(len(fps) * FPS_LOW_SHARE)], 1)    # the slowest 1 % of the seconds
        if out and self.hw_readings >= MIN_SAMPLES:
            out["cpu_throttle_s"] = float(self.cpu_throttled * POLL_EVERY)
        return out or None


# ------------------------------------------------------------------ monitor thread
class SysMonitor:
    """Reads the values once a second in its own thread while ``active`` (set by the app: HUD on and DBD
    running). ``snapshot`` is replaced as a whole – safe to read from the UI thread."""

    def __init__(self):
        self.active = False
        self.snapshot = Snapshot()
        self.nvml_error = ""
        self.hwinfo_seen = False
        self.fps_rows = None               # 1.8.59: HWiNFO's frame readings as last read (None = HWiNFO not read)
        self.windows_error = ""            # FSC-0074: what the values of Windows (busiest core, other cards) said
        self._nvml = self._card = self._times = self._cores = None
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        if self._thread is None and IS_WIN:
            self._thread = threading.Thread(target=self._run, daemon=True, name="sysinfo")
            self._thread.start()

    def stop(self):
        self._stop.set()

    def _run(self):
        while not self._stop.wait(POLL_EVERY):
            if not self.active:
                self._times = self._cores = None
                continue
            if self._times is None and self._begin():       # a load needs two readings: none without it (a field more a
                continue                                     # second later would let the card grow)
            self.snapshot = self._reading(time.time())
        for source in (self._nvml, self._card):
            if source is not None:
                source.close()

    def _begin(self) -> bool:
        try:
            self._times, self._cores = _system_times(), _core_times()
        except Exception as e:
            self.windows_error = self.windows_error or f"{type(e).__name__}: {e}"
        return self._times is not None

    def _reading(self, now: float) -> Snapshot:
        """One reading of every source: the NVIDIA driver, HWiNFO, and what is missing then from Windows (FSC-0074)."""
        snap = Snapshot(t=now)
        try:
            times = _system_times()
            snap.cpu_load = cpu_load(self._times, times) if times else None
            self._times = times
            ram = _memory()
            if ram:
                snap.ram_used, snap.ram_total = ram
            if self._nvml is None:
                self._nvml = Nvml()
                self.nvml_error = self._nvml.error
            self._nvml.read(snap)
            hw = parse_hwinfo(read_hwinfo() or b"")
            if hw:
                snap.hwinfo = self.hwinfo_seen = True
                snap.cpu_temp = hw["cpu_temp"]
                snap.gpu_hot, snap.gpu_mem = hw["gpu_hot"], hw["gpu_mem"]
                snap.cpu_power, snap.core_max = hw["cpu_power"], hw["core_max"]
                snap.cpu_throttle = hw["cpu_throttle"]
                snap.fps = hw["fps"]
                self.fps_rows = hw["fps_rows"]
                if snap.gpu_temp is None:
                    snap.gpu_temp = hw["gpu_temp"]           # AMD/Intel: GPU temperature from HWiNFO
        except Exception as e:                               # never kill the thread over one reading
            self.nvml_error = self.nvml_error or f"{type(e).__name__}: {e}"
        for source in (self._read_core, self._read_card):
            try:
                source(snap)
            except Exception as e:
                self.windows_error = self.windows_error or f"{type(e).__name__}: {e}"
        return snap

    def _read_core(self, snap: Snapshot) -> None:
        cores = _core_times()
        if snap.core_max is None:
            snap.core_max = busiest_core(self._cores, cores)
        self._cores = cores

    def _read_card(self, snap: Snapshot) -> None:
        if self._nvml is not None and self._nvml.lib is not None:
            return                                               # NVIDIA: its driver tells more
        if self._card is None:
            self._card = WindowsGpu()
            self.windows_error = self.windows_error or self._card.error
        self._card.read(snap)

    def diag_line(self) -> str:
        s = self.snapshot
        return (f"Systemwerte: aktiv={self.active} GPU={s.gpu_name or '—'} nvml={self.nvml_error or 'ok'} "
                f"Windows={self.windows_error or 'ok'} "
                f"HWiNFO={'ja' if s.hwinfo else ('früher ja' if self.hwinfo_seen else 'nein')} "
                f"CPU={s.cpu_temp}°C/{s.cpu_load}% GPU={s.gpu_temp}°C/{s.gpu_load}% GPU-Leistung={s.gpu_share}% "
                f"Hotspot={s.gpu_hot} Mem={s.gpu_mem} drosselt={s.throttle or 'nein'} "
                f"CPU-Leistung={s.cpu_power}W Kern max={s.core_max}% CPU drosselt={s.cpu_throttle or 'nein'} "
                f"FPS={s.fps} FPS-Zeilen von HWiNFO="
                + ("–" if self.fps_rows is None else ", ".join(self.fps_rows) or "keine"))
