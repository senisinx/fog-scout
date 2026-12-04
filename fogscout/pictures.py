"""1.57.150 (red-team round RT-01): the one place that opens a picture file with Pillow.

Pillow picks the decoder by the file's content, never by its name, and tries every format it knows: an EPS file
called ``map.webp`` went to the EPS decoder, which starts a program named ``gswin64c`` found through ``PATH`` – the
user's PATH holds folders any program of the user may write to, and the installed program runs as administrator
(reproduced with a stand-in on PATH: thumbnails, the map on the overlay, the cover of the song playing). The files
come from folders the user's programs write (the data folder, Steam's screenshots) and from the media session.

``open_picture`` names the formats the program works with; anything else is no picture (UnidentifiedImageError, an
OSError – what the callers already catch for a broken file). Every ``Image.open`` of the package goes through
here (guard ``tests/test_pictures.py``)."""
from __future__ import annotations

# what the dialogs offer and the program writes itself (catalog.IMAGE_EXT, thumbnails, covers); a JPEG with several
# pictures (MPO) still opens – Pillow's JPEG decoder hands it on itself
FORMATS = ("PNG", "JPEG", "WEBP", "GIF", "BMP")


def open_picture(fp):
    """``PIL.Image.open(fp)`` for these formats only (a path or a file object; lazy like Image.open)."""
    from PIL import Image                # here: some callers load Pillow only when they have a picture
    return Image.open(fp, formats=FORMATS)
