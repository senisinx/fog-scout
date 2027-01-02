"""Fog Scout's own recording: a process of its own that records one window and its sound tracks (FSC-0099).

``ownrec`` starts Fog Scout itself in this role (``--own-recording``, __main__) and tells it by its standard input what to do,
one JSON object per line: first what to record, then ``{"do": "start"}``, ``"pause"``, ``"resume"`` and ``"stop"`` – a "stop"
without a "start" before it ends it with nothing recorded. ``{"do": "mute", "track": …}`` counts at any time and at once: nothing is
listened to for that track any more, it is silent to its end. ``{"do": "microphone", "id": …}`` likewise: another microphone
from now on, "" = the one Windows has as its default, also when that changes. The answers go to the standard output the same way (``say``):

    step        a step of the preparation begins ("name") – the last one named is where it hangs when it hangs
    ready       the encoder is there, "start" begins at once: "width", "height", "fps", "encoder" (its name)
    running     at the first picture, then once a second and at every pause: "seconds", "pictures", "missing" (sixtieths of a second
                without a picture), "bytes", "paused"
    sound       a track hears something or not: "track", "on", "code" (what Windows said, TWO_DISCORDS or MUTED)
    error       "kind" (Trouble) and what Windows said
    finished    the files are closed: "why" it ended, "whole" (nothing went wrong) and the numbers

It ends at "stop" and by itself when Fog Scout is gone (the standard input closes), when the window is closed or gets another
size, or when something fails. The picture and every track are files of their own, readable up to the end however the process
ends; ownrec.join makes them one.

Windows' own ways only: the picture comes from Windows Graphics Capture (the window as the compositor has it), H.264 from the
graphics driver's encoder through Media Foundation, the sound from WASAPI. Nothing is asked of the game: no process is opened,
no hook. Two process ids are asked for, and only to tell Windows whose sound is meant: Discord's (``discord_pid``) and, when the
user wants the game's sound alone (FSC-0141), that of the window being recorded (``game_pid``). Standard library only – no Qt, numpy, OpenCV or onnxruntime."""
from __future__ import annotations

import ctypes
import json
import math
import os
import queue
import re
import shutil
import sys
import threading
import time
from ctypes import byref, c_int16, c_int32, c_int64, c_ubyte, c_uint32, c_uint64, c_void_p, c_wchar_p

from . import wincom as com

FPS = 60
KEYFRAME = 60                           # pictures from one key frame to the next
PICTURE_GAP_MS = 8                      # Windows hands out pictures at least this far apart (a game may run at 300 a second)
FIRST_PICTURE_S = 5.0                   # no picture for so long after the start: this window cannot be recorded
SOUND_RATE = 48000                      # samples a second; two channels of 16 bits = SAMPLE bytes
SAMPLE = 4
SOUND_BLOCK = SOUND_RATE // 10          # written at once
SOUND_SLACK = SOUND_RATE // 100         # a packet this far off its place is moved: before it silence, or its start is cut
SOUND_LATE_S = 0.5                      # nothing heard for so long: silence is written (a source is silent by not delivering)
RETRY_S = 1.0                           # a source that could not be opened, or went away, is tried again after this, then after …
RETRY_MOST_S = 16.0                     # … twice as long each time, at most this – until one has lasted this long
DISCORD_S = 0.25                        # how often Discord's window is looked for
MIN_FREE = 1024 ** 3                    # the drive this full: the files are closed while they still can be
SIZE_S = 1.0                            # another size for so long is one: a window that comes back is tiny for a picture
STUCK_S = 10.0                          # a sound track that has not moved for so long is told; without Fog Scout: time to end

TRACKS = ("pc", "dbd", "other", "discord", "mic")    # all but Discord, the game alone, all but both (only beside the game's), Discord, the microphone
PICTURE = "picture"
TWO_DISCORDS = "two discords"           # Windows can leave one program out, not two: the PC's track is silent meanwhile
MUTED = "switched off"                  # the user does not want this track any more: silent on purpose


def chosen(order: dict) -> tuple:
    """The sound tracks that ``order`` asks for: none at all is one that is only a picture. The PC's unless it is switched off –
    or the game's alone is wanted: that is in the PC's too, and Windows can leave only one program out (Discord)."""
    wanted = [t for t in TRACKS if order.get(t, t == "pc")]
    return tuple(t for t in wanted if t not in ("pc", "other") or ("dbd" in wanted) is (t == "other"))


def megabits(width: int, height: int) -> int:
    """Megabits a second for a picture of this size: 20 for 1920×1080, 40 for 3440×1440."""
    return round(6 + width * height / 145_000)


def part_path(base: str, name: str) -> str:
    """The file of the picture or of a track – not named as a video: one of them alone is no recording."""
    return f"{base}.{name}.part"


class Trouble(Exception):
    """Why there is no recording, or why it ended: "windows" (a part of Windows is missing), "card" (graphics card), "folder"
    (not there), "encoder" (none on the card for this size), "window" (cannot be recorded), "full" (drive), "recording"
    (anything else on the way), "internal"."""

    def __init__(self, kind: str, detail: str = ""):
        super().__init__(kind)
        self.kind, self.detail = kind, detail


FULL_CODES = (0x80070070, 0x80070027)              # ERROR_DISK_FULL, ERROR_HANDLE_DISK_FULL
FOLDER_CODES = (0x80070002, 0x80070003, 0x80070015)      # file/path not found, the drive is not ready


def trouble_of(step: str, error: com.ComError) -> Trouble:
    """What a failed call means: the step it belongs to, unless its code says more."""
    kind = ("full" if error.code in FULL_CODES else "folder" if error.code in FOLDER_CODES
            else "card" if error.code >> 16 == 0x887a else step)
    return Trouble(kind, str(error))


# ------------------------------------------------------------------ talking to Fog Scout
_out: queue.SimpleQueue = queue.SimpleQueue()


def say(state: str, **more):
    _out.put(json.dumps({"state": state, **more}) + "\n")


def _write_out():
    """The one that writes: while Fog Scout does not read (busy, frozen) only this thread waits, never the recording."""
    while True:
        line = _out.get()
        try:
            os.write(1, line.encode())
        except OSError:
            pass                                    # Fog Scout is gone: the standard input says so
        if '"finished"' in line:
            return


class Orders(threading.Thread):
    """The lines of the standard input; None once it is closed. Then Fog Scout is gone and nobody is left to end a recording that
    hangs: this process gets STUCK_S to close its files and is over then, whatever its other threads are waiting for."""

    def __init__(self):
        super().__init__(daemon=True)
        self._lines: queue.SimpleQueue = queue.SimpleQueue()
        self.muted: set = set()                     # never waits in the line behind the others: it counts at once
        self.microphone = ""                        # … nor does this (Track.wanted)

    def run(self):
        try:
            with open(0, "rb", closefd=False) as fh:
                for line in fh:
                    said = json.loads(line)
                    if said.get("do") == "mute":
                        self.muted.add(said.get("track"))
                    elif said.get("do") == "microphone":
                        self.microphone = str(said.get("id") or "")
                    else:
                        self.microphone = str(said.get("mic_id") or "") if "base" in said else self.microphone
                        self._lines.put(said)
        finally:
            self._lines.put(None)
            time.sleep(STUCK_S)
            os._exit(1)

    def wait(self):
        return self._lines.get()

    def now(self) -> str:
        """"" as long as there is nothing new, "pause", "resume", else why the recording ends."""
        try:
            line = self._lines.get_nowait()
        except queue.Empty:
            return ""
        return "parent" if not line else line["do"] if line.get("do") in ("pause", "resume") else "stop"


# ------------------------------------------------------------------ when what belongs (pure)
class Slots:
    """Which sixtieth of a second a picture is for: the file has one place for each. A picture a little early takes the next
    place when its own is taken – a game at exactly 60 pictures a second comes now a bit before, now a bit after the line."""
    EARLY = 0.15                                    # so far behind the taken place it still counts for the next one
    BORROW = 0.1                                    # and once even so far before it

    def __init__(self, begin: float):
        self.begin, self.last, self.used, self.missing = begin, -1, 0, 0
        self._borrowed = False

    def place(self, at: float) -> int | None:
        """The place for the picture taken at ``at``; None: it is not needed. Nothing is counted before ``take``."""
        exact = (at - self.begin) * FPS
        place = int(exact + 0.5) if exact >= 0 else -1
        if place <= self.last and exact > self.last + self.EARLY:
            place = self.last + 1
        if place == self.last and not self._borrowed and exact > self.last - self.BORROW:
            self._borrowed = True                   # one ahead, once: the next one must be on time again
            return self.last + 1
        if place > self.last:
            self._borrowed = False
            return place
        return None

    def take(self, place: int):
        self.missing += place - self.last - 1
        self.last, self.used = place, self.used + 1


def fit_sound(written: int, at: int, count: int) -> tuple:
    """A packet of ``count`` samples that belongs at sample ``at``, with ``written`` samples in the file: (silence before it,
    samples to leave out at its start). A small difference is the clocks' and stays."""
    skip = min(count, max(0, -at))                  # from before the first picture
    gap = at + skip - written
    if gap > SOUND_SLACK and skip < count:
        return gap, skip
    if gap < -SOUND_SLACK:
        return 0, min(count, skip - gap)
    return 0, skip


# ------------------------------------------------------------------ Windows, small things
_wait = com.function("kernel32", "WaitForSingleObject", c_void_p, c_uint32, restype=c_uint32)
_make_event = com.function("kernel32", "CreateEventW", c_void_p, c_int32, c_int32, c_wchar_p, restype=c_void_p)
_set_event = com.function("kernel32", "SetEvent", c_void_p, restype=c_uint32)
_close_handle = com.function("kernel32", "CloseHandle", c_void_p, restype=c_uint32)
_this_thread = com.function("kernel32", "GetCurrentThread", restype=c_void_p)
_thread_priority = com.function("kernel32", "GetThreadPriority", c_void_p, restype=c_uint32)
_set_thread_priority = com.function("kernel32", "SetThreadPriority", c_void_p, c_int32, restype=c_uint32)
_set_priority_class = com.function("kernel32", "SetPriorityClass", c_void_p, c_uint32, restype=c_uint32)
_next_thread = com.function("ntdll", "NtGetNextThread", c_void_p, c_void_p, c_uint32, c_uint32, c_uint32, c_void_p, restype=c_uint32)
_card_priority = com.function("gdi32", "D3DKMTSetProcessSchedulingPriorityClass", c_void_p, c_int32, restype=c_uint32)
_ro_initialize = com.function("combase", "RoInitialize", c_int32)
_ro_uninitialize = com.function("combase", "RoUninitialize", restype=None)
_is_window = com.function("user32", "IsWindow", c_void_p, restype=c_uint32)
_next_window = com.function("user32", "FindWindowExW", c_void_p, c_void_p, c_wchar_p, c_wchar_p, restype=c_void_p)
_window_text = com.function("user32", "GetWindowTextW", c_void_p, c_wchar_p, c_int32, restype=c_uint32)
_window_process = com.function("user32", "GetWindowThreadProcessId", c_void_p, c_void_p, restype=c_uint32)

THIS_PROCESS = -1                       # GetCurrentProcess(): always the caller itself, never another process
ABOVE_NORMAL_PRIORITY_CLASS = 0x8000
CARD_PRIORITY_HIGH = 4
THREAD_PRIORITY_NORMAL, THREAD_PRIORITY_HIGHEST = 0, 2
THREAD_ACCESS = 0x20 | 0x800            # THREAD_SET_INFORMATION | THREAD_QUERY_LIMITED_INFORMATION
MULTITHREADED = 1


def begin_thread():
    """Every thread that calls Windows' picture and sound: COM, and ahead of the program's other threads."""
    _ro_initialize(MULTITHREADED)
    _set_thread_priority(_this_thread(), THREAD_PRIORITY_HIGHEST)


DISCORD_CLASSES = ("Zed::Window", "Chrome_WidgetWin_1")   # Discord's window since December 2026, and before
DISCORD_TITLE = re.compile(r"(^|.* - )Discord( PTB| Canary)?")


def discord_pid() -> list:
    """The process behind Discord's window (open, minimised or in the notification area) – of every Discord there is: it and its
    test versions run side by side. Windows needs it to keep Discord's sound apart. Asked only for a window that is Discord's
    by its class and title; the process itself is not opened."""
    text, found = ctypes.create_unicode_buffer(512), []
    for cls in DISCORD_CLASSES:
        window = None
        while window := _next_window(None, window, cls, None):
            _window_text(window, text, len(text))
            if DISCORD_TITLE.fullmatch(text.value):
                pid = c_uint32()
                _window_process(window, byref(pid))
                if pid.value and pid.value not in found:
                    found.append(pid.value)
    return found


GAME_CLASS, GAME_TITLE = "UnrealWindow", "deadbydaylight"      # the whole title but for its spaces (capture.is_game_window takes more)


def game_pid(window: int) -> int:
    """FSC-0141, allowed by the user for the sound alone: the process behind ``window``, the one that is being recorded – 0 unless it is
    Dead by Daylight's by its class and title. Windows needs it to keep the game's sound apart. Only while it is recorded and only for the
    track "dbd" (Recording._look_who); told to nobody, written nowhere, and the process itself is not opened."""
    found = None
    while (found := _next_window(None, found, GAME_CLASS, None)) and found != window:
        pass
    if not found:
        return 0
    text, pid = ctypes.create_unicode_buffer(512), c_uint32()
    _window_text(found, text, len(text))
    if GAME_TITLE == "".join(text.value.lower().split()):
        _window_process(found, byref(pid))
    return pid.value


def lift_driver_threads(starting: threading.Event):
    """While an encoder is being set up (``starting``): threads of this very process with a priority below normal get the
    normal one. NVIDIA's driver makes its helpers with the lowest and waits for them – with the processor busy that took up to
    49 s. NtGetNextThread names the threads of the process it is given, here always our own; without it nothing is lifted."""
    try:
        begin_thread()
        while True:
            starting.wait()
            thread, following = None, c_void_p()
            while _next_thread(THIS_PROCESS, thread, THREAD_ACCESS, 0, 0, byref(following)) == 0:
                if thread:
                    _close_handle(thread)
                thread = following.value
                if c_int32(_thread_priority(thread)).value < THREAD_PRIORITY_NORMAL:
                    _set_thread_priority(thread, THREAD_PRIORITY_NORMAL)
            if thread:
                _close_handle(thread)
            time.sleep(0.01)
    except (AttributeError, OSError, com.ComError):
        pass


# ------------------------------------------------------------------ the picture
class Size(ctypes.Structure):
    _fields_ = [("width", c_int32), ("height", c_int32)]


class VideoStream(ctypes.Structure):                                  # D3D11_VIDEO_PROCESSOR_STREAM
    _fields_ = [("enable", c_int32), ("numbers", c_uint32 * 4), ("past", c_void_p), ("input", c_void_p),
                ("future", c_void_p), ("right_eye", c_void_p * 3)]


_create_device = com.function("d3d11", "D3D11CreateDevice", c_void_p, c_uint32, c_void_p, c_uint32, c_void_p, c_uint32, c_uint32,
                              c_void_p, c_void_p, c_void_p)
_winrt_device = com.function("d3d11", "CreateDirect3D11DeviceFromDXGIDevice", c_void_p, c_void_p)
_protect = com.method("ID3D11Multithread", "SetMultithreadProtected", c_int32)
_card_thread_priority = com.method("IDXGIDevice", "SetGPUThreadPriority", c_int32)
_flush = com.method("ID3D11DeviceContext", "Flush")
_create_enumerator = com.method("ID3D11VideoDevice", "CreateVideoProcessorEnumerator", c_void_p, c_void_p)
_create_processor = com.method("ID3D11VideoDevice", "CreateVideoProcessor", c_void_p, c_uint32, c_void_p)
_input_view = com.method("ID3D11VideoDevice", "CreateVideoProcessorInputView", c_void_p, c_void_p, c_void_p, c_void_p)
_output_view = com.method("ID3D11VideoDevice", "CreateVideoProcessorOutputView", c_void_p, c_void_p, c_void_p, c_void_p)
_input_colours = com.method("ID3D11VideoContext", "VideoProcessorSetStreamColorSpace", c_void_p, c_uint32, c_void_p)
_output_colours = com.method("ID3D11VideoContext", "VideoProcessorSetOutputColorSpace", c_void_p, c_void_p)
_convert = com.method("ID3D11VideoContext", "VideoProcessorBlt", c_void_p, c_void_p, c_uint32, c_uint32, c_void_p)

_mf_startup = com.function("mfplat", "MFStartup", c_uint32, c_uint32)
_create_manager = com.function("mfplat", "MFCreateDXGIDeviceManager", c_void_p, c_void_p)
_reset_device = com.method("IMFDXGIDeviceManager", "ResetDevice", c_void_p, c_uint32)
_create_writer = com.function("mfreadwrite", "MFCreateSinkWriterFromURL", c_wchar_p, c_void_p, c_void_p, c_void_p)
_add_stream = com.method("IMFSinkWriter", "AddStream", c_void_p, c_void_p)
_set_input = com.method("IMFSinkWriter", "SetInputMediaType", c_uint32, c_void_p, c_void_p)
_begin_writing = com.method("IMFSinkWriter", "BeginWriting")
_write_sample = com.method("IMFSinkWriter", "WriteSample", c_uint32, c_void_p)
_finalize = com.method("IMFSinkWriter", "Finalize")
_transform_of = com.method("IMFSinkWriterEx", "GetTransformForStream", c_uint32, c_uint32, c_void_p, c_void_p)
_transform_attributes = com.method("IMFTransform", "GetAttributes", c_void_p)
_text_of = com.method("IMFAttributes", "GetString", c_void_p, c_wchar_p, c_uint32, c_void_p)
_create_allocator = com.function("mfplat", "MFCreateVideoSampleAllocatorEx", c_void_p, c_void_p)
_allocator_manager = com.method("IMFVideoSampleAllocatorEx", "SetDirectXManager", c_void_p)
_allocator_begin = com.method("IMFVideoSampleAllocatorEx", "InitializeSampleAllocatorEx", c_uint32, c_uint32, c_void_p, c_void_p)
_allocate = com.method("IMFVideoSampleAllocatorEx", "AllocateSample", c_void_p)
_sample_buffer = com.method("IMFSample", "GetBufferByIndex", c_uint32, c_void_p)
_sample_time = com.method("IMFSample", "SetSampleTime", c_int64)
_sample_length = com.method("IMFSample", "SetSampleDuration", c_int64)
_add_buffer = com.method("IMFSample", "AddBuffer", c_void_p)
_buffer_length = com.method("IMFMediaBuffer", "SetCurrentLength", c_uint32)
_buffer_texture = com.method("IMFDXGIBuffer", "GetResource", c_void_p, c_void_p)
_buffer_layer = com.method("IMFDXGIBuffer", "GetSubresourceIndex", c_void_p)
_picture_bytes = com.method("IMF2DBuffer", "GetContiguousLength", c_void_p)

MF_VERSION = 0x20070
TICKS = 10_000_000                      # Windows' unit of time in one second
HARDWARE = 1                            # D3D_DRIVER_TYPE_HARDWARE
DEVICE_FLAGS = 0x20 | 0x800             # BGRA support, video support
D3D11_SDK_VERSION = 7
NO_ROOM = 0xc00d4a3e                    # MF_E_SAMPLEALLOCATOR_EMPTY: the encoder still has every picture
ROOM = (8, 24)                          # pictures it may have at once: at the start, at most
BIND_FLAGS = 0x20 | 0x8 | 0x400         # render target, shader resource, video encoder
RGB_FULL, YUV_BT709_LIMITED = 0, 1 << 2 | 1 << 4      # D3D11_VIDEO_PROCESSOR_COLOR_SPACE


def file_writer(path: str, **settings) -> c_void_p:
    return com.new(_create_writer, path, None, com.attributes(**settings))


class Card:
    """The graphics card as the capture and the encoder share it."""

    def __init__(self):
        self.device, self.context = c_void_p(), c_void_p()
        _create_device(None, HARDWARE, None, DEVICE_FLAGS, None, 0, D3D11_SDK_VERSION, byref(self.device), None, byref(self.context))
        _protect.ask(com.query(self.context, "ID3D11Multithread"), 1)
        self.dxgi = com.query(self.device, "IDXGIDevice")
        _card_thread_priority.ask(self.dxgi, 7)                       # ahead of the game: a picture costs little …
        _card_priority(THIS_PROCESS, CARD_PRIORITY_HIGH)              # … and must not wait behind a full card


class Encoder:
    """A picture of the window becomes the next one of the file, without ever leaving the card."""

    def __init__(self, card: Card, path: str, width: int, height: int):
        self._context, self._video = card.context, com.query(card.device, "ID3D11VideoDevice")
        self._convert_with = com.query(card.context, "ID3D11VideoContext")
        token = c_uint32()
        manager = com.new(_create_manager, byref(token))
        _reset_device(manager, card.device, token)
        step("folder")
        self._writer = file_writer(path, MF_READWRITE_ENABLE_HARDWARE_TRANSFORMS=1, MF_LOW_LATENCY=1, MF_SINK_WRITER_D3D_MANAGER=manager,
                                   MF_TRANSCODE_CONTAINERTYPE="MFTranscodeContainerType_FMPEG4")      # readable up to a crash
        step("encoder")
        form = dict(MF_MT_MAJOR_TYPE="MFMediaType_Video", MF_MT_FRAME_SIZE=(width, height), MF_MT_FRAME_RATE=(FPS, 1),
                    MF_MT_PIXEL_ASPECT_RATIO=(1, 1), MF_MT_INTERLACE_MODE=2, MF_MT_YUV_MATRIX=1, MF_MT_VIDEO_NOMINAL_RANGE=2)
        self._stream = c_uint32()
        _add_stream(self._writer, com.media_type(MF_MT_SUBTYPE="MFVideoFormat_H264", MF_MT_AVG_BITRATE=megabits(width, height) * 1_000_000,
                                                 MF_MT_MPEG2_PROFILE=100, MF_MT_MAX_KEYFRAME_SPACING=KEYFRAME, **form), byref(self._stream))
        raw = com.media_type(MF_MT_SUBTYPE="MFVideoFormat_NV12", **form)
        _set_input(self._writer, self._stream, raw, com.attributes(MF_LOW_LATENCY=1, AVEncMPVDefaultBPictureCount=0, AVEncMPVGOPSize=KEYFRAME))
        if not self._on_the_card():
            raise Trouble("encoder", "none on the card")              # Windows' own one is far too slow for this
        _begin_writing(self._writer)
        self._allocator = com.new(_create_allocator, byref(com.iid("IMFVideoSampleAllocatorEx")))
        _allocator_manager(self._allocator, manager)
        _allocator_begin(self._allocator, *ROOM, com.attributes(MF_SA_BUFFERS_PER_SAMPLE=1, MF_SA_D3D11_USAGE=0, MF_SA_D3D11_BINDFLAGS=BIND_FLAGS), raw)
        shape = (c_uint32 * 10)(0, FPS, 1, width, height, FPS, 1, width, height, 1)      # progressive, same size, fastest
        self._enumerator = com.new(_create_enumerator, self._video, shape)
        self._processor = com.new(_create_processor, self._video, self._enumerator, 0)
        _input_colours.ask(self._convert_with, self._processor, 0, byref(c_uint32(RGB_FULL)))
        _output_colours.ask(self._convert_with, self._processor, byref(c_uint32(YUV_BT709_LIMITED)))
        self._bytes = 0
        self._held, self._place = None, 0          # the newest picture: written when the next one says how long it lasted

    def _on_the_card(self) -> bool:
        """Whether the encoder is the graphics driver's; ``name``: what that calls it."""
        writer = com.query(self._writer, "IMFSinkWriterEx")
        for i in range(10):
            kind, transform, found = com.GUID(), c_void_p(), c_void_p()
            if _transform_of.ask(writer, self._stream, i, byref(kind), byref(transform)) < 0:
                break
            if kind == com.mf("MFT_CATEGORY_VIDEO_ENCODER") and _transform_attributes.ask(transform, byref(found)) >= 0:
                text = ctypes.create_unicode_buffer(4096)
                there = _text_of.ask(found, byref(com.mf("MFT_ENUM_HARDWARE_URL")), text, len(text), None) >= 0
                self.name = text.value if _text_of.ask(found, byref(com.mf("MFT_FRIENDLY_NAME")), text, len(text), None) >= 0 else ""
                return there
        return False

    def write(self, texture: c_void_p, place: int) -> bool:
        """False: the encoder is behind, this picture is left out."""
        sample = c_void_p()
        code = _allocate.ask(self._allocator, byref(sample))
        if code & 0xffffffff == NO_ROOM:
            return False
        if code < 0:
            raise com.ComError("AllocateSample", code)
        used = []

        def keep(pointer):
            used.append(pointer)
            return pointer
        try:
            buffer = keep(com.new(_sample_buffer, sample, 0))
            on_card = keep(com.query(buffer, "IMFDXGIBuffer"))
            target = keep(com.new(_buffer_texture, on_card, byref(com.iid("ID3D11Texture2D"))))
            layer = c_uint32()
            _buffer_layer(on_card, byref(layer))
            shape = (c_uint32 * 4)(2, 0, layer.value, 1) if layer.value else (c_uint32 * 4)(1, 0, 0, 0)   # one of an array, or alone
            into = keep(com.new(_output_view, self._video, target, self._enumerator, shape))
            taken = keep(com.new(_input_view, self._video, texture, self._enumerator, (c_uint32 * 4)(0, 1, 0, 0)))
            _convert(self._convert_with, self._processor, into, 0, 1, byref(VideoStream(enable=1, input=taken.value)))
            _flush.ask(self._context)
            if not self._bytes:
                length = c_uint32()
                _picture_bytes(keep(com.query(buffer, "IMF2DBuffer")), byref(length))
                self._bytes = length.value
            _buffer_length(buffer, self._bytes)
        except com.ComError:
            used.insert(0, sample)
            raise
        finally:
            com.release(*reversed(used))
        self._pass_on(place)
        self._held, self._place = sample, place
        return True

    def _pass_on(self, until: int):
        """The held picture goes to the encoder. The file knows only how long each one lasts, not when it is: a gap that is no
        part of the picture before it would let everything after it run ahead of the sound."""
        held, self._held = self._held, None
        if held:
            try:
                _sample_time(held, self._place * TICKS // FPS)
                _sample_length(held, max(1, until - self._place) * TICKS // FPS)
                _write_sample(self._writer, self._stream, held)
            finally:
                com.release(held)

    def close(self, until: int = 0):
        """``until``: the place where the recording ends."""
        try:
            self._pass_on(until)
        finally:
            _finalize(self._writer)


_create_string = com.function("combase", "WindowsCreateString", c_wchar_p, c_uint32, c_void_p)
_factory_of = com.function("combase", "RoGetActivationFactory", c_void_p, c_void_p, c_void_p)
_item_for_window = com.method("IGraphicsCaptureItemInterop", "CreateForWindow", c_void_p, c_void_p, c_void_p)
_item_size = com.method("IGraphicsCaptureItem", "get_Size", c_void_p)
_create_pool = com.method("IDirect3D11CaptureFramePoolStatics2", "CreateFreeThreaded", c_void_p, c_int32, c_int32, Size, c_void_p)
_create_session = com.method("IDirect3D11CaptureFramePool", "CreateCaptureSession", c_void_p, c_void_p)
_on_frame = com.method("IDirect3D11CaptureFramePool", "add_FrameArrived", c_void_p, c_void_p)
_next_frame = com.method("IDirect3D11CaptureFramePool", "TryGetNextFrame", c_void_p)
_show_cursor = com.method("IGraphicsCaptureSession2", "put_IsCursorCaptureEnabled", c_ubyte)
_show_border = com.method("IGraphicsCaptureSession3", "put_IsBorderRequired", c_ubyte)
_least_gap = com.method("IGraphicsCaptureSession5", "put_MinUpdateInterval", c_int64)
_start_capture = com.method("IGraphicsCaptureSession", "StartCapture")
_frame_surface = com.method("IDirect3D11CaptureFrame", "get_Surface", c_void_p)
_frame_time = com.method("IDirect3D11CaptureFrame", "get_SystemRelativeTime", c_void_p)
_frame_size = com.method("IDirect3D11CaptureFrame", "get_ContentSize", c_void_p)
_surface_texture = com.method("IDirect3DDxgiInterfaceAccess", "GetInterface", c_void_p, c_void_p)
_close = com.method("IClosable", "Close")

BGRA8, POOL = 87, 3                     # DXGI_FORMAT_B8G8R8A8_UNORM; pictures Windows holds for us


def winrt_factory(name: str, interface: str) -> c_void_p:
    return com.new(_factory_of, com.new(_create_string, name, len(name)), byref(com.iid(interface)))


def close(thing: c_void_p):
    closable = com.query(thing, "IClosable")
    _close.ask(closable)
    com.release(closable)


class WindowPicture:
    """The pictures of one window as Windows' compositor has them (Windows Graphics Capture) – of nothing else on the screen."""

    def __init__(self, window: int):
        interop = winrt_factory("Windows.Graphics.Capture.GraphicsCaptureItem", "IGraphicsCaptureItemInterop")
        self._item = com.new(_item_for_window, interop, window, byref(com.iid("IGraphicsCaptureItem")))
        self.size = Size()
        _item_size(self._item, byref(self.size))
        self._event = _make_event(None, 0, 0, None)

    def start(self, card: Card):
        device = com.query(com.new(_winrt_device, card.dxgi), "IDirect3DDevice")
        pools = winrt_factory("Windows.Graphics.Capture.Direct3D11CaptureFramePool", "IDirect3D11CaptureFramePoolStatics2")
        self._pool = com.query(com.new(_create_pool, pools, device, BGRA8, POOL, self.size), "IDirect3D11CaptureFramePool")
        self._session = com.new(_create_session, self._pool, self._item)
        arrived = com.Callback("FrameArrivedHandler", 2, lambda _pool, _args: _set_event(self._event))
        _on_frame(self._pool, arrived.pointer, byref(c_int64()))
        for call, interface, value in ((_show_cursor, "IGraphicsCaptureSession2", 0), (_show_border, "IGraphicsCaptureSession3", 0),
                                       (_least_gap, "IGraphicsCaptureSession5", PICTURE_GAP_MS * TICKS // 1000)):
            try:
                call(com.query(self._session, interface), value)
            except com.ComError:
                pass                                                  # an older Windows: with its yellow frame, every picture
        _start_capture(self._session)

    def wait(self, ms: int):
        _wait(self._event, ms)

    def frames(self):
        """What has arrived: (texture, its time, (width, height) of the window). The texture is Windows' own until the next. Not
        more than Windows holds at once: with a game faster than the encoder there would always be one more."""
        for _ in range(POOL):
            frame = c_void_p()
            _next_frame(self._pool, byref(frame))
            if not frame:
                return
            used = [frame]
            try:
                surface = com.new(_frame_surface, frame)
                used.append(surface)
                access = com.query(surface, "IDirect3DDxgiInterfaceAccess")
                used.append(access)
                texture = com.new(_surface_texture, access, byref(com.iid("ID3D11Texture2D")))
                used.append(texture)
                at, size = c_int64(), Size()
                _frame_time(frame, byref(at))
                _frame_size(frame, byref(size))
                yield texture, at.value / TICKS, (size.width, size.height)
            finally:
                close(frame)
                com.release(*reversed(used))

    def close(self):
        close(self._session)
        close(self._pool)


# ------------------------------------------------------------------ the sound
class WaveFormat(ctypes.Structure):                                   # WAVEFORMATEX
    _pack_, _layout_ = 1, "ms"
    _fields_ = [("tag", ctypes.c_uint16), ("channels", ctypes.c_uint16), ("rate", c_uint32), ("bytes_per_second", c_uint32),
                ("block", ctypes.c_uint16), ("bits", ctypes.c_uint16), ("extra", ctypes.c_uint16)]


class LoopbackParams(ctypes.Structure):                               # AUDIOCLIENT_ACTIVATION_PARAMS
    _fields_ = [("kind", c_uint32), ("process", c_uint32), ("mode", c_uint32)]


class BlobVariant(ctypes.Structure):                                  # PROPVARIANT holding a blob
    _fields_ = [("kind", ctypes.c_uint16), ("reserved", ctypes.c_uint16 * 3), ("size", c_uint32), ("data", c_void_p)]


_create_object = com.function("ole32", "CoCreateInstance", c_void_p, c_void_p, c_uint32, c_void_p, c_void_p)
_default_device = com.method("IMMDeviceEnumerator", "GetDefaultAudioEndpoint", c_uint32, c_uint32, c_void_p)
_list_devices = com.method("IMMDeviceEnumerator", "EnumAudioEndpoints", c_uint32, c_uint32, c_void_p)
_find_device = com.method("IMMDeviceEnumerator", "GetDevice", c_wchar_p, c_void_p)
_count_devices = com.method("IMMDeviceCollection", "GetCount", c_void_p)
_nth_device = com.method("IMMDeviceCollection", "Item", c_uint32, c_void_p)
_open_device = com.method("IMMDevice", "Activate", c_void_p, c_uint32, c_void_p, c_void_p)
_device_values = com.method("IMMDevice", "OpenPropertyStore", c_uint32, c_void_p)
_device_id = com.method("IMMDevice", "GetId", c_void_p)
_device_value = com.method("IPropertyStore", "GetValue", c_void_p, c_void_p)
_clear_value = com.function("ole32", "PropVariantClear", c_void_p)
_free_text = com.function("ole32", "CoTaskMemFree", c_void_p, restype=None)
_open_loopback = com.function("mmdevapi", "ActivateAudioInterfaceAsync", c_wchar_p, c_void_p, c_void_p, c_void_p, c_void_p)
_open_result = com.method("IActivateAudioInterfaceAsyncOperation", "GetActivateResult", c_void_p, c_void_p)
_sound_begin = com.method("IAudioClient", "Initialize", c_uint32, c_uint32, c_int64, c_int64, c_void_p, c_void_p)
_sound_event = com.method("IAudioClient", "SetEventHandle", c_void_p)
_sound_service = com.method("IAudioClient", "GetService", c_void_p, c_void_p)
_sound_start = com.method("IAudioClient", "Start")
_sound_stop = com.method("IAudioClient", "Stop")
_packet_size = com.method("IAudioCaptureClient", "GetNextPacketSize", c_void_p)
_packet = com.method("IAudioCaptureClient", "GetBuffer", c_void_p, c_void_p, c_void_p, c_void_p, c_void_p)
_packet_done = com.method("IAudioCaptureClient", "ReleaseBuffer", c_uint32)
_memory_buffer = com.function("mfplat", "MFCreateMemoryBuffer", c_uint32, c_void_p)
_create_sample = com.function("mfplat", "MFCreateSample", c_void_p)
_lock = com.method("IMFMediaBuffer", "Lock", c_void_p, c_void_p, c_void_p)
_unlock = com.method("IMFMediaBuffer", "Unlock")

MM_DEVICE_ENUMERATOR = com.guid("bcde0395-e52f-467c-8e3d-c4579291692e")
IN_PROCESS = 1                                                         # CLSCTX_INPROC_SERVER
RECORDING_DEVICE, DEFAULT_ROLE = 1, 0                                  # eCapture, eConsole
PLUGGED_IN = 1                                                         # DEVICE_STATE_ACTIVE
MIC_LOOK_S = 1.0                                                       # how often is asked which one is Windows' default
LOOPBACK_DEVICE = "VAD\\Process_Loopback"
ONLY_PROCESS, ALL_BUT_PROCESS = 0, 1                                   # … each with the programs it started
ALL_BUT_TWO = 2                                                        # not Windows' word: Rest
FLAG_EVENT, FLAG_LOOPBACK, FLAG_CONVERT = 0x40000, 0x20000, 0x80000000 | 0x08000000      # convert: any device to our format
BUFFER_TICKS = TICKS // 5
SILENT, NO_TIME = 2, 4                                                 # AUDCLNT_BUFFERFLAGS_…
OPEN_S = 5.0
MIC = "microphone"


def loopback_client(process: int, mode: int) -> c_void_p:
    """The sound the PC plays, of one process or of all but one (Windows 10 2004 and up). Windows keeps them apart by the
    process id; the process is not touched."""
    params = LoopbackParams(1, process, mode)                          # …_TYPE_PROCESS_LOOPBACK
    blob = BlobVariant(kind=65, size=ctypes.sizeof(params), data=ctypes.addressof(params))      # VT_BLOB
    done, late, answer = threading.Event(), threading.Event(), []

    def opened(operation):
        code, client = c_int32(-1), c_void_p()
        failed = _open_result.ask(c_void_p(operation), byref(code), byref(client))
        if late.is_set():                                              # nobody waits for it any more
            com.release(client)
            callback.let_go()
            return
        answer.append((failed if failed < 0 else code.value, client))
        done.set()
    callback = com.Callback("IActivateAudioInterfaceCompletionHandler", 1, opened)
    operation = com.new(_open_loopback, LOOPBACK_DEVICE, byref(com.iid("IAudioClient")), byref(blob), callback.pointer)
    if done.wait(OPEN_S):
        callback.let_go()
    else:
        late.set()
    com.release(operation)
    code, client = answer[0] if answer else (-2147023436, None)        # ERROR_TIMEOUT
    if code < 0:
        com.release(client)
        raise com.ComError("ActivateAudioInterfaceAsync", code)
    return client


class PropertyKey(ctypes.Structure):                                  # PROPERTYKEY
    _fields_ = [("group", com.GUID), ("number", c_uint32)]


DEVICE_NAME = PropertyKey(com.guid("a45c254e-df1c-4efd-8020-67d146a850e0"), 14)      # as Windows' sound settings show it
TEXT = 31                                                              # VT_LPWSTR


class TextVariant(ctypes.Structure):                                  # PROPVARIANT holding a text
    _fields_ = [("kind", ctypes.c_uint16), ("reserved", ctypes.c_uint16 * 3), ("text", c_void_p), ("more", c_void_p)]


def _devices() -> c_void_p:
    return com.new(_create_object, byref(MM_DEVICE_ENUMERATOR), None, IN_PROCESS, byref(com.iid("IMMDeviceEnumerator")))


def _id_of(device) -> str:
    text = com.new(_device_id, device)
    try:
        return ctypes.wstring_at(text)
    finally:
        _free_text(text)


def _name_of(device) -> str:
    values, value = com.new(_device_values, device, 0), TextVariant()      # STGM_READ
    try:
        _device_value(values, byref(DEVICE_NAME), byref(value))
        return ctypes.wstring_at(value.text) if value.kind == TEXT and value.text else ""
    finally:
        _clear_value(byref(value))
        com.release(values)


def microphones() -> list:
    """[(id, name)] of the recording devices that are plugged in and switched on. Nothing is opened, nothing listened to. The thread
    has to be one that may use COM."""
    devices, found, out = _devices(), None, []
    try:
        found, count = com.new(_list_devices, devices, RECORDING_DEVICE, PLUGGED_IN), c_uint32()
        _count_devices(found, byref(count))
        for i in range(count.value):
            device = com.new(_nth_device, found, i)
            try:
                out.append((_id_of(device), _name_of(device)))
            finally:
                com.release(device)
    finally:
        com.release(found, devices)
    return out


def ask_microphones() -> list | None:
    """``microphones`` for Fog Scout itself, on a thread of its own: a sound service that hangs holds nothing up. None: Windows did
    not say."""
    try:
        _ro_initialize(MULTITHREADED)
    except (com.ComError, OSError):
        return None
    try:
        return microphones()
    except com.ComError:
        return None
    finally:
        _ro_uninitialize()


def default_microphone() -> str:
    """The id of Windows' default recording device, "" without one. ComError: Windows' list of devices does not answer."""
    devices, device = _devices(), None
    try:
        device = com.new(_default_device, devices, RECORDING_DEVICE, DEFAULT_ROLE)
        return _id_of(device)
    except com.ComError:
        return ""
    finally:
        com.release(device, devices)


def microphone_client(which: str = "") -> c_void_p:
    """The recording device with the id ``which``, "" = Windows' default."""
    devices = _devices()
    device = None
    try:
        device = com.new(_find_device, devices, which) if which else com.new(_default_device, devices, RECORDING_DEVICE, DEFAULT_ROLE)
        return com.new(_open_device, device, byref(com.iid("IAudioClient")), IN_PROCESS, None)
    finally:
        com.release(device, devices)


class Source:
    """One open sound source: (MIC, the device's id or ""), or (mode, process id). ``real``: samples as 32-bit fractions of 1, which
    are not cut off where several programs together are too loud."""

    def __init__(self, what, event: int, real: bool = False):
        mic = what[0] == MIC
        self._client, self._packets = microphone_client(what[1]) if mic else loopback_client(what[1], what[0]), None
        flags = FLAG_EVENT | (FLAG_CONVERT if mic else FLAG_LOOPBACK)
        size = 2 * SAMPLE if real else SAMPLE
        form = WaveFormat(3 if real else 1, 2, SOUND_RATE, SOUND_RATE * size, size, 4 * size, 0)
        try:
            _sound_begin(self._client, 0, flags, BUFFER_TICKS, 0, byref(form), None)
            _sound_event(self._client, event)
            self._packets = com.new(_sound_service, self._client, byref(com.iid("IAudioCaptureClient")))
            _sound_start(self._client)
        except com.ComError:
            self.close()
            raise

    def packets(self):
        """What was heard since the last look: (when it began, samples, their address or None for silence)."""
        waiting, data, count, flags = c_uint32(), c_void_p(), c_uint32(), c_uint32()
        place, at = c_uint64(), c_uint64()
        while True:
            _packet_size(self._packets, byref(waiting))
            if not waiting.value:
                return
            _packet(self._packets, byref(data), byref(count), byref(flags), byref(place), byref(at))
            began = time.perf_counter() - count.value / SOUND_RATE if flags.value & NO_TIME else at.value / TICKS
            yield began, count.value, None if flags.value & SILENT else data.value
            _packet_done(self._packets, count)

    def close(self):
        _sound_stop.ask(self._client)
        com.release(self._packets, self._client)


REST = "rest"


class Rest:
    """FSC-0142, asked like a Source: what the PC plays but for two programs, (ALL_BUT_TWO, one, the other). Windows can leave out one only:
    the other's sound, which it hands out alone as well, is taken off. Both come from the same mixer in packets of 10 ms with
    the very same samples, but each is told a beginning of its own, up to a packet beside the truth: of the few places that the
    other's sound can have, it is taken off at the one where the least is left. What is given out waits DELAY packets for that. As long
    as it cannot be taken off for certain there is silence, never the other's sound; after UNSURE packets of it a ComError, REST."""
    PACKET = SOUND_RATE // 100
    PLACES = (-3, -2, -1, 0, 1, 2, 3)                # in packets; the outermost only show that it is farther off than can be told
    DELAY = 10
    SETTLES = 10                                     # after the beginning, and after a gap: one of them may still lack what the other has
    UNSURE = 300
    FADES = 0.995                                    # what was heard is forgotten like this from packet to packet: about 2 s
    SURE = 3
    FAINT = 0.01                                     # so much less than all the rest: the place cannot be told, and does not matter

    def __init__(self, what, event: int):
        self._all = Source((ALL_BUT_PROCESS, what[1]), event, True)
        try:
            self._one = Source((ONLY_PROCESS, what[2]), event, True)
        except com.ComError:
            self._all.close()
            raise
        self._waiting: dict = {}                     # place in the order -> (when it began, its samples or None for silence, their energy)
        self._taken: dict = {}                       # … of the one that is taken off
        self._ends = [None, None]                    # of both: (the last place, when that began)
        self.place, self._looked, self._unsure, self._from = 0, -1, 0, 0
        self._given = None                           # the packet given out last: its address is read until the next
        self._forget()

    def _forget(self):
        self._left = dict.fromkeys(self.PLACES, 0.0)
        self._whole = self._heard = 0.0
        self._other_place()

    def _other_place(self):
        self._apart = dict.fromkeys(self.PLACES, 0.0)      # how much the other's sound at each place differs from that at ``place``
        self._chance = dict.fromkeys(self.PLACES, 0.0)     # what all the rest does to the difference of what is left: its squares

    def _read(self, source: Source, which: int, into: dict):
        for began, count, data in source.packets():
            if count != self.PACKET:
                raise com.ComError("packet", count)
            last = self._ends[which] or self._ends[1 - which]
            at = 0 if last is None else last[0] + round((began - last[1]) * SOUND_RATE / count)
            if self._ends[which]:                    # one after the other whatever the clock says, unless some are missing
                at = max(at, last[0] + 1)
            if self._ends[which] is None or at > last[0] + 1:      # the beginning, or some are missing
                self._from = at + self.SETTLES       # the place may be another one now: what was heard before says nothing about it
                self._forget()
                self._looked = max(self._looked, at - self.PLACES[0] - 1)      # … nor does any packet from before it
            self._ends[which] = at, began
            sound = None if data is None else memoryview((ctypes.c_float * (2 * count)).from_address(data)).cast("B").cast("f").tolist()
            into[at] = began, sound, math.sumprod(sound, sound) if sound else 0.0

    def _look(self, at: int):
        """What would be left of the packet ``at`` with the other's sound at each place – and which is the right one."""
        fades, here = self.FADES, self.place
        _began, whole, loud = self._waiting[at]
        _began, ours, heard = self._taken[at + here]
        self._whole, self._heard = self._whole * fades + loud, self._heard * fades + heard
        left = {}
        for k in self.PLACES:                        # |whole - sound|²
            _began, sound, energy = self._taken[at + k]
            left[k] = loud + energy - 2 * (math.sumprod(whole, sound) if whole and sound else 0.0)
            self._left[k] = self._left[k] * fades + left[k]
        for k in self.PLACES:
            if k != here:
                _began, sound, energy = self._taken[at + k]
                apart = heard + energy - 2 * (math.sumprod(ours, sound) if ours and sound else 0.0)
                self._apart[k] = self._apart[k] * fades + apart
                self._chance[k] = self._chance[k] * fades + (left[k] - left[here] - apart) ** 2
        best = min(self.PLACES, key=self._left.get)
        if self._left[here] - self._left[best] > self.FAINT ** 2 * self._whole:      # less is chance, and not to be heard
            self.place, self._from = best, max(self._from, at + self.SETTLES)
            self._other_place()                      # what is known of the old place says nothing about this one

    def _sure(self) -> bool:
        """With its sound at a wrong place, as much more is left as the two places differ – unless the rest of the sound does that
        by chance. Sure: every other place is worse by half of that, and chance is SURE times too small for it. A place where its
        sound is next to the same may be any."""
        here = self._left[self.place]
        if self.place in (self.PLACES[0], self.PLACES[-1]):
            return False
        for k in self.PLACES:
            apart = self._apart[k]
            if apart > self.FAINT * self._whole and (self._left[k] - here < apart / 2 or apart / 2 < self.SURE * math.sqrt(self._chance[k])):
                return False
        return self._heard <= self.FAINT * self._whole or self._whole - here > self._heard / 2

    def packets(self):
        try:
            yield from self._packets()
        except (ArithmeticError, LookupError, TypeError, ValueError):      # a fault of its own: this track is silent, the recording goes on
            raise com.ComError(REST, 0) from None

    def _packets(self):
        self._read(self._one, 1, self._taken)
        self._read(self._all, 0, self._waiting)
        ends = [e[0] for e in self._ends if e]
        if max(len(self._waiting), len(self._taken), max(ends, default=0) - min(ends, default=0)) > self.UNSURE:
            raise com.ComError(REST, 0)
        if None in self._ends:
            return
        newest = self._ends[0][0]
        for at in sorted(self._waiting):
            if at > self._looked and all(at + k in self._taken for k in self.PLACES):
                self._look(at)
                self._looked = at
        for at in sorted(self._waiting):
            if newest - at < self.DELAY:
                break
            began, whole, _loud = self._waiting.pop(at)
            known = self._from <= at <= self._looked and at + self.place in self._taken and self._sure()
            self._unsure = 0 if known else self._unsure + 1 if whole else self._unsure
            if self._unsure > self.UNSURE:
                raise com.ComError(REST, 0)
            self._given = self._without(whole, self._taken[at + self.place][1]) if known and whole else None
            yield began, self.PACKET, self._given and ctypes.addressof(self._given)
        for at in [a for a in self._taken if a < newest - self.DELAY + self.PLACES[0]]:
            del self._taken[at]

    def _without(self, whole: list, sound: list | None):
        """The samples of ``whole`` less those of ``sound`` as a track has them; None: nothing is left."""
        rest = [int((a - b) * 32768) for a, b in zip(whole, sound)] if sound else [int(a * 32768) for a in whole]
        if max(rest) > 32767 or min(rest) < -32768:
            rest = [max(-32768, min(32767, v)) for v in rest]
        return (c_int16 * len(rest))(*rest) if any(rest) else None

    def close(self):
        self._one.close()
        self._all.close()


def open_source(what, event: int):
    return (Rest if what[0] == ALL_BUT_TWO else Source)(what, event)


class SoundFile:
    """One track, AAC with 192 kbit/s; ``written`` counts its samples."""

    def __init__(self, path: str):
        self._writer = file_writer(path, MF_TRANSCODE_CONTAINERTYPE="MFTranscodeContainerType_ADTS")
        form = dict(MF_MT_MAJOR_TYPE="MFMediaType_Audio", MF_MT_AUDIO_BITS_PER_SAMPLE=16, MF_MT_AUDIO_SAMPLES_PER_SECOND=SOUND_RATE,
                    MF_MT_AUDIO_NUM_CHANNELS=2)
        self._stream, self.written = c_uint32(), 0
        _add_stream(self._writer, com.media_type(MF_MT_SUBTYPE="MFAudioFormat_AAC", MF_MT_AUDIO_AVG_BYTES_PER_SECOND=24000,
                                                 MF_MT_AAC_PAYLOAD_TYPE=1, **form), byref(self._stream))
        _set_input(self._writer, self._stream, com.media_type(
            MF_MT_SUBTYPE="MFAudioFormat_PCM", MF_MT_AUDIO_BLOCK_ALIGNMENT=SAMPLE, MF_MT_AUDIO_AVG_BYTES_PER_SECOND=SOUND_RATE * SAMPLE, **form), None)
        _begin_writing(self._writer)

    def write(self, count: int, data: int | None = None):
        """``count`` samples from the address ``data``; without one silence."""
        while count > 0:
            n = min(count, SOUND_BLOCK)
            buffer, sample, room = com.new(_memory_buffer, n * SAMPLE), com.new(_create_sample), c_void_p()
            try:
                _lock(buffer, byref(room), None, None)
                if data:
                    ctypes.memmove(room, data, n * SAMPLE)
                    data += n * SAMPLE
                else:
                    ctypes.memset(room, 0, n * SAMPLE)
                _unlock(buffer)
                _buffer_length(buffer, n * SAMPLE)
                _add_buffer(sample, buffer)
                _sample_time(sample, self.written * TICKS // SOUND_RATE)
                _sample_length(sample, n * TICKS // SOUND_RATE)
                _write_sample(self._writer, self._stream, sample)
            finally:
                com.release(sample, buffer)
            self.written += n
            count -= n

    def close(self):
        _finalize(self._writer)


class Clock:
    """What the picture and the tracks share: when the first picture was, when it ended, and who Discord is."""

    def __init__(self):
        self.begin = self.end = 0.0
        self.begun, self.ended = threading.Event(), threading.Event()
        self.paused = 0.0                                              # since when it is paused; 0: it is not
        self.pauses: tuple = ()                                        # (from, to) of those that are over: what is heard comes late (Rest)
        self.discord, self.two_discords = 0, False
        self.game = 0                                                  # game_pid()'s answer; 0: not asked, or it is not the game's window
        self.muted: set = set()                                        # the tracks that listen to nothing any more (Orders.muted)
        self.microphone = str                                          # () -> the id of the one chosen, "" = Windows' default

    def note_discord(self, found: list):
        """``found``: discord_pid()'s answer. When Discord is gone its id stays: nothing is switched before there is another."""
        if found and self.discord not in found:
            self.discord = found[0]
        self.two_discords = len(found) > 1

    def samples(self) -> int:
        """How many a track may have: no more than the picture lasts, once that is known."""
        return round((self.end - self.begin) * SOUND_RATE) if self.ended.is_set() else sys.maxsize


class Track(threading.Thread):
    """One sound track, as long as the picture: what comes too late or not at all is silence. Everything is on the picture's
    clock (both times are QueryPerformanceCounter's)."""

    def __init__(self, name: str, path: str, clock: Clock):
        super().__init__(daemon=True)
        self.track, self._path, self._clock = name, path, clock
        self.trouble: Trouble | None = None
        self.moved = time.perf_counter()
        self.silence = self.cut = 0                                    # samples put in and left out, for the report
        self.seconds = 0.0
        self._default, self._looked = "", float("-inf")
        self._silent = False                                           # the source that failed gave nothing but silence for a while (Rest)

    def _windows_default(self) -> str:
        """Windows' default microphone of now. Test round 1.65: changed under a recording, the one before went on being recorded."""
        now = time.perf_counter()
        if now - self._looked >= MIC_LOOK_S:
            self._looked = now
            try:
                self._default = default_microphone() or self._default      # "": it names none for a moment, the one before goes on
            except com.ComError:                                       # Windows did not answer: it goes on as well
                pass
        return self._default

    def wanted(self):
        """What to listen to now; None: nothing (Discord is not open, or twice, the game's window is none, or the track was switched off)."""
        muted, chosen = self.track in self._clock.muted, self.track == "mic" and self._clock.microphone()
        if muted or chosen:                                            # what was Windows' default before is not opened for it later
            self._default, self._looked = "", float("-inf")
        if muted:
            return None
        if self.track == "mic":
            return MIC, chosen or self._windows_default()
        if self.track == "discord":
            return (ONLY_PROCESS, self._clock.discord) if self._clock.discord else None
        if self.track == "dbd":                                        # nothing else in its place, ever
            return (ONLY_PROCESS, self._clock.game) if self._clock.game else None
        if self._clock.two_discords:
            return None
        discord = self._clock.discord or os.getpid()                   # never Discord – not even when it is not recorded
        if self.track == "other":                                      # nor the game, and without it nothing: it would be in there unnoticed
            game = 0 if "dbd" in self._clock.muted else self._clock.game
            return (ALL_BUT_TWO, discord, game) if game else None
        return ALL_BUT_PROCESS, discord

    def run(self):
        try:
            begin_thread()
            self._record()
        except com.ComError as e:
            self.trouble = trouble_of("recording", e)
        except OSError as e:                                           # a library of Windows that is not there
            self.trouble = Trouble("recording", type(e).__name__)

    def _record(self):
        out, event = SoundFile(self._path), _make_event(None, 0, 0, None)
        source, current, told = None, (), None                         # (): nothing asked for yet
        opened = again = 0.0
        pause, doubt = RETRY_S, False                                  # ``doubt``: it opens, but nothing can be read from it
        while not self._clock.ended.is_set():
            self.moved = time.perf_counter()
            wanted = self.wanted()
            if wanted != current or (source is None and wanted and self.moved >= again):
                if source:
                    source.close()
                if wanted != current:
                    pause = RETRY_S
                source, current, on = None, wanted, False
                code = MUTED if self.track in self._clock.muted else TWO_DISCORDS if self.track in ("pc", "other") and self._clock.two_discords and not wanted else ""
                if wanted:
                    try:
                        source, on, opened = open_source(wanted, event), True, time.perf_counter()
                    except com.ComError as e:
                        code = str(e)
                        again, pause = time.perf_counter() + pause, min(2 * pause, RETRY_MOST_S)
                if on and doubt:
                    on, code = False, "read"
                if (on, code) != told:                                 # not every second anew
                    told = on, code
                    say("sound", track=self.track, on=on, code=code)
                continue                                               # opening may take seconds: has it ended meanwhile?
            if source:
                _wait(event, 50)
            else:
                time.sleep(0.01)
            if not self._clock.begun.is_set():
                if source:
                    self._listen(source, None)
                continue
            if source and not self._listen(source, out):
                now = time.perf_counter()
                source.close()
                doubt = now - opened <= RETRY_MOST_S or self._silent
                if not doubt:
                    pause = RETRY_S
                source, again, pause = None, now + pause, min(2 * pause, RETRY_MOST_S)
            elif source and doubt and time.perf_counter() - opened > RETRY_MOST_S:
                doubt, told = False, (True, "")
                say("sound", track=self.track, on=True, code="")
            if self._clock.paused:                                     # asked before ``begin``, as in _listen
                continue
            late = round((time.perf_counter() - SOUND_LATE_S - self._clock.begin) * SOUND_RATE) - out.written
            if late > 0:
                self._silence(out, late)
        if source:
            source.close()
        if self._clock.begun.is_set():
            self._silence(out, self._clock.samples())
        out.close()
        self.seconds = out.written / SOUND_RATE

    def _silence(self, out: SoundFile, count: int):
        count = min(count, self._clock.samples() - out.written)
        if count > 0:
            out.write(count)
            self.silence += count

    def _listen(self, source: Source, out: SoundFile | None) -> bool:
        """What was heard goes into the file (``out`` None: before the first picture, it goes nowhere; nor does what is heard in a
        pause). False: the source is gone (unplugged, another default device)."""
        packets = source.packets()
        while True:
            try:
                began, count, data = next(packets)
            except StopIteration:
                return True
            except com.ComError as e:
                self._silent = e.call == REST
                return False
            pauses, begin, paused = self._clock.pauses, self._clock.begin, self._clock.paused
            if out is None or (paused and began >= paused) or any(a <= began < b for a, b in pauses):
                continue                                               # the background comes later than it was heard: by when it began
            begin -= sum(b - a for a, b in pauses if began < a)        # … and where the file was then
            gap, skip = fit_sound(out.written, round((began - begin) * SOUND_RATE), count)
            self._silence(out, gap)
            self.cut += skip
            out.write(min(count - skip, self._clock.samples() - out.written), data and data + skip * SAMPLE)


# ------------------------------------------------------------------ the recording
_step = "windows"


def step(name: str):
    """What comes next: said, and the kind of a Trouble until the next one."""
    global _step
    _step = name
    say("step", name=name)


class Recording:
    """What is prepared once and then runs until it is ended."""

    def __init__(self, order: dict, starting: threading.Event):
        self._window, self._base, self._starting = int(order["window"]), str(order["base"]), starting
        self._names = chosen(order)
        self._clock, self._tracks = Clock(), []
        self._slots: Slots | None = None
        step("windows")
        _mf_startup(MF_VERSION, 0)
        step("card")
        self._card = Card()
        step("window")
        self._picture = WindowPicture(self._window)
        self._size = self._picture.size.width, self._picture.size.height
        self.width, self.height = self._size[0] & ~1, self._size[1] & ~1
        self._encoder = Encoder(self._card, part_path(self._base, PICTURE), self.width, self.height)
        self.encoder = self._encoder.name

    def run(self, orders: Orders) -> str:
        """Records until something ends it; returns what."""
        step("recording")
        self._clock.muted, self._clock.microphone = orders.muted, lambda: orders.microphone
        self._look_who()
        self._tracks = [Track(n, part_path(self._base, n), self._clock) for n in self._names]
        for t in self._tracks:
            t.start()
        started = time.perf_counter()
        self._picture.start(self._card)
        look = tell = changed = 0.0
        while True:
            self._picture.wait(20)
            for texture, at, size in self._picture.frames():
                if size == self._size:
                    changed = 0.0
                    if not self._clock.paused:
                        self._take(texture, max(at, started))
                elif not changed:
                    changed = time.perf_counter()
            now = time.perf_counter()
            said = orders.now()
            if said in ("pause", "resume"):
                self._pause(said == "pause", now)
                said = ""
            why = (said or ("" if _is_window(self._window) else "window")
                   or ("size" if changed and now - changed > SIZE_S else ""))      # the file has one size, it cannot go on
            if why:
                return why
            if now >= look:
                look = now + DISCORD_S
                self._look_who()
            if now >= tell:
                tell = now + 1.0
                self._look_after(now, started)

    def _look_who(self):
        """Whose sound is to be kept apart: Discord's, and the game's only for a track of its own that is listened to."""
        clock = self._clock
        clock.note_discord(discord_pid())
        clock.game = game_pid(self._window) if "dbd" in self._names and "dbd" not in clock.muted else 0

    def _take(self, texture, at: float):
        if self._slots is None:                                        # the first picture: here the recording begins
            self._slots = Slots(at)
            self._clock.begin = at
            self._clock.begun.set()
            self._starting.clear()
            say("running", **self.numbers(at))
        place = self._slots.place(at)
        if place is not None and self._encoder.write(texture, place):
            self._slots.take(place)

    def _pause(self, on: bool, now: float):
        """Nothing is written until it goes on; then the file goes on where it stopped: its beginning moves by the pause."""
        clock = self._clock
        if self._slots is None or on == bool(clock.paused):
            return
        if on:
            clock.paused = now
        else:
            self._slots.begin += now - clock.paused
            clock.pauses += ((clock.paused, now),)
            clock.begin = self._slots.begin                            # before ``paused``: a track asks for that first
            clock.paused = 0.0
        say("running", **self.numbers(now))

    def _look_after(self, now: float, started: float):
        """Once a second: is all well, and how far is it?"""
        for t in self._tracks:
            if t.trouble:
                raise t.trouble
            if now - t.moved > STUCK_S:
                raise Trouble("recording", f"track {t.track} hangs")
        if self._slots is None:
            if now - started > FIRST_PICTURE_S:
                raise Trouble("window", "no picture")
            return
        try:
            free = shutil.disk_usage(os.path.dirname(self._base)).free
        except OSError as e:
            raise Trouble("folder", type(e).__name__) from None
        if free < MIN_FREE:
            raise Trouble("full")
        say("running", **self.numbers(now))

    def numbers(self, now: float) -> dict:
        s = self._slots
        size = 0
        for name in (PICTURE, *self._names):
            try:
                size += os.stat(part_path(self._base, name)).st_size
            except OSError:
                pass
        return {"seconds": round((self._clock.paused or now) - s.begin, 3) if s else 0.0, "pictures": s.used if s else 0,
                "missing": s.missing if s else 0, "bytes": size, "paused": bool(self._clock.paused)}

    def finish(self) -> tuple:
        """Closes every file; (everything as it should be, the numbers)."""
        clock, whole = self._clock, True
        clock.end = max(clock.paused or time.perf_counter(), clock.begin)
        clock.ended.set()
        places = round((clock.end - clock.begin) * FPS)
        for close_it in (self._picture.close, lambda: self._encoder.close(places)):
            try:
                close_it()
            except (com.ComError, AttributeError):                     # AttributeError: ended before the capture began
                whole = False
        for t in self._tracks:
            t.join(STUCK_S)
            whole = whole and not t.is_alive() and t.trouble is None
        return whole, {**self.numbers(clock.end), "sound": [
            {"track": t.track, "seconds": round(t.seconds, 3), "silence": round(t.silence / SOUND_RATE, 3),
             "cut": round(t.cut / SOUND_RATE, 3)} for t in self._tracks]}


def _guarded(work, *args):
    """(what ``work`` answers, None), or (None, its Trouble) – said at once."""
    try:
        return work(*args), None
    except Trouble as e:
        trouble = e
    except com.ComError as e:
        trouble = trouble_of(_step, e)
    except OSError as e:                                               # a library of Windows that is not there
        trouble = Trouble(_step, type(e).__name__)
    except Exception as e:
        line = e.__traceback__
        while line.tb_next:
            line = line.tb_next
        trouble = Trouble("internal", f"{type(e).__name__} {line.tb_lineno}")
    say("error", kind=trouble.kind, detail=trouble.detail)
    return None, trouble


def main():
    if sys.platform != "win32":
        return 2
    sys.setswitchinterval(0.001)                                       # a picture must not wait 5 ms for a sound track
    writer = threading.Thread(target=_write_out, daemon=True)
    writer.start()
    orders = Orders()
    orders.start()
    order = orders.wait()
    if order is None:
        return 0
    _set_priority_class(THIS_PROCESS, ABOVE_NORMAL_PRIORITY_CLASS)     # else a busy processor costs every third picture
    starting = threading.Event()
    starting.set()
    threading.Thread(target=lift_driver_threads, args=(starting,), daemon=True).start()
    recording, trouble = _guarded(lambda: (begin_thread(), Recording(order, starting))[1])
    why, whole, numbers = "", False, {}
    if recording:
        starting.clear()
        say("ready", width=recording.width, height=recording.height, fps=FPS, encoder=recording.encoder)
        said = orders.wait()
        if said and said.get("do") == "start":
            starting.set()
            why, trouble = _guarded(recording.run, orders)
        else:
            why = "stop" if said else "parent"                         # let go before it began, or Fog Scout went away
        whole, numbers = recording.finish()
    say("finished", why=trouble.kind if trouble else why, whole=whole and trouble is None, **numbers)
    writer.join(5.0)
    os._exit(0)                                                        # Windows' threads may still call back: never into a Python that ends
