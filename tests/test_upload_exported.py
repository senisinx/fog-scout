"""FSC-0131: what an export of the clip editor with hidden names is for YouTube (uploadcover.exported). Only sums, no video."""
import pytest

from fogscout import clipedit, keptboxes
from fogscout.clipedit import Edit, Part
from fogscout.uploadcover import AS_SEEN, COVER, OPEN, exported

FULL, MIDDLE = (0.0, 0.0, 1.0, 1.0), (0.25, 0.25, 0.5, 0.5)
HD, WIDE = (1920, 1080), (3440, 1440)
ELSEWHERE = (0.4, 0.0, 0.2, 0.08)
BARS = (0.1279, 0.0, 0.7442, 1.0)                          # 16:9 in the middle of 3440x1440
SMALL = (0.125, 0.125, 0.75, 0.75)                         # a smaller picture with borders all around


def _names(size=HD, content=FULL):
    x, y, w, h = clipedit.names_box(size[0] * content[2], size[1] * content[3])
    return (content[0] + x * content[2], content[1] + y * content[3], w * content[2], h * content[3])


def _of(parts=(Part(0, 4),), crop=None, box=ELSEWHERE, size=HD, **kw):
    return exported(Edit(list(parts), crop), [size], lambda _src: [box], **kw)


@pytest.mark.parametrize("box", [ELSEWHERE, _names()])
@pytest.mark.parametrize("size, crop, content", [
    (HD, None, None), (HD, FULL, None), (HD, (0.001, 0.0, 0.998, 1.0), None),
    (WIDE, None, BARS), (WIDE, BARS, BARS), (WIDE, BARS, None), (WIDE, FULL, None), (HD, SMALL, SMALL), (HD, None, SMALL)])
def test_the_game_as_it_was_recorded_is_covered_by_the_upload(size, crop, content, box):
    """„Ohne schwarze Ränder“ is chosen by the editor itself: it was taken for a cut, and the names went up readable."""
    assert _of(crop=crop, size=size, content=content, box=box) == COVER


@pytest.mark.parametrize("parts, crop", [
    ([Part(0, 4)], (0.0, 0.2, 0.8, 0.8)), ([Part(0, 4, zoom=((0.0, 0.3, 0.7, 0.7),) * 2)], None),
    ([Part(0, 2), Part(2, 4, zoom=((0.0, 0.3, 0.7, 0.7),) * 2)], None), ([Part(0, 4, zoom=(FULL, MIDDLE))], None),
    ([Part(0, 4, zoom=(MIDDLE, FULL))], None), ([Part(1, 1, hold=2.0, zoom=(FULL, MIDDLE))], None)])
def test_moved_names_are_open_until_a_box_is_on_them(parts, crop):
    whole = any(not p.zoom or FULL in p.zoom for p in parts) and crop is None
    assert _of(parts, crop) == OPEN
    assert _of(parts, crop, _names()) == (COVER if whole else AS_SEEN)
    x, y, w, h = _names()
    assert _of(parts, crop, (x, y, w, h * 0.7)) == OPEN                              # the last name is free
    assert _of(parts, crop, (x, y, w, h, 0.0, 1.0)) == OPEN                          # hidden for a while only


@pytest.mark.parametrize("parts, crop", [([Part(0, 4)], (0.4, 0.2, 0.5, 0.5)), ([Part(0, 4, zoom=(MIDDLE, MIDDLE))], (0.2, 0.0, 0.6, 1.0))])
def test_a_picture_without_the_list_goes_up_as_it_is(parts, crop):
    assert _of(parts, crop) == AS_SEEN


def test_one_part_as_recorded_is_enough_to_be_covered():
    """The first one showed the list, and one zoom in the second made the whole clip count as hidden."""
    assert _of([Part(0, 2), Part(2, 4, zoom=((0.4, 0.2, 0.5, 0.5),) * 2)]) == COVER


def test_a_short_shows_what_its_layout_leaves():
    assert _of(short="blur") == OPEN and _of(short="blur", box=_names()) == AS_SEEN
    assert _of(short="crop") == AS_SEEN                                              # the middle: no list in it
    assert _of(short="crop", crop=(0.0, 0.0, 0.3164, 1.0)) == OPEN                   # 9:16 at the left edge


def test_the_names_lie_in_the_game_of_a_recording_with_borders():
    cut = (0.0, 0.3, 0.6, 0.7)
    assert _of(crop=cut, content=SMALL, box=_names()) == OPEN
    assert _of(crop=cut, content=SMALL, box=_names(HD, SMALL)) == AS_SEEN


def test_every_recording_of_a_montage_is_looked_at():
    infos = [clipedit.Info(9, *HD, 60.0, 1), clipedit.Info(9, *WIDE, 60.0, 1)]
    zoomed = [Part(0, 2, zoom=((0.4, 0.2, 0.5, 0.5),) * 2), Part(0, 2, src=1, zoom=((0.1, 0.3, 0.7, 0.7),) * 2)]

    def of(box):
        return exported(Edit(zoomed), [HD, WIDE], lambda src: keptboxes.on_picture([box], infos[0], infos[src]))
    assert of(ELSEWHERE) == OPEN and of(_names()) == AS_SEEN
