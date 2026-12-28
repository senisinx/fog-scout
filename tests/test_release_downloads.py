"""1.57.114 (Saru: "merke dir die Downloads von den releases damit wir die immer haben"): the release job deletes the
older build-<N> releases and with them GitHub's download counts – tools/release_downloads.py carries them on in the
text of the new release."""
import json
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import release_downloads as rd  # noqa: E402


def _release(tag, version, setup, sha):
    base = "https://github.com/senisinx/fog-scout/releases/download/%s/" % tag
    name = "FogScout-Setup-%s.exe" % version
    return {"tag_name": tag, "assets": [
        {"name": name, "download_count": setup, "browser_download_url": base + name},
        {"name": name + ".sha256", "download_count": sha, "browser_download_url": base + name + ".sha256"}]}


def test_the_counts_of_the_removed_releases_go_on_in_the_new_one():
    first = rd.combine([_release("build-616", "1.57.112", 5, 3)], [], "build-617")
    assert first == {"format": rd.FORMAT, "builds": {"build-616": {"version": "1.57.112", "setup": 5, "sha256": 3}},
                     "total": 5}
    # next release: build-616 is gone, its counts come from the file on build-617; build-617 counted meanwhile
    releases = [dict(_release("build-617", "1.57.114", 7, 1), assets=_release("build-617", "1.57.114", 7, 1)["assets"]
                     + [{"name": "downloads.json", "download_count": 0}]), _release("build-618", "1.57.115", 0, 0)]
    second = rd.combine(releases, [first], "build-618")
    assert list(second["builds"]) == ["build-616", "build-617"] and second["total"] == 12
    assert second["builds"]["build-617"] == {"version": "1.57.114", "setup": 7, "sha256": 1}


def test_a_count_never_goes_down_and_the_new_release_is_not_listed():
    kept = {"format": rd.FORMAT, "builds": {"build-9": {"version": "1.2", "setup": 40, "sha256": 2},
                                           "build-10": {"version": "1.3", "setup": 4, "sha256": 0}}}
    out = rd.combine([_release("build-9", "1.2", 30, 9)], [kept, kept], "build-10")
    assert out["builds"] == {"build-9": {"version": "1.2", "setup": 40, "sha256": 9}} and out["total"] == 40
    assert [t for t in rd.combine([], [kept], "build-11")["builds"]] == ["build-9", "build-10"]   # by number


def test_only_our_own_releases_and_clean_values_are_counted():
    strange = [{"tag_name": "v1.0", "assets": [{"name": "FogScout-Setup-1.0.exe", "download_count": 99}]},
               {"tag_name": "build-5", "assets": [{"name": "other.zip", "download_count": 50},
                                                  {"name": "FogScout-Setup-1.1.exe", "download_count": -3}]},
               "nonsense"]
    kept = [{"format": "other", "builds": {"build-1": {"setup": 7}}},
            {"format": rd.FORMAT, "builds": {"../x": {"setup": 7}, "build-2": {"setup": True, "version": "<b>"}}}]
    out = rd.combine(strange, kept, "build-6")
    assert out["builds"] == {"build-2": {"version": "", "setup": 0, "sha256": 0},
                             "build-5": {"version": "1.1", "setup": 0, "sha256": 0}} and out["total"] == 0


def _run(folder, releases, new="build-4", files=None):
    (folder / "kept").mkdir(exist_ok=True)
    for tag, data in (files or {}).items():
        (folder / "kept" / (tag + ".json")).write_text(json.dumps(data), encoding="utf-8")
    (folder / "releases.json").write_text(json.dumps(releases), encoding="utf-8")
    out = folder / "counts.md"
    out.unlink(missing_ok=True)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "release_downloads.py"), str(folder / "releases.json"), str(folder / "kept"), str(out), new],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout.strip(), out.read_text(encoding="utf-8") if out.exists() else ""


EARLIER = {"format": rd.FORMAT, "builds": {"build-2": {"version": "1.1", "setup": 8, "sha256": 1}}, "total": 8}


def test_the_counts_go_from_text_to_text_in_a_line_nobody_sees(tmp_path):
    """28.12.2026: downloads.json stood first among the files of a release, and people downloaded it."""
    code, total, line = _run(tmp_path, [_release("build-3", "1.2", 2, 0)], files={"build-3": EARLIER})         # the last one that has the file
    assert (code, total) == (0, "10") and line.startswith("<!-- ") and line.endswith(" -->\n") and line.count("\n") == 1
    assert "--" not in line[4:-5] and ">" not in line[4:-5]                          # nothing in it ends the comment early
    for text in ("What is new\n\n" + line, ("What is new\n\n" + line).replace("\n", "\r\n"), line.strip() + "\n\nadded by hand"):
        shutil.rmtree(tmp_path / "kept")
        code, total, after = _run(tmp_path, [dict(_release("build-3", "1.2", 2, 0), body=text)])
        assert (code, total) == (0, "10") and after == line


@pytest.mark.parametrize("body", [None, "", "What is new", "<!-- %s {} -->" % rd.FORMAT, "<!-- %s {broken} -->" % rd.FORMAT,
                                  "<!-- %s [] -->" % rd.FORMAT, rd.line(EARLIER) * 2, "<!-- %s" % rd.FORMAT])
def test_a_release_that_does_not_hand_its_counts_over_stops_the_job(tmp_path, body):
    """It is deleted afterwards, and GitHub's own counts with it."""
    assert _run(tmp_path, [dict(_release("build-3", "1.2", 2, 0), body=body)])[0] == 1
    assert _run(tmp_path, [dict(_release("build-3", "1.2", 2, 0), body=rd.line(EARLIER))])[0] == 0
    assert _run(tmp_path, [dict(_release("build-3", "1.2", 2, 0), body=body)], new="build-3")[0] == 0              # the new one itself has none yet


def test_another_tag_is_refused():
    assert subprocess.run([sys.executable, os.path.join(ROOT, "tools", "release_downloads.py"), "a", "b", "c", "v1"], capture_output=True).returncode == 2
