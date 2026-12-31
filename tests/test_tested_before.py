"""tools/tested_before.py: a release rests on the tests of develop only when the files are the very same and that run was
green in every job. GitHub's answers are made up here; nothing goes out."""
import datetime
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

import release_checks as rc  # noqa: E402
import tested_before as tb  # noqa: E402

REPO, SHA = "senisinx/fog-scout", "a" * 40
NOW = datetime.datetime(2026, 12, 31, 12, tzinfo=datetime.timezone.utc)


def _run(**kw):
    return dict({"id": 7, "run_number": 70, "run_attempt": 1, "path": ".github/workflows/tests.yml", "event": "push",
                 "head_branch": "develop", "head_sha": SHA, "status": "completed", "conclusion": "success",
                 "run_started_at": "2026-12-31T11:00:00Z"}, **kw)


def _jobs(**ends):
    return [{"id": 100 + n, "name": name, "run_id": 7, "head_sha": SHA, "status": "completed",
             "conclusion": ends.get(name, "success"), "runner_id": 21, "steps": [{"name": "x", "conclusion": "success"}]}
            for n, name in enumerate(rc.JOBS)]


def _api(runs, jobs=None):
    def api(path):
        if "/workflows/tests.yml/runs?" in path:
            assert f"head_sha={SHA}&event=push&branch=develop" in path
            return {"total_count": len(runs), "workflow_runs": runs}
        if "/jobs?" in path:
            found = _jobs() if jobs is None else jobs
            return {"total_count": len(found), "jobs": found}
        return runs[0]
    return api


def test_a_green_run_of_develop_is_enough():
    assert tb.green_run(REPO, SHA, _api([_run()]), NOW) == 7


@pytest.mark.parametrize("runs, jobs", [
    ([], None), ([_run(conclusion="failure")], None), ([_run(conclusion="cancelled")], None),
    ([_run(status="in_progress", conclusion=None)], None), ([_run(event="pull_request")], None),
    ([_run(head_branch="main")], None), ([_run(head_sha="b" * 40)], None), ([_run(path=".github/workflows/x.yml")], None),
    ([_run(), _run(id=8, run_number=71, conclusion="failure")], None),                    # a newer one is red
    ([_run(run_started_at="2026-12-28T11:00:00Z")], None), ([_run(run_started_at="2027-01-01T11:00:00Z")], None),
    ([_run(run_started_at=None)], None), ([_run(run_started_at="2026-12-31T11:00:00")], None),
    ([_run()], _jobs(windows="skipped")), ([_run()], _jobs(pytest="failure")), ([_run()], _jobs()[1:]), ([_run()], [])])
def test_anything_else_is_not(runs, jobs):
    with pytest.raises((rc.NotTested, rc.ApiError)):
        tb.green_run(REPO, SHA, _api(runs, jobs), NOW)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """main and develop from one commit; ``git(...)`` in it."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")

    def git(*args):
        return subprocess.run(["git", *args], cwd=tmp_path, env=env, check=True, capture_output=True, text=True, timeout=60).stdout.strip()

    def commit(name, text):
        (tmp_path / name).write_text(text)
        git("add", "-A")
        git("commit", "-q", "-m", name)
    git("init", "-q", "-b", "main")
    commit("a", "1")
    git("checkout", "-q", "-b", "develop")
    commit("b", "2")
    monkeypatch.chdir(tmp_path)
    for name in [k for k in os.environ if k.startswith("GIT_")]:
        monkeypatch.delenv(name)
    git.commit = commit
    return git


def test_only_a_merge_that_changed_nothing_counts(repo):
    tip = repo("rev-parse", "develop")
    with pytest.raises(rc.NotTested, match="kein Merge"):                 # develop itself: no merge
        tb.merged_commit()
    repo("checkout", "-q", "main")
    repo("merge", "-q", "--no-ff", "develop", "-m", "release")
    assert tb.merged_commit() == tip


def test_a_merge_with_something_of_mains_own_runs_everything(repo):
    repo("checkout", "-q", "main")
    repo.commit("hotfix", "3")
    repo("merge", "-q", "--no-ff", "develop", "-m", "release")
    with pytest.raises(rc.NotTested, match="anderer Inhalt"):
        tb.merged_commit()


def test_it_says_yes_only_when_sure_and_never_fails(tmp_path, monkeypatch, capsys):
    out = tmp_path / "out"
    out.write_text("")
    monkeypatch.setenv("GH_REPO", REPO)
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.setattr(tb, "merged_commit", lambda: SHA)

    def no(_repo, _sha):
        raise rc.ApiError("x\n::error::y")
    monkeypatch.setattr(tb, "green_run", no)
    assert tb.main() == 0 and out.read_text() == ""
    assert capsys.readouterr().out == "Alle Tests laufen: x ::error::y\n"          # one line: no command to the runner
    monkeypatch.setattr(tb, "green_run", lambda _repo, _sha: 7)
    assert tb.main() == 0 and out.read_text() == "tested=yes\n"
    out.write_text("")
    monkeypatch.setenv("GH_REPO", "")
    assert tb.main() == 0 and out.read_text() == ""
