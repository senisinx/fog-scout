"""A release is not tested three times over: whether the very files that are checked out passed tests.yml on develop already.

    GH_REPO=owner/name python tools/tested_before.py        (.github/workflows/tests.yml, job ``already``)

A release is a merge of develop into main. While main has nothing of its own, that merge has the same files as the commit of
develop it takes – and that one was tested in full when it was pushed. The pull request and the push to main then only say so,
instead of running every test again on the same content. Told apart by git's own id of the whole content (the tree), so one
changed byte, a workflow or a test too, means: everything runs.

Says ``tested=yes`` to GITHUB_OUTPUT only when all of this is true:
* HEAD is a merge of two commits and has the same tree as the second one;
* the newest run of tests.yml for the push of that commit to develop is green, with every job of release_checks.JOBS;
* it is not older than MAX_AGE: the runners' own software moves on.
Anything else, also no answer from GitHub, is no error: it says why, and the tests run. Reads only. Standard library only."""
import datetime
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import release_checks as rc  # noqa: E402 – beside this file

BRANCH = "develop"
MAX_AGE = datetime.timedelta(days=3)


def git(*args) -> str:
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise rc.NotTested(f"git: {type(e).__name__}") from e
    if r.returncode != 0:
        raise rc.NotTested(f"git {args[0]}: {r.returncode}")
    return r.stdout.strip()


def merged_commit(ask=git) -> str:
    """The commit that was merged, when the merge changed nothing of it."""
    commits = ask("rev-list", "--parents", "-n", "1", "HEAD").split()
    if len(commits) != 3 or not all(re.fullmatch(r"[0-9a-f]{40}", c) for c in commits):
        raise rc.NotTested("kein Merge aus zwei Commits")
    here, there = (ask("rev-parse", "--verify", f"{c}^{{tree}}") for c in (commits[0], commits[2]))
    if not re.fullmatch(r"[0-9a-f]{40}", here) or here != there:
        raise rc.NotTested(f"anderer Inhalt als {commits[2]}")
    return commits[2]


def green_run(repo, sha, api=rc.gh_api, now=None) -> int:
    """The id of the green run for the push of ``sha`` to develop; NotTested or ApiError when there is none to rely on."""
    run = rc.newest_run(api, repo, sha, BRANCH)
    if run is None:
        raise rc.NotTested(f"kein Lauf von tests.yml für {sha} (Push auf {BRANCH})")
    if (run.get("status"), run.get("conclusion")) != ("completed", "success"):
        raise rc.NotTested(f"Tests-Lauf {run['id']} ist nicht grün ({run.get('status')}/{run.get('conclusion')})")
    try:
        begun = datetime.datetime.fromisoformat(str(run.get("run_started_at")).replace("Z", "+00:00"))
        age = (now or datetime.datetime.now(datetime.timezone.utc)) - begun
    except (ValueError, TypeError) as e:
        raise rc.ApiError("Tests-Lauf ohne brauchbare Zeit") from e
    if not datetime.timedelta(0) <= age <= MAX_AGE:
        raise rc.NotTested(f"Tests-Lauf {run['id']} ist zu alt")
    rc.check_jobs(api, repo, run)
    return run["id"]


def main() -> int:
    repo, out = os.environ.get("GH_REPO", ""), os.environ.get("GITHUB_OUTPUT", "")
    try:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not out:
            raise rc.NotTested("GH_REPO oder GITHUB_OUTPUT fehlt")
        sha = merged_commit()
        run = green_run(repo, sha)
    except (rc.NotTested, rc.ApiError) as e:
        print(rc.one_line(f"Alle Tests laufen: {e}"))
        return 0
    with open(out, "a", encoding="utf-8") as fh:
        fh.write("tested=yes\n")
    print(rc.one_line(f"Derselbe Inhalt wie {sha}, dort sind alle Tests grün (Tests-Lauf {run}) – nicht noch einmal"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
