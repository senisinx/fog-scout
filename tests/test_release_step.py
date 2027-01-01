"""FSC-0024: the look before a release (.github/workflows/build.yml, job ``release``) run as the runner runs it – bash
and jq, with a made-up ``gh`` and ``python3`` before everything else on the PATH. Nothing goes out."""
import hashlib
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


TOOLS = ("jq", "cat", "sed", "awk", "sha256sum", "cut", "wc", "ls", "mkdir", "tr")     # what the steps use besides bash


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


COUNTS = '<!-- fogscout-downloads {"format":"fogscout-downloads","builds":{%s}} -->\n'


def _release(tag, **kw):
    """A release as GitHub lists it, finished, with its two files and the counts in its text."""
    names = ("FogScout-Setup-1.2.3.exe", "FogScout-Setup-1.2.3.exe.sha256")
    return {"tag_name": tag, "draft": False, "prerelease": False,
            "body": "text\n\n" + COUNTS % '"build-5":{"version":"1.1","setup":20,"sha256":0}',
            "assets": [{"name": n, "state": "uploaded", "download_count": 3} for n in names], **kw}


def _checkout(folder):
    """The files the job has: exactly those its checkout names."""
    step = next(t for t in _steps() if "sparse-checkout: |" in t)
    for name in step.split("sparse-checkout: |\n", 1)[1].split("sparse-checkout-cone-mode", 1)[0].split():
        (folder / name).parent.mkdir(exist_ok=True)
        there = os.path.join(ROOT, *name.split("/"))
        (shutil.copytree if os.path.isdir(there) else shutil.copy)(there, folder / name)
    note = "".join(f"## {code}\n### {code} Kopf\n- {code}: neu\n" for code in ("en", "de", "it", "ru", "zh", "ja", "ko"))
    (folder / "news" / "1.2.3.md").write_text(note, encoding="utf-8")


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
GH_RELEASE = r'''#!/usr/bin/env bash
printf '%s\n' "gh $*" >> "$FAKE/calls"
filter=.; for a in "$@"; do [ "$last" = -q ] && filter=$a; last=$a; done
case "$*" in
  "release view --json name -q .name") echo "Fog Scout 1.2.2 (Build 11)"; exit 0 ;;
  "release download "*) echo '{"format": "fogscout-downloads", "builds": {"build-4": {"setup": 100}}}' > "$7"; exit 0 ;;
  "release create "*)
    cat notes.md > "$FAKE/notes"; printf '%s\n' "$@" > "$FAKE/created"; mkdir "$FAKE/up"
    for a in "${@:4}"; do case "$a" in --*) break ;; esac; cat "$a" > "$FAKE/up/${a##*/}"; done
    exit 0 ;;
  "release delete "*) [ ! -f "$FAKE/keeps-$3" ]; exit ;;
  "api -X DELETE "*) exit 0 ;;
  "release list "*) jq -r '.[].tag_name' < "$(ls "$FAKE"/releases* | sed -n '$p')"; exit ;;
  "api repos/$GH_REPO/releases?per_page=100"*)
    n=$(cat "$FAKE/asked" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE/asked"
    while [ ! -f "$FAKE/releases$n" ]; do n=$((n - 1)); done; f="$FAKE/releases$n" ;;
  "api repos/$GH_REPO/git/matching-refs/tags/$TAG")
    n=$(cat "$FAKE/tags" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE/tags"
    while [ ! -f "$FAKE/tag$n" ]; do n=$((n - 1)); done; f="$FAKE/tag$n" ;;
  "api repos/$GH_REPO/git/matching-refs/tags/build-"*)
    n=$(cat "$FAKE/reads" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE/reads"
    while [ ! -f "$FAKE/refs$n" ]; do n=$((n - 1)); done; f="$FAKE/refs$n" ;;
  *) exit 9 ;;
esac
if [ "$filter" = . ]; then cat "$f"; else jq -r "$filter" < "$f"; fi
'''
PYTHON = r'''#!/usr/bin/env bash
printf '%s\n' "python3 $*" >> "$FAKE/calls"
exit "$(cat "$FAKE/tested")"
'''
SLEEP = '#!/usr/bin/env bash\nprintf "%s\\n" "sleep $*" >> "$FAKE/calls"\n'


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
        if sys.platform == "win32":                   # jq ends its lines there with CR LF, the runner's (Linux) does not
            stubs["jq"] = f'#!{there}\nset -o pipefail\n"{_tool("jq").replace(os.sep, "/")}" "$@" | tr -d "\\r"\n'
        for name, text in stubs.items():
            (bin_ / name).write_text(text.replace("#!/usr/bin/env bash", "#!" + there), encoding="utf-8", newline="\n")
            (bin_ / name).chmod(0o755)
        keep = {k: os.environ[k] for k in ("SYSTEMROOT", "TEMP", "TMP", "TMPDIR") if k in os.environ}
        script = textwrap.dedent(step.split("run: |\n", 1)[1])
        # the runner's own way for "run:" without a shell named
        return subprocess.run([bash, "--noprofile", "--norc", "-e", "-c", script], cwd=tmp_path, capture_output=True,
                              text=True, encoding="utf-8", timeout=60, env={**keep, "PYTHONUTF8": "1", **env, "PATH": str(bin_)})      # the runner is UTF-8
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
    asked = [c for c in calls if c.startswith("python3 ")]             # FSC-0114: the note first, then the long wait
    assert asked == ["python3 tools/release_notes.py --check", "python3 tools/release_checks.py"]
    assert look(releases=())[:2] == YES                                  # the first; a tag with a longer name
    assert look(refs=[("build-120", "commit", OTHER)])[:2] == YES


def test_a_release_that_is_there_already_is_left_alone(look):
    here = ("build-12", "commit", SHA)
    code, said, out, calls = look(releases=("build-12", "build-11"), refs=[here, ("build-120", "commit", OTHER)])
    assert (code, said) == NO and "gibt es schon" in out and "python3 tools/release_checks.py" not in calls
    for refs in ([], [("build-12", "commit", OTHER)], [("build-12", "tag", SHA)], [("build-120", "commit", SHA)]):
        code, said, out, calls = look(releases=("build-12", "build-11"), refs=refs)
        assert code == 1 and said == [] and "::error::" in out and "von Hand" in out, out
        assert "python3 tools/release_checks.py" not in calls and not [c for c in calls if "delete" in c.lower()]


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
NOT_REFS = [json.dumps([bad]) for bad in ({"ref": "refs/tags/build-120"},
                                          {"ref": None, "object": {"type": "commit", "sha": SHA}},
                                          {"ref": "refs/tags/build-120", "object": {"type": "commit"}},
                                          {"ref": "refs/tags/build-120", "object": {"type": "commit", "sha": 7}})]


@pytest.mark.parametrize("asked", ["releases1", "releases2", "refs"])
def test_an_answer_of_another_form_never_means_that_there_is_nothing(look, asked):
    for text in NOT_A_LIST + (NOT_REFS if asked == "refs" else NOT_RELEASES):
        code, said, out, calls = look(raw={asked: text})
        assert code != 0 and said == [], (text, out)
        assert ("python3 tools/release_checks.py" in calls) == (asked != "releases1")


SETUP = "FogScout-Setup-1.2.3.exe"
BYTES = b"MZ\r\n\x00\xff\x1a setup\n"
HALF = {
    "a draft": {"draft": True},
    "a prerelease": {"prerelease": True},
    "no files": {"assets": []},
    "no setup": {"assets": [a for a in _release("")["assets"] if a["name"] != SETUP]},
    "no checksum": {"assets": [a for a in _release("")["assets"] if a["name"] != SETUP + ".sha256"]},
    "the checksum of another": {"assets": [{**a, "name": a["name"].replace("3.exe.sha", "4.exe.sha")}
                                           for a in _release("")["assets"]]},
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


# TASK-004, 3: the step that publishes and tidies up, run whole
@pytest.fixture
def publish(tmp_path, shell):
    """``publish(first, second, …)``: the releases GitHub lists each time it is asked (the last answer stays); a text is
    sent as it is. It is asked twice before the new release is made; without a third answer that one is listed from then on.
    ``refs``: the texts sent for the tags of all builds, one after the other (else ``tags``). ``at``: the same for what the new tag is at – (kind, commit), None while GitHub does not list it.
    → (exit code, output, calls)."""
    fake = tmp_path / "fake"
    _checkout(tmp_path)

    def go(*answers, tags=("build-9", "build-10", "build-11", "build-12", "build-13", "build-120", "other"), keeps=(), refs=None,
           at=(("commit", SHA),)):
        for folder in (fake, tmp_path / "setup", tmp_path / "kept"):
            shutil.rmtree(folder, ignore_errors=True)
        fake.mkdir()
        (tmp_path / "setup").mkdir()
        (tmp_path / "setup" / SETUP).write_bytes(BYTES)
        if len(answers) < 3 and not isinstance(answers[-1], str):
            answers = (*answers, answers[-1])[:2] + (("build-12", *answers[-1]),)
        for n, answer in enumerate(answers, 1):
            text = answer if isinstance(answer, str) else json.dumps([t if isinstance(t, dict) else _release(t) for t in answer])
            (fake / f"releases{n}").write_text(text, encoding="utf-8")
        found = [{"ref": f"refs/tags/{t}", "object": {"type": "commit", "sha": OTHER}} for t in tags]
        for n, text in enumerate([json.dumps(found)] if refs is None else refs, 1):
            (fake / f"refs{n}").write_text(text, encoding="utf-8")
        for n, answer in enumerate(at, 1):
            new = [("build-120", ("commit", OTHER))] + ([("build-12", answer)] if answer else [])
            new = [{"ref": f"refs/tags/{t}", "object": {"type": kind, "sha": sha}} for t, (kind, sha) in new] \
                if not isinstance(answer, str) else answer
            (fake / f"tag{n}").write_text(new if isinstance(new, str) else json.dumps(new), encoding="utf-8")
        for tag in keeps:
            (fake / f"keeps-{tag}").touch()
        python = f'#!/usr/bin/env bash\nexec "{sys.executable.replace(os.sep, "/")}" "$@"\n'
        r = shell(_steps()[-1], {"gh": GH_RELEASE, "python3": python, "sleep": SLEEP}, FAKE=fake.as_posix(), GH_REPO="o/r",
                  TAG="build-12", RUN="12", SHOWN="2", GITHUB_SHA=SHA, GITHUB_REPOSITORY="o/r",
                  GITHUB_WORKSPACE=tmp_path.as_posix())
        return r.returncode, r.stdout + r.stderr, (fake / "calls").read_text(encoding="utf-8").splitlines()
    return go


def _gone(calls):
    return ([c.split()[3] for c in calls if c.startswith("gh release delete ")],
            [c.rsplit("/", 1)[1] for c in calls if c.startswith("gh api -X DELETE ")])


def _made(calls):
    return [c for c in calls if c.startswith("gh release create build-12 ")]


def test_the_release_comes_out_and_only_older_ones_go(publish, tmp_path):
    code, out, calls = publish(("build-11", "build-9", "other", "build-1234567890"))
    assert code == 0 and len(_made(calls)) == 1, out
    assert f"create build-12 {SETUP} {SETUP}.sha256 --target {SHA}" in _made(calls)[0]      # nothing else to download
    notes = (tmp_path / "fake" / "notes").read_text(encoding="utf-8")
    assert "Downloads of earlier builds (setup): 26\n" in notes and "downloads.json" not in notes
    assert notes.splitlines()[-2] == "" and json.loads(notes.splitlines()[-1][len("<!-- fogscout-downloads "):-len(" -->")])["builds"] == {
        "build-5": {"version": "1.1", "setup": 20, "sha256": 0},
        **{f"build-{n}": {"version": "1.2.3", "setup": 3, "sha256": 3} for n in (9, 11)}}
    assert _gone(calls) == (["build-11", "build-9"], ["build-10"])       # a tag left alone; never 13 or 120, nor other names


def test_the_page_has_the_note_in_seven_languages_and_nothing_comes_out_without_it(publish, tmp_path):
    """FSC-0114"""
    code, out, _calls = publish(("build-11",))
    assert code == 0, out
    notes = (tmp_path / "fake" / "notes").read_text(encoding="utf-8")
    assert "## What is new\n\n### en Kopf\n\n- en: neu\n\n<details><summary>Deutsch</summary>\n\n### de Kopf\n\n- de: neu\n\n</details>" in notes
    assert notes.count("<details>") == 6 and notes.index("ko: neu") < notes.index("SHA-256 of") < notes.index("## Guide")
    (tmp_path / "news" / "1.2.3.md").unlink()
    code, out, calls = publish(("build-11",))
    assert code != 0 and "news/1.2.3.md" in out and not _made(calls) and _gone(calls) == ([], [])


def test_what_goes_up_is_the_setup_that_was_built_and_its_checksum(publish, tmp_path):
    whole = hashlib.sha256(BYTES).hexdigest()
    code, out, _calls = publish(("build-11",))
    assert code == 0, out
    up = {p.name: p.read_bytes() for p in (tmp_path / "fake" / "up").iterdir()}
    assert sorted(up) == [SETUP, SETUP + ".sha256"] and up[SETUP] == BYTES
    digest, name = up[SETUP + ".sha256"].decode().split()
    assert digest == whole and name.removeprefix("*") == SETUP            # Windows' sha256sum puts a star before the name
    assert f"SHA-256 of {SETUP}: {whole}\n" in (tmp_path / "fake" / "notes").read_text(encoding="utf-8")
    assert (tmp_path / "fake" / "created").read_text(encoding="utf-8").splitlines() == [
        "release", "create", "build-12", SETUP, SETUP + ".sha256", "--target", SHA,
        "--title", "Fog Scout 1.2.3 (Build 2)", "--notes-file", "notes.md", "--latest"]


def test_nothing_older_goes_before_the_new_tag_is_at_this_commit(publish):
    code, out, calls = publish(("build-11",))
    assert code == 0 and _waited(calls) == 0 and _gone(calls)[0] == ["build-11"], out
    code, out, calls = publish(("build-11",), at=(None, None, ("commit", SHA)))          # listed a moment later
    assert code == 0 and _waited(calls) == 2 and _gone(calls)[0] == ["build-11"], out
    code, out, calls = publish(("build-11",), at=("", "<html>", None, "{}", ("commit", SHA)))      # or no answer for a moment
    assert code == 0 and _waited(calls) == 4 and _gone(calls)[0] == ["build-11"], out
    for at in (("commit", OTHER), ("tag", SHA), None, "", "[{}]"):
        code, out, calls = publish(("build-11",), at=(at,))
        assert code == 1 and _made(calls) and _gone(calls) == ([], []) and _waited(calls) == 4, out
        assert "::error::build-12 ist veröffentlicht" in out and "von Hand" in out


def _waited(calls):
    return calls.count("sleep 2")


BEFORE = (("build-11",), ("build-11",))                              # what is listed until the new release is made


def test_older_builds_go_once_the_new_release_is_listed(publish):
    new = ("build-12", "build-11")
    for late, waits in (((("build-11",), new), 1), (("", "<html>", ("build-11",), new), 3),
                        (((_release("build-12", **HALF["no checksum"]), "build-11"), new), 1)):
        code, out, calls = publish(*BEFORE, *late)
        assert code == 0 and _waited(calls) == waits and _gone(calls) == (["build-11"], ["build-9", "build-10"]), out
    for never in (("build-11",), ("build-13", "build-11"), ("build-120", "build-11"), ()):
        code, out, calls = publish(*BEFORE, never)
        assert code == 1 and _made(calls) and _waited(calls) == 4 and _gone(calls) == ([], []), out
        assert "::error::build-12 ist angelegt, aber es steht nicht in der Liste" in out and "von Hand" in out


@pytest.mark.parametrize("what", [*HALF, "twice"])
def test_a_new_release_that_is_not_listed_whole_lets_the_older_ones_stay(publish, what):
    new = ("build-12", _release("build-12", draft=True)) if what == "twice" else (_release("build-12", **HALF[what]),)
    code, out, calls = publish(*BEFORE, (*new, "build-11"))
    assert code == 1 and _made(calls) and _waited(calls) == 4 and _gone(calls) == ([], []), out
    assert "::error::build-12 ist angelegt, aber es steht nicht als fertiges Release" in out and "von Hand" in out


def test_both_lists_are_read_before_the_first_one_goes(publish):
    code, out, calls = publish(("build-11", "build-9"))
    first = next(i for i, c in enumerate(calls) if c.startswith("gh release delete "))
    rest = [c for c in calls[first:] if not c.startswith(("gh release delete ", "gh api -X DELETE "))]
    assert code == 0 and rest == [], out
    tags = json.dumps([{"ref": "refs/tags/build-9", "object": {"type": "commit", "sha": OTHER}}])
    code, out, calls = publish(("build-11",), refs=("", "[{}]", tags))                      # no answer for a moment
    assert code == 0 and _waited(calls) == 2 and _gone(calls) == (["build-11"], ["build-9"]), out


def test_both_steps_mean_the_same_by_a_whole_release():
    looks = [re.findall(r"jq -r --arg tag \"\$TAG\" '(.+?)' <<<", step, re.S) for step in (_check_step(), _steps()[-1])]
    assert [len(found) for found in looks] == [1, 1]
    assert looks[0][0].split() == looks[1][0].split()


def _with_file(tag, **kw):
    """A release from up to 1.61.13: its counts are a file."""
    r = _release(tag, body="text", **kw)
    return {**r, "assets": [*r["assets"], {"name": "downloads.json", "state": "uploaded", "download_count": 1}]}


def test_the_counts_of_a_release_that_still_has_the_file_go_on(publish, tmp_path):
    code, out, calls = publish((_with_file("build-11"),))
    assert code == 0 and "gh release download build-11 --pattern downloads.json --output kept/build-11.json" in calls, out
    assert "(setup): 103\n" in (tmp_path / "fake" / "notes").read_text(encoding="utf-8") and _gone(calls)[0] == ["build-11"]


def test_a_release_without_its_counts_stops_the_job_before_anything_goes(publish):
    code, out, calls = publish((_release("build-11", body="somebody wrote it anew"),))
    assert code != 0 and "::error::" in out and "build-11" in out and not _made(calls) and _gone(calls) == ([], []), out


def test_a_newer_build_that_came_out_meanwhile_stays(publish):
    """Before: every build but this one was „older“ – the newer one, its tag and its counts with it."""
    code, out, calls = publish(("build-11",), ("build-13", "build-11"))
    assert code == 1 and "nicht neuer" in out and not _made(calls) and _gone(calls) == ([], [])
    code, out, calls = publish(("build-11",), ("build-11",), ("build-13", "build-12", "build-11"))
    assert code == 0 and _made(calls) and _gone(calls)[0] == ["build-11"] and "build-13" not in _gone(calls)[1], out
    code, out, calls = publish((_with_file("build-13"), "build-11"))
    assert not [c for c in calls if c.startswith("gh release download build-13")]


@pytest.mark.parametrize("answer", ["", "{}", "[{}]", "<html>"])
def test_a_list_that_did_not_come_stops_the_job_before_anything_goes(publish, answer):
    assert publish(answer)[0] != 0
    code, out, calls = publish(("build-11",), answer)
    assert code != 0 and not _made(calls) and _gone(calls) == ([], []), out
    code, out, calls = publish(("build-11",), ("build-11",), answer)
    assert code != 0 and _made(calls) and _gone(calls) == ([], []), out                  # out, but not tidied up: seen
    code, out, calls = publish(("build-11",), refs=(answer,))
    assert code != 0 and _made(calls) and _gone(calls) == ([], []), out
    assert "::error::build-12 ist angelegt, aber die Liste der Tags kam nicht" in out and "von Hand" in out


def test_the_tag_of_a_release_that_could_not_be_deleted_stays(publish):
    """Without its tag GitHub turns a release into a draft."""
    code, out, calls = publish(("build-11", "build-9"), keeps=("build-11",))
    assert code == 0 and "Konnte build-11 nicht entfernen" in out and _gone(calls) == (["build-11", "build-9"], ["build-10"]), out
