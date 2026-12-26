"""FSC-0024: the look before a release (.github/workflows/build.yml, job ``release``) run as the runner runs it – bash
and jq, with a made-up ``gh`` and ``python3`` before everything else on the PATH. Nothing goes out."""
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHA, OTHER = "a" * 40, "b" * 40


TOOLS = ("jq", "cat", "sed", "awk", "sha256sum", "cut", "wc", "ls", "mkdir")          # what the steps use besides bash


def _tool(name):
    """The program ``name`` – on Windows from Git's own folder (a bash.exe in System32 would be the one of WSL)."""
    if sys.platform != "win32" or name == "jq":
        return shutil.which(name)
    git = shutil.which("git")                       # <Git>/cmd/git.exe or <Git>/mingw64/bin/git.exe
    for up in range(2, 4):
        exe = os.path.join(git or "", *[".."] * up, "usr", "bin", name + ".exe")
        if git and os.path.isfile(exe):
            return os.path.normpath(exe)
    return None


def _need_tools():
    """TASK-004: where the release itself runs (Linux in the CI), a missing bash or jq is a failure – all of these tests
    could be skipped there and nobody saw it. On a developer's Windows without jq they are skipped."""
    missing = [name for name in ("bash", *TOOLS) if not _tool(name)]
    if missing and sys.platform == "linux" and os.environ.get("CI"):
        pytest.fail("missing: " + ", ".join(missing))
    if missing:
        pytest.skip("missing: " + ", ".join(missing))


def _steps():
    with open(os.path.join(ROOT, ".github", "workflows", "build.yml"), encoding="utf-8") as fh:
        job = fh.read().split("\n  release:\n", 1)[1]
    return re.split(r"\n(?=      - )", re.sub(r"\n +#[^\n]*(?=\n      - )", "", job.split("\n    steps:\n", 1)[1]))


def _check_step():
    return next(s for s in _steps() if "tools/release_checks.py" in s and "run: |" in s)


def _release(tag, **kw):
    """A release as GitHub lists it, finished and with its three files."""
    names = ("FogScout-Setup-1.2.3.exe", "FogScout-Setup-1.2.3.exe.sha256", "downloads.json")
    return {"tag_name": tag, "draft": False, "prerelease": False,
            "assets": [{"name": n, "state": "uploaded", "download_count": 3} for n in names], **kw}


def _checkout(folder):
    """The files the job has: exactly those its checkout names."""
    step = next(t for t in _steps() if "sparse-checkout: |" in t)
    for name in step.split("sparse-checkout: |\n", 1)[1].split("sparse-checkout-cone-mode", 1)[0].split():
        (folder / name).parent.mkdir(exist_ok=True)
        shutil.copy(os.path.join(ROOT, *name.split("/")), folder / name)


GH = r'''#!/usr/bin/env bash
printf '%s\n' "gh $*" >> "$FAKE/calls"
if [ "$1 $2" = "release view" ]; then echo "$2" >&2; exit "$(cat "$FAKE/view")"; fi
[ "$1" = api ] || exit 9
case "$2" in
  "repos/$GH_REPO/releases?per_page=100")
    n=$(cat "$FAKE/asked" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE/asked"
    f="$FAKE/releases$n"; [ -f "$f" ] || f="$FAKE/releases1" ;;
  "repos/$GH_REPO/git/matching-refs/tags/$TAG") f="$FAKE/refs" ;;
  *) exit 9 ;;
esac
cat "$f"
[ ! -f "$f.fails" ]
'''
PYTHON = r'''#!/usr/bin/env bash
printf '%s\n' "python3 $*" >> "$FAKE/calls"
exit "$(cat "$FAKE/tested")"
'''


@pytest.fixture
def shell(tmp_path):
    """``shell(step, stubs, **env)`` runs the script of a step → its result. The PATH is one folder with nothing in it but
    the stubs and TOOLS (the real gh lies next to jq on GitHub's machines), the environment is made here: no BASH_ENV, no
    exported function, no token."""
    _need_tools()
    bash = _tool("bash")
    there = "/usr/bin/bash" if sys.platform == "win32" else bash

    def go(step, stubs, **env):
        bin_ = tmp_path / "bin"
        shutil.rmtree(bin_, ignore_errors=True)
        bin_.mkdir()
        for name in ("env", "bash", *TOOLS):
            stubs = {name: f'#!{there}\nexec "{_tool(name).replace(os.sep, "/")}" "$@"\n', **stubs}
        for name, text in stubs.items():
            (bin_ / name).write_text(text.replace("#!/usr/bin/env bash", "#!" + there), encoding="utf-8", newline="\n")
            (bin_ / name).chmod(0o755)
        keep = {k: os.environ[k] for k in ("SYSTEMROOT", "TEMP", "TMP", "TMPDIR") if k in os.environ}
        script = textwrap.dedent(step.split("run: |\n", 1)[1])
        # the runner's own way for "run:" without a shell named
        return subprocess.run([bash, "--noprofile", "--norc", "-e", "-c", script], cwd=tmp_path, capture_output=True,
                              text=True, encoding="utf-8", timeout=60, env={**keep, **env, "PATH": str(bin_)})
    return go


@pytest.fixture
def look(tmp_path, shell):
    """``look(...)`` runs the step for build 12 of SHA → (exit code, lines for later steps, output, calls)."""
    fake = tmp_path / "fake"
    _checkout(tmp_path)

    def go(releases=("build-11",), later=None, refs=(), tested=0, fails=(), raw=None):
        shutil.rmtree(fake, ignore_errors=True)
        fake.mkdir()

        def put(name, value):
            (fake / name).write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8", newline="\n")
        put("releases1", [_release(t) if isinstance(t, str) else t for t in releases])
        if later is not None:
            put("releases2", [_release(t) for t in later])
        put("refs", [{"ref": f"refs/tags/{t}", "object": {"type": kind, "sha": sha}} for t, kind, sha in refs])
        put("tested", str(tested))
        put("view", "0" if "build-12" in releases else "1")
        for name in fails:
            put(name + ".fails", "")
        for name, value in (raw or {}).items():
            put(name, value)
        out = fake / "output"
        put("output", "")
        r = shell(_check_step(), {"gh": GH, "python3": PYTHON}, FAKE=fake.as_posix(), GH_REPO="o/r", TAG="build-12",
                  RUN="12", GITHUB_SHA=SHA, GITHUB_OUTPUT=out.as_posix(), GITHUB_WORKSPACE=tmp_path.as_posix())
        calls = (fake / "calls").read_text(encoding="utf-8").splitlines() if (fake / "calls").exists() else []
        return r.returncode, out.read_text(encoding="utf-8").splitlines(), r.stdout + r.stderr, calls
    return go


def test_nothing_is_proven_or_published_without_the_word_of_the_look_before():
    """A release that is there already ended only this one step: the proof of origin and the release step ran on."""
    steps = _steps()
    at = steps.index(_check_step())
    name = re.search(r"^        id: (\w+)$", steps[at], re.M).group(1)
    assert len(steps) == at + 3
    assert "actions/attest-build-provenance" in steps[at + 1] and "gh release create" in steps[at + 2]
    for step in steps[at + 1:]:
        assert re.findall(r"^        if: (.+)$", step, re.M) == [f"steps.{name}.outputs.publish == 'yes'"]


YES, NO = (0, ["publish=yes"]), (0, ["publish=no"])                # anything else is no word at all


@pytest.mark.parametrize("platform, ci, ends", [("linux", "true", "failed"), ("linux", "", "skipped"),
                                                ("win32", "true", "skipped")])
def test_missing_tools_are_an_error_where_the_release_runs(monkeypatch, platform, ci, ends):
    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.setenv("CI", ci)
    monkeypatch.setattr(shutil, "which", lambda name: None)
    with pytest.raises((pytest.fail.Exception, pytest.skip.Exception)) as e:
        _need_tools()
    assert e.type is {"failed": pytest.fail.Exception, "skipped": pytest.skip.Exception}[ends] and "jq" in str(e.value)


def test_the_steps_run_with_nothing_of_the_users_shell_and_never_the_real_gh(look, tmp_path, monkeypatch):
    began = tmp_path / "startup"
    (tmp_path / "rc").write_text(f'echo x >> "{began.as_posix()}"\n', encoding="utf-8")
    monkeypatch.setenv("BASH_ENV", (tmp_path / "rc").as_posix())
    monkeypatch.setenv("BASH_FUNC_gh%%", "() { echo '[]'; }")
    monkeypatch.setenv("GH_TOKEN", "secret")
    real = tmp_path / "real"
    real.mkdir()
    (real / "gh").write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8", newline="\n")
    (real / "gh").chmod(0o755)
    monkeypatch.setenv("PATH", str(real) + os.pathsep + os.environ["PATH"])
    code, said, out, calls = look()
    assert (code, said) == YES and not began.exists(), out
    assert sum(c.startswith("gh ") for c in calls) == 3                  # every question reached the made-up one


def test_the_harness_has_no_way_to_a_real_gh(shell):
    r = shell("run: |\ncommand -v gh || echo none\necho ${GH_TOKEN-unset}\n", {})
    assert r.stdout.split() == ["none", "unset"], r.stderr


def test_a_newer_tested_build_may_be_published(look):
    code, said, out, calls = look()
    assert (code, said) == YES, out
    assert "python3 tools/release_checks.py" in calls
    assert look(releases=())[:2] == YES                                  # the first; a tag with a longer name
    assert look(refs=[("build-120", "commit", OTHER)])[:2] == YES


def test_a_release_that_is_there_already_is_left_alone(look):
    code, said, out, calls = look(releases=("build-12", "build-11"))
    assert (code, said) == NO and "gibt es schon" in out and "python3 tools/release_checks.py" not in calls


@pytest.mark.parametrize("answer", [{"fails": ["releases1"]}, {"raw": {"releases1": ""}}, {"raw": {"releases1": "{}"}},
                                    {"raw": {"releases1": '{"message": "Bad credentials"}'}},
                                    {"raw": {"releases1": "<html>"}}])
def test_no_answer_is_not_the_answer_that_there_is_no_release(look, answer):
    code, said, out, calls = look(**answer)
    assert code != 0 and said == [], out
    assert "python3 tools/release_checks.py" not in calls


def test_an_untested_or_older_build_is_not_published(look):
    assert look(tested=1)[:2] == (1, [])
    for case in ({"releases": ("build-13",)}, {"releases": ("build-11",), "later": ("build-13", "build-11")}):
        code, said, out, _calls = look(**case)
        assert code == 1 and said == [] and "nicht neuer" in out                # also one that came out during the wait


def test_a_tag_without_a_release_has_to_be_at_this_commit(look):
    """The release would take the tag as it is: another commit than the one tested and built."""
    assert look(refs=[("build-12", "commit", SHA)])[:2] == YES
    for ref in (("build-12", "commit", OTHER), ("build-12", "tag", SHA)):
        code, said, out, _calls = look(refs=[ref])
        assert code == 1 and said == [] and "::error::" in out and "build-12" in out
    for answer in ({"fails": ["refs"]}, *({"raw": {"refs": text}} for text in ("", "{}", '{"message": "x"}'))):
        code, said, out, _calls = look(**answer)
        assert code != 0 and said == [], (answer, out)


# TASK-004, 5: what GitHub sends has to be one list with the fields that are read – else it does not mean „there is none“
NOT_A_LIST = ["", " \n", "null", "{}", '"x"', "[", "<html>", '{"message": "x"}', "[] []", "[]\n{}", "[null]", "[[]]", "[{}]"]
NOT_RELEASES = [json.dumps([_release("build-11"), {**_release("build-10"), **bad}]) for bad in (
    {"tag_name": None}, {"tag_name": 13}, {"draft": None}, {"draft": "false"}, {"prerelease": None}, {"assets": None},
    {"assets": [None]}, {"assets": [{"state": "uploaded"}]}, {"assets": [{"name": "x"}]})]
NOT_REFS = [json.dumps([bad]) for bad in ({"ref": "refs/tags/build-120"}, {"ref": None, "object": {"type": "commit", "sha": SHA}},
                                          {"ref": "refs/tags/build-120", "object": {"type": "commit"}},
                                          {"ref": "refs/tags/build-120", "object": {"type": "commit", "sha": 7}})]


@pytest.mark.parametrize("asked", ["releases1", "releases2", "refs"])
def test_an_answer_of_another_form_never_means_that_there_is_nothing(look, asked):
    for text in NOT_A_LIST + (NOT_REFS if asked == "refs" else NOT_RELEASES):
        code, said, out, calls = look(raw={asked: text})
        assert code != 0 and said == [], (text, out)
        assert ("python3 tools/release_checks.py" in calls) == (asked != "releases1")


SETUP = "FogScout-Setup-1.2.3.exe"
HALF = {
    "a draft": {"draft": True},
    "a prerelease": {"prerelease": True},
    "no files": {"assets": []},
    "no setup": {"assets": [a for a in _release("")["assets"] if a["name"] != SETUP]},
    "no checksum": {"assets": [a for a in _release("")["assets"] if a["name"] != SETUP + ".sha256"]},
    "no counts": {"assets": [a for a in _release("")["assets"] if a["name"] != "downloads.json"]},
    "the checksum of another": {"assets": [{**a, "name": a["name"].replace("3.exe.sha", "4.exe.sha")} for a in _release("")["assets"]]},
    "not loaded up to its end": {"assets": [{**a, "state": "starter"} for a in _release("")["assets"]]},
}


@pytest.mark.parametrize("what", HALF)
def test_a_release_that_is_not_whole_is_no_release_that_is_there(look, what):
    """TASK-004, 4: gh makes a draft, loads the files up and publishes it then. Broken off in between, the second try was
    green – and nothing had come out."""
    code, said, out, calls = look(releases=("build-11", _release("build-12", **HALF[what])))
    assert code == 1 and said == [] and "::error::" in out and "von Hand" in out and "build-12" in out, out
    assert "python3 tools/release_checks.py" not in calls and not [c for c in calls if "delete" in c.lower()]


def test_two_releases_of_one_tag_are_nothing_to_go_on_with(look):
    code, said, out, _calls = look(releases=("build-12", _release("build-12", draft=True)))
    assert code == 1 and said == [] and "von Hand" in out
