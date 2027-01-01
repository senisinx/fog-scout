"""1.28 (audit F8): the CI workflow – read as text (no YAML package in the project): every action pinned to a full
commit SHA, older runs of a pull request cancelled (never on main), the Pythons start.bat accepts are the ones the
tests run on, and the jobs on 3.12 keep their old check names."""
import itertools
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOWS = os.path.join(ROOT, ".github", "workflows")


def _read(name):
    with open(os.path.join(WORKFLOWS, name), encoding="utf-8") as fh:
        return fh.read()


def test_every_action_is_pinned_to_a_full_commit_sha():
    for name in os.listdir(WORKFLOWS):
        if not name.endswith((".yml", ".yaml")):
            continue
        uses = re.findall(r"^\s*-?\s*uses:\s*(\S+)(.*)$", _read(name), re.M)
        # release-source.yml uses no action at all (it runs nothing of a pull request): test_repo_hygiene
        assert uses or name == "release-source.yml", name
        for ref, comment in uses:
            assert re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}", ref), (name, ref)
            assert re.search(r"#\s*v\d", comment), (name, ref, "the tag belongs in the comment")


WRITES = {("build.yml", "release"): {"contents", "id-token", "attestations"}}      # who may write, and what


def _rights(text):
    """{job, None for the whole file: {right: value}}. ``permissions: {}`` and a block of ``name: read|write|none`` are
    the only two ways to write it here; every other one is an error, so that none has to be guessed."""
    lines = [x for x in (re.sub(r"(^|\s)#.*$", "", x).rstrip() for x in text.splitlines()) if x]
    assert lines.count("jobs:") == 1
    out, jobs, job = {}, False, None
    for at, line in enumerate(lines):
        if not line.startswith(" "):
            jobs, job = line == "jobs:", None
        elif jobs and re.match(r"  \S", line):
            name = re.fullmatch(r"  ([\w-]+):", line)
            assert name, line                                        # no job in one line, none that stands for another
            job = name[1]
        if not re.search(r"\bpermissions\b", line, re.I):
            continue
        pad = "    " if job else ""
        assert line in (pad + "permissions: {}", pad + "permissions:") and job not in out, line
        rights = {}
        if line.endswith(":"):
            for row in itertools.takewhile(lambda x: x.startswith(pad + " "), lines[at + 1:]):
                right = re.fullmatch(pad + r"  ([a-z-]+): (read|write|none)", row)
                assert right and right[1] not in rights, row
                rights[right[1]] = right[2]
            assert rights, line
        out[job] = rights
    return out


def _check_rights(name, text):
    rights = _rights(text)
    assert None in rights, name                                      # else what the repository's settings say
    for job, has in rights.items():
        assert {r for r, v in has.items() if v == "write"} == WRITES.get((name, job), set()), (name, job)
    assert {job for file, job in WRITES if file == name} <= set(rights), name


def test_only_the_release_may_write_and_every_workflow_says_its_rights():
    names = [n for n in sorted(os.listdir(WORKFLOWS)) if n.endswith((".yml", ".yaml"))]
    assert {"build.yml", "tests.yml", "release-source.yml"} <= set(names)
    for name in names:
        _check_rights(name, _read(name))


@pytest.mark.parametrize("rights", [
    "    permissions:\n      contents: write\n", "    permissions: {contents: write}\n", "    permissions: write-all\n",
    "    permissions:\n      write-all\n", "    permissions:\n      packages: write\n",
    '    permissions:\n      "contents": "write"\n', '    "permissions": write-all\n', "    permissions: *all\n", "    permissions:\n"])
def test_another_job_that_may_write_is_noticed(rights):
    for name in ("build.yml", "tests.yml"):
        head, jobs = _read(name).split("\njobs:\n")
        other = "  other:\n    runs-on: ubuntu-latest\n%s    steps:\n      - run: echo\n"
        _check_rights(name, f"{head}\njobs:\n{other % ''}{jobs}")       # the job itself is no matter
        with pytest.raises(AssertionError):
            _check_rights(name, f"{head}\njobs:\n{other % rights}{jobs}")


def test_a_workflow_without_rights_of_its_own_or_with_more_of_them_is_noticed():
    text = _read("build.yml")
    head = "\npermissions:\n  contents: read\n"
    for was, new in ((head, "\n"), (head, "\npermissions: write-all\n"), (head, head.replace("read", "write")),
                     ("      actions: read ", "      actions: write "), ("      attestations: write\n", ""),
                     ("\n  release:\n", "\n  other: *release\n  release:\n")):
        assert text.count(was) == 1, was
        with pytest.raises(AssertionError):
            _check_rights("build.yml", text.replace(was, new))


def test_a_newer_push_cancels_only_runs_of_the_same_pull_request():
    text = _read("tests.yml")
    block = text[text.index("\nconcurrency:"):text.index("\njobs:")]
    assert "github.event.pull_request.number || github.ref" in block
    assert "cancel-in-progress: ${{ github.event_name == 'pull_request' }}" in block


def test_the_tests_run_on_every_python_start_bat_accepts():
    text = _read("tests.yml")
    linux = re.search(r"runs-on: ubuntu-latest.*?python: \[([^\]]*)\]", text, re.S).group(1)
    windows = re.search(r"runs-on: windows-latest.*?python: \[([^\]]*)\]", text, re.S).group(1)
    with open(os.path.join(ROOT, "start.bat"), encoding="utf-8", errors="replace") as fh:
        bat = fh.read()
    supported = re.findall(r"3\.1\d", re.search(r"Python (3\.1\d(?:, 3\.1\d)* oder 3\.1\d)", bat).group(1))
    assert re.findall(r"3\.1\d", linux) == supported                          # Linux: all of them
    win = re.findall(r"3\.1\d", windows)
    assert win == [supported[0], supported[-1]]                              # Windows: the lowest and highest
    assert "name: ${{ matrix.python == '3.12' && 'pytest'" in text            # required checks keep their names
    assert "name: ${{ matrix.python == '3.12' && 'windows'" in text
    assert "if: matrix.python == '3.12'" in text and "pyflakes fogscout tests tools" in text


def test_a_hanging_windows_test_prints_its_stack_before_the_job_is_cut_off():
    """1.57.206: a test hung for good about 6 minutes in; the job's limit came before --timeout=900 and the log named
    neither the test nor its stack. A suite takes up to 16 minutes there, so the stack has to come within 4."""
    text = _read("tests.yml")
    job = text[text.index("\n  windows-part:"):text.index("\n  windows:")]
    limit = int(re.search(r"timeout-minutes: (\d+)", job).group(1))
    calls = [line for line in job.splitlines() if "-m pytest" in line]
    assert calls
    for call in calls:
        assert int(re.search(r"-o faulthandler_timeout=(\d+)", call).group(1)) <= (limit - 16) * 60, call


ALONE = "tests/one_at_a_time.txt"
# What only one program at a time can have: the focus, the clipboard, Windows' own windows and hotkeys (user32).
SHARED = re.compile(r"\.(?:activateWindow|setActiveWindow|setFocus|hasFocus|isActiveWindow|focusWidget|clipboard)\("
                    r"|\bwindll\.user32\b|\bWinDLL\(\s*[\"']user32\b")


def _alone():
    with open(os.path.join(ROOT, *ALONE.split("/")), encoding="utf-8") as fh:
        return fh.read().splitlines()


def test_the_windows_steps_leave_no_test_file_out():
    """Two steps there: the files of the list one after the other, all others in parallel. Both take the list from the same
    file, so what one step leaves out is just what the other runs."""
    text = _read("tests.yml")
    job = text[text.index("\n  windows-part:"):text.index("\n  windows:")]
    steps = [s for s in job.split("\n      - ") if "-m pytest" in s and "tests/test_windows.py" not in s]
    lines = [[x.strip() for x in s[s.index("run: |") + 6:].splitlines() if x.strip()] for s in steps]
    call = "python -X faulthandler -m pytest -q --timeout=900 -o faulthandler_timeout=120 --part=${{ matrix.part }}/8 "
    assert lines == [[f"$alone = Get-Content {ALONE}", call + "$alone"],
                     [f'$others = Get-Content {ALONE} | ForEach-Object {{ "--ignore=$_" }}', call + "--durations=15 -n auto tests $others"]]
    assert not re.search(r"\n        (?:if|continue-on-error|shell|working-directory):", "".join(steps))


GATE = 'test "$RESULT" = "success" || test "$RESULT $BEFORE" = "skipped success/yes"'


def test_a_required_check_passes_only_with_green_parts_or_the_word_that_develop_had_them():
    """The line itself, run by a shell: left-out parts count only when "already" ended well and said yes."""
    bash = shutil.which("bash") if os.name != "nt" else None
    if not bash:
        pytest.skip("bash of the Linux runner")
    ends, good = ("success", "failure", "cancelled", "skipped", ""), []
    for result in ends:
        for before in [f"{e}/{said}" for e in ends for said in ("yes", "", "no")]:
            r = subprocess.run([bash, "-e", "-c", GATE], env={"RESULT": result, "BEFORE": before}, timeout=30)
            good += [(result, before)] if r.returncode == 0 else []
    assert [g for g in good if g[0] != "success"] == [("skipped", "success/yes")]
    assert len(good) == 16                                           # and every one with green parts


def test_only_a_release_may_rest_on_the_tests_of_develop():
    """The look is for main alone – a pull request into develop runs everything – and may read, nothing else."""
    text = _read("tests.yml")
    job = text[text.index("\n  already:"):text.index("\n  pytest-part:")]
    assert ("    if: >-\n      github.ref == 'refs/heads/main' || (github.base_ref == 'main' && github.head_ref == 'develop'\n"
            "      && github.event.pull_request.head.repo.full_name == github.repository)\n") in job
    assert "    permissions:\n      contents: read\n      actions: read " in job
    assert "persist-credentials: false" in job and "fetch-depth: 2 " in job and "continue-on-error" not in job
    runs = re.findall(r"^        run: (.*)$", job, re.M)
    assert runs == ["python3 tools/update_guard.py HEAD^1 HEAD", "python3 tools/tested_before.py"]
    assert "tested: ${{ steps.look.outputs.tested }}" in job and job.index("id: look") < job.index("tested_before.py")


@pytest.mark.parametrize("job, after, parts", [("pytest", "windows-part", 4), ("windows", "", 8)])
def test_every_part_of_the_tests_runs_and_all_must_pass(job, after, parts):
    """The parts are 1 … n of n, and the required checks look at all of them – also when one was cancelled or left out: a
    job that is skipped would count as passed."""
    text = _read("tests.yml")
    part = text[text.index(f"\n  {job}-part:"):text.index(f"\n  {job}:")]
    gate = text[text.index(f"\n  {job}:"):text.index(f"\n  {after}:") if after else None]
    assert re.findall(r"^        part: (.*)$", part, re.M) == [str(list(range(1, parts + 1)))]
    calls = [x for x in part.splitlines() if "-m pytest" in x and '-k "media_foundation or file_window_of_windows"' not in x]
    assert calls and all(f" --part=${{{{ matrix.part }}}}/{parts} " in x for x in calls)
    head = part[:part.index("    steps:")]
    assert not re.search(r"^ +(?:continue-on-error|exclude|include|max-parallel):", head, re.M)
    # left out for one reason alone: the job "already" said that develop was tested with the very same files
    assert re.findall(r"^    needs: (.*)$", head, re.M) == ["already"]
    assert [x.split("      #")[0].strip() for x in re.findall(r"^ +if: (.*)$", head, re.M)] == [
        "${{ !cancelled() && needs.already.outputs.tested != 'yes' }}"]
    lines = [x.strip() for x in gate.splitlines() if x.strip() and not x.strip().startswith("#")]
    assert lines[2:4] == [f"needs: [already, {job}-part]", "if: always()"]
    assert lines[-5:] == ["- name: Alle Teile grün", "env:", f"RESULT: ${{{{ needs.{job}-part.result }}}}",
                          "BEFORE: ${{ needs.already.result }}/${{ needs.already.outputs.tested }}", f"run: {GATE}"]
    assert "continue-on-error" not in part + gate
    pythons = re.findall(r"python: \[([^\]]*)\]", part + gate)
    assert len(pythons) == 2 and pythons[0] == pythons[1]


def test_every_test_is_in_exactly_one_part():
    """By its name alone, so it does not matter what else a runner collects – asked of pytest itself."""
    def names(*more):
        out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *more,
                              "tests/test_ticktime.py", "tests/test_net.py", "tests/test_workflow.py"], cwd=ROOT,
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        return [x for x in out.stdout.splitlines() if "::" in x], out
    whole, _out = names()
    parts = [names(f"--part={n}/5")[0] for n in range(1, 6)]
    assert len(whole) > 30 and all(parts)
    assert sorted(sum(parts, [])) == sorted(whole)
    for wrong in ("0/5", "6/5", "2", "a/b", "1/0"):
        got, out = names(f"--part={wrong}")
        assert not got and out.returncode == 4, wrong                    # a wrong part ends the step, it does not pass


def test_the_list_names_test_files_that_are_there_each_once():
    """An empty list would run the whole suite one by one, a wrong name end the step – and a blank line be a file."""
    names = _alone()
    assert names and names == sorted(set(names))
    assert all(re.fullmatch(r"tests/test_\w+\.py", n) and os.path.isfile(os.path.join(ROOT, *n.split("/"))) for n in names)


def test_a_test_file_that_needs_the_desktop_to_itself_is_on_the_list():
    """In parallel another test's window takes the focus or the clipboard away in the middle of a test. A new file that
    asks for one of them belongs in tests/one_at_a_time.txt."""
    here, need = os.path.join(ROOT, "tests"), []
    for name in sorted(os.listdir(here)):
        if re.fullmatch(r"test_\w+\.py", name) and name != os.path.basename(__file__):
            with open(os.path.join(here, name), encoding="utf-8") as fh:
                if SHARED.search(fh.read()):
                    need.append("tests/" + name)
    assert "tests/test_windows.py" in need and "tests/test_qt.py" in need              # the pattern still finds them
    assert [n for n in need if n not in _alone()] == []


def test_the_installer_check_never_waits_without_a_limit():
    """1.57.135: the step "Installer ausprobieren" hung twice until the job's 30 minutes (runs 46325904178,
    46963030277 – the second one a release, which was then skipped) without a line of output. Every wait in it is
    bounded (Wait-Bounded) and says which call hung; Start-Process -Wait and a bare WaitForExit() never come back."""
    text = _read("build.yml")
    start = text.index("- name: Installer ausprobieren")
    step = text[start:text.index("- uses:", start)]
    assert not re.search(r"-Wait\b", step)                        # Start-Process -Wait waits without end
    assert step.count(".WaitForExit()") == 1                           # only inside Wait-Bounded, after the bound
    starts = re.findall(r"Start-Process [^\n]*", step)
    assert starts and all("-PassThru" in call for call in starts)
    assert len(starts) == len(re.findall(r"Wait-Bounded \$\w+ ", step))   # each start has its bounded wait
    assert "function Wait-Bounded" in step and "function Show-Hang" in step and "Get-Content $logFile" in step
