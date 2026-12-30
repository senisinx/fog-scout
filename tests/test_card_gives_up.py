"""FSC-0085: the graphics card's encoder gives up in the middle of an export – the CPU does it, once, and says so. ffmpeg is
the real one but for the runs with a graphics-card encoder: those end as they did on a PC with one."""
import os
import subprocess
import sys
import threading
from types import SimpleNamespace

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import clipedit, encoders, project, qt_clip  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402
import test_export_for as purposes  # noqa: E402

qapp, reg, editor, board = zoom.qapp, zoom.reg, zoom.editor, purposes.board                 # the fixtures
FF = clipedit.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
AVAIL = {"h264_qsv": True, "hevc_qsv": True, "libx264": True, "libx265": True}
INVALID = -1094995529                                                    # ffmpeg's "Invalid data found when processing input"
# as measured with h264_qsv on an Intel Arc 140V (ffmpeg 7.1)
SAID = ("[h264_qsv @ 000001ffcf550400] Invalid FrameType:0.\n[vost#0:0/h264_qsv @ 000001ffcf550080] video encoding failed\n"
        "[vost#0:0/h264_qsv @ 000001ffcf550080] Error flushing encoder: Invalid data found when processing input\n"
        "[vost#0:0/h264_qsv @ 000001ffcf550080] Task finished with error code: -1094995529 (Invalid data found when processing "
        "input)\n")
FULL = ("[out#0/mp4 @ 0000025a] Error writing trailer: No space left on device\n[vost#0:0/h264_qsv @ 0000025b] Error submitting a "
        "packet to the muxer: No space left on device\n[h264_qsv @ 0000025c] Error closing\n")
LOCKED = "[out#0/mp4 @ 0000025a] Error opening output x.mp4.tmp: Permission denied\nError opening output files: Permission denied\n"
GONE = "[in#0 @ 0000025a] Error opening input: No such file or directory\nError opening input files: No such file or directory\n"
BROKEN = "[in#0 @ 0000025a] Error opening input: Invalid data found when processing input\n"


# ---- what it was
@pytest.mark.parametrize("err, card", [(SAID, True), ("", True), ("[h264_qsv @ 1] device lost\nx: Input/output error", True),
                                       ("[vost#0:0/h264_qsv @ 1] video encoding failed", True),
                                       (FULL, False), (LOCKED, False), (GONE, False), (BROKEN, False)],
                         ids=["said", "crashed", "device lost", "failed", "full", "locked", "gone", "broken"])
def test_only_the_cards_own_failure_is_one_for_the_cpu(err, card):
    args = ["ffmpeg", "-i", "a.mkv", "-c:v", "h264_qsv", "out.mp4"]
    assert encoders.gave_up(args, 1, err) is card
    assert not encoders.gave_up(args, 0, err)
    assert not encoders.gave_up(["ffmpeg", "-i", "my_qsv", "-c:v", "libx264", "out.mp4"], 1, err)       # the CPU did it


# ---- in the editor
@pytest.fixture
def card(monkeypatch):
    """The runs of ffmpeg an export starts: ``runs`` = [encoder], ``args``; those with h264_qsv say ``err`` and end with ``rc``
    after writing half a file, ``cpu``: so do those of the CPU. ``then()`` is called at the end of the card's run."""
    state = SimpleNamespace(runs=[], args=[], err=SAID, rc=INVALID, cpu="", then=lambda: None, hangs=False)
    real = subprocess.Popen

    def popen(args, **kw):
        if "-c:v" not in args or "-progress" not in args:
            return real(args, **kw)
        enc = args[args.index("-c:v") + 1]
        state.runs.append(enc)
        state.args.append(list(args))
        err = state.err if enc.endswith("_qsv") else state.cpu
        if not err and not enc.endswith("_qsv"):
            return real(args, **kw)
        half = (f"import sys,time; open({args[-1]!r}, 'wb').write(b'half'); print('out_time_us=900000', flush=True); "
                f"time.sleep({30 if state.hangs else 0}); sys.stderr.write({err!r}); sys.stderr.flush(); "
                f"import os; os._exit({state.rc})")
        p = real([sys.executable, "-c", half], **kw)
        if enc.endswith("_qsv"):
            wait = p.communicate

            def communicate(*a, **k):
                try:
                    return wait(*a, **k)
                finally:
                    state.then()
            p.communicate = communicate
        return p
    monkeypatch.setattr(qt_clip.subprocess, "Popen", popen)
    return state


@pytest.fixture
def win(editor, qapp, tmp_path):
    """The editor with a made-up recording, a black box and three seconds of it, on a PC with Quick Sync."""
    win = editor(encoding=encoders.Encoding(hw="auto"))
    assert zoom._pump(qapp, lambda: win._avail is not None, 60)
    win._encoders_known(AVAIL)
    win.parts = [Part(0.5, 3.5)]
    win.said, win.told = [], []
    win.log = lambda text, cat="": win.said.append((text, cat))
    real = win.status.setText
    win.status.setText = lambda text, *a: (win.told.append(text), real(text, *a))
    return win


def _left(win):
    """What lies in the folder of the clips – but for the one the editor saves its project in when a test takes longer."""
    names = os.listdir(win.clips_dir) if os.path.isdir(win.clips_dir) else []
    return sorted(n for n in names if n != project.PROJECT_DIR)


def _export(qapp, win, purpose="exact"):
    win.export_for(purpose)
    purposes._done(qapp, win)


FAILED = "Export mit der Grafikkarte abgebrochen: "
TOOK_OVER = "Der Prozessor hat übernommen."


@needs_ffmpeg
def test_the_cpu_makes_the_clip_the_card_gave_up_on(win, card, qapp):
    before = win._encoding
    _export(qapp, win)
    assert card.runs == ["h264_qsv", "libx264"]
    out = win._last_out
    assert _left(win) == [os.path.basename(out)] and clipedit.probe(out, FF).duration == pytest.approx(3.0, abs=0.15)
    assert win.status.text().startswith("Gespeichert: ") and win.status.text().endswith(TOOK_OVER)
    assert [c for _t, c in win.said] == ["System", "System"] and win.said[0][0].startswith(FAILED)
    assert "Invalid data found" in win.said[0][0] and win.said[1][0].startswith("Clip gespeichert: ")
    assert win._encoding == before and win.encoding().hw == "qsv"                       # the next one is the card's again
    again = [t for t in win.told if "mit dem Prozessor" in t]
    assert again[0].startswith("Die Grafikkarte hat abgebrochen – kodiere ") and win.told.index(again[0]) > 0
    assert not qt_clip._SAVES and not qt_clip.EXPORTS._order and not win.busy.isVisible()


@needs_ffmpeg
def test_the_second_one_has_the_same_cuts_boxes_sound_and_limit(win, card, qapp, board):
    win.parts = [Part(0.5, 2.0), Part(3.0, 3.6, speed=2.0)]
    win.preview.boxes = [(0.1, 0.4, 0.2, 0.3)]
    win._censor_on, win._censor_style = True, "black"
    _export(qapp, win, "discord")
    assert card.runs == ["h264_qsv", "libx264"] and win._last_out, win.status.text()

    def rest(args):
        """The command without what the encoder's name and its own words for quality and pixels are."""
        at = args.index("-c:v")
        own, i = [], at
        while args[i].startswith("-") and args[i] in ("-c:v", "-preset", "-global_quality", "-crf"):
            i += 2
        own += args[:at] + args[i:]
        return ["yuv420p" if a == "nv12" else a for a in own]
    first, second = map(rest, card.args)
    assert first == second and "-b:v" in first and "drawbox" in " ".join(first)
    assert board() == [os.path.basename(win._last_out)]
    assert "Strg+V" in win.status.text() and win.status.text().endswith(TOOK_OVER)


@needs_ffmpeg
def test_its_progress_begins_anew_and_says_who_works(win, card, qapp):
    seen, real = [], win._save_progress

    def note(out, percent):
        real(out, percent)
        seen.append((percent, win.status.text(), len(card.runs)))
    win.bridge.handlers["save_progress"] = [note]
    win.bridge.handlers["save_again"].append(lambda out: seen.append(("again", win.busy.maximum(), len(card.runs))))
    _export(qapp, win)
    at = next(i for i, s in enumerate(seen) if s[0] == "again")
    assert seen[at][1] == 0                                                                # the bar: nothing known yet
    assert all("mit dem Prozessor" not in t for _p, t, _n in seen[:at])
    assert all(t.endswith(f"mit dem Prozessor … {p} %") for p, t, _n in seen[at + 1:])


@needs_ffmpeg
def test_both_failed_is_one_message_and_both_reasons_in_the_log(win, card, qapp):
    card.cpu = "[libx264 @ 1] broken settings\n"
    _export(qapp, win)
    assert card.runs == ["h264_qsv", "libx264"] and _left(win) == [] and win._last_out is None
    assert [c for _t, c in win.said] == ["System", "Fehler"]
    assert win.said[0][0].startswith(FAILED) and win.said[1][0] == win.status.text() == \
        "Clip nicht gespeichert: [libx264 @ 1] broken settings"


@needs_ffmpeg
@pytest.mark.parametrize("err", [FULL, LOCKED, GONE], ids=["full", "locked", "gone"])
def test_a_disk_or_a_recording_that_fails_is_not_tried_again(win, card, qapp, err):
    card.err = err
    _export(qapp, win)
    assert card.runs == ["h264_qsv"] and _left(win) == [] and [c for _t, c in win.said] == ["Fehler"]
    assert win.status.text().startswith("Clip nicht gespeichert: ") and "Prozessor" not in " ".join(win.told)


@needs_ffmpeg
def test_the_time_limit_is_no_reason_to_try_again(win, card, qapp, monkeypatch):
    card.hangs = True
    monkeypatch.setattr(clipedit, "export_timeout", lambda seconds: 1.5)
    _export(qapp, win)
    assert card.runs == ["h264_qsv"] and _left(win) == [] and "timed out" in win.status.text()


@needs_ffmpeg
def test_quitting_ends_it_in_either_try(win, card, qapp):
    card.hangs = True
    win.export_for("exact")
    assert zoom._pump(qapp, lambda: card.runs, 20)
    assert len(qt_clip.stop_saves(5)) == 1
    assert card.runs == ["h264_qsv"] and _left(win) == []
    assert [t for t, _c in win.said] == ["Clip nicht gespeichert: beim Beenden abgebrochen"]
    card.hangs, card.runs[:] = False, []
    going, export = threading.Event(), clipedit.export                      # now while the CPU begins

    def stopped(*a, **kw):
        if kw["encoding"].hw == "":
            going.set()
            qt_clip._SAVES[0].stop()
        return export(*a, **kw)
    clipedit.export = stopped
    try:
        _export(qapp, win)
    finally:
        clipedit.export = export
    assert going.is_set() and card.runs == ["h264_qsv"] and _left(win) == []
    assert win.said[-1][0].endswith("beim Beenden abgebrochen") and win.said[-2][0].startswith(FAILED)


@needs_ffmpeg
def test_a_recording_replaced_meanwhile_is_not_tried_again(win, card, qapp):
    def replaced():
        with open(win.path, "ab") as fh:
            fh.write(b"another one")
    card.then = replaced
    _export(qapp, win)
    assert card.runs == ["h264_qsv"] and _left(win) == [] and win.said[0][0].startswith(FAILED)
    assert win.status.text() == "Clip nicht gespeichert: eine Aufnahme wurde inzwischen ersetzt"


@needs_ffmpeg
def test_what_is_refused_before_it_begins_is_refused_once(win, card, qapp, monkeypatch):
    monkeypatch.setattr(clipedit, "discord_too_long", lambda seconds, mb: "zu lang")
    _export(qapp, win, "discord")
    assert card.runs == [] and win.status.text() == "Clip nicht gespeichert: zu lang"
    win._encoding_fill()
    monkeypatch.setattr(clipedit.fsops, "foreign_name", lambda p: True)
    _export(qapp, win)
    assert card.runs == [] and [c for _t, c in win.said] == ["Fehler", "Fehler"]


@needs_ffmpeg
def test_the_cpus_own_failure_is_no_reason_for_another(win, card, qapp):
    win._encoding = encoders.Encoding()
    card.cpu = SAID.replace("h264_qsv", "libx264")
    _export(qapp, win)
    assert card.runs == ["libx264"] and [c for _t, c in win.said] == ["Fehler"]


@needs_ffmpeg
def test_the_next_export_waits_for_the_second_try(win, card, qapp):
    """The queue: one after the other, each tried again for itself."""
    win.export_for("exact")
    win.export_for("youtube")
    names = [j.out for j in qt_clip._SAVES]
    assert len(names) == 2 and names[0] != names[1]
    purposes._done(qapp, win)
    assert card.runs == ["h264_qsv", "libx264"] * 2 and _left(win) == sorted(map(os.path.basename, names))
    assert [t.split(":")[0] for t, _c in win.said] == ["Export mit der Grafikkarte abgebrochen", "Clip gespeichert"] * 2


@needs_ffmpeg
def test_a_window_closed_meanwhile_still_gets_its_clip(win, editor, card, qapp):
    saved, win.on_saved = [], lambda out: saved.append(out)
    win.export_for("exact")
    editor.close(win)
    purposes._done(qapp, win)
    assert card.runs == ["h264_qsv", "libx264"] and list(map(os.path.basename, saved)) == _left(win) != []
    assert win.said[0][0].startswith(FAILED) and win.said[-1][0].startswith("Clip gespeichert: ")
