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
TONE = {"pc": 500, "dbd": 700, "other": 1200, "discord": 900, "mic": 1500}
NAMES = ("pc", "discord", "mic")
SETS = [c for names in (NAMES, ("dbd", "discord", "mic")) for n in (1, 2, 3) for c in itertools.combinations(names, n)]
CHOICES = [c for n in range(5) for c in itertools.combinations(obsrec.SOURCES, n)]
Named = obsrec.Named


def _ids(v):
    return "+".join(v) or "none" if isinstance(v, tuple) else None


def _meant(names, chosen):
    """What may be heard of a recording with the tracks ``names``, said without the code under test."""
    ok = {"dbd": "dbd" in chosen, "other": "other" in chosen, "discord": "discord" in chosen, "mic": "mic" in chosen, "pc": "dbd" in chosen and "other" in chosen}
    return [s for s in names if ok[s]]


def _ticks(chosen):
    """``chosen`` as the settings say it (clip_choice): the PC's sound has a switch of its own, the background says nothing of it."""
    pc = "dbd" in chosen and "other" in chosen
    return (*(s for s in chosen if s != "other" or not pc), *(("pc",) if pc else ()))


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
    (["pc", "pc"], ()), (["pc", "mix"], ()), (["dbd", "mic"], ("dbd", "mic")), (["dbd", "other"], ("dbd", "other")), (["else"], ()), (["pc", 3], ()), ([["pc"]], ()), ({"pc": 1}, ())])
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


@pytest.mark.parametrize("names, chosen, heard", [(("dbd", "mic"), ("pc", "mic"), {1}), (("mix", "dbd", "mic"), ("pc", "mic"), {2}),
                                                  (("dbd", "mic"), ("pc", "dbd", "mic"), {0, 1}), (("pc", "mic"), ("dbd", "mic"), {1})])
def test_the_pcs_switch_says_nothing_of_a_round_with_the_games_sound(names, chosen, heard):
    """It is hidden then and keeps its value: the game's sound went into the upload though it was off."""
    flt, out = obsrec.one_sound("round", len(names), chosen, Named(names))
    assert {i for i in range(3) if f"0:a:{i}" in flt + out} == heard


# ---- the instant clip
def _f8(obs, app, monkeypatch, src, says, wanted, ffmpeg=True, ticks=_ticks):
    """An instant clip of the buffer ``src`` by the real ffmpeg: (event, the clips of the index)."""
    obs.record_dir = app.folder
    r, posted = _set_up(obs, app.folder, clip_sources=ticks(wanted))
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
        (("dbd", "discord", "mic"), ("dbd", "mic")), (("dbd", "mic"), ("discord", "other")), (("dbd",), obsrec.SOURCES),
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
    labels = {"pc": "PC-Ton", "dbd": "Spiel", "discord": "Discord", "mic": "Mikrofon"}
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
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_a_recording_without_any_sound_opens_and_is_saved_like_that(qapp, app, made, compact):
    """All three switched off: a picture alone, nothing to choose and nothing to ask. Beside one with sound it has none either."""
    win = _open(qapp, app, _own(app, made, "a.mkv", ()), compact)
    assert not win._has_sound and _shown(win) == {} and win.mix_hint.text() == "Diese Aufnahme hat keinen Ton."
    assert _tones(_saved(qapp, app, win)) == []
    if not compact:
        _add(qapp, win, _own(app, made, "b.mkv", ("pc", "mic")))
        n = len(app.saved)
        win.save()
        assert not _asked(win) and _pump(qapp, lambda: len(app.saved) > n), win.status.text()
        assert _tones(os.path.join(app.folder, app.saved[-1]["key"].rel)) == ["pc", "mic"]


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
    s, want = _Sound(tmp_path, made(names), rel="r.mkv", sources=_ticks(wanted)), _meant(names, wanted)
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


# ---- what a clip made in the editor has in its sound
def _clip_row(app, name):
    [c] = [c for c in obsrec.load_clips(obsrec.clips_dir(app.folder)) if c.file == name]
    return c


def _kept(app, path):
    """The clip exported last, in the index of the clips as the program writes it."""
    e = app.saved[-1]
    app.clips.append(obsrec.Clip(file=os.path.basename(path), t=500.0 + len(app.clips), mix=e["mix"], within=e["within"]))
    obsrec.save_clips(obsrec.clips_dir(app.folder), app.clips)
    return path


@needs_ffmpeg
def test_a_clip_with_the_sound_of_the_pc_is_asked_about_when_that_is_off(qapp, app, tmp_path, made):
    app.settings["clip_mix_on"] = dict.fromkeys(obsrec.SOURCES, True)
    win = _open(qapp, app, _own(app, made, "a.mkv", ("pc", "mic")))
    clip = _kept(app, _saved(qapp, app, win))
    assert app.saved[-1]["mix"] is True and _clip_row(app, os.path.basename(clip)).within == ["pc", "mic"]
    win = _open(qapp, app, _own(app, made, "b.mkv", NAMES))
    _add(qapp, win, clip)
    _add(qapp, win, _rec(app, tmp_path, "obs.mkv", 31))
    out = _saved(qapp, app, win)
    assert app.saved[-1]["mix"] is True and app.saved[-1]["within"] == list(NAMES) and "pc" in _tones(out)
    win.mix_boxes["pc"].setChecked(False)
    n = len(app.saved)
    win.save()
    assert os.path.basename(clip) in _asked(win) and "PC-Ton" in _asked(win) and "b.mkv" not in _asked(win) and len(app.saved) == n
    _yes(win)
    assert _pump(qapp, lambda: len(app.saved) > n)
    assert app.saved[-1]["mix"] is False and app.saved[-1]["within"] == list(NAMES)      # it is in there still


@needs_ffmpeg
def test_what_is_off_in_an_export_is_not_said_to_be_in_it(qapp, app, tmp_path, made):
    win = _open(qapp, app, _own(app, made, "a.mkv", NAMES))
    _saved(qapp, app, win)
    assert app.saved[-1]["within"] == ["pc", "mic"]                                       # Discord is off from the start
    win = _open(qapp, app, _rec(app, tmp_path, "obs.mkv", 31))
    _saved(qapp, app, win)
    assert app.saved[-1]["within"] is None


@pytest.mark.parametrize("n, mix, mask, within, want", [
    (3, {"pc": 1.0, "discord": 0.0, "mic": 0.5}, Named(NAMES), (), ("pc", "mic")), (3, {"pc": 1.0}, Named(("pc", "mic")), (), obsrec.NAMED_SOURCES), (3, None, Named(), (), obsrec.NAMED_SOURCES),
    (2, {"dbd": 1.0, "mic": 0.0}, Named(("dbd", "mic")), (), ("dbd",)),
    (3, dict.fromkeys(obsrec.EVERY_SOURCE, 0.0), Named(NAMES), (), ()), (0, None, Named(), (), ()), (1, None, 31, ("pc",), ("pc",)), (5, {"dbd": 1.0}, 31, (), ()),
    (1, {"dbd": 0.0}, 31, ("pc",), ())])
def test_what_is_in_the_sound_taken_of_a_file(n, mix, mask, within, want):
    assert obsrec.own_within(n, mix, mask, within) == want


def test_a_clip_says_what_is_in_it_only_when_there_is_something_to_say(tmp_path):
    row = {"within": ["pc"]}
    obsrec.save_clips(str(tmp_path), [obsrec.Clip(file="a.mp4", t=1.0), obsrec.Clip(file="b.mp4", t=2.0, **row)])
    a, b = (tmp_path / obsrec.CLIPS_INDEX).read_text(encoding="utf-8").splitlines()
    assert "within" not in json.loads(a) and json.loads(b)["within"] == ["pc"]
    assert [obsrec.clip_within(c) for c in obsrec.load_clips(str(tmp_path))] == [(), ("pc",)]
    assert obsrec.clip_within(SimpleNamespace(within=["x"])) == obsrec.clip_within(SimpleNamespace(within="pc")) == obsrec.NAMED_SOURCES      # unreadable: anything


@pytest.mark.parametrize("off, sure", [({}, True), ({"pc": 0.0}, False), ({"mic": 0.0}, False)], ids=["all on", "pc off", "mic off"])
def test_a_clip_is_no_proof_when_something_in_it_is_off(off, sure):
    mix = {**dict.fromkeys(obsrec.EVERY_SOURCE, 1.0), **off}
    assert obsrec.edited_sound(1, mix, ("clip", True, 31, ("pc",)), 31) is sure


def test_a_round_may_have_its_mix_first():
    """Test round 1.65. What is off stays out all the same: it is taken from the tracks behind."""
    mask = obsrec.round_tracks({"own": ["mix", "pc", "mic"]})
    assert mask == Named(("mix", "pc", "mic")) and obsrec.track_sources(3, mask) == {"pc": 1, "mic": 2}
    flt, _out = obsrec.one_sound("round", 3, ("dbd", "other"), mask)
    assert "0:a:1" in flt + _out and "0:a:0" not in flt + _out and "0:a:2" not in flt + _out


# ---- what is on the tracks is not known any more
def _forgotten(app):
    """A second entry of the same file says something else."""
    first = app.recs[0]
    app.recs.append(obsrec.Recording(t=first.t + 50, file=first.file, label="Coal Tower", extra={"own": ["mic", "discord"]}))
    obsrec.save_index(app.folder, app.recs)


@needs_ffmpeg
@pytest.mark.parametrize("compact", [False, True], ids=["editor", "compact"])
def test_what_was_off_stays_out_when_the_tracks_are_not_known_any_more(qapp, app, made, compact):
    win = _open(qapp, app, _own(app, made, "a.mkv", ("discord", "mic")), compact)
    assert win.mix() == {"discord": 0.0, "mic": 1.0} and not win._muted
    _forgotten(app)
    assert _tones(_saved(qapp, app, win)) == [] and not win.clip_sound.isChecked()
    win.clip_sound.click()                                                                # by hand, as when it was opened so
    assert _tones(_saved(qapp, app, win)) == ["discord"] and app.saved[-1]["mix"] is False


@needs_ffmpeg
def test_nothing_was_off_so_the_first_track_is_heard_on(qapp, app, made):
    app.settings["clip_mix_on"] = dict.fromkeys(obsrec.SOURCES, True)
    win = _open(qapp, app, _own(app, made, "a.mkv", ("discord", "mic")))
    _forgotten(app)
    assert _tones(_saved(qapp, app, win)) == ["discord"]


def _loaded(win, extra):
    """What _apply_data does with a project of the same clips."""
    win._apply_project_extra(extra)
    win._apply(win._state())


@needs_ffmpeg
@pytest.mark.parametrize("was_off", [False, True], ids=["only in the project", "in the settings too"])
def test_a_project_with_something_off_is_silent_when_the_tracks_are_not_known_any_more(qapp, app, made, was_off):
    app.settings["clip_mix_on"] = dict.fromkeys(obsrec.SOURCES, True)                     # only the project has it off
    win = _open(qapp, app, _own(app, made, "a.mkv", ("discord", "mic")))
    win.mix_boxes["discord"].setChecked(False)
    extra = win._project_extra()
    assert "muted" not in extra
    _forgotten(app)
    app.settings["clip_mix_on"] = {**dict.fromkeys(obsrec.SOURCES, True), "discord": not was_off}
    win = _open(qapp, app, os.path.join(app.folder, "a.mkv"))
    assert win._muted is was_off
    _loaded(win, extra)
    assert win._muted and not win.clip_sound.isChecked()                                  # at once, not only in what is saved
    assert _tones(_saved(qapp, app, win)) == [] and not win.clip_sound.isChecked()


@needs_ffmpeg
def test_the_sound_brought_back_by_hand_after_opening_such_a_project_stays(qapp, app, made):
    app.settings["clip_mix_on"] = dict.fromkeys(obsrec.SOURCES, True)
    win = _open(qapp, app, _own(app, made, "a.mkv", ("discord", "mic")))
    win.mix_boxes["discord"].setChecked(False)
    extra = win._project_extra()
    _forgotten(app)
    app.settings["clip_mix_on"] = dict.fromkeys(obsrec.SOURCES, True)
    win = _open(qapp, app, os.path.join(app.folder, "a.mkv"))
    _loaded(win, extra)
    win.clip_sound.click()
    assert _tones(_saved(qapp, app, win)) == ["discord"] and win.clip_sound.isChecked()


# ---- the instant clip keeps the buffer when the wanted sound is not in it
def _buffers(app):
    return [f for f in os.listdir(app.folder) if f.endswith(".mkv")]


@needs_ffmpeg
@pytest.mark.parametrize("says, unread, wanted, stays", [
    (NAMES, True, ("dbd", "other", "mic"), True), ((), False, ("mic",), True), (("pc", "mic"), False, ("mic",), True), (NAMES, True, (), False), ((), False, (), False),
    (NAMES, False, ("dbd", "other", "mic"), False), (("pc", "discord", "mic"), False, ("dbd",), False)],
    ids=["not read", "not known", "does not fit", "not read, silent on purpose", "not known, silent on purpose", "all is well", "none of the chosen"])
def test_a_clip_without_the_wanted_sound_does_not_cost_the_buffer(obs, app, monkeypatch, made, says, unread, wanted, stays):
    if unread:
        monkeypatch.setattr(obsrec, "audio_tracks", lambda *a, unread=0, **k: unread)
    d, [c] = _f8(obs, app, monkeypatch, made(NAMES), Named(says), wanted)
    assert d["ok"] and _buffers(app) == ([d["kept"]] if stays else []) and ("kept" in d) is stays
    assert (_tones(d["path"]) == []) is (wanted != ("dbd", "other", "mic") or stays)
    if stays:
        assert _tones(os.path.join(app.folder, d["kept"])) or clipedit.probe(os.path.join(app.folder, d["kept"]), FF).audio_tracks == 3


@needs_ffmpeg
def test_a_buffer_of_which_nothing_is_known_and_that_is_not_cut_is_named(obs, app, monkeypatch, made):
    monkeypatch.setattr(obsrec.Recorder, "_cut_clip", lambda *a, **k: (None, 0.0))
    d, clips = _f8(obs, app, monkeypatch, made(NAMES), Named(), ("mic",))
    [left] = _buffers(app)
    assert not d["ok"] and clips == [] and d["why"] == f"Der ganze Puffer ist behalten: {left}"


@pytest.mark.parametrize("kept", ["", "Replay_1.mkv"])
def test_the_message_says_which_buffer_was_kept(kept):
    from fogscout.app_settings import SettingsTab
    logs, shown = [], []
    app = SimpleNamespace(settings={}, _yt_takes_clips=lambda: False, _clip_toast=lambda *a: shown.append(a), _log=lambda text, *a: logs.append(text),
                          _rec_card_clip_saved=lambda f: None, _rec_dirty=False)
    SettingsTab._rec_event(app, "clip", {"ok": True, "whole": False, "quiet": True, "own": True, "file": "a.mp4", "path": "a.mp4", "seconds": 30,
                                         **({"kept": kept} if kept else {})})
    assert any("Replay_1.mkv" in t for t in logs) is ("Replay_1.mkv" in shown[0][1]) is bool(kept) and shown[0][1].startswith("Der Sofort-Clip ist stumm")


# ---- a montage with recordings of both kinds
@needs_ffmpeg
def test_a_recording_with_one_track_is_heard_beside_one_with_only_the_sound_of_the_pc(qapp, app, tmp_path, made):
    win = _open(qapp, app, _rec(app, tmp_path, "obs.mkv", 1))
    _add(qapp, win, _own(app, made, "b.mkv", ("pc",)))
    app.settings["clip_mix_on"] = win._mix_on = dict.fromkeys(obsrec.SOURCES, True)
    win._mix_fill()
    assert win.mix() == {"pc": 1.0}
    out = _saved(qapp, app, win)
    assert _heard(out, test_sound_sources.ALL_TRACKS) > -35 and _tones(out) == ["pc"]
    win.mix_boxes["pc"].setChecked(False)
    assert _tones(_saved(qapp, app, win)) == [] and clipedit.probe(os.path.join(app.folder, app.saved[-1]["key"].rel), FF).audio_tracks == 0


def test_the_switch_for_the_pc_stands_for_the_game_and_the_background_where_those_have_none():
    assert obsrec.with_pc(None) is None and obsrec.with_pc({"dbd": 1.0}) == {"dbd": 1.0}
    assert obsrec.with_pc({"pc": 0.5, "dbd": 0.0}) == {"pc": 0.5, "dbd": 0.0, "other": 0.5}
    assert obsrec.heard_anyway(1, {"pc": 0.0, "mic": 1.0}) == ["dbd", "other"] and obsrec.heard_anyway(1, {"pc": 1.0, "mic": 0.0}) == ["mic"]


# ---- a file that names only some of its tracks
@needs_ffmpeg
def test_a_file_that_names_only_some_of_its_tracks_is_not_taken_for_one_of_obs(qapp, app, made, tmp_path):
    half = os.path.join(app.folder, "half.mkv")
    obsrec._run([FF, "-v", "error", "-y", "-i", made(NAMES), "-map", "0", "-c", "copy", "-metadata:s:a:1", "title=x", half], timeout=60)
    assert isinstance(clipedit.probe(half, FF).titles, Named) and not isinstance(clipedit.probe(made(NAMES, False), FF).titles, Named)
    win = _open(qapp, app, half)
    assert _shown(win) == {} and win._muted and _tones(_saved(qapp, app, win)) == []


# ---- from the preview to the big editor
@needs_ffmpeg
def test_the_preview_hands_over_a_switch_it_did_not_have(qapp, app, made):
    path = _own(app, made, "a.mkv", ("pc", "mic"), says=("mic",))
    small = _open(qapp, app, path, True)
    app.recs[0].extra["own"] = ["pc", "mic"]
    obsrec.save_index(app.folder, app.recs)
    big = _open(qapp, app, path)
    big.take_over(0.0, 2.0, 0.0, sound=small.sound_over())
    assert set(big.mix()) == {"pc", "mic"}


# ---- a pre-roll that names its tracks (ObsSource.saved_tracks)
@pytest.mark.parametrize("before, tracks, joins", [
    (NAMES, NAMES, True), (("discord", "mic"), ("pc", "mic"), False), (("mic", "pc"), ("pc", "mic"), False), (("pc", "mic"), NAMES, False), ((), NAMES, False),
    (NAMES, (), False), ((), (), False), (("pc",), 31, False)], ids=lambda v: _ids(v) if isinstance(v, tuple) else str(v))
def test_a_pre_roll_is_joined_only_to_a_round_with_the_same_tracks(tmp_path, monkeypatch, before, tracks, joins):
    """Else both files stay, and it is said. How long the tracks were known (_reaches) is no question then."""
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", _fake_ffmpeg()[0])
    tracks = Named(tracks) if isinstance(tracks, tuple) else tracks
    monkeypatch.setattr(obsrec.Recorder, "_written_tracks", lambda self, c: tracks)
    monkeypatch.setattr(obsrec.Recorder, "_reaches", staticmethod(lambda *a, **k: False))
    monkeypatch.setattr(obsrec.ObsSource, "saved_tracks", lambda self, c: Named(before))
    monkeypatch.setattr(obsrec, "audio_tracks", lambda *a, **k: 1)             # no names, but sound: nobody knows whose
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, _posted = _recorder(obs, str(tmp_path), pre=True, merge=True)
        r._begin({"t": 1.0, "label": "A"})
        r._finish({})
    finally:
        obs.stop()
    [rec] = obsrec.load_index(str(tmp_path))
    there = sorted(f for f in os.listdir(tmp_path) if f.endswith((".mkv", ".mp4")))
    assert there == sorted(filter(None, (rec.file, rec.pre))) and bool(rec.pre) is (not joins)
    assert ("nicht angefügt" in r.status) is (not joins)
    assert rec.extra.get("own") == (list(tracks) if isinstance(tracks, Named) else None)          # the round's own, whatever the pre-roll has


@needs_ffmpeg
def test_an_instant_clip_is_cut_by_the_tracks_of_the_buffer_not_those_recorded_now(obs, app, monkeypatch, made):
    monkeypatch.setattr(obsrec.ObsSource, "saved_tracks", lambda self, c: Named(("discord", "mic")))
    d, [c] = _f8(obs, app, monkeypatch, made(("discord", "mic")), Named(("pc", "mic")), ("dbd", "other", "mic"))
    assert _tones(d["path"]) == ["mic"] and c.own == ["mic"] and c.mix


@needs_ffmpeg
@pytest.mark.parametrize("chosen, tones", [(("dbd", "other"), ["dbd", "other"]), (("dbd",), ["dbd"]), (("other", "mic"), ["other"])])
def test_the_background_is_in_a_clip_when_it_was_chosen_for_clips(obs, app, monkeypatch, made, chosen, tones):
    """FSC-0142: a track of its own beside the game's, and never in there otherwise."""
    tracks = Named(("dbd", "other"))
    monkeypatch.setattr(obsrec.ObsSource, "saved_tracks", lambda self, c: tracks)
    _d, [c] = _f8(obs, app, monkeypatch, made(tuple(tracks)), tracks, chosen, ticks=tuple)
    assert [t for t in c.own if t != "mix"] == tones and c.mix


def test_obs_does_not_name_the_tracks_of_its_buffer():
    assert obsrec.ObsSource(None).saved_tracks(None) is None


@pytest.mark.parametrize("names, mix, missing", [
    (("pc", "mic"), {"dbd": 1.0, "mic": 1.0}, []), (("dbd", "mic"), {"pc": 1.0, "mic": 1.0}, []), (("dbd",), {"dbd": 1.0, "mic": 1.0}, ["mic"]),
    (("mic",), {"dbd": 1.0, "mic": 1.0}, ["dbd"]), (("dbd",), {"dbd": 1.0, "other": 1.0}, []), (("pc",), {"other": 1.0}, [])])
def test_the_game_is_not_missing_where_the_sound_of_the_pc_is(names, mix, missing):
    """FSC-0141: recordings of both kinds, and of OBS, in one montage."""
    assert obsrec.not_there(len(names), mix, (), Named(names)) == missing
