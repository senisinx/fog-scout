"""1.57.192: measuring a size never moves an animated map back to its first frame."""
from PIL import Image

from fogscout import overlay_win32 as ow


class _Root:
    def __init__(self):
        self.jobs = []

    def after(self, ms, fn):
        self.jobs.append((ms, fn))
        return len(self.jobs)

    def after_cancel(self, job):
        pass


class _Overlay(ow.PictureOverlay):
    def _push(self, *a):
        return None


def _frames():
    return [(Image.new("RGBA", (400, 300), (c, 0, 0, 255)), 200) for c in (60, 120, 180)]


def _overlay():
    root = _Root()
    ov = _Overlay(root)
    ov.set_map("animated.webp", "Gideon", frames=_frames())      # frames given: nothing is loaded
    ov._shown = True
    ov.set_timer("0:05")
    return ov, root


def test_measuring_other_sizes_keeps_the_frame_on_display():
    ov, root = _overlay()
    ov.render(400)
    assert ov._frame_i == 0 and root.jobs                  # the animation runs
    ov._next_frame()
    assert ov._frame_i == 1                                # the second frame is on the screen
    ov.set_timer("0:06")
    ov._ping = 48                                          # the lines change: fit_room measures again
    h = ov.fit_room(400, 200)
    assert h < 400 and ov._frame_i == 1
    ov.render(400, push=False)
    assert ov._frame_i == 1
    ov.render(400)                                         # the size on the screen again: it goes on
    assert ov._frame_i == 1


def test_a_new_size_or_map_on_the_screen_starts_from_the_first_frame():
    ov, root = _overlay()
    ov.render(400)
    ov._next_frame()
    ov.render(300)                                         # another size shown
    assert ov._frame_i == 0
    ov._next_frame()
    ov._frames = _frames()
    ov._base_key = ov._key = None
    ov._forget_sizes()                                     # another map (set_map)
    ov.render(300)
    assert ov._frame_i == 0
