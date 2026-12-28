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
    job = text[text.index("\n  windows:"):]
    steps = [s for s in job.split("\n      - ") if "-m pytest" in s and "tests/test_windows.py" not in s]
    lines = [[x.strip() for x in s[s.index("run: |") + 6:].splitlines() if x.strip()] for s in steps]
    call = "python -X faulthandler -m pytest -q --timeout=900 -o faulthandler_timeout=120 "
    assert lines == [[f"$alone = Get-Content {ALONE}", call + "$alone"],
                     [f'$others = Get-Content {ALONE} | ForEach-Object {{ "--ignore=$_" }}', call + "-n auto tests $others"]]
    assert not re.search(r"\n        (?:if|continue-on-error|shell|working-directory):", "".join(steps))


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
