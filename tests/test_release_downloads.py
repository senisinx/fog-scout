"""1.57.114 (Saru: "merke dir die Downloads von den releases damit wir die immer haben"): the release job deletes the
older build-<N> releases and with them GitHub's download counts – tools/release_downloads.py carries them on in the
downloads.json of the new release."""
import json
import os
import subprocess
import sys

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


def test_the_script_writes_the_file_and_prints_the_total(tmp_path):
    (tmp_path / "kept").mkdir()
    (tmp_path / "kept" / "build-3.json").write_text(json.dumps(
        {"format": rd.FORMAT, "builds": {"build-2": {"version": "1.1", "setup": 8, "sha256": 1}}}), encoding="utf-8")
    (tmp_path / "releases.json").write_text(json.dumps([_release("build-3", "1.2", 2, 0)]), encoding="utf-8")
    out = tmp_path / "downloads.json"
    run = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "release_downloads.py"),
                          str(tmp_path / "releases.json"), str(tmp_path / "kept"), str(out), "build-4"],
                         capture_output=True, text=True, check=True)
    assert run.stdout.strip() == "10"
    assert json.loads(out.read_text(encoding="utf-8"))["builds"]["build-3"]["setup"] == 2
    bad = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "release_downloads.py"), "a", "b", "c", "v1"],
                         capture_output=True, text=True)
    assert bad.returncode == 2
