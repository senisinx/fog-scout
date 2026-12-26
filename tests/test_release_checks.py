"""FSC-0024: before a release is published, tools/release_checks.py finds the run of tests.yml for exactly this commit
(a push to main), waits a bounded time for it and wants every job of it green. GitHub's answers are made up here;
nothing goes out."""
import os
import re
import sys
from urllib.parse import parse_qs, urlsplit

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import release_checks as rc  # noqa: E402

REPO, SHA, OTHER = "senisinx/fog-scout", "a" * 40, "b" * 40
JOBS = ("pytest", "pytest (3.13)", "pytest (3.14)", "windows", "windows (3.14)")


def _run(state="success", **kw):
    """A run of tests.yml: ``state`` = its conclusion, or a status while it is not through."""
    waiting = state in ("queued", "in_progress", "waiting", "pending", "requested")
    return dict({"id": 7, "run_number": 70, "path": ".github/workflows/tests.yml", "event": "push", "head_branch": "main",
                 "head_sha": SHA, "status": state if waiting else "completed", "conclusion": None if waiting else state},
                **kw)


def _jobs(**other):
    return [{"name": n, "status": "completed", "conclusion": other.get(n, "success")} for n in JOBS]


class GitHub:
    """Answers as the REST API does, in pages; ``rounds`` = the runs it lists, one entry per time it is asked (the last
    one stays). It ignores the filters of the address: what a run is has to be read from the run itself."""

    def __init__(self, *rounds, jobs=None):
        self.rounds, self.jobs = list(rounds), _jobs() if jobs is None else jobs
        self.asked, self.now = [], 0.0

    def api(self, path):
        self.asked.append(path)
        url = urlsplit(path)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        page, per = int(query.get("page", 1)), int(query.get("per_page", 30))
        if url.path == f"repos/{REPO}/actions/workflows/tests.yml/runs":
            assert (query["head_sha"], query["event"], query["branch"]) == (SHA, "push", "main")
            name, found = "workflow_runs", self.rounds[0]
            if len(self.rounds) > 1 and (isinstance(found, Exception) or page * per >= len(found)):
                self.rounds.pop(0)
        else:
            assert re.fullmatch(rf"repos/{REPO}/actions/runs/\d+/jobs", url.path), path
            assert query["filter"] == "latest"
            name, found = "jobs", self.jobs
        if isinstance(found, Exception):
            raise found
        return {"total_count": len(found), name: found[(page - 1) * per:page * per]}

    def sleep(self, seconds):
        assert seconds > 0
        self.now += seconds

    def check(self):
        return rc.wait_for_tests(REPO, SHA, api=self.api, sleep=self.sleep, clock=lambda: self.now, say=lambda _t: None)


def test_a_green_run_passes_at_once():
    hub = GitHub([_run()])
    assert hub.check() == 7 and hub.now == 0


@pytest.mark.parametrize("state", ["queued", "in_progress", "waiting", "pending", "requested"])
def test_a_run_that_is_still_going_is_waited_for(state):
    hub = GitHub([_run(state)], [_run(state)], [_run()])
    assert hub.check() == 7 and 0 < hub.now < rc.LIMIT


@pytest.mark.parametrize("end", ["failure", "cancelled", "timed_out", "skipped", "neutral", "action_required", "stale",
                                 "startup_failure", None])
def test_a_run_that_ends_any_other_way_than_green_stops_the_release(end):
    done = _run("failure", conclusion=end)
    with pytest.raises(rc.NotTested, match="nicht erfolgreich"):
        GitHub([_run("in_progress")], [done]).check()
    with pytest.raises(rc.NotTested, match="nicht erfolgreich"):
        GitHub([done]).check()


NOT_THE_RUN = {
    "none": [],
    "another event": [_run(event="pull_request")],
    "by hand": [_run(event="workflow_dispatch")],
    "another branch": [_run(head_branch="develop")],
    "another commit": [_run(head_sha=OTHER)],
    "another workflow of the same name": [_run(path=".github/workflows/other.yml", name="Tests")],
}


@pytest.mark.parametrize("what", NOT_THE_RUN)
def test_only_the_push_of_this_commit_to_main_counts(what):
    hub = GitHub(NOT_THE_RUN[what])
    with pytest.raises(rc.NotTested, match="kein Lauf"):
        hub.check()
    assert hub.now == 0                                               # a run that is not there is not waited for


@pytest.mark.parametrize("job", JOBS)
@pytest.mark.parametrize("end", ["skipped", "cancelled", "failure", None])
def test_every_expected_job_has_to_be_green_itself(job, end):
    """GitHub calls a run with a skipped job successful all the same."""
    with pytest.raises(rc.NotTested, match=re.escape(f"„{job}“")):
        GitHub([_run()], jobs=_jobs(**{job: end})).check()


def test_a_job_that_is_missing_stops_the_release():
    with pytest.raises(rc.NotTested, match=r"windows \(3\.14\).*fehlt"):
        GitHub([_run()], jobs=_jobs()[:-1]).check()


def test_two_jobs_of_one_name_both_have_to_be_green():
    twice = _jobs() + [{"name": "pytest", "status": "completed", "conclusion": "failure"}]
    with pytest.raises(rc.NotTested):
        GitHub([_run()], jobs=twice).check()
    with pytest.raises(rc.NotTested):
        GitHub([_run()], jobs=twice[::-1]).check()


def test_the_answer_is_read_to_its_last_page():
    others = [_run("failure", id=1000 + n, run_number=n, event="pull_request") for n in range(rc.PER_PAGE * 2)]
    fill = [{"name": f"more {n}", "status": "completed", "conclusion": "success"} for n in range(rc.PER_PAGE)]
    assert GitHub(others + [_run(run_number=900)], jobs=fill + _jobs()).check() == 7
    with pytest.raises(rc.NotTested, match="windows"):                 # a red job on the second page is seen
        GitHub([_run()], jobs=fill + _jobs(windows="failure")).check()


def test_of_several_runs_the_newest_one_counts():
    old, new = _run(id=1, run_number=5), _run("failure", id=2, run_number=6)
    for order in ([old, new], [new, old]):
        with pytest.raises(rc.NotTested):
            GitHub(order).check()
    assert GitHub([_run("cancelled", id=1, run_number=5), _run(id=2, run_number=6)]).check() == 2


def test_the_wait_has_an_end():
    hub = GitHub([_run("in_progress")])
    with pytest.raises(rc.NotTested, match="nach .* Minuten"):
        hub.check()
    assert rc.LIMIT - rc.PAUSE <= hub.now <= rc.LIMIT


def test_a_short_failure_of_github_is_asked_again_a_lasting_one_ends_it():
    assert GitHub(rc.ApiError("502"), [_run("in_progress")], rc.ApiError("502"), [_run()]).check() == 7
    hub = GitHub(rc.ApiError("502"))
    with pytest.raises(rc.NotTested, match="502"):
        hub.check()
    assert hub.now < rc.LIMIT / 2


@pytest.mark.parametrize("answer", [None, [], {}, {"total_count": 1}, {"total_count": 1, "workflow_runs": "x"},
                                    {"total_count": 3, "workflow_runs": [_run()]},
                                    {"total_count": 1, "workflow_runs": [None]}])
def test_an_answer_of_another_form_is_no_pass(answer):
    hub = GitHub([])
    hub.api = lambda _path: answer
    with pytest.raises(rc.NotTested):
        hub.check()


def test_the_expected_jobs_are_those_of_tests_yml():
    with open(os.path.join(ROOT, ".github", "workflows", "tests.yml"), encoding="utf-8") as fh:
        tests = fh.read()
    expected = []
    for job in ("pytest", "windows"):
        part = tests.split(f"\n  {job}:\n", 1)[1]
        assert f"matrix.python == '3.12' && '{job}' || format('{job} ({{0}})', matrix.python)" in part
        pythons = re.findall(r'"(3\.\d+)"', re.search(r"python: \[([^\]]+)\]", part).group(1))
        expected += [job if p == "3.12" else f"{job} ({p})" for p in pythons]
    assert sorted(rc.JOBS) == sorted(expected) == sorted(JOBS)
    assert re.findall(r"^  ([\w-]+):$", tests[tests.index("\njobs:\n"):], re.M) == ["pytest", "windows"]   # no job left out
    limits = [int(n) for n in re.findall(r"timeout-minutes: (\d+)", tests)]
    assert max(limits) * 60 < rc.LIMIT <= (max(limits) + 15) * 60         # the longest job plus a while in the queue


def test_the_command_ends_with_one_when_it_is_no_pass(monkeypatch, capsys):
    monkeypatch.setenv("GH_REPO", REPO)
    monkeypatch.setenv("GITHUB_SHA", SHA)

    def no(repo, sha):
        assert (repo, sha) == (REPO, SHA)
        raise rc.NotTested("x\ny")
    monkeypatch.setattr(rc, "wait_for_tests", no)
    assert rc.main() == 1
    assert capsys.readouterr().out == "::error::x y – nichts veröffentlicht\n"
    monkeypatch.setattr(rc, "wait_for_tests", lambda repo, sha: 7)
    assert rc.main() == 0
    monkeypatch.setenv("GITHUB_SHA", "main")
    assert rc.main() == 1
