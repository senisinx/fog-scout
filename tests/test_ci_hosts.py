"""FSC-0030 (3): the installer step of build.yml installs, starts and uninstalls the real program – the one place where the
real hosts file is read, and only on GitHub's throw-away runners. tools/ci_hosts.py looks before and after: nothing else
reads it, and nothing changes it. Here it never sees the real file: every path is one of the test's own."""
import importlib
import os
import re
import sys

import pytest

from fogscout import hostsedit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

HOSTED = {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted"}
REFUSED = 3                               # not on a throw-away runner: nothing was read
SECRET = "10.11.12.13 a-name-nobody-should-see"
PLAIN = b"# Copyright (c) Microsoft Corp.\r\n127.0.0.1 localhost\r\n" + SECRET.encode() + b"\r\n# caf\xe9"


@pytest.fixture
def ci(monkeypatch):
    for name in ("GITHUB_ACTIONS", "RUNNER_ENVIRONMENT", "RUNNER_TEMP"):      # these tests run on such a runner themselves
        monkeypatch.delenv(name, raising=False)
    return importlib.import_module("ci_hosts")


@pytest.fixture
def hosted(ci, monkeypatch, tmp_path):
    """The variables of a throw-away runner – only together with a file of the test's own."""
    etc, temp = tmp_path / "etc", tmp_path / "temp"
    etc.mkdir()
    temp.mkdir()
    (etc / "hosts").write_bytes(PLAIN)
    monkeypatch.setattr(hostsedit, "hosts_path", lambda: str(etc / "hosts"))
    for name, value in {**HOSTED, "RUNNER_TEMP": str(temp)}.items():
        monkeypatch.setenv(name, value)
    return etc / "hosts"


@pytest.mark.parametrize("word", ["before", "after"])
@pytest.mark.parametrize("env", [
    {}, {"GITHUB_ACTIONS": "true"}, {"RUNNER_ENVIRONMENT": "github-hosted"},
    {**HOSTED, "RUNNER_ENVIRONMENT": "self-hosted"}, {**HOSTED, "RUNNER_ENVIRONMENT": ""},
    {**HOSTED, "RUNNER_ENVIRONMENT": "GitHub-Hosted"}, {**HOSTED, "RUNNER_ENVIRONMENT": "github-hosted "},
    {**HOSTED, "GITHUB_ACTIONS": "TRUE"}, {**HOSTED, "GITHUB_ACTIONS": "1"}, {**HOSTED, "GITHUB_ACTIONS": ""},
    {**HOSTED, "GITHUB_ACTIONS": "false"}])
def test_anywhere_else_the_path_is_not_even_asked_for(ci, monkeypatch, tmp_path, env, word):
    asked = []
    monkeypatch.setattr(hostsedit, "hosts_path", lambda: asked.append(1) or str(tmp_path / "none"))
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    assert ci.main([word]) == REFUSED
    assert asked == [] and os.listdir(tmp_path) == []


@pytest.mark.parametrize("words", [[], ["now"], ["before", "after"], ["before", "x"]])
def test_other_words_read_nothing(ci, hosted, monkeypatch, words):
    monkeypatch.setattr(hostsedit, "hosts_path", lambda: pytest.fail("asked for the path"))
    assert ci.main(words) not in (0, REFUSED)


def test_an_untouched_file_is_fine_and_neither_changed_nor_shown(ci, hosted, tmp_path, capsys):
    assert ci.main(["before"]) == 0 and ci.main(["after"]) == 0
    assert hosted.read_bytes() == PLAIN and os.listdir(hosted.parent) == ["hosts"]
    said = "".join(capsys.readouterr())
    kept = b"".join(p.read_bytes() for p in (tmp_path / "temp").iterdir())
    assert "geprüft" in said and "::warning" not in said           # what to look for in the first run's log
    assert SECRET not in said and b"a-name" not in kept
    assert not re.search(r"[0-9a-f]{32}", said)                    # no checksum in the log


def test_it_only_opens_the_file_to_read(ci, hosted, monkeypatch):
    import builtins
    real, how = builtins.open, []

    def watched(path, mode="r", *a, **k):
        if os.path.dirname(str(path)) == str(hosted.parent):
            how.append(mode)
        return real(path, mode, *a, **k)
    monkeypatch.setattr(builtins, "open", watched)
    assert ci.main(["before"]) == 0 and ci.main(["after"]) == 0
    assert len(how) >= 2 and set(how) == {"rb"}


@pytest.mark.parametrize("mark", [hostsedit.BEGIN, hostsedit.OLD_BEGIN])
def test_a_file_with_our_section_stops_the_step_before_the_installation(ci, hosted, mark):
    """Then the uninstaller would write – not what was allowed. Half a section counts too."""
    hosted.write_bytes(PLAIN + b"\r\n" + mark.encode("latin-1") + b"\r\n")
    assert ci.main(["before"]) == 1


def test_a_file_that_cannot_be_read_stops_the_step(ci, hosted):
    hosted.unlink()
    hosted.mkdir()
    assert ci.main(["before"]) == 1


@pytest.mark.parametrize("change", [PLAIN + b"\r\n", PLAIN.replace(b"\r\n", b"\n"), b"", PLAIN.replace(b"\xe9", b"e")])
def test_a_changed_file_is_reported(ci, hosted, change):
    assert ci.main(["before"]) == 0
    hosted.write_bytes(change)
    assert ci.main(["after"]) == 1


def test_a_file_that_is_gone_is_reported(ci, hosted):
    assert ci.main(["before"]) == 0
    hosted.unlink()
    assert ci.main(["after"]) == 1


# the copy from before the first change, its old name, and the name it has while it is written (FSC-0025: a fixed one)
BACKUPS = ("BACKUP_SUFFIX", "OLD_BACKUP_SUFFIX", "BACKUP_PART")


@pytest.mark.parametrize("name", BACKUPS)
def test_a_new_backup_is_reported(ci, hosted, name):
    """Written and put back: the file is the same, the backup gives it away – half a one, too."""
    assert ci.main(["before"]) == 0
    (hosted.parent / ("hosts" + getattr(hostsedit, name))).write_bytes(PLAIN)
    assert ci.main(["after"]) == 1


@pytest.mark.parametrize("name", BACKUPS)
def test_a_backup_that_was_there_before_says_nothing(ci, hosted, name):
    (hosted.parent / ("hosts" + getattr(hostsedit, name))).write_bytes(PLAIN)
    assert ci.main(["before"]) == 0 and ci.main(["after"]) == 0


def test_the_folder_is_never_listed_and_no_backup_is_read(ci, hosted, monkeypatch):
    """Allowed is reading the hosts file, not its folder: only whether the three fixed names are there."""
    import builtins
    import glob
    import pathlib
    for name in BACKUPS[:2]:
        (hosted.parent / ("hosts" + getattr(hostsedit, name))).write_bytes(PLAIN)
    real, opened = builtins.open, []

    def watched(path, *a, **k):
        opened.append(os.path.basename(str(path)))
        return real(path, *a, **k)
    with monkeypatch.context() as m:
        for where, what in ((os, "listdir"), (os, "scandir"), (os, "walk"), (glob, "glob"), (glob, "iglob"),
                            (pathlib.Path, "iterdir"), (pathlib.Path, "glob")):
            m.setattr(where, what, lambda *a, **k: pytest.fail("a folder was listed"))
        m.setattr(builtins, "open", watched)
        codes = ci.main(["before"]), ci.main(["after"])
    assert codes == (0, 0) and opened.count("hosts") == 2
    assert not [x for x in opened if x.startswith("hosts.")]


def test_after_without_before_is_no_check(ci, hosted):
    assert ci.main(["after"]) == 1


def test_a_broken_note_is_no_check(ci, hosted, tmp_path):
    assert ci.main(["before"]) == 0
    for p in (tmp_path / "temp").iterdir():
        p.write_bytes(b"")
    assert ci.main(["after"]) == 1


# ------------------------------------------------------------------ the workflow
def _build() -> str:
    with open(os.path.join(ROOT, ".github", "workflows", "build.yml"), encoding="utf-8") as fh:
        return fh.read()


def _step() -> list:
    """The code lines of the installer step's script (comments and empty lines left out)."""
    text = _build()
    start = text.index("- name: Installer ausprobieren")
    step = text[start:text.index("- uses:", start)]
    lines = [x.strip() for x in step[step.index("run: |") + 6:].splitlines()]
    return [x for x in lines if x and not x.startswith("#")]


def _calls(lines, word) -> list:
    return [i for i, x in enumerate(lines) if x.split("#")[0].strip() == f"python tools\\ci_hosts.py {word}"]


@pytest.mark.parametrize("word", ["before", "after"])
def test_the_step_asks_once_and_stops_at_every_other_code(word):
    """pwsh goes on after a program that failed: the line below the call has to look, and 0 alone goes on."""
    lines = _step()
    (at,) = _calls(lines, word)
    assert re.match(r'if \(\$LASTEXITCODE -ne 0\) \{ throw ', lines[at + 1])


def test_the_look_comes_before_the_whole_step_and_after_the_uninstaller():
    """The program reads the file at each start too (app.py: _srv_refresh), not only when it is uninstalled."""
    lines = _step()
    (before,), (after,) = _calls(lines, "before"), _calls(lines, "after")
    assert before == 0
    uninstalled = next(i for i, x in enumerate(lines) if "unins000.exe" in x and "Start-Process" in x)
    waited = next(i for i, x in enumerate(lines) if i > uninstalled and 'Wait-Bounded $u "Deinstallation"' in x)
    assert after > waited
    assert not any("Start-Process" in x or "Invoke-S" in x for x in lines[after:])


def test_nothing_else_calls_it():
    """No other step, no other workflow, no script of the program."""
    found = []
    for folder in (os.path.join(ROOT, ".github", "workflows"), os.path.join(ROOT, "tools"), os.path.join(ROOT, "fogscout"),
                   ROOT):
        for name in os.listdir(folder):
            if name.endswith((".yml", ".yaml", ".py", ".bat", ".ps1")) and name != "ci_hosts.py":
                with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as fh:
                    found += [name] * fh.read().count("ci_hosts.py ")
    assert found == ["build.yml", "build.yml"]
    job = _build().split("\n  release:\n", 1)[0]
    assert job.count("ci_hosts.py ") == 2 and "runs-on: windows-latest" in job
