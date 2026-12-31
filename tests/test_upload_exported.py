"""FSC-0131: which export of the clip editor the upload can cover, and that every other one hides all places of names itself."""
import pytest

from fogscout import clipedit, uploadcover
from fogscout.clipedit import Edit, Info, Part
from fogscout.uploadcover import as_recorded

FULL, MIDDLE = (0.0, 0.0, 1.0, 1.0), (0.25, 0.25, 0.5, 0.5)
HD, WIDE = (1920, 1080), (3440, 1440)
BARS = (0.1279, 0.0, 0.7442, 1.0)                          # 16:9 in the middle of 3440x1440
SMALL = (0.125, 0.125, 0.75, 0.75)                         # a smaller picture with borders all around


@pytest.mark.parametrize("size, crop, content", [
    (HD, None, None), (HD, FULL, None), (HD, (0.001, 0.0, 0.998, 1.0), None),
    (WIDE, None, BARS), (WIDE, BARS, BARS), (WIDE, BARS, None), (WIDE, FULL, None), (HD, SMALL, SMALL), (HD, None, SMALL)])
def test_the_game_as_it_was_recorded_is_left_to_the_upload(size, crop, content):
    """„Ohne schwarze Ränder“ is chosen by the editor itself: it was taken for a cut, and the names went up readable."""
    assert as_recorded(Edit([Part(0, 2), Part(3, 4, speed=2.0)], crop), size, content)


@pytest.mark.parametrize("edit", [
    Edit([Part(0, 4)], (0.0, 0.06, 0.94, 0.94)), Edit([Part(0, 4)], (0.3, 0.0, 0.3164, 1.0)), Edit([Part(0, 4, zoom=(MIDDLE, MIDDLE))]),
    Edit([Part(0, 2), Part(2, 4, zoom=(FULL, MIDDLE))]), Edit([Part(0, 2), Part(0, 2, src=1)], sources=["a", "b"])])
def test_whatever_moves_the_names_hides_them_itself(edit):
    assert not as_recorded(edit, HD)


def test_the_places_are_hidden_on_every_recording_before_it_is_zoomed():
    infos = [Info(9, *HD, 60.0, 1), Info(9, *WIDE, 60.0, 1)]
    edit = Edit([Part(0, 2, zoom=(MIDDLE, MIDDLE)), Part(0, 2, src=1), Part(3, 4)], (0.1, 0.0, 0.8, 1.0), sources=["a", "b"])
    places = {0: [(0.1, 0.2, 0.3, 0.4)], 1: [(0.5, 0.6, 0.1, 0.1)]}

    def graph(censor, places):
        return clipedit.edit_graph(edit, infos[0], "exact", censor=censor, censor_style="black", infos=infos, places=places)[0]
    got = graph([(0.0, 0.0, 0.05, 0.05)], places)
    said = [got[got.index(f"[vt{i}];"):got.index(f"[vc{i}];")] for i in range(3)]               # each part, before its zoom
    a, b = ("x={}:y={}:w={}:h={}".format(*clipedit.box_px(p[0], *size)) for p, size in ((places[0], HD), (places[1], WIDE)))
    assert [a in s for s in said] == [True, False, True] and [b in s for s in said] == [False, True, False]
    assert got.index("[vc0];") < got.index("[vz0];") < got.index("[vcr0];")
    assert graph([(0.0, 0.0, 0.05, 0.05)], None) == graph([(0.0, 0.0, 0.05, 0.05)], {})


def test_the_places_of_an_export_are_those_of_an_upload(monkeypatch):
    monkeypatch.setattr(uploadcover, "look", lambda *a: (HD, [FULL, SMALL]))
    got = uploadcover.export_places("a.mkv", 9.0, "ffmpeg", None)
    assert got == uploadcover.places((), *HD, [FULL, SMALL]) and len(got) >= 4
