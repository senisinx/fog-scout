"""FSC-0024: only a tested commit is released (.github/workflows/build.yml, job ``release``).

    GH_REPO=owner/name GITHUB_SHA=<commit> python tools/release_checks.py

Finds the run of ``tests.yml`` for exactly this commit – by the workflow's file, a push, on main – waits for it while it
is still going and wants every job in JOBS of that run to have succeeded. Before, the checks of the commit were read once
and known by their names alone: a release started too early stopped, and a check of the same name from another workflow or
event would have counted. GitHub's own word "success" for a run is not enough: a run with a skipped job has it too.

Exit code 0 = tested; 1 = no pass, with the reason as an ``::error::`` line. Reads through ``gh api`` (the job needs
``actions: read``), writes nothing. Standard library only."""
import json
import os
import re
import subprocess
import sys
import time

WORKFLOW = ".github/workflows/tests.yml"
JOBS = ("pytest", "pytest (3.13)", "pytest (3.14)", "windows", "windows (3.14)")   # test_release_checks compares them
# How long to wait at most: the jobs of tests.yml run side by side and the longest may take 35 minutes (its
# timeout-minutes); 10 more for a runner to become free. After that something hangs, and waiting on helps nobody.
LIMIT = 45 * 60
PAUSE = 30                # s between two questions
PER_PAGE = 100            # the most GitHub gives
MAX_PAGES = 20
TRIES = 5                 # so many failed questions in a row end it


class NotTested(Exception):
    """This commit must not be released; the text says why."""


class ApiError(Exception):
    """No usable answer this time."""


def gh_api(path):
    try:
        r = subprocess.run(["gh", "api", path], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ApiError(type(e).__name__) from e
    if r.returncode != 0:
        raise ApiError((r.stderr or "").strip()[-200:] or f"gh: {r.returncode}")
    try:
        return json.loads(r.stdout)
    except ValueError as e:
        raise ApiError("kein JSON") from e


def _pages(api, path, name) -> list:
    """Every entry of a list over all its pages; fewer than GitHub counts is no answer."""
    out = []
    for page in range(1, MAX_PAGES + 1):
        answer = api(f"{path}&per_page={PER_PAGE}&page={page}")
        part = answer.get(name) if isinstance(answer, dict) else None
        total = answer.get("total_count") if isinstance(answer, dict) else None
        if not isinstance(part, list) or not all(isinstance(x, dict) for x in part) or not isinstance(total, int):
            raise ApiError("Antwort in unbekannter Form")
        out += part
        if len(out) >= total:
            return out
        if not part:
            break
    raise ApiError(f"Liste unvollständig ({len(out)})")


def _newest_run(api, repo, sha):
    """The newest run of tests.yml for the push of ``sha`` to main, or None. The address already asks for just that;
    what a run is, is read from the run once more."""
    runs = _pages(api, f"repos/{repo}/actions/workflows/{os.path.basename(WORKFLOW)}/runs"
                       f"?head_sha={sha}&event=push&branch=main", "workflow_runs")
    mine = [r for r in runs if r.get("head_sha") == sha and r.get("event") == "push" and r.get("head_branch") == "main"
            and str(r.get("path")).split("@")[0] == WORKFLOW
            and isinstance(r.get("id"), int) and isinstance(r.get("run_number"), int)]
    return max(mine, key=lambda r: r["run_number"], default=None)


def _check_jobs(api, repo, run_id) -> None:
    jobs = _pages(api, f"repos/{repo}/actions/runs/{run_id}/jobs?filter=latest", "jobs")
    for name in JOBS:
        states = [f"{j.get('status')}/{j.get('conclusion')}" for j in jobs if j.get("name") == name]
        bad = next((s for s in states if s != "completed/success"), None if states else "fehlt")
        if bad:
            raise NotTested(f"Tests-Lauf {run_id}: Job „{name}“ nicht erfolgreich ({bad})")


def wait_for_tests(repo, sha, api=gh_api, sleep=time.sleep, clock=time.monotonic, say=print) -> int:
    """The id of the green run of tests.yml for ``sha``; raises NotTested."""
    end, failed = clock() + LIMIT, 0
    while True:
        try:
            run = _newest_run(api, repo, sha)
            if run is None:
                raise NotTested(f"kein Lauf von tests.yml für {sha} (Push auf main)")
            state = f"{run.get('status')}/{run.get('conclusion')}"
            if run.get("status") == "completed":
                if run.get("conclusion") != "success":
                    raise NotTested(f"Tests-Lauf {run['id']} für {sha} nicht erfolgreich ({state})")
                _check_jobs(api, repo, run["id"])
                say(f"Tests-Lauf {run['id']} für {sha}: alle {len(JOBS)} Jobs grün")
                return run["id"]
            failed = 0
            say(f"Tests-Lauf {run['id']} läuft noch ({state}) – warte")
        except ApiError as e:
            failed += 1
            say(f"Abfrage fehlgeschlagen: {e}")
            if failed >= TRIES:
                raise NotTested(f"GitHub gibt keine brauchbare Antwort ({e})") from e
        if clock() + PAUSE > end:
            raise NotTested(f"Tests-Lauf für {sha} auch nach {LIMIT // 60} Minuten nicht fertig")
        sleep(PAUSE)


def main() -> int:
    repo, sha = os.environ.get("GH_REPO", ""), os.environ.get("GITHUB_SHA", "")
    try:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise NotTested("GH_REPO oder GITHUB_SHA fehlt")
        wait_for_tests(repo, sha)
    except NotTested as e:
        print(f"::error::{' '.join(str(e).split())} – nichts veröffentlicht")     # one line: GitHub reads line by line
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
