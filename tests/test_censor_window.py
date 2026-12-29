"""1.41: censor boxes for a while – [x, y, w, h, t0, t1] with t0/t1 in seconds of the recording (like the drawings'
times): the export hides them only then (ffmpeg enable, a still: in or out), the preview shows them only then, the
project keeps the window (format 8) and drops a box with a broken one, the editor sets it at the playhead."""
import os
import random
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, obsrec, project, sequence  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

FF = obsrec.ffmpeg_exe()


def test_a_box_with_a_window_hides_only_then_in_the_graph():
    always, later = [0.0, 0.0, 0.5, 0.5], [0.5, 0.5, 0.25, 0.25, 12.0, 20.0]
    assert clipedit.box_window(always) is None and clipedit.box_window(later) == (12.0, 20.0)
    assert clipedit.box_active(later, 12.0) and clipedit.box_active(later, 20.0) and not clipedit.box_active(later, 21)
    g = clipedit.censor_graph([always, later], "black", 320, 180, base=10.0)
    assert "drawbox=x=0:y=0:w=160:h=90:color=black:t=fill[c0]" in g               # no window: no enable
    assert "t=fill:enable='between(t,1.998,10.035)'[c1]" in g                     # seconds of this input (box_hides)
    g = clipedit.censor_graph([later], "pixel", 320, 180, base=15.0)
    assert "overlay=160:90:enable='between(t,0.000,5.035)'" in g                  # started inside: from 0
    assert "delogo" in clipedit.censor_graph([later], "retouch", 320, 180) and \
        ":enable='between(t,11.998,20.035)'" in clipedit.censor_graph([later], "retouch", 320, 180)
    assert "drawbox" not in clipedit.censor_graph([later], "black", 320, 180, still_at=5.0)   # a still before it
    assert "enable" not in clipedit.censor_graph([later], "black", 320, 180, still_at=15.0)   # a still inside it
    assert clipedit.boxes_in([always, later], 0, 11.96) == [always]               # ends before the window starts
    assert clipedit.boxes_in([always, later], 0, 11.99) == [always, later]        # … by less than a picture: that one is shown
    assert clipedit.boxes_in([always, later], 19, 30) == [always, later]
    assert clipedit.boxes_in([always, later], 25, 25, still=True) == [always]


def test_the_project_keeps_the_window_and_drops_a_box_with_a_broken_one():
    st = sequence.EditState([Part(0, 30)], boxes=[[0.1, 0.1, 0.2, 0.2], [0.5, 0.5, 0.2, 0.2, 4.0, 9.5]],
                            censor_on=True)
    data = project.to_dict2(project.content_dict(st, {}), "pid", {}, {}, None)
    assert data["version"] == project.CURRENT == project.VERSION8
    data["censor"]["boxes"] += [[0.1, 0.1, 0.1, 0.1, 9.0, 3.0], [0.1, 0.1, 0.1, 0.1, -1, 3],
                                [0.1, 0.1, 0.1, 0.1, "nan", 3], [0.1, 0.1, 0.1, 0.1, 3]]
    state, _e, _v, _n = project.validate(data, 30.0, [Part(0, 30)])
    assert state.boxes == [[0.1, 0.1, 0.2, 0.2], [0.5, 0.5, 0.2, 0.2, 4.0, 9.5]]
    assert project._box([0.1, 0.1, 0.2, 0.2, 1, 2]) is None                      # a crop never takes a window


@pytest.fixture(scope="module")
def clip(tmp_path_factory):
    if FF is None:
        pytest.skip("imageio-ffmpeg not installed")
    path = str(tmp_path_factory.mktemp("cw") / "2026-11-07 03-10 Coal Tower – Nurse.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "color=c=white:size=320x180:rate=30:duration=8", "-c:v", "libx264", "-preset", "veryfast",
                    "-g", "30", "-pix_fmt", "yuv420p", path], check=True, timeout=120)
    return path


def _dark(path, t, info):
    img = clipedit.frame_at(path, t, 180, info=info, ffmpeg=FF)
    return sum(img.getpixel((40, 40))) < 60                                      # inside the box's top-left corner


def test_the_export_hides_a_box_only_in_its_window_also_after_a_cut_and_in_a_still(clip, tmp_path):
    info = clipedit.probe(clip, FF)
    box = [0.0, 0.0, 0.5, 0.5, 4.0, 6.0]                                         # seconds 4–6 of the recording
    edit = clipedit.Edit([Part(3.0, 7.0), Part(5.0, 5.0, hold=1.0), Part(1.0, 2.0)])
    out = str(tmp_path / "w.mp4")
    ok, why = clipedit.export(clip, edit, out, "exact", FF, info=info, censor=[box], censor_style="black")
    assert ok, why
    oi = clipedit.probe(out, FF)
    assert not _dark(out, 0.5, oi)                                               # recording 3.5 s: not yet
    assert _dark(out, 2.0, oi)                                                   # recording 5.0 s: hidden
    assert not _dark(out, 3.6, oi)                                               # recording 6.6 s: over
    assert _dark(out, 4.5, oi)                                                   # the still shows 5.0 s: hidden
    assert not _dark(out, 5.5, oi)                                               # recording 1.5 s: never


def test_the_compact_cut_hides_a_box_only_in_its_window(clip, tmp_path):
    info = clipedit.probe(clip, FF)
    out = str(tmp_path / "c.mp4")
    ok, why = clipedit.cut(clip, 2.0, 6.0, out, "exact", FF, info=info, censor=[[0.0, 0.0, 0.5, 0.5, 4.0, 5.0]],
                           censor_style="black")
    assert ok, why
    oi = clipedit.probe(out, FF)
    assert not _dark(out, 1.0, oi) and _dark(out, 2.5, oi) and not _dark(out, 3.6, oi)


# ---- FSC-0039: every picture is told by its number – no name is left bare for a frame at either end of a window
RATES = {"30": "30", "50": "50", "59.94": "60000/1001", "60": "60"}


def _numbered(path, rate, seconds=2.4):
    """A recording whose pictures carry their number (eight bits, lower half), white above – one key frame at the start."""
    lum = "if(lt(Y,40),235,if(bitand(N,pow(2,floor(X/40))),235,16))"
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"nullsrc=size=320x80:rate={rate}:duration={seconds},geq=lum='{lum}':cb=128:cr=128",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", path],
                   check=True, timeout=120)
    return path


def _number(img):
    return sum(1 << k for k in range(8) if img.convert("L").getpixel((img.width * (40 * k + 20) // 320, img.height * 3 // 4)) > 125)


@pytest.fixture(scope="module", params=[(k, r) for k in ("mp4", "mkv", "remuxed") for r in ("24", "30", "30000/1001", "50", "60",
                                                                                           "60000/1001", "120")],
                ids=lambda p: "-".join(p).replace("/", "_"))
def numbered(request, tmp_path_factory):
    """(file, its frame rate). An .mkv keeps whole milliseconds, an .mp4 made from it as well, one of its own does not."""
    kind, rate = request.param
    folder = tmp_path_factory.mktemp("numbered")
    path = _numbered(str(folder / ("a.mp4" if kind == "mp4" else "a.mkv")), rate)
    if kind == "remuxed":
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", path, "-c", "copy", str(folder / "b.mp4")],
                       check=True, timeout=120)
        path = str(folder / "b.mp4")
    return path, clipedit.probe(path, FF)


def test_a_picture_is_the_one_its_number_names(numbered):
    """The number is what the editor keeps a picture under: under its neighbour's it came back for another second, and a
    box from there on left it bare. On a picture's own second, right beside it and anywhere between."""
    path, info = numbered
    fps, r = info.fps, random.Random(60)
    seconds = [k / fps for k in (5, 8, 11, 14, 20)] + [k / fps + d for k in (5, 11) for d in (0.0004, -0.0004)]
    for t in seconds + [r.uniform(0.0, 0.9) for _ in range(3)]:
        got = [(k, _number(img)) for k, img in clipedit.frames_from(path, t, 3, 80, info, FF)]
        assert got == [(clipedit.frame_key(t, fps) + i,) * 2 for i in range(3)], t
    for t in seconds[1:7:2]:
        assert _number(clipedit.frame_at(path, t, 80, info, FF)) == clipedit.frame_key(t, fps), t


@pytest.mark.parametrize("fps", [0.0, 24.0, 29.97, 50.0, 60.0, 144.0])
def test_a_picture_is_never_looked_for_before_a_box_reaches_it(fps):
    """Also where the pictures are not evenly apart: one that much earlier would be bare under a box from that second on."""
    r = random.Random(7)
    for t in [0.0, 1.0, 1 / 3] + [r.uniform(0.0, 4000.0) for _ in range(500)]:
        assert max(0.0, t - clipedit.BOX_EDGE_S) <= clipedit.picture_seek(t, fps) <= t + 0.5 / (fps or 30.0)


def _pictures(path):
    from PIL import Image
    raw = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-i", path, "-an", "-fps_mode", "passthrough", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True, check=True, timeout=120).stdout
    return [Image.frombytes("L", (320, 80), raw[i:i + 25600]) for i in range(0, len(raw), 25600)]


@pytest.mark.parametrize("shared", [False, True], ids=["own input", "shared input"])
@pytest.mark.parametrize("rate", RATES)
def test_a_box_that_begins_where_a_scene_ends_hides_the_last_picture(tmp_path, monkeypatch, rate, shared):
    """A scene that ends between two pictures showed the next one too, and a box that begins right there was left out. FSC-0080:
    that picture is not written any more – in a clip of one scene as in a montage whose scenes share an input for want of
    room – and the box counts as before, should it ever come along."""
    path = _numbered(str(tmp_path / "n.mkv"), RATES[rate])
    info, out = clipedit.probe(path, FF), str(tmp_path / "o.mp4")
    if shared:
        monkeypatch.setattr(clipedit, "CMD_MAX", 1)                              # never room: one input for all scenes
    for a, b in ((12, 28), (15, 40), (31, 58)):                                   # from after picture a to before picture b
        start, end, first = (a + 0.2) / info.fps, (b - 0.2) / info.fps, b
        box = [0.8, 0.0, 0.2, 0.4, first / info.fps, 2.4]
        # the whole picture as a crop: the export takes its filter graph for one scene too, not cut()
        edit = clipedit.Edit([Part(0.0, 0.1), Part(start, end)] if shared else [Part(start, end)], crop=(0.0, 0.0, 1.0, 1.0))
        assert not edit.simple()
        for how in ("export", "cut") if not shared else ("export",):
            ok, why = (clipedit.export(path, edit, out, "exact", FF, censor=[box], censor_style="black")
                       if how == "export" else
                       clipedit.cut(path, start, end, out, "exact", FF, censor=[box], censor_style="black"))
            assert ok, why
            assert _number(_pictures(out)[-1]) == first - 1, (how, start, end)
        assert clipedit.boxes_in([box], start, end, fps=info.fps) == [box]


@pytest.mark.parametrize("ending", ["mkv", "mp4"])
@pytest.mark.parametrize("rate", RATES)
def test_a_window_hides_the_picture_it_was_set_on(tmp_path, rate, ending):
    """„Ab hier“ and „Bis hier“ on the picture the editor shows at a second (frame_at: the first at or after it), anywhere
    between two frames, also at the very start of a clip (0.4996: ffmpeg is told 0.500): the export hides that picture – and at most one more beside it."""
    path = _numbered(str(tmp_path / f"n.{ending}"), RATES[rate])
    info = clipedit.probe(path, FF)
    fps = info.fps
    nows = [0.49, 0.4996, 0.5 + 40 / fps, 0.5 + 40.03 / fps, 0.5 + 40.5 / fps, 1.21, 1.21 + 0.98 / fps, 1.5 + 0.2 / fps]
    shown = [_number(clipedit.frame_at(path, t, 80, info=info, ffmpeg=FF)) for t in nows]
    boxes = [[k * 20 / 320, 0.0, 16 / 320, 0.4, *w] for k, w in enumerate([(0.0, t) for t in nows] + [(t, 2.4) for t in nows])]
    wrong = []
    for way, parts in (("cut", [(0.4996, 2.0)]), ("clips", [(0.4996, 1.21), (1.21, 2.0)])):
        out = str(tmp_path / f"{way}.mp4")
        ok, why = clipedit.export(path, clipedit.Edit([Part(*p) for p in parts]), out, "exact", FF, info=info, censor=boxes,
                                  censor_style="black")
        assert ok, why
        pictures = [(_number(p), [p.getpixel((k * 20 + 8, 14)) < 125 for k in range(len(boxes))]) for p in _pictures(out)]
        assert len({n for n, _hid in pictures}) >= 1.45 * fps
        for n, hid in pictures:
            for k, (t, at) in enumerate(zip(nows, shown)):
                until, since = hid[k], hid[k + len(nows)]
                if until != (n <= at) and n != at + 1:
                    wrong.append((way, "until", round(t, 4), at, n, until))
                if since != (n >= at) and n != at - 1:
                    wrong.append((way, "from", round(t, 4), at, n, since))
    assert not wrong, "\n".join(map(str, wrong))


@pytest.mark.parametrize("way", ["forwards", "backwards", "cut"])
@pytest.mark.parametrize("ending", ["mkv", "mp4"])
@pytest.mark.parametrize("rate", RATES)
def test_no_picture_of_a_window_is_bare_at_the_edge_of_a_clip(tmp_path, rate, ending, way):
    """Clips that begin or end within 1.2 ms of a frame, in steps of 0.1 ms, with windows that begin or end there: ffmpeg is
    told milliseconds and may read that frame or not – every picture in the file that lies in a window is hidden."""
    path = _numbered(str(tmp_path / f"n.{ending}"), RATES[rate], 1.4)
    info = clipedit.probe(path, FF)
    fps, k = info.fps, int(info.fps)
    at, steps = k / fps, [d / 10000 for d in range(-12, 13)]
    windows = [w for d in (0.0, -0.0004, -0.0001, 0.0001, 0.0004) for w in ((at + d, 9.0), (0.0, at + d), (at + d, at + d + 0.0005))]
    boxes = [[i * 20 / 320, 0.0, 16 / 320, 0.4, *w] for i, w in enumerate(windows)]
    clips = [Part(at - 0.1301, at + d, reverse=way == "backwards") for d in steps] + \
        [Part(at + d, at + 0.1301, reverse=way == "backwards") for d in steps]
    pictures = []
    for i, edit in enumerate([[c] for c in clips[::3]] if way == "cut" else [clips[:25], clips[25:]]):
        out = str(tmp_path / f"o{i}.mp4")
        ok, why = clipedit.export(path, clipedit.Edit(edit), out, "exact", FF, info=info, censor=boxes, censor_style="black")
        assert ok, why
        pictures += _pictures(out)
    seen = set()
    for picture in pictures:
        n = _number(picture)
        seen.add(n)
        for i, (t0, t1) in enumerate(windows):
            hid = picture.getpixel((i * 20 + 8, 14)) < 125
            assert hid or not t0 - 1e-6 <= n / fps <= t1 + 1e-6, (n, windows[i], "bare")
            assert not hid or t0 - 1.01 / fps < n / fps < t1 + 2.01 / fps, (n, windows[i], "hidden")
    assert {k - 1, k, k + 1} <= seen


def test_a_clip_ends_before_the_picture_that_begins_at_its_end(tmp_path):
    """ffmpeg is told milliseconds: a clip up to 1.01667 s went to 1.017 – one picture more than was asked for."""
    path = _numbered(str(tmp_path / "n.mp4"), "60")
    out, end = str(tmp_path / "o.mp4"), 61 / 60
    ok, why = clipedit.cut(path, 0.0, end, out, "exact", FF, info=clipedit.probe(path, FF), censor=[[0.0, 0.0, 0.2, 0.4, end, 2.4]],
                           censor_style="black")
    assert ok, why
    assert _number(_pictures(out)[-1]) == 60
    assert clipedit.boxes_in([[0.0, 0.0, 0.2, 0.4, end, 2.4]], 0.0, end, fps=60.0)              # it would be hidden all the same


# ---- the editor
@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


def test_the_editor_limits_the_marked_box_at_the_playhead_with_undo(qapp, clip, tmp_path):
    import time
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), sound=False)
    win.show()
    deadline = time.time() + 30
    while time.time() < deadline and win.preview._img is None:
        qapp.processEvents()
        time.sleep(0.01)

    def goto(t):                                                                  # and its picture is there: that one counts
        win.goto(t)
        end = time.time() + 30
        while time.time() < end and (win.preview.shown is None or win.preview.shown.t != t):
            qapp.processEvents()
            time.sleep(0.01)
        assert win.preview.shown.t == t
    try:
        saved = []
        win.on_setting = lambda k, v: saved.append((k, v))
        win.preview.add_box([0.0, 0.0, 0.5, 0.5])
        goto(3.0)
        win.box_from_here()
        assert win.preview.boxes[0] == [0.0, 0.0, 0.5, 0.5, 3.0, pytest.approx(info_len(win))]
        goto(5.0)
        win.box_until_here()
        assert win.preview.boxes[0] == [0.0, 0.0, 0.5, 0.5, 3.0, 5.0]
        assert "0:05" in win.status.text()
        assert ("clip_censor_boxes", []) in saved                                 # a window is not for the next clip
        win.preview.set_now(6.0)
        assert not clipedit.box_active(win.preview.boxes[0], win.preview.now)
        win.undo()
        assert win.preview.boxes[0][4:] == [3.0, pytest.approx(info_len(win))]
        win.box_always()
        assert win.preview.boxes[0] == [0.0, 0.0, 0.5, 0.5]
        goto(0.0)
        win.box_until_here()                                                      # nothing before the start
        assert win.preview.boxes[0] == [0.0, 0.0, 0.5, 0.5]
    finally:
        win.close()


def info_len(win):
    return float(win.info.duration)


def test_played_backwards_the_preview_hides_the_pictures_the_export_hides(qapp, tmp_path):
    """FSC-0039: the second of the picture played backwards was one frame late – box and drawing came on another picture."""
    import time
    from PIL import Image
    from PySide6.QtGui import QImage
    from fogscout import annotate, qt_editor
    path = _numbered(str(tmp_path / "n.mkv"), "30")
    win = qt_editor.EditorWindow(path, [], str(tmp_path / "Clips"), sound=False)
    win.show()

    def until(done):
        end = time.time() + 60
        while time.time() < end and not done():
            qapp.processEvents()
            time.sleep(0.002)
        return done()
    seen = {}
    try:
        assert until(lambda: win.preview._img is not None and win.history is not None)
        state = win._state()
        state.parts, state.boxes, state.censor_on = [Part(0.0, 2.0, 0.5, reverse=True)], [[0.0, 0.0, 0.2, 0.4, 1.0, 2.0]], True
        state.censor_style = "black"
        state.shapes = [annotate.Shape("line", [(0.45, 0.2), (0.75, 0.2)], "#000000", 0.2, t0=1.0, t1=2.0)]
        win._apply(state)
        real = win.preview.set_frame

        def set_frame(img, *a, **k):
            real(img, *a, **k)
            if win.playing:
                now, img = win.preview.now, img.convertToFormat(QImage.Format_RGB888)
                pil = Image.frombytes("RGB", (img.width(), img.height()), bytes(img.constBits()), "raw", "RGB",
                                      img.bytesPerLine())
                seen[_number(pil)] = (clipedit.box_active(win.preview.boxes[0], now), win.preview.shapes[0].shown_at(now))
        win.preview.set_frame = set_frame
        win.toggle_play()
        assert until(lambda: not win.playing)
        del win.preview.set_frame
        assert {28, 29, 30, 31} <= set(seen) and len(seen) > 40
        out = str(tmp_path / "back.mp4")
        ok, why = clipedit.export(path, clipedit.Edit(win.parts, shapes=win.preview.shapes), out, "exact", FF, censor=win.preview.boxes,
                                  censor_style="black")
        assert ok, why
    finally:
        win.close()
    hidden = {_number(p): (p.getpixel((30, 14)) < 125, p.getpixel((160, 16)) < 125) for p in _pictures(out)}
    assert {28, 29, 30, 31} <= set(hidden)
    assert {n: (hidden[n], got) for n, got in seen.items() if n in hidden and hidden[n] != got} == {}


@pytest.mark.parametrize("back", [False, True], ids=["forwards", "backwards"])
@pytest.mark.parametrize("rate", RATES)
def test_the_seconds_for_a_box_reach_the_picture_the_player_shows(qapp, tmp_path, monkeypatch, rate, back):
    """Every picture of the player against the playhead of its moment: as long as it is on the screen, the seconds „Ab hier“ and
    „Bis hier“ take have it inside (box_hides) – clips beginning and ending between two frames."""
    import types
    from fogscout import qt_clip, qt_editor
    path = _numbered(str(tmp_path / "n.mp4"), RATES[rate])
    info = clipedit.probe(path, FF)
    monkeypatch.setattr(clipedit, "time", types.SimpleNamespace(monotonic=lambda: 0.0))         # no picture is ever late
    outside, count = [], 0
    for start, end in ((0.2071, 2.088), (0.1234, 1.71), (0.3576, 1.3383), (0.0166, 1.0049)):
        shown = []
        clipedit.FramePlayer(path, start, info, lambda t, img: shown.append((t, _number(img))), lambda: None, end=end, ffmpeg=FF,
                             speed=1e9, reverse=back).run()
        count += len(shown)
        for t, n in shown:
            at = end - (t - start) if back else t
            win = types.SimpleNamespace(_src_info=lambda _p: info,
                                        preview=types.SimpleNamespace(shown=qt_clip.Shown(t, head=at)))
            since, until = qt_editor.EditorWindow._box_now(win)
            if not clipedit.box_hides([0, 0, 1, 1, since, 9.0], info.fps)[0] <= n / info.fps \
                    <= clipedit.box_hides([0, 0, 1, 1, 0.0, until], info.fps)[1]:
                outside.append((start, end, round(t, 4), n))
    assert count > 100 and outside == []


@pytest.mark.parametrize("back", [False, True], ids=["forwards", "backwards"])
@pytest.mark.parametrize("rate", RATES)
def test_a_box_set_after_a_pause_hides_the_picture_shown_then(qapp, tmp_path, rate, back):
    """The player shows 30 pictures a second of the recording's 50 or 60, backwards from an end between two frames: its clock
    is up to two frames beside the picture. „Bis hier“ and „Ab hier“ hide the picture on the screen – while it plays, at
    once after the pause and when the picture of the playhead has come."""
    import time
    from PIL import Image
    from PySide6.QtGui import QImage
    from fogscout import qt_editor
    path = _numbered(str(tmp_path / "n.mkv"), RATES[rate])
    win = qt_editor.EditorWindow(path, [], str(tmp_path / "Clips"), sound=False)
    win.show()

    def until(done, seconds=60):
        end = time.time() + seconds
        while time.time() < end and not done():
            qapp.processEvents()
            time.sleep(0.002)
        return done()

    def shown():
        img = win.preview._img.convertToFormat(QImage.Format_RGB888)
        return _number(Image.frombytes("RGB", (img.width(), img.height()), bytes(img.constBits()), "raw", "RGB",
                                       img.bytesPerLine()))
    found = []

    def set_both(when):
        for button in (win.box_until_here, win.box_from_here):
            win.preview.set_boxes([[0.0, 0.0, 0.2, 0.4]])
            win.preview.selected = 0
            button()
            found.append((when, button.__name__, shown(), win.preview.boxes[0][4:]))
    try:
        assert until(lambda: win.preview._img is not None and win.history is not None)
        state = win._state()
        state.parts, state.censor_on = [Part(0.2071, 2.088, 0.5, reverse=back)], True
        win._apply(state)
        for pos, pause in ((0.9, win.toggle_play), (2.3, win.shuttle_stop)):
            win.toggle_play()
            assert until(lambda: win.pos > pos and win.playing)
            set_both("playing")
            pause()
            assert not win.playing and win._key_shown is None                     # no key picture of seconds before in between
            set_both("paused")
            before = win.preview._img
            assert until(lambda: win.preview._img is not before, 20), "no picture of the playhead"
            assert win._box_now() == (win._src_pos(), win._src_pos())           # from here on exactly the playhead
            set_both("loaded")
        out = str(tmp_path / "o.mp4")
        ok, why = clipedit.export(path, clipedit.Edit(win.parts), out, "exact", FF, censor_style="black",
                                  censor=[[i * 20 / 320, 0.0, 16 / 320, 0.4, *f[3]] for i, f in enumerate(found)])
        assert ok, why
    finally:
        win.close()
    bare = {(_number(p), i) for p in _pictures(out) for i in range(len(found)) if p.getpixel((i * 20 + 8, 14)) >= 125}
    assert not [f for i, f in enumerate(found) if (f[2], i) in bare]
