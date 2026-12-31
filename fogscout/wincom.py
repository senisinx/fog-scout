"""COM through ctypes, only what Fog Scout's own recording (ownproc) calls: Windows Graphics Capture, Direct3D 11, Media
Foundation and WASAPI. ``INTERFACES`` holds each interface's id and the place of the methods used here in its table, as the
Windows SDK (10.0.26100) declares them – ids and places never change once an interface is published.

Standard library only: the recording runs in a process of its own that loads nothing else. The module can be imported
everywhere, a call works only on Windows."""
from __future__ import annotations

import ctypes
import functools
import threading
import time
import uuid
from ctypes import byref, c_int32, c_uint32, c_uint64, c_void_p

INTERFACES = {
    "IUnknown": ("00000000-0000-0000-c000-000000000046", {"QueryInterface": 0, "Release": 2}),
    "IAgileObject": ("94ea2b94-e9cc-49e0-c0ff-ee64ca8f5b90", {}),
    "IClosable": ("30d5a829-7fa4-4026-83bb-d75bae4ea99e", {"Close": 6}),
    # the picture: Windows Graphics Capture
    "IGraphicsCaptureItemInterop": ("3628e81b-3cac-4c60-b7f4-23ce0e0c3356", {"CreateForWindow": 3}),
    "IGraphicsCaptureItem": ("79c3f95b-31f7-4ec2-a464-632ef5d30760", {"get_Size": 7}),
    "IDirect3D11CaptureFramePoolStatics2": ("589b103f-6bbc-5df5-a991-02e28b3b66d5", {"CreateFreeThreaded": 6}),
    "IDirect3D11CaptureFramePool": ("24eb6d22-1975-422e-82e7-780dbd8ddf24",
                                    {"TryGetNextFrame": 7, "add_FrameArrived": 8, "CreateCaptureSession": 10}),
    "FrameArrivedHandler": ("51a947f7-79cf-5a3e-a3a5-1289cfa6dfe8", {}),
    "IDirect3D11CaptureFrame": ("fa50c623-38da-4b32-acf3-fa9734ad800e",
                                {"get_Surface": 6, "get_SystemRelativeTime": 7, "get_ContentSize": 8}),
    "IGraphicsCaptureSession": ("814e42a9-f70f-4ad7-939b-fddcc6eb880d", {"StartCapture": 6}),
    "IGraphicsCaptureSession2": ("2c39ae40-7d2e-5044-804e-8b6799d4cf9e", {"put_IsCursorCaptureEnabled": 7}),
    "IGraphicsCaptureSession3": ("f2cdd966-22ae-5ea1-9596-3a289344c3be", {"put_IsBorderRequired": 7}),
    "IGraphicsCaptureSession5": ("67c0ea62-1f85-5061-925a-239be0ac09cb", {"put_MinUpdateInterval": 7}),
    "IDirect3DDevice": ("a37624ab-8d5f-4650-9d3e-9eae3d9bc670", {}),
    "IDirect3DDxgiInterfaceAccess": ("a9b3d012-3df2-4ee3-b8d1-8695f457d3c1", {"GetInterface": 3}),
    # the graphics card: Direct3D 11
    "IDXGIDevice": ("54ec77fa-1377-44e6-8c32-88fd5f44c84c", {"SetGPUThreadPriority": 10}),
    "ID3D11Texture2D": ("6f15aaf2-d208-4e89-9ab4-489535d34f9c", {}),
    "ID3D11DeviceContext": ("c0bfa96c-e089-44fb-8eaf-26f8796190da", {"Flush": 111}),
    "ID3D11Multithread": ("9b7e4e00-342c-4106-a19f-4f2704f689f0", {"SetMultithreadProtected": 5}),
    "ID3D11VideoDevice": ("10ec4d5b-975a-4689-b9e4-d0aac30fe333",
                          {"CreateVideoProcessor": 4, "CreateVideoProcessorInputView": 8,
                           "CreateVideoProcessorOutputView": 9, "CreateVideoProcessorEnumerator": 10}),
    "ID3D11VideoContext": ("61f21c45-3c0e-4a74-9cea-67100d9ad5e4",
                           {"VideoProcessorSetOutputColorSpace": 15, "VideoProcessorSetStreamColorSpace": 28,
                            "VideoProcessorBlt": 53}),
    # the files: Media Foundation
    "IMFAttributes": ("2cd2d921-c447-44a7-a13c-4adabfc247e3",
                      {"GetString": 12, "SetUINT32": 21, "SetUINT64": 22, "SetGUID": 24, "SetUnknown": 27}),
    "IMFSample": ("c40a00f2-b93a-4d80-ae8c-5a1c634f58e4",
                  {"SetSampleTime": 36, "SetSampleDuration": 38, "GetBufferByIndex": 40, "AddBuffer": 42}),
    "IMFMediaBuffer": ("045fa593-8799-42b8-bc8d-8968c6453507", {"Lock": 3, "Unlock": 4, "SetCurrentLength": 6}),
    "IMF2DBuffer": ("7dc9d5f9-9ed9-44ec-9bbf-0600bb589fbb", {"GetContiguousLength": 7}),
    "IMFDXGIBuffer": ("e7174cfa-1c9e-48b1-8866-626226bfc258", {"GetResource": 3, "GetSubresourceIndex": 4}),
    "IMFDXGIDeviceManager": ("eb533d5d-2db6-40f8-97a9-494692014f07", {"ResetDevice": 7}),
    "IMFVideoSampleAllocatorEx": ("545b3a48-3283-4f62-866f-a62d8f598f9f",
                                  {"SetDirectXManager": 3, "AllocateSample": 6, "InitializeSampleAllocatorEx": 7}),
    "IMFSinkWriter": ("3137f1cd-fe5e-4805-a5d8-fb477448cb3d",
                      {"AddStream": 3, "SetInputMediaType": 4, "BeginWriting": 5, "WriteSample": 6, "Finalize": 11}),
    "IMFSinkWriterEx": ("588d72ab-5bc1-496a-8714-b70617141b25", {"GetTransformForStream": 14}),
    "IMFTransform": ("bf94c121-5b05-4e6f-8000-ba598961414d", {"GetAttributes": 8}),
    # the sound: WASAPI
    "IActivateAudioInterfaceCompletionHandler": ("41d949ab-9862-444a-80f6-c261334da5eb", {}),
    "IActivateAudioInterfaceAsyncOperation": ("72a22d78-cde4-431d-b8cc-843a71199b6d", {"GetActivateResult": 3}),
    "IMMDeviceEnumerator": ("a95664d2-9614-4f35-a746-de8db63617e6", 
                            {"EnumAudioEndpoints": 3, "GetDefaultAudioEndpoint": 4, "GetDevice": 5}),
    "IMMDeviceCollection": ("0bd7a1be-7a1a-44db-8397-cc5392387b5e", {"GetCount": 3, "Item": 4}),
    "IMMDevice": ("d666063f-1587-4e43-81f1-b948e807363f", {"Activate": 3, "OpenPropertyStore": 4, "GetId": 5}),
    "IPropertyStore": ("886d8eeb-8cf2-4446-8d02-cdba1dbdcf99", {"GetValue": 5}),
    "IAudioClient": ("1cb9ad4c-dbfa-4c32-b178-c2f568a703b2",
                     {"Initialize": 3, "Start": 10, "Stop": 11, "SetEventHandle": 13, "GetService": 14}),
    "IAudioCaptureClient": ("c8adbd64-e71e-48a0-a4de-185c395cd317",
                            {"GetBuffer": 3, "ReleaseBuffer": 4, "GetNextPacketSize": 5}),
}

E_NOINTERFACE = -2147467262


class ComError(Exception):
    """A call of Windows that failed: which one, and its HRESULT (as Windows' documentation writes it, 0x80…)."""

    def __init__(self, call: str, code: int):
        super().__init__(f"{call} 0x{code & 0xffffffff:08x}")
        self.call, self.code = call, code & 0xffffffff


class GUID(ctypes.Structure):
    _fields_ = [("bytes", ctypes.c_ubyte * 16)]

    def __eq__(self, other):
        return isinstance(other, GUID) and bytes(self.bytes) == bytes(other.bytes)

    __hash__ = None


def guid(text: str) -> GUID:
    return GUID.from_buffer_copy(uuid.UUID(text).bytes_le)


@functools.lru_cache(maxsize=None)
def iid(interface: str) -> GUID:
    return guid(INTERFACES[interface][0])


@functools.lru_cache(maxsize=None)
def dll(name: str):
    """A library of Windows, from System32 and nowhere else."""
    from .paths import system_exe
    return ctypes.WinDLL(system_exe(name + ".dll"))


def function(library: str, name: str, *argtypes, restype=c_int32):
    """A function of a Windows library; one that answers with an HRESULT raises ComError when it failed."""
    @functools.lru_cache(maxsize=None)
    def made():
        fn = dll(library)[name]
        fn.argtypes, fn.restype = argtypes, restype
        return fn

    def call(*args):
        result = made()(*args)
        if restype is c_int32 and result < 0:
            raise ComError(name, result)
        return result
    return call


def method(interface: str, name: str, *argtypes):
    """A method of an interface: ``call(pointer, …)`` raises ComError when it failed, ``call.ask(pointer, …)`` hands the
    HRESULT back."""
    place = INTERFACES[interface][1][name]
    made = []

    def ask(this, *args):
        if not made:
            made.append(ctypes.WINFUNCTYPE(c_int32, *argtypes)(place, name))
        return made[0](this, *args)

    def call(this, *args):
        result = ask(this, *args)
        if result < 0:
            raise ComError(f"{interface}.{name}", result)
        return result
    call.ask = ask
    return call


def new(call, *args) -> c_void_p:
    """What ``call(*args, out)`` hands out in its last place."""
    out = c_void_p()
    call(*args, byref(out))
    return out


_query = method("IUnknown", "QueryInterface", c_void_p, c_void_p)
_release = method("IUnknown", "Release")


def query(this: c_void_p, interface: str) -> c_void_p:
    return new(_query, this, byref(iid(interface)))


def release(*pointers):
    for p in pointers:
        if p:
            _release.ask(p)


class Callback:
    """A COM object with one method of our own, for the two places where Windows calls back (a picture is there, a sound source
    is open). ``fn`` runs on a thread of Windows. It is kept until ``let_go`` and Windows has released it too – and KEPT_S longer:
    the call that released it is one into this very object and may not have returned yet."""
    _kept: list = []
    _lock = threading.Lock()
    KEPT_S = 5.0

    def __init__(self, interface: str, argcount: int, fn):
        known = [iid(n) for n in (interface, "IUnknown", "IAgileObject")]

        def query_interface(this, wanted, out):
            fits = GUID.from_address(wanted) in known
            c_void_p.from_address(out).value = this if fits else None
            if fits:
                self._count(1)
            return 0 if fits else E_NOINTERFACE

        def invoke(_this, *args):
            fn(*args)
            return 0
        count = ctypes.WINFUNCTYPE(c_uint32, c_void_p)
        self._methods = (ctypes.WINFUNCTYPE(c_int32, c_void_p, c_void_p, c_void_p)(query_interface),
                         count(lambda this: self._count(1)), count(lambda this: self._count(-1)),
                         ctypes.WINFUNCTYPE(c_int32, c_void_p, *[c_void_p] * argcount)(invoke))
        self._table = (c_void_p * 4)(*[ctypes.cast(m, c_void_p) for m in self._methods])
        self._object = c_void_p(ctypes.addressof(self._table))
        self.pointer = c_void_p(ctypes.addressof(self._object))
        self._holders, self._free_since = 1, 0.0
        now = time.monotonic()
        with self._lock:
            self._kept[:] = [c for c in self._kept if c._holders > 0 or now - c._free_since < self.KEPT_S]
            self._kept.append(self)

    def _count(self, change: int) -> int:
        with self._lock:
            self._holders += change
            self._free_since = time.monotonic()
            return max(0, self._holders)

    def let_go(self):
        """Nobody here needs it any more."""
        self._count(-1)


# ---- Media Foundation's attributes: every setting and every format is one
MF = {
    "MF_TRANSCODE_CONTAINERTYPE": "150ff23f-4abc-478b-ac4f-e1916fba1cca",
    "MFTranscodeContainerType_ADTS": "132fd27d-0f02-43de-a301-38fbbbb3834e",
    "MFTranscodeContainerType_FMPEG4": "9ba876f1-419f-4b77-a1e0-35959d9d4004",
    "MF_READWRITE_ENABLE_HARDWARE_TRANSFORMS": "a634a91c-822b-41b9-a494-4de4643612b0",
    "MF_SINK_WRITER_D3D_MANAGER": "ec822da2-e1e9-4b29-a0d8-563c719f5269",
    "MF_LOW_LATENCY": "9c27891a-ed7a-40e1-88e8-b22727a024ee",               # = CODECAPI_AVLowLatencyMode
    "MF_MT_MAJOR_TYPE": "48eba18e-f8c9-4687-bf11-0a74c9f96a8f",
    "MF_MT_SUBTYPE": "f7e34c9a-42e8-4714-b74b-cb29d72c35e5",
    "MFMediaType_Video": "73646976-0000-0010-8000-00aa00389b71",
    "MFVideoFormat_H264": "34363248-0000-0010-8000-00aa00389b71",
    "MFVideoFormat_NV12": "3231564e-0000-0010-8000-00aa00389b71",
    "MF_MT_FRAME_SIZE": "1652c33d-d6b2-4012-b834-72030849a37d",
    "MF_MT_FRAME_RATE": "c459a2e8-3d2c-4e44-b132-fee5156c7bb0",
    "MF_MT_PIXEL_ASPECT_RATIO": "c6376a1e-8d0a-4027-be45-6d9a0ad39bb6",
    "MF_MT_INTERLACE_MODE": "e2724bb8-e676-4806-b4b2-a8d6efb44ccd",
    "MF_MT_YUV_MATRIX": "3e23d450-2c75-4d25-a00e-b91670d12327",
    "MF_MT_VIDEO_NOMINAL_RANGE": "c21b8ee5-b956-4071-8daf-325edf5cab11",
    "MF_MT_AVG_BITRATE": "20332624-fb0d-4d9e-bd0d-cbf6786c102e",
    "MF_MT_MPEG2_PROFILE": "ad76a80b-2d5c-4e0b-b375-64e520137036",
    "MF_MT_MAX_KEYFRAME_SPACING": "c16eb52b-73a1-476f-8d62-839d6a020652",
    "AVEncMPVGOPSize": "95f31b26-95a4-41aa-9303-246a7fc6eef1",
    "AVEncMPVDefaultBPictureCount": "8d390aac-dc5c-4200-b57f-814d04babab2",
    "MF_SA_BUFFERS_PER_SAMPLE": "873c5171-1e3d-4e25-988d-b433ce041983",
    "MF_SA_D3D11_USAGE": "e85fe442-2ca3-486e-a9c7-109dda609880",
    "MF_SA_D3D11_BINDFLAGS": "eacf97ad-065c-4408-bee3-fdcbfd128be2",
    "MFT_CATEGORY_VIDEO_ENCODER": "f79eac7d-e545-4387-bdee-d647d7bde42a",
    "MFT_ENUM_HARDWARE_URL": "2fb866ac-b078-4942-ab6c-003d05cda674",
    "MFT_FRIENDLY_NAME": "314ffbae-5b41-4c95-9c19-4e7d586face3",
    "MFMediaType_Audio": "73647561-0000-0010-8000-00aa00389b71",
    "MFAudioFormat_PCM": "00000001-0000-0010-8000-00aa00389b71",
    "MFAudioFormat_AAC": "00001610-0000-0010-8000-00aa00389b71",
    "MF_MT_AUDIO_NUM_CHANNELS": "37e48bf5-645e-4c5b-89de-ada9e29b696a",
    "MF_MT_AUDIO_SAMPLES_PER_SECOND": "5faeeae7-0290-4c31-9e8a-c534f68d9dba",
    "MF_MT_AUDIO_AVG_BYTES_PER_SECOND": "1aab75c8-cfef-451c-ab95-ac034b8e1731",
    "MF_MT_AUDIO_BLOCK_ALIGNMENT": "322de230-9eeb-43bd-ab7a-ff412251541d",
    "MF_MT_AUDIO_BITS_PER_SAMPLE": "f2deb57f-40fa-4764-aa33-ed4f2d1ff669",
    "MF_MT_AAC_PAYLOAD_TYPE": "bfbabe79-7434-4d1c-94f0-72a3b9e17188",
}
_create_attributes = function("mfplat", "MFCreateAttributes", c_void_p, c_uint32)
_create_media_type = function("mfplat", "MFCreateMediaType", c_void_p)
_set_number = method("IMFAttributes", "SetUINT32", c_void_p, c_uint32)
_set_pair = method("IMFAttributes", "SetUINT64", c_void_p, c_uint64)
_set_guid = method("IMFAttributes", "SetGUID", c_void_p, c_void_p)
_set_object = method("IMFAttributes", "SetUnknown", c_void_p, c_void_p)


@functools.lru_cache(maxsize=None)
def mf(name: str) -> GUID:
    return guid(MF[name])


def _fill(target: c_void_p, values: dict) -> c_void_p:
    for name, value in values.items():
        if isinstance(value, str):
            _set_guid(target, byref(mf(name)), byref(mf(value)))
        elif isinstance(value, tuple):                             # two numbers in one: a size, a fraction
            _set_pair(target, byref(mf(name)), value[0] << 32 | value[1])
        elif isinstance(value, c_void_p):
            _set_object(target, byref(mf(name)), value)
        else:
            _set_number(target, byref(mf(name)), value)
    return target


def attributes(**values) -> c_void_p:
    out = c_void_p()
    _create_attributes(byref(out), len(values))
    return _fill(out, values)


def media_type(**values) -> c_void_p:
    return _fill(new(_create_media_type), values)
