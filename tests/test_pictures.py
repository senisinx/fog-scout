"""1.57.150 (red-team round RT-01): a file under a picture's name is decoded only as one of the formats the program
works with – never by a decoder that starts another program."""
import ast
import io
import os
import sys

import pytest
from PIL import Image, UnidentifiedImageError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from fogscout import media, overlay, pictures, thumbs  # noqa: E402

EPS = b"%!PS-Adobe-3.0 EPSF-3.0\n%%BoundingBox: 0 0 64 64\n%%EndComments\n0 0 64 64 rectfill\nshowpage\n%%EOF\n"


@pytest.fixture
def no_ghostscript(monkeypatch):
    """Any way to Ghostscript fails the test: the search for the program and its start."""
    from PIL import EpsImagePlugin

    def reached(*_a, **_k):
        raise AssertionError("the EPS decoder was reached")

    monkeypatch.setattr(EpsImagePlugin, "has_ghostscript", reached)
    monkeypatch.setattr(EpsImagePlugin, "Ghostscript", reached)


def _eps(tmp_path, name):
    p = tmp_path / name
    p.write_bytes(EPS)
    return str(p)


def test_pillow_itself_takes_an_eps_file_under_a_pictures_name(tmp_path):
    """Why the list is needed: the decoder follows the content, not the name."""
    with Image.open(_eps(tmp_path, "map.webp")) as im:
        assert im.format == "EPS"


@pytest.mark.parametrize("name", ["map.webp", "icon.png", "shot.jpg", "anim.gif", "old.bmp"])
def test_an_eps_file_under_a_pictures_name_is_no_picture(tmp_path, no_ghostscript, name):
    with pytest.raises(UnidentifiedImageError):
        pictures.open_picture(_eps(tmp_path, name))
    with pytest.raises(OSError):                       # what the callers catch for a broken file
        pictures.open_picture(io.BytesIO(EPS))


def test_the_loaders_that_ran_the_decoder_refuse_the_file(tmp_path, no_ghostscript):
    """The three places the probe started the stand-in from: thumbnails (maps page, screenshots, clips), the map
    shown when it is detected, the cover of the song playing."""
    with pytest.raises(OSError):
        thumbs.thumbnail(_eps(tmp_path, "a.jpg"), (200, 120))
    with pytest.raises(OSError):
        overlay.load_frames(_eps(tmp_path, "x.webp"), 0)
    assert media.decode_cover(EPS) is None


@pytest.mark.parametrize("fmt", pictures.FORMATS)
def test_the_formats_of_the_program_still_open(tmp_path, fmt):
    p = str(tmp_path / ("p." + fmt.lower()))
    Image.new("RGB", (8, 6), (200, 30, 30)).save(p, format=fmt)
    with pictures.open_picture(p) as im:
        assert im.format == fmt and im.size == (8, 6)
        im.convert("RGBA")


def test_every_picture_of_the_package_is_opened_through_the_list():
    """No ``Image.open`` (or ``open`` taken from PIL) outside pictures.py – a new place would bring every decoder
    of Pillow back."""
    pkg = os.path.join(ROOT, "fogscout")
    bad = []
    for name in sorted(os.listdir(pkg)):
        if not name.endswith(".py") or name == "pictures.py":
            continue
        tree = ast.parse(open(os.path.join(pkg, name), encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr == "open" and \
                    isinstance(node.value, ast.Name) and node.value.id in ("Image", "PIL"):
                bad.append(f"{name}:{node.lineno}")
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("PIL") and \
                    any(a.name == "open" for a in node.names):
                bad.append(f"{name}:{node.lineno}")
    assert not bad, bad
    src = open(os.path.join(pkg, "pictures.py"), encoding="utf-8").read()
    assert "Image.open(fp, formats=FORMATS)" in src


def test_the_packaged_program_does_not_carry_the_eps_decoder():
    """1.57.151: beside the list – the decoder that starts a program is left out of the .exe (Pillow skips a
    decoder it cannot import)."""
    spec = open(os.path.join(ROOT, "installer", "fogscout.spec"), encoding="utf-8").read()
    assert 'excludes=["tkinter", "PIL.EpsImagePlugin"]' in spec
