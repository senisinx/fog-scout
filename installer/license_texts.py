"""1.57.217 (FOG-0010 R-06/R-07/R-13): the license texts that go into the setup (folder ``licenses``) – used by
``fogscout.spec`` and the tests. As in Fog Translate.

What a package brings itself is copied at build time from the installed package; what it does not bring lies in the
repository's folder ``licenses`` (``FIXED``), which the setup carries as a whole. A packaged distribution without any
text stops the build.
"""
from __future__ import annotations

import importlib.metadata
import os
import re
import sys

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "licenses")
FOLDER = "licenses"
_QT = ("LGPL-3.0.txt", "GPL-3.0.txt", "Qt-third-party.txt")
_WINRT = ("pywinrt.txt",)
FIXED = {"pyside6-essentials": _QT, "pyside6-addons": _QT, "shiboken6": _QT,   # they bring only the paid license's text
         "imageio-ffmpeg": ("ffmpeg.txt", "GPL-3.0.txt"),                      # brings its own, not ffmpeg's
         "flatbuffers": ("Apache-2.0.txt",),                                   # these bring none
         "winrt-runtime": _WINRT, "winrt-windows-foundation": _WINRT, "winrt-windows-media-control": _WINRT,
         "winrt-windows-storage-streams": _WINRT}
PYTHON = "Python-third-party.txt"
BUILD = ("pyinstaller", "pyinstaller-hooks-contrib")        # the start code of the .exe and the hooks run at its start
_NAME = r"(licen[cs]es?|copying|notice|authors|thirdpartynotices)\b[^/]*$"
_TEXT = re.compile(r"(^|/)" + _NAME + r"|/licenses/", re.I)
_TOP = re.compile(r"^[^/]+/" + _NAME, re.I)                 # onnxruntime keeps its two beside the code
_NOT_OURS = "LicenseRef-Qt-Commercial"


class Missing(Exception):
    """A part of the program without a license text."""


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def of_package(name: str) -> list[tuple[str, str]]:
    """[(path in the program folder, source file)] for one installed distribution; ``Missing`` when there is none."""
    out = [(FOLDER + "/" + n, os.path.join(HERE, n)) for n in FIXED.get(norm(name), ())]
    dist = importlib.metadata.distribution(name)
    own, beside = [], []
    for f in dist.files or []:
        path = str(f).replace("\\", "/")
        info, _, rest = path.partition(".dist-info/")
        if rest and "/" not in info:
            if _TEXT.search("/" + rest) and _NOT_OURS not in rest:
                own.append((rest.removeprefix("licenses/"), f))
        elif _TOP.match(path) and not path.endswith((".py", ".pyc")):
            beside.append((path.split("/", 1)[1], f))
    out += [("%s/%s/%s" % (FOLDER, norm(name), rest), str(dist.locate_file(f))) for rest, f in own or beside]
    out = [(to, src) for to, src in out if os.path.isfile(src) and os.path.getsize(src)]
    if not out:
        raise Missing(name)
    return out


def of_python(prefix: str = sys.base_prefix) -> list[tuple[str, str]]:
    """Python's own license (on Windows with OpenSSL, libffi, bzip2 …) and that of the code inside it."""
    lib = "python%d.%d" % sys.version_info[:2]
    for path in (os.path.join(prefix, "LICENSE.txt"), os.path.join(prefix, "lib", lib, "LICENSE.txt")):
        if os.path.isfile(path):
            return [(FOLDER + "/Python/LICENSE.txt", path), (FOLDER + "/" + PYTHON, os.path.join(HERE, PYTHON))]
    raise Missing("Python")


def packaged(*tocs) -> set[str]:
    """The distributions whose files PyInstaller put into the program (``a.pure``, ``a.binaries``, ``a.datas``)."""
    owner = {}
    for dist in importlib.metadata.distributions():
        for f in dist.files or []:
            owner[os.path.normcase(os.path.abspath(str(dist.locate_file(f))))] = norm(dist.metadata["Name"])
    paths = (os.path.normcase(os.path.abspath(entry[1])) for toc in tocs for entry in toc if entry[1])
    return {owner[p] for p in paths if p in owner}


def everything(names) -> list[tuple[str, str]]:
    """All texts for these distributions, Python and PyInstaller's parts, each once."""
    found = dict(of_python())
    for name in sorted({norm(n) for n in names} | set(BUILD)):
        found.update(of_package(name))
    return sorted(found.items())
