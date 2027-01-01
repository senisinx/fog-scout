"""Audit (testing round): everything the program reads back from a file or an answer of a service – settings,
projects, indexes, rounds, match files, the Spotify queue, Claude's operations, backup archives – takes *any* JSON
value without an exception other than the one its caller handles (a documented ValueError), and never keeps a value
of the wrong type. Seeded (the same values in every run), a few seconds; the five holes this round found each have
their own test below, so a failure names the function, the value and the seed.

Not a proof: a fixed seed finds what it finds. Raise ``ROUNDS`` locally to search wider."""
import dataclasses
import json
import math
import os
import random
import sys
import zipfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import (backups, config, editcommands, highlights, history, inputs, inputtrack,  # noqa: E402
                      layoutmem, mapnotes, moments, musictrack, official, project, recindex, relupdate,
                      roundexport, sequence, shorts, spotify, sysinfo, timers, ytupload)

ROUNDS = 150
ATOMS = [None, True, False, 0, 1, -1, 2 ** 63, 10 ** 400, 1e308, float("inf"), float("-inf"), float("nan"), 0.5,
         "", "x", "0", "1e999", "nan", "\x00", "ä" * 5, "a" * 5000, "../../x", "C:\\x.mp4", "12:34", [], {}, [[]],
         {"": {}}]
KEYS = ["t", "start", "end", "parts", "format", "version", "id", "name", "source", "speed", "map", "seconds", "role",
        "kind", "ops", "op", "at", "to", "from", "x", "y", "w", "h", "clips", "path", "events", "text", "size", "items",
        "queue", "currently_playing", "tag_name", "assets", "rev", "view", "inputs", "music", "short", "subs", "layout",
        "matches", "marks", "title", "crop", "overlay", "rel", "added", "session", "attempts"]


def _junk(rnd, depth=0):
    r = rnd.random()
    if depth > 3 or r < 0.55:
        return rnd.choice(ATOMS)
    if r < 0.78:
        return [_junk(rnd, depth + 1) for _ in range(rnd.randint(0, 4))]
    return {rnd.choice(KEYS): _junk(rnd, depth + 1) for _ in range(rnd.randint(0, 6))}


def _mutated(rnd, value):
    """A valid value with some fields replaced by junk or missing – what a damaged or hand-edited file looks like."""
    if isinstance(value, dict) and value:
        out = {}
        for k, v in value.items():
            p = rnd.random()
            if p < 0.12:
                out[k] = _junk(rnd)
            elif p >= 0.16:
                out[k] = _mutated(rnd, v)
        return out
    if isinstance(value, list) and value:
        return [_mutated(rnd, v) for v in value] + ([_junk(rnd)] if rnd.random() < 0.1 else [])
    return _junk(rnd) if rnd.random() < 0.08 else value


def _dump(value) -> bytes:
    return json.dumps(value, default=str).encode("utf-8")


def _file(folder, name, value=None, raw=None) -> str:
    path = os.path.join(str(folder), name)
    with open(path, "wb") as fh:
        fh.write(raw if raw is not None else _dump(value))
    return path


def _lines(folder, name, value) -> str:
    rows = value if isinstance(value, list) else [value]
    return _file(folder, name, raw=b"".join(_dump(v) + b"\n" for v in rows))


def _index(folder, name, value, load):
    sub = os.path.join(str(folder), "idx")
    os.makedirs(sub, exist_ok=True)
    _file(sub, name, value)
    return load(sub)


def _as_dict(value):
    return value if isinstance(value, dict) else {"x": value}


STATE = sequence.EditState()
# name → (call(value, folder, rnd), the exception its callers handle or None)
PURE = {
    "project.from_dict": (lambda v, d, r: project.from_dict(v, r.choice([0.0, 60.0])), None),
    "project.validate": (lambda v, d, r: project.validate(v, r.choice([0.0, 60.0]), []), None),
    "project.load": (lambda v, d, r: project.load(_file(d, "p.json", v)), None),
    "project.read_entry": (lambda v, d, r: project.read_entry(_file(d, "x.fogscout.json", v)), None),
    "project.montage_sources": (lambda v, d, r: project.montage_sources(v), None),
    "project.resolve": (lambda v, d, r: project.resolve(_as_dict(v), []), None),
    "inputtrack.from_dict": (lambda v, d, r: inputtrack.from_dict(v), None),
    "inputs.load": (lambda v, d, r: inputs.load(_file(d, "i.json", v)), None),
    "moments.load_game": (lambda v, d, r: moments.load_game(_file(d, "g.json", v)), None),
    "musictrack.from_dict": (lambda v, d, r: musictrack.from_dict(v), None),
    "shorts.from_dict": (lambda v, d, r: shorts.from_dict(v), None),
    "highlights.parse": (lambda v, d, r: highlights.parse(_as_dict(v), 60.0), ValueError),
    "highlights.check_parse": (lambda v, d, r: highlights.check_parse(v, 60.0), ValueError),
    "highlights.thumb_parse": (lambda v, d, r: highlights.thumb_parse(v, 3), ValueError),
    "editcommands.apply": (lambda v, d, r: editcommands.apply(STATE, v, "editor"), ValueError),
    "editcommands.templates": (lambda v, d, r: editcommands.templates(v), None),
    "editcommands.from_template": (lambda v, d, r: editcommands.from_template(STATE, v, "editor"), None),
    "official.parse": (lambda v, d, r: official.parse(v), ValueError),
    "official.load": (lambda v, d, r: official.load(_lines(d, "official.jsonl", v)), None),
    "history.load": (lambda v, d, r: history.load(_lines(d, "rounds.jsonl", v)), None),
    "history.load_lost_rounds": (lambda v, d, r: history.load_lost_rounds(_lines(d, "lost.jsonl", v)), None),
    "recindex.load_index": (lambda v, d, r: _index(d, recindex.INDEX, v, recindex.load_index), None),
    "recindex.load_clips": (lambda v, d, r: _index(d, recindex.CLIPS_INDEX, v, recindex.load_clips), None),
    "relupdate.parse_release": (lambda v, d, r: relupdate.parse_release(v), ValueError),
    "spotify.parse_queue": (lambda v, d, r: spotify.parse_queue(v), None),
    "mapnotes.get": (lambda v, d, r: mapnotes.get(v, "x"), None),
    "mapnotes.put": (lambda v, d, r: mapnotes.put(v, "x", _junk(r)), None),
    "mapnotes.lines": (lambda v, d, r: mapnotes.lines(v), None),
    "timers.rows": (lambda v, d, r: timers.rows(v if isinstance(v, dict) else {}, None, 0.0), None),
    "layoutmem.apply": (lambda v, d, r: layoutmem.apply({"overlay": {}}, v), None),
    "ytupload.Job.from_dict": (lambda v, d, r: ytupload.Job.from_dict(v), None),
    "ytupload.Quota.from_dict": (lambda v, d, r: ytupload.Quota.from_dict(v), None),
    "roundexport.parse_when": (lambda v, d, r: roundexport.parse_when(v if isinstance(v, str) else str(v)), ValueError),
    "sequence.parse_time": (lambda v, d, r: sequence.parse_time(v if isinstance(v, str) else str(v)), None),
}


@pytest.mark.parametrize("name", sorted(PURE))
def test_a_reader_takes_any_json_value(name, tmp_path):
    call, allowed = PURE[name]
    rnd = random.Random(20261204)
    seeds = {"project.from_dict": project.to_dict(STATE, "a.mkv", "a"),
             "project.load": project.to_dict(STATE, "a.mkv", "a"),
             "project.validate": project.to_dict2(project.content_dict(STATE), project.new_id(),
                                                  {"name": "a.mkv", "size": 1, "sha256": "0" * 64}, {"n": 1}, None)}
    for i in range(ROUNDS):
        value = _mutated(rnd, seeds[name]) if name in seeds and rnd.random() < 0.6 else _junk(rnd)
        try:
            call(value, tmp_path, rnd)
        except Exception as e:                            # noqa: BLE001 – the point of the test
            if allowed is None or not isinstance(e, allowed):
                pytest.fail(f"{name}, value {i}: {type(e).__name__}: {e}\n{_dump(value)[:500]!r}")


@pytest.mark.parametrize("name,call", [
    ("sysinfo.parse_hwinfo", lambda raw: sysinfo.parse_hwinfo(raw)),
])
def test_a_binary_reader_takes_any_bytes(name, call):
    rnd = random.Random(20261204)
    for _ in range(ROUNDS * 2):
        raw = bytes(rnd.getrandbits(8) for _ in range(rnd.choice([0, 1, 7, 20, 28, 64, 300, 4000])))
        out = call(raw)                                   # no exception, and nothing but its documented kinds
        assert out is None or isinstance(out, (dict, tuple, set)), (name, type(out))


def test_the_binary_input_file_takes_any_bytes(tmp_path):
    rnd = random.Random(20261204)
    for _ in range(ROUNDS):
        raw = bytes(rnd.getrandbits(8) for _ in range(rnd.choice([0, 1, 7, 64, 300])))
        assert isinstance(inputs.load(_file(tmp_path, "i.bin", raw=raw)), list)


def test_damaged_settings_load_and_save_again(tmp_path):
    """A settings.json with fields of the wrong type starts with the defaults for them and can be written back."""
    rnd = random.Random(20261204)
    base = json.loads(json.dumps(config.DEFAULTS, default=str))
    for i in range(40):
        path = _file(tmp_path, f"settings{i}.json", _mutated(rnd, base) if rnd.random() < 0.7 else _junk(rnd))
        s = config.Settings(path)
        assert isinstance(s["overlay"], dict) and isinstance(s["hotkeys"], dict)
        assert 0.5 <= s["ui_zoom"] <= 3.0
        s.save()
        assert config.Settings(path).data == s.data                 # what was written reads back the same


# ------------------------------------------------------------------ the holes this round found, one test each
def test_a_note_list_instead_of_a_dict_is_an_empty_start():
    assert mapnotes.put(["a", "b"], "coal", "Shack") == {"coal": "Shack"}
    assert mapnotes.put("junk", "coal", "") == {} and mapnotes.put(None, "coal", "x") == {"coal": "x"}
    assert mapnotes.put({"a": 1}, "coal", "x") == {"a": "1", "coal": "x"}          # a dict as before


def test_a_queue_that_is_no_list_is_an_empty_queue():
    for bad in (5, 1e308, True, {"a": 1}, "x"):
        up = spotify.parse_queue({"currently_playing": {"name": "Song"}, "queue": bad}, wall=1.0)
        assert up.title == "Song" and up.items == ()


def test_an_old_project_with_a_clip_stored_as_a_dict_is_no_project():
    data = project.to_dict(sequence.EditState([sequence.Part(0.0, 10.0)]), "a.mkv", "a")
    assert project.from_dict(data, 60.0) is not None
    assert project.from_dict(dict(data, parts=[{"start": 0, "end": 10}]), 60.0) is None      # was a KeyError


def test_a_stored_layout_that_is_no_dict_changes_nothing():
    data = {"overlay": {"anchor": "auto", "pos_x": 0.25}}
    before = json.loads(json.dumps(data))
    for bad in (5, None, [], "x", {"overlay": 5}, {"overlay": [1]}):
        layoutmem.apply(data, bad)
        assert data == before
    layoutmem.apply(data, {"overlay": {"anchor": "left"}})
    assert data["overlay"]["anchor"] == "left"


def test_an_upload_job_keeps_no_value_of_the_wrong_type():
    """The queue's file is the user's: a job with ``rel`` 5 or ``size`` "x" stopped the uploader at
    every tick with a TypeError and never left the queue."""
    assert ytupload.Job.from_dict({"rel": 5}) is None and ytupload.Job.from_dict({"rel": ["a.mkv"]}) is None
    j = ytupload.Job.from_dict({"rel": "Clips/a.mp4", "kind": 7, "title": None, "description": [], "added": "x",
                                "session": 3, "size": "x", "attempts": -2, "video": {}})
    assert j == ytupload.Job(rel="Clips/a.mp4", kind="round", look=True)    # FSC-0021: not known what it is – the stricter
    for added in (float("nan"), float("inf"), 10 ** 400, True):
        assert ytupload.Job.from_dict({"rel": "a.mkv", "added": added}).added == 0.0
    assert ytupload.Job.from_dict({"rel": "a.mkv", "kind": "other"}).kind == "round"
    good = {"rel": "Clips/a.mp4", "kind": "round", "title": "T", "description": "D", "added": 5.5, "size": 10,
            "attempts": 2, "video": "abc"}
    assert dataclasses.asdict(ytupload.Job.from_dict(good)) == dict(
        good, session="", ident="", tracks=0, copy="", copy_ident="", copy_mix="", mix=False,
        ended=False, held=False, look=True, folder="", hide=False, edited=False, copy_cover="")    # a good one as stored; no mark: an older version's
    rnd = random.Random(20261204)
    seen = 0
    for _ in range(ROUNDS * 2):
        d = {k: _junk(rnd) for k in ("kind", "title", "description", "added", "session", "size", "attempts",
                                     "video", "tracks", "copy", "copy_ident", "copy_mix", "mix", "ended", "held", "look", "folder",
                                     "hide", "edited", "copy_cover")
             if rnd.random() < 0.7}
        assert ytupload.Job.from_dict({**d, "rel": _junk(rnd)}) is None, d        # junk is no file name of a video …
        d["rel"] = "Clips/a.mp4"                                     # … FSC-0021: with one the checks below are reached
        for k, v in (("copy", rnd.choice(("0123456789abcdef.mkv", "-", "../a.mkv"))), ("kind", rnd.choice(("clip", "round")))):
            if rnd.random() < 0.3:
                d[k] = v
        j = ytupload.Job.from_dict(d)
        assert j is not None, d
        seen += 1
        assert j.kind in ("clip", "round") and type(j.mix) is bool and (not j.mix or d["mix"] is True), d
        assert j.edited is (d.get("edited") is True), d   # FSC-0126: nothing but a clear yes sends a picture as it is
        for k in ("ended", "held", "hide"):               # FSC-0032: anything but a clear no counts as a yes
            assert getattr(j, k) is (k in d and d[k] is not False), d
        assert all(isinstance(v, str) for v in (j.rel, j.kind, j.title, j.description, j.session, j.video,
                                                  j.copy, j.copy_ident, j.copy_mix, j.copy_cover)), d
        assert type(j.tracks) is int and j.tracks >= 0 and (j.copy == "" or ytupload.COPY_RE.fullmatch(j.copy)), d
        assert type(j.size) is int and type(j.attempts) is int and j.size >= 0 and j.attempts >= 0, d
        assert isinstance(j.added, (int, float)) and math.isfinite(j.added), d
        json.dumps(dataclasses.asdict(j), allow_nan=False)                # goes back into its file
        ytupload.metadata(j, "private")
    assert seen == ROUNDS * 2


def test_the_queues_file_may_hold_anything(tmp_path):
    """FSC-0032: read by the app's thread when the program starts – it always starts, and what comes out is stored."""
    rnd = random.Random(20261228)
    store = tmp_path / ytupload.QUEUE_FILE
    for i in range(ROUNDS // 4):
        d = {"jobs": [{"rel": "Clips/a.mp4", **{k: _junk(rnd) for k in ("session", "size", "ended", "held")}}, _junk(rnd)],
             "quota": {k: _junk(rnd) for k in ("day", "used", "uploads", "refused", "units_refused")}}
        text = json.dumps(rnd.choice((d, _junk(rnd), {"jobs": _junk(rnd)}, {**d, "quota": _junk(rnd)})), default=str)
        store.write_text(text[:rnd.randrange(len(text) + 1)] if i % 3 == 0 else text, encoding="utf-8")
        up = ytupload.Uploader(lambda *a: None, store=str(store))
        up.configure(False, "", "", "private", "")
        assert up.ready and all(isinstance(j, ytupload.Job) for j in up.jobs), text
        up.quota.allows(1.8e9)
        up.diag_line()
        assert up.clear(), text
        again = ytupload.Uploader(lambda *a: None, store=str(store))
        again.configure(False, "", "", "private", "")
        assert again.ready and again.jobs == [], text


# ------------------------------------------------------------------ backup archives
NAMES = ["rounds.jsonl", "official.jsonl", "settings.json", "user_maps/a.webp", "corpus/a.jpg", "corpus/a.json",
         "../x", "C:/x", "user_maps/../../x", "x/" * 50 + "a", "USER_MAPS/A.WEBP", "manifest.json"]
BODIES = [b"", b"{}", b"[]", b"{\n", b'{"t": 1e999}\n', b'{"t": "x", "map": 5}\n' * 3, b"\xff\xfe\x00",
          b'{"overlay": 5, "ui_zoom": "x"}']


@pytest.mark.filterwarnings("ignore:Duplicate name")
def test_an_odd_or_damaged_archive_is_refused_or_merged_and_writes_nothing_outside(tmp_path):
    rnd = random.Random(20261204)
    outside = set(os.listdir(tmp_path.parent))
    for i in range(60):
        path = str(tmp_path / f"b{i}.zip")
        with zipfile.ZipFile(path, "w") as z:
            for _ in range(rnd.randint(0, 6)):
                z.writestr(rnd.choice(NAMES), rnd.choice(BODIES + [bytes(rnd.getrandbits(8) for _ in range(200))]))
        if rnd.random() < 0.25:                           # a few bytes of the archive overwritten
            with open(path, "r+b") as fh:
                fh.seek(rnd.randint(0, max(0, os.path.getsize(path) - 8)))
                fh.write(bytes(rnd.getrandbits(8) for _ in range(8)))
        data = tmp_path / f"data{i}"
        data.mkdir()
        for fn in (backups.inspect, backups.restore):
            try:
                fn(str(data), path)
            except (ValueError, OSError, zipfile.BadZipFile):
                pass                                      # refused: what the page reports to the user
        for root, _dirs, files in os.walk(data):          # whatever was restored lies inside the data folder …
            for name in files:
                assert os.path.realpath(os.path.join(root, name)).startswith(os.path.realpath(data))
    assert set(os.listdir(tmp_path.parent)) == outside    # … and nothing appeared beside the test's folder
