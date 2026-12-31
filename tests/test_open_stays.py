"""FSC-0086: cleaning up leaves every recording alone that is open on its page – in the small editor beside the table or the
player above the tiles, from before it is opened until it is closed. Generated recordings in a throwaway folder."""
import os
import queue
import sys
import time
from types import SimpleNamespace as N

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import obsrec  # noqa: E402
from fogscout.app_recordings import RecordingsTab  # noqa: E402

import test_kept_boxes  # noqa: E402

qapp, reg, settings = test_kept_boxes.qapp, test_kept_boxes.reg, test_kept_boxes.settings                 # the fixtures
OLD = 30 * 86400


def _recorder(folder, names, **cfg):
    """A recorder that is not started, with old farming recordings ``names``; everything in use is known."""
    r = obsrec.Recorder(lambda *_a, **_d: None)
    r.cfg, r._look_at_space = obsrec.Config(on=True, folder=str(folder), farming_days=7, **cfg), lambda **_k: None
    for n in names:
        path = os.path.join(str(folder), n)
        if not os.path.exists(path):
            with open(path, "wb") as fh:
                fh.write(b"\0" * 100)
    obsrec.save_index(str(folder), [obsrec.Recording(t=time.time() - OLD + i, file=n, farming=True, size=100)
                                    for i, n in enumerate(names)])
    r.protect(())
    return r


def _left(folder):
    return [r.file for r in obsrec.load_index(str(folder)) if os.path.exists(os.path.join(str(folder), r.file))]


def test_cleaning_up_skips_what_is_open_and_takes_it_once_it_is_closed(tmp_path):
    r = _recorder(tmp_path, ["a.mkv", "b.mkv"])
    r.protect((), [str(tmp_path / "a.mkv")])
    r._expire_farming(force=True)
    assert _left(tmp_path) == ["a.mkv"]
    r.protect(())
    r._expire_farming(force=True)
    assert _left(tmp_path) == []


def test_making_room_skips_it_too(tmp_path):
    r = _recorder(tmp_path, ["a.mkv", "b.mkv", "new.mkv"])
    r.protect((), [str(tmp_path / "a.mkv")])
    _recs, deleted = r._prune(str(tmp_path), obsrec.load_index(str(tmp_path)), 1, "new.mkv")
    assert deleted == ["b.mkv"]


def test_it_can_still_be_deleted_by_hand(tmp_path):
    """The marked recording is always open beside the table."""
    r = _recorder(tmp_path, ["a.mkv", "b.mkv"])
    r.protect((), [str(tmp_path / "a.mkv")])
    r._delete_one(obsrec.load_index(str(tmp_path))[0].t, "a.mkv", r.meant("a.mkv"))
    assert _left(tmp_path) == ["b.mkv"]


def test_what_is_waited_for_is_told_together_with_what_is_open(tmp_path):
    r = _recorder(tmp_path, ["a.mkv", "b.mkv", "c.mkv"])
    r.protect(["b.mkv"], [str(tmp_path / "a.mkv")])
    r._expire_farming(force=True)
    assert _left(tmp_path) == ["a.mkv", "b.mkv"]
    r.protect(None, [str(tmp_path / "a.mkv")])                                      # the queue is not known: nothing goes
    r._expire_farming(force=True)
    assert _left(tmp_path) == ["a.mkv", "b.mkv"]


@pytest.fixture
def page(qapp, tmp_path, settings):
    """The recordings page with the small editor of two old farming recordings, and the recorder that cleans up."""
    app = test_kept_boxes._App(tmp_path, settings)
    for n in "ab":
        test_kept_boxes.zoom._video(os.path.join(app.folder, n + ".mkv"))
    app.recorder = _recorder(app.folder, ["a.mkv", "b.mkv"])
    rows = [N(t=100.0 + i, file=n + ".mkv", marks=[], extra={}, kind="clip") for i, n in enumerate("ab")]
    made = []

    def show(w):
        old, app.host.content = app.host.content, w
        if old is not None:
            old.close()
        if w is not None:
            made.append(w)
            app.host.layout().addWidget(w)
            w.show()
    app.host.set_content = show
    yield N(app=app, a=rows[0], b=rows[1], show=show)
    for w in [*made, app.host]:
        w.close()
    test_kept_boxes.zoom._pump(qapp, lambda: False, 0.2)


@pytest.mark.skipif(test_kept_boxes.zoom.FF is None, reason="imageio-ffmpeg not installed")
@pytest.mark.parametrize("tiles", [False, True], ids=["beside the table", "above the tiles"])
def test_the_page_says_what_it_has_open_before_it_opens_it(page, qapp, monkeypatch, tiles):
    from fogscout import qt_clip
    app, real, seen = page.app, qt_clip.ClipWindow, []
    app._recs_as_tiles, app._rec_facts = lambda: tiles, lambda _r: None

    def window(path, *a, **kw):                                                     # cleaning up just before it is there
        app.recorder._expire_farming(force=True)
        seen.append(_left(app.folder))
        return real(path, *a, **kw)
    monkeypatch.setattr(qt_clip, "ClipWindow", window)
    app._rec_protect()
    win = app.beside(page.a, "rec")
    assert seen == [["a.mkv"]] and win.path.endswith("a.mkv")
    win.stop()                                                                      # paused, nothing is exported
    for _i in range(3):                                                             # the ticks of the page
        app._rec_protect()
        app.recorder._expire_farming(force=True)
    assert _left(app.folder) == ["a.mkv"]
    page.show(None)                                                                 # closed
    app._rec_protect()
    assert app.recorder._shown == frozenset()

    def gone():                                                                     # its ffmpeg may hold the file a moment longer
        app.recorder._expire_farming(force=True)
        return _left(app.folder) == []
    assert test_kept_boxes.zoom._pump(qapp, gone, 20)


@pytest.mark.skipif(test_kept_boxes.zoom.FF is None, reason="imageio-ffmpeg not installed")
def test_only_what_is_open_now_counts(page, qapp):
    app = page.app
    app.beside(page.a, "rec")
    app.beside(page.b, "rec")
    app._rec_protect()
    assert {os.path.basename(n) for n in app.recorder._shown} == {"b.mkv"}            # (ffmpeg may hold a.mkv a moment longer)


def test_a_window_that_is_gone_with_its_page_no_longer_counts():
    class Gone:
        path = "/rec/a.mkv"

        def isVisible(self):
            raise RuntimeError("deleted")
    w, sent = Gone(), []
    app = N(_clip_windows=[], recorder=N(protect=lambda *a: sent.append(a)), _rec_previews=[(N(content=w), w)])
    RecordingsTab._rec_protect(app)
    assert sent == [(frozenset(), frozenset())] and app._rec_previews == []


@pytest.mark.skipif(test_kept_boxes.zoom.FF is None, reason="imageio-ffmpeg not installed")
def test_it_counts_from_before_the_file_is_read_and_ends_with_the_preview(page, monkeypatch):
    """No tick of the page in between: reading a file takes seconds on a drive that sleeps."""
    from fogscout import clipedit
    app, real, seen, app.events = page.app, clipedit.probe, [], queue.Queue()

    def probe(path):                                                                # cleaning up while it is read
        app.recorder._expire_farming(force=True)
        seen.append(_left(app.folder))
        return real(path)
    monkeypatch.setattr(clipedit, "probe", probe)
    app.marked, app._rec_preview_t = page.a, (page.a.t, page.a.file)
    app._rec_preview_build(app.host, page.a, os.path.join(app.folder, "a.mkv"))
    _call, done, args = app.events.get(timeout=30)
    assert seen == [["a.mkv"]]
    done(*args)
    assert app.host.content.path.endswith("a.mkv") and not app._rec_opening
    assert {os.path.basename(n) for n in app.recorder._shown} == {"a.mkv"}
    app.rec_host = app.rec_top_host = N(pack_forget=lambda: None)
    app._rec_preview_clear()
    assert app.recorder._shown == frozenset()


def test_a_file_that_is_not_wanted_any_more_is_let_go(monkeypatch):
    from fogscout import clipedit
    monkeypatch.setattr(clipedit, "probe", lambda path: path)
    sent = []
    app = N(_clip_windows=[], recorder=N(protect=lambda _names, shown: sent.append(set(shown))), _probe_seq={}, events=queue.Queue())
    app._rec_protect = lambda: RecordingsTab._rec_protect(app)
    for path in ("/rec/a.mkv", "/rec/b.mkv"):                                       # the next row before the first was read
        RecordingsTab._probe_then(app, "rec", path, lambda *_a: None)
    for _i in range(2):
        _call, done, args = app.events.get(timeout=30)
        done(*args)
    assert sent == [{"/rec/a.mkv"}, {"/rec/b.mkv"}, set()]
