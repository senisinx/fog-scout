"""FSC-0099: a recording that is not made by OBS names its audio tracks (obsrec.Named). What is switched off is never in an instant
clip, an export or an upload, and nothing is guessed from the number of the tracks. Tones made by ffmpeg, one per source; nothing
here records, and nothing goes up."""
import itertools
import json
import os
import shutil
from types import SimpleNamespace

import pytest

from fogscout import clipedit, obsrec
from test_export_for import _heard
from test_obsrec import FakeObs, _drain, _fake_ffmpeg, _instant, _recorder
from test_sound_sources import _add, _asked, _open, _rec, _yes
from test_upload_editor import _pump
from test_upload_queue import Desk
from test_upload_review import _set_up
from test_ytupload import FF, _Sound, _sent, needs_ffmpeg
import test_sound_sources
import test_upload_queue
import test_ytupload

obs, app, qapp = test_sound_sources.obs, test_sound_sources.app, test_sound_sources.qapp
fake, small = test_ytupload.fake, test_upload_queue.small
TONE = {"pc": 500, "discord": 900, "mic": 1500}
NAMES = tuple(TONE)
SETS = [c for n in (1, 2, 3) for c in itertools.combinations(NAMES, n)]
CHOICES = [c for n in range(5) for c in itertools.combinations(obsrec.SOURCES, n)]
Named = obsrec.Named


def _ids(v):
    return "+".join(v) or "none" if isinstance(v, tuple) else None


def _meant(names, chosen):
    """What may be heard of a recording with the tracks ``names``, said without the code under test."""
    ok = {"discord": "discord" in chosen, "mic": "mic" in chosen, "pc": "dbd" in chosen and "other" in chosen}
    return [s for s in names if ok[s]]


def _made(path, names, titles=True, seconds=3):
    """A recording with one tone per track, called as the recorder of one's own calls them."""
    tones = [a for s in names for a in ("-f", "lavfi", "-i", f"sine=frequency={TONE[s]}:duration={seconds}")]
    args = [a for k, s in enumerate(names) for a in ("-map", f"{k + 1}:a", *(
        (f"-metadata:s:a:{k}", f"title={obsrec.TRACK_TITLE}{s}") if titles else ()))]
    rc, err = obsrec._run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=duration={seconds}:size=160x90:rate=30", *tones,
                           "-map", "0:v", *args, "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                           str(path)], timeout=60)
    assert rc == 0, err
    return str(path)


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """names -> such a recording, made once."""
    folder, have = tmp_path_factory.mktemp("named"), {}

    def get(names, titles=True):
        key = tuple(names), titles
        if key not in have:
            have[key] = _made(folder / f"{'-'.join(names)}-{titles}.mkv", names, titles)
        return have[key]
    return get


def _tones(path, k=None):
    """The sources heard in ``path`` (or in its audio track ``k``)."""
    if k is not None:
        one = f"{path}.{k}.wav"
        rc, err = obsrec._run([FF, "-v", "error", "-y", "-i", path, "-map", f"0:a:{k}", one], timeout=60)
        assert rc == 0, err
        path = one
    elif clipedit.probe(path, FF).audio_tracks == 0:
        return []
    return [s for s, tone in TONE.items() if _heard(path, tone) > -35]


def _own(app, made, name, names, says="same", titles=True):
    """A recording in the index with the tracks ``names``; ``says``: what the index calls them (None: no entry at all)."""
    path = os.path.join(app.folder, name)
    shutil.copyfile(made(names, titles), path)
    if says is not None:
        app.recs.append(obsrec.Recording(t=100.0 + len(app.recs), file=name, label="Coal Tower",
                                         extra={"own": list(names if says == "same" else says)}))
        obsrec.save_index(app.folder, app.recs)
    return path


def _shown(win):
    boxes = win.strip.sources if getattr(win, "sharing", False) else win.mix_boxes
    return {k: b.text() for k, b in boxes.items() if b.isVisibleTo(win)}


def _saved(qapp, app, win, asked=False):
    n = len(app.saved)
    win.save()
    assert bool(_asked(win)) is asked, _asked(win)
    if asked:
        _yes(win)
    assert _pump(qapp, lambda: len(app.saved) > n), win.status.text()
    return os.path.join(app.folder, app.saved[-1]["key"].rel)


# ---- what the names say
@pytest.mark.parametrize("value, want", [
    (["pc", "discord", "mic"], NAMES), (["mic"], ("mic",)), (["mix", "pc", "mic"], ("mix", "pc", "mic")), ([], ()), (None, ()), ("pc", ()), (7, ()),
    (["pc", "pc"], ()), (["pc", "mix"], ()), (["dbd"], ()), (["pc", 3], ()), ([["pc"]], ()), ({"pc": 1}, ())])
def test_only_a_list_of_known_names_says_something(value, want):
    got = obsrec.named(value)
    assert isinstance(got, Named) and got == want and got                         # also an empty one: it is no recording of OBS


@pytest.mark.parametrize("n", range(7))
@pytest.mark.parametrize("names", [(), ("pc",), ("pc", "discord", "mic")], ids=_ids)
def test_names_that_do_not_fit_the_file_are_never_replaced_by_the_order_obs_has(n, names):
    mask, off = Named(names), {**dict.fromkeys(obsrec.EVERY_SOURCE, 1.0), "discord": 0.0}
    if n == len(names) and n:
        return
    assert obsrec.track_sources(n, mask) == {} and not obsrec.tracks_fit(n, obsrec.SOURCES, mask)
    assert obsrec.clip_sound_args(n, obsrec.SOURCES, mask)[0] == ["-map", "0:v", "-an"]
    assert not obsrec.edited_sound(n, off, ("round", mask), mask)
    if n:
        assert obsrec.heard_anyway(n, off, mask) == ["discord"]
        with pytest.raises(obsrec.SoundUnknown, match="round"):
            obsrec.one_sound("round", n, obsrec.SOURCES, mask)


@pytest.mark.parametrize("mask, proof, sure", [
    (NAMES, NAMES, True), (NAMES, ("mic", "discord", "pc"), False), (("mic", "discord", "pc"), NAMES, False), ((), NAMES, False), (NAMES, (), False),
    (NAMES, 0, False), (NAMES, 7, False), (7, NAMES, False), (0, NAMES, False)])
def test_the_sound_of_an_edit_is_certain_only_by_the_names_the_index_has(mask, proof, sure):
    mask, proof = (Named(v) if isinstance(v, tuple) else v for v in (mask, proof))
    assert obsrec.edited_sound(3, {**dict.fromkeys(obsrec.EVERY_SOURCE, 1.0), "discord": 0.0}, ("round", proof), mask) is sure


@pytest.mark.parametrize("chosen", CHOICES, ids=_ids)
@pytest.mark.parametrize("names", SETS, ids=_ids)
def test_every_choice_for_every_recording(names, chosen):
    mask, n, want = Named(names), len(names), _meant(names, chosen)
    maps, codec = obsrec.clip_sound_args(n, chosen, mask)
    taken = {int(a.split(":")[2]) for a in maps if a.startswith("0:a:")}
    assert "0" not in maps and "0:a" not in maps and "0:a?" not in maps or n == 1
    if n > 1:
        assert {names[i] for i in taken} == set(want)
    assert ("-an" in maps) is (not want)
    assert obsrec.clip_tracks(n, chosen, mask) == (("mix", *want) if len(want) > 1 else tuple(want))
    assert obsrec.clip_certain(n, chosen, mask) is (bool(want) or not chosen)
    assert obsrec.whole_fits(n, chosen, mask) is (want == list(names))
    if want:
        got = obsrec.one_sound("round", n, chosen, mask)
        used = {names[i] for i in range(n) if got and f"0:a:{i}" in (got[0] or got[1])}
        assert got is None and n == 1 or used == set(want)
    else:
        with pytest.raises(obsrec.SoundUnknown, match="own" if chosen else "none"):
            obsrec.one_sound("round", n, chosen, mask)


# ---- the instant clip
def _f8(obs, app, monkeypatch, src, says, wanted, ffmpeg=True):
    """An instant clip of the buffer ``src`` by the real ffmpeg: (event, the clips of the index)."""
    obs.record_dir = app.folder
    r, posted = _set_up(obs, app.folder, clip_sources=wanted)
    monkeypatch.setattr(r, "_written_tracks", lambda c: says)
    real = r._save_replay

    def save(c):
        path = real(c)
        shutil.copyfile(src, path)
        return path
    monkeypatch.setattr(r, "_save_replay", save)
    if not ffmpeg:
        monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: None)
    _drain(posted)
    r._instant_clip({"label": "Coal Tower"})
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    app.clips = obsrec.load_clips(obsrec.clips_dir(app.folder))
    return d, app.clips


REAL = [(("pc", "discord", "mic"), obsrec.SOURCES), (("pc", "discord", "mic"), ("dbd", "other", "mic")), (("pc", "discord", "mic"), ("dbd",)),
        (("pc", "discord", "mic"), ("dbd", "discord", "mic")), (("pc", "discord", "mic"), ("dbd", "other")), (("pc", "discord", "mic"), ()),
        (("pc", "mic"), obsrec.SOURCES), (("pc", "mic"), ("mic",)), (("pc", "discord"), ("dbd", "other")), (("discord", "mic"), ("dbd", "mic")),
        (("pc",), obsrec.SOURCES), (("pc",), ("dbd", "discord")), (("mic",), ("dbd", "other"))]


@needs_ffmpeg
@pytest.mark.parametrize("names, wanted", REAL, ids=_ids)
def test_an_instant_clip_has_the_mix_first_and_nothing_that_is_off(obs, app, monkeypatch, made, names, wanted):
    d, [c] = _f8(obs, app, monkeypatch, made(names), Named(names), wanted)
    want = _meant(names, wanted)
    order = ([want] if len(want) > 1 else []) + [[s] for s in want]
    n = clipedit.probe(d["path"], FF).audio_tracks
    assert d["ok"] and not d["whole"] and [_tones(d["path"], k) for k in range(n)] == order
    silent = bool(wanted) and not want
    assert (c.mix, c.quiet, c.own, c.tracks) == (not silent, silent, (["mix"] if len(want) > 1 else []) + want, 0)
    assert (d["mix"], d.get("quiet", False), d.get("own", False)) == (not silent, silent, silent)
    if want:                                                                      # and the file itself says so too
        assert clipedit.probe(d["path"], FF).titles == tuple(c.own)
        info = obsrec._run([FF, "-hide_banner", "-i", d["path"]], timeout=30)[1]
        assert [b"(default)" in line for line in info.splitlines() if b": Audio:" in line] == [True] + [False] * (n - 1)


@needs_ffmpeg
@pytest.mark.parametrize("says", [(), ("pc", "mic"), ("mic",)], ids=_ids)
def test_an_instant_clip_of_unknown_tracks_has_no_sound(obs, app, monkeypatch, made, says):
    d, [c] = _f8(obs, app, monkeypatch, made(NAMES), Named(says), ("dbd", "other"))
    assert clipedit.probe(d["path"], FF).audio_tracks == 0
    assert (c.mix, c.quiet, c.own) == (False, True, []) and d["quiet"] and d["own"]


@needs_ffmpeg
@pytest.mark.parametrize("wanted, kept", [(obsrec.SOURCES, True), (("dbd", "other", "mic"), False), ((), False)], ids=["all", "no discord", "none"])
def test_an_uncut_buffer_is_a_clip_only_when_nothing_in_it_is_off(obs, app, monkeypatch, made, wanted, kept):
    """Without ffmpeg nobody can count the tracks: such a buffer never is one."""
    monkeypatch.setattr(obsrec.Recorder, "_cut_clip", lambda *a, **k: (None, 0.0))
    d, clips = _f8(obs, app, monkeypatch, made(NAMES), Named(NAMES), wanted)
    assert d["ok"] is kept and len(clips) == kept
    left = [f for f in os.listdir(app.folder) if f.endswith((".mkv", ".mp4"))]
    assert len(left) == (not kept)                                                # nothing is lost: it stays where it was


@needs_ffmpeg
def test_without_ffmpeg_the_buffer_is_no_clip(obs, app, monkeypatch, made):
    d, clips = _f8(obs, app, monkeypatch, made(NAMES), Named(NAMES), ("dbd", "other"), ffmpeg=False)
    assert not d["ok"] and clips == [] and [f for f in os.listdir(app.folder) if f.endswith(".mkv")]


def test_the_event_of_an_obs_clip_has_nothing_new(tmp_path, monkeypatch):
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=5, mask=31)
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    [line] = (tmp_path / "Clips" / obsrec.CLIPS_INDEX).read_text(encoding="utf-8").splitlines()
    assert d["ok"] and "own" not in d and "own" not in json.loads(line)


def test_a_silent_clip_of_a_recording_of_ones_own_says_why():
    from fogscout.app_settings import CLIP_QUIET_OWN, SettingsTab
    logs, shown, sent = [], [], []
    app = SimpleNamespace(settings={"youtube_on": True}, _yt_ready=lambda: True, _yt_takes_clips=lambda: True, _clip_toast=lambda *a: shown.append(a),
                          _log=lambda text, *a: logs.append(text), _rec_card_clip_saved=lambda f: None, _rec_dirty=False,
                          _yt_auto_clip=lambda name, *a, **k: sent.append(name))
    SettingsTab._rec_event(app, "clip", {"ok": True, "whole": False, "quiet": True, "own": True, "file": "a.mp4", "path": "a.mp4", "seconds": 30})
    assert not sent and logs.count(CLIP_QUIET_OWN) == 1 and shown[0][1] == CLIP_QUIET_OWN


# ---- the index
@pytest.mark.parametrize("tracks, extra", [(Named(NAMES), {"own": list(NAMES)}), (Named(), {"own": []}), (31, {"tracks": 31}), (0, {})])
def test_a_round_keeps_the_names(obs, tmp_path, monkeypatch, tracks, extra):
    r, _posted = _set_up(obs, str(tmp_path))
    monkeypatch.setattr(r, "_written_tracks", lambda c: tracks)
    r._begin({"t": 100.0, "label": "Coal Tower", "role": "killer"})
    r._finish({})
    [entry] = obsrec.load_index(str(tmp_path))
    assert {k: v for k, v in entry.extra.items() if k in ("own", "tracks")} == extra
    assert ("sources" in entry.extra) is ("own" not in extra)


@pytest.mark.parametrize("reaches, joins, own", [(True, True, NAMES), (False, True, ()), (False, False, NAMES)], ids=["known", "older", "not joined"])
def test_a_round_joined_with_an_older_pre_roll_names_no_tracks(tmp_path, monkeypatch, reaches, joins, own):
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", _fake_ffmpeg(ok=joins)[0])
    monkeypatch.setattr(obsrec.Recorder, "_written_tracks", lambda self, c: Named(NAMES))
    monkeypatch.setattr(obsrec.Recorder, "_reaches", staticmethod(lambda *a, **k: reaches))
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, _posted = _recorder(obs, str(tmp_path), pre=True, merge=True)
        r._begin({"t": 1.0, "label": "A"})
        r._finish({})
    finally:
        obs.stop()
    [rec] = obsrec.load_index(str(tmp_path))
    assert rec.extra["own"] == list(own) and bool(rec.pre) is (not joins)


def test_an_entry_nobody_can_prove_names_no_tracks_and_stays_a_recording_of_ones_own():
    for extra, left in (({"own": ["pc"]}, {"own": []}), ({"tracks": 31}, {}), ({}, {})):
        entry = obsrec.Recording(t=1.0, file="a.mkv", extra=dict(extra))
        obsrec.Recorder._unproven(entry)
        assert entry.extra == {**left, "adopted": True}


def test_a_clip_keeps_the_names_and_one_of_obs_gets_no_new_word(tmp_path):
    cdir = str(tmp_path)
    obsrec.save_clips(cdir, [obsrec.Clip(file="a.mp4", own=["mix", "pc", "mic"], mix=True), obsrec.Clip(file="b.mp4", tracks=31), obsrec.Clip(file="c.mp4", own=[])])
    lines = [json.loads(x) for x in (tmp_path / obsrec.CLIPS_INDEX).read_text(encoding="utf-8").splitlines()]
    assert [x.get("own", "-") for x in lines] == [["mix", "pc", "mic"], "-", []]
    assert [obsrec.clip_mask(c) for c in obsrec.load_clips(cdir)] == [("mix", "pc", "mic"), 31, ()]


# ---- the windows
@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
@pytest.mark.parametrize("names", SETS, ids=_ids)
def test_the_switches_are_those_of_the_tracks_there_are(qapp, app, made, names, compact):
    win = _open(qapp, app, _own(app, made, "a.mkv", names), compact)              # Discord is off
    if compact:
        win.share_btn.click()
    labels = {"pc": "PC-Ton", "discord": "Discord", "mic": "Mikrofon"}
    assert _shown(win) == {s: labels[s] for s in names}
    assert win.mix() == {s: 0.0 if s == "discord" else 1.0 for s in names}
    assert not win.clip_sound.isVisibleTo(win) and "OBS" not in " ".join(win.mix_boxes[s].toolTip() for s in names) + win.mix_hint.text()


@needs_ffmpeg
@pytest.mark.parametrize("names, on", [(NAMES, ("pc", "mic")), (NAMES, ("mic",)), (NAMES, ("pc", "discord", "mic")), (("pc", "discord"), ("pc",)), (("mic",), ("mic",)),
                                       (("discord",), ())], ids=_ids)
def test_an_export_has_what_is_switched_on(qapp, app, made, names, on):
    win = _open(qapp, app, _own(app, made, "a.mkv", names))
    for s in names:
        win.mix_boxes[s].setChecked(s in on)
    out = _saved(qapp, app, win)
    assert _tones(out) == [s for s in names if s in on] and app.saved[-1]["mix"] is True


@needs_ffmpeg
@pytest.mark.parametrize("off", [("dbd",), ("other",), ("dbd", "other"), ()], ids=_ids)
def test_the_sound_of_the_pc_starts_off_when_the_game_or_the_background_is(qapp, app, made, off):
    app.settings["clip_mix_on"] = {s: s not in off for s in obsrec.SOURCES}
    path = _own(app, made, "a.mkv", NAMES)
    win = _open(qapp, app, path)
    assert win.mix_boxes["pc"].isChecked() is (not off) and "pc" not in win._mix_on
    if off:
        assert _tones(_saved(qapp, app, win)) == ["discord", "mic"]
        win.mix_boxes["pc"].setChecked(True)                                       # chosen itself: that counts from now on
        assert app.settings["clip_mix_on"] == {**{s: s not in off for s in obsrec.SOURCES}, "pc": True}
        assert _open(qapp, app, path).mix_boxes["pc"].isChecked()


@needs_ffmpeg
def test_a_window_with_an_obs_recording_stores_no_new_word(qapp, app, tmp_path):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 31))
    win.mix_boxes["mic"].setChecked(False)
    assert set(win.mix_boxes) == set(obsrec.SOURCES) == set(app.settings["clip_mix_on"]) == set(win._mix_on) and set(win.mix()) == set(obsrec.SOURCES)


@needs_ffmpeg
@pytest.mark.parametrize("first", ["own", "obs"])
def test_a_montage_of_both_kinds_leaves_out_what_is_off_in_each(qapp, app, tmp_path, made, first):
    paths = {"own": _own(app, made, "own.mkv", NAMES), "obs": _rec(app, tmp_path, "obs.mkv", 31)}
    win = _open(qapp, app, paths.pop(first))
    _add(qapp, win, *paths.values())
    assert set(_shown(win)) == set(obsrec.EVERY_SOURCE)
    win.mix_boxes["pc"].setChecked(False)
    win.mix_boxes["dbd"].setChecked(False)
    win.mix_boxes["other"].setChecked(False)
    assert _tones(_saved(qapp, app, win)) == ["mic"]                                # Discord is off from the start


@needs_ffmpeg
@pytest.mark.parametrize("kind", ["round", "clip"])
def test_a_file_without_an_entry_is_read_by_its_own_names_and_proves_nothing(qapp, obs, app, monkeypatch, made, kind):
    if kind == "round":
        path = _own(app, made, "a.mkv", NAMES, says=None)
    else:
        path = _f8(obs, app, monkeypatch, made(NAMES), Named(NAMES), obsrec.SOURCES)[0]["path"]
        app.clips = []
        obsrec.save_clips(obsrec.clips_dir(app.folder), [])
    win = _open(qapp, app, path)
    assert set(_shown(win)) == set(NAMES) and win.mix()["discord"] == 0.0
    assert _tones(_saved(qapp, app, win)) == ["pc", "mic"] and app.saved[-1]["mix"] is False


@needs_ffmpeg
def test_a_file_that_names_only_some_of_its_tracks_says_nothing(tmp_path):
    path = _made(tmp_path / "a.mkv", NAMES)
    half = str(tmp_path / "b.mkv")
    obsrec._run([FF, "-v", "error", "-y", "-i", path, "-map", "0", "-c", "copy", "-metadata:s:a:1", "title=x", half], timeout=60)
    assert clipedit.probe(path, FF).titles == NAMES and clipedit.probe(half, FF).titles == ()


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_a_recording_of_ones_own_with_unknown_tracks_opens_silent(qapp, app, made, compact):
    """The index says it is one, but not which track is whose: its file is not asked over the index. The sound comes back by hand."""
    win = _open(qapp, app, _own(app, made, "a.mkv", NAMES, says=()), compact)
    if compact:
        win.share_btn.click()
    assert _shown(win) == {} and win._muted
    out = _saved(qapp, app, win)
    assert _tones(out) == []
    (win.strip.sound if compact else win.clip_sound).click()
    assert win.mix_hint.text() == "Welche Tonspur was enthält, ist hier nicht bekannt. Zu hören ist die erste."
    assert _tones(_saved(qapp, app, win)) == ["pc"] and app.saved[-1]["mix"] is False


@needs_ffmpeg
def test_a_montage_of_nothing_but_unknown_tracks_asks_too(qapp, app, made):
    """No switches at all here: the first track of each is taken, and nobody knows that Discord is not on it."""
    win = _open(qapp, app, _own(app, made, "a.mkv", NAMES, says=()))
    _add(qapp, win, _own(app, made, "b.mkv", NAMES, says=("mic",)))
    win._muted = False
    n = len(app.saved)
    win.save()
    assert all(f in _asked(win) for f in ("a.mkv", "b.mkv", "Discord")) and "Mikrofon" not in _asked(win) and len(app.saved) == n


@needs_ffmpeg
def test_a_montage_asks_about_a_recording_whose_tracks_are_not_known(qapp, app, tmp_path, made):
    win = _open(qapp, app, _rec(app, tmp_path, "a.mkv", 31))
    _add(qapp, win, _own(app, made, "b.mkv", NAMES, says=()))
    n = len(app.saved)
    win.save()
    assert "b.mkv" in _asked(win) and "Discord" in _asked(win) and len(app.saved) == n


# ---- the upload
@needs_ffmpeg
@pytest.mark.parametrize("names, wanted", [(n, w) for n, w in REAL if w], ids=_ids)
def test_a_round_goes_up_with_what_is_chosen_or_stays_here(fake, tmp_path, made, names, wanted):
    s, want = _Sound(tmp_path, made(names), rel="r.mkv", sources=wanted), _meant(names, wanted)
    s.add(kind="round", tracks=Named(names))
    s.tick(until=lambda: s.told("failed"))
    if want:
        got = _sent(fake, tmp_path)
        assert clipedit.probe(got, FF).audio_tracks == 1 and _tones(got) == want
    else:
        assert fake.inserts == 0 and "PC-Ton" in str(s.told("failed"))
    assert s.copies() == []


@needs_ffmpeg
@pytest.mark.parametrize("says", [Named(), Named(("pc", "mic")), 0], ids=["unknown", "does not fit", "no word"])
def test_a_round_without_a_fitting_entry_stays_here_whatever_its_file_says(fake, tmp_path, made, says):
    s = _Sound(tmp_path, made(NAMES), rel="r.mkv")
    s.add(kind="round", tracks=says)
    s.tick(until=lambda: s.told("failed"))
    assert fake.inserts == 0 and len(s.told("failed")) == 1


def test_a_waiting_round_is_proven_by_the_index_after_a_restart(small, tmp_path):
    d = Desk(tmp_path, one_sound=True)
    d.index("round", "r.mkv", extra={"own": list(NAMES)})
    d.up.add(d.job("r.mkv", kind="round", tracks=Named(NAMES)))
    d.up.set_state(True, obsrec.SOURCES, d.folder)                                # (it waits)
    d.tick()
    d.up.flush()
    d2 = Desk(tmp_path, one_sound=True)
    [job] = d2.up.jobs
    assert not d2.up.held()
    d2.up._proof(job)
    assert job.tracks == NAMES and isinstance(job.tracks, Named)


def test_two_entries_that_differ_prove_nothing(small, tmp_path):
    d = Desk(tmp_path, one_sound=True)
    os.makedirs(d.folder, exist_ok=True)
    job = d.job("r.mkv", kind="round")
    for second, proven in (({"own": list(NAMES)}, NAMES), ({"own": ["pc", "mic", "discord"]}, 0), ({"tracks": 7}, 0), ({}, 0)):
        job.known = False
        obsrec.save_index(d.folder, [obsrec.Recording(t=1.0, file="r.mkv", extra={"own": list(NAMES)}), obsrec.Recording(t=2.0, file="r.mkv", extra=second)])
        d.up._proof(job)
        assert job.tracks == proven
