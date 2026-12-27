"""1.28 (audit F8): the CI workflow – read as text (no YAML package in the project): every action pinned to a full
commit SHA, older runs of a pull request cancelled (never on main), the Pythons start.bat accepts are the ones the
tests run on, and the jobs on 3.12 keep their old check names."""
import os
import re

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
    job = text[text.index("\n  windows:"):]
    limit = int(re.search(r"timeout-minutes: (\d+)", job).group(1))
    calls = [line for line in job.splitlines() if "-m pytest" in line]
    assert calls
    for call in calls:
        assert int(re.search(r"-o faulthandler_timeout=(\d+)", call).group(1)) <= (limit - 16) * 60, call


def test_the_windows_steps_leave_no_test_file_out():
    """The updater's tests run in a step of their own there (in parallel): what one step leaves out, the other runs."""
    text = _read("tests.yml")
    everything, updater = [x for x in text[text.index("\n  windows:"):].splitlines()
                           if "-m pytest" in x and "tests/test_windows.py" not in x]
    left_out = [os.path.basename(x) for x in re.findall(r'--ignore(?:-glob)?=([^\s"]+)', everything)]
    taken = re.findall(r"tests/(test_[\w*]+\.py)", updater)
    assert re.search(r"faulthandler_timeout=\d+ tests ", everything) and " -n auto " in updater
    assert sorted(x.lstrip("*") for x in left_out) == sorted(taken) == ["test_start_bat.py", "test_update*.py"]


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
