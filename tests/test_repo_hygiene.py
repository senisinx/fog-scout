"""The repository is public (security check, Oct 2026): no runtime files and nothing that looks like a secret in the
tracked files. A cheap guard, not a scanner – it only catches the obvious kinds again."""
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# CLAUDE.md "Laufzeitdateien, nicht committen"
RUNTIME = re.compile(r"(^|/)(settings\.json(\.broken)?|(fogscout|dbdmapscout)\.log|diagnose\.txt|rounds\.jsonl|"
                     r"official\.jsonl|(rounds|official)-archive\.jsonl|update_status\.txt|(fogscout|dbdmapscout)-crash(-last)?\.txt|"
                     r"(fogscout|dbdmapscout)-matches.*\.json|(fogscout|dbdmapscout)-structure\.json)$|"
                     r"(^|/)(debug|user_maps|cache|backup|\.venv)/|^corpus/")
SECRET = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|"
                    r"github_pat_[A-Za-z0-9_]{40,}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|"
                    r"sk-ant-(?:api|admin)\d{2}-[A-Za-z0-9_-]{40,}|"      # review F-02: the user's own Claude key
                    r"sk-(?:proj|svcacct|admin)-[A-Za-z0-9_-]{40,}|(?<![A-Za-z0-9-])sk-[A-Za-z0-9]{40,}")   # OpenAI's (FSC-0016)
TEXT = (".py", ".js", ".md", ".bat", ".txt", ".json", ".yml", ".yaml", ".cfg", ".toml", ".ini")


def _tracked():
    if not shutil.which("git") or not os.path.isdir(os.path.join(ROOT, ".git")):
        pytest.skip("not a git checkout")
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, timeout=30)
    if out.returncode != 0:
        pytest.skip("git ls-files failed")
    return [p for p in out.stdout.decode("utf-8", "replace").split("\0") if p]


def test_no_runtime_file_is_tracked():
    assert [p for p in _tracked() if RUNTIME.search(p)] == []


def test_no_tracked_text_file_holds_a_key_or_token():
    found = []
    for p in _tracked():
        if not p.lower().endswith(TEXT) or not os.path.isfile(os.path.join(ROOT, p)):
            continue
        with open(os.path.join(ROOT, p), encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                if SECRET.search(line):
                    found.append(f"{p}:{n}")                # the place only, never the value
    assert found == []


def test_an_anthropic_key_is_recognised_but_not_the_prefix_in_texts():
    """Review F-02: askclaude stores the user's own API key (sk-ant-…) – one pasted into a tracked file must be
    caught. The synthetic key is put together here at run time, so no line of this file matches itself; the
    prefix alone, as the program's texts name it, and a cut-off key are no alarm."""
    head = "sk-" + "ant-"
    assert SECRET.search(head + "api03-" + "A" * 80 + "-x_Q")
    assert SECRET.search("key = '" + head + "admin01-" + "b" * 48 + "'")
    for harmless in (head, head + "api03-", "beginnt mit " + head + ".", head + "api03-" + "x" * 12,
                     "(" + head + "…)"):
        assert not SECRET.search(harmless), harmless


def test_an_openai_key_is_recognised_but_not_the_prefix_in_texts():
    """FSC-0016: the same for the user's own OpenAI key – with a project, of a service account, and the old form."""
    head = "sk-"
    for key in (head + "proj-" + "A1_-" * 20, head + "svcacct-" + "b" * 60, head + "admin-" + "C" * 60, head + "a1B2" * 12):
        assert SECRET.search("key = '" + key + "'"), key[:12]
    for harmless in (head, head + "proj-", head + "proj-" + "x" * 12, head + "x" * 20, "ta" + head + "a" * 48,
                     "(" + head + "…)"):
        assert not SECRET.search(harmless), harmless


def _requirements(name):
    """(line number, spec, hashes) of every package in a requirements file – a line ending in "\\" goes on."""
    out, buf, start = [], "", 0
    with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            text = line.split("#", 1)[0].rstrip()
            if not buf:
                start = n
            if text.endswith("\\"):
                buf += text[:-1] + " "
                continue
            buf += text
            if buf.strip():
                hashes = re.findall(r"--hash=sha256:([0-9a-f]{64})", buf)
                spec = re.sub(r"--hash=\S+", "", buf).split(";", 1)[0].strip()
                out.append((start, spec, hashes))
            buf = ""
    return out


HASHED = ("requirements.txt", "requirements-extra.txt", "requirements-build.txt", "requirements-pip.txt")


def test_every_package_is_pinned_to_a_tested_version():
    """1.8.53 (user: pin the packages): start.bat installs with administrator rights – a new release of a package
    must never come in by itself, only after it was tested and written here. 1.38.57 (security review before the
    release): the files pip installs for the program and the .exe also carry the SHA-256 of every wheel
    (tools/hash_requirements.py) – a wheel added to PyPI later under the same version is refused."""
    loose = []
    for name in HASHED + ("requirements-dev.txt",):                     # dev: 1.34.2, the checks' tools (CI only)
        for n, spec, hashes in _requirements(name):
            if not re.fullmatch(r"[A-Za-z0-9_.\-]+==[0-9][0-9A-Za-z.\-]*", spec):
                loose.append(f"{name}:{n}: {spec}")
            if name in HASHED and not hashes:
                loose.append(f"{name}:{n}: {spec} without --hash")
    assert loose == []


def test_the_installs_use_the_hashes_and_only_pypi():
    """1.38.57: every pip install of a hashed file runs isolated (no pip.ini, no PIP_* of the user) against PyPI
    only – start.bat and update.py run it as administrator."""
    with open(os.path.join(ROOT, "start.bat"), encoding="utf-8") as fh:
        bat = fh.read()
    with open(os.path.join(ROOT, "fogscout", "update.py"), encoding="utf-8") as fh:
        upd = fh.read()
    for line in bat.splitlines():
        if " -m pip install" in line:
            assert "--isolated" in line and "--index-url https://pypi.org/simple" in line, line
    assert '"--isolated"' in upd and '"--require-hashes"' in upd and '"https://pypi.org/simple"' in upd


PIP_VERSION = "26.2.1"


def test_ci_and_start_bat_install_only_pinned_tools():
    """1.34.2 (review W2): the checks installed the newest pytest/pyflakes and upgraded pip to whatever came out –
    start.bat too, with administrator rights. Now every pip install names a pinned file or the one pip version."""
    loose = []
    for name in (".github/workflows/tests.yml", ".github/workflows/build.yml", "start.bat"):
        with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                if " -m pip install" not in line:
                    continue
                if "--upgrade" in line or re.search(r"install(?: --only-binary=:all:)? pip(?!==)", line):
                    loose.append(f"{name}:{n}: {line.strip()}")
                for word in re.findall(r"(?<![-=\w])(pytest|pyflakes|pytest-timeout)(?![\w.=-])", line):
                    loose.append(f"{name}:{n}: {word} without a version")
                if " pip==" in line and f"pip=={PIP_VERSION}" not in line:
                    loose.append(f"{name}:{n}: another pip than {PIP_VERSION}")
    assert loose == []
    assert [spec for _, spec, _ in _requirements("requirements-pip.txt")] == [f"pip=={PIP_VERSION}"]   # start.bat
    # CR-017 (code review): the workflows take pip from the same hashed file as start.bat, never by name alone
    for name in (".github/workflows/tests.yml", ".github/workflows/build.yml"):
        with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
            text = fh.read()
        assert "pip install pip==" not in text and "--require-hashes --only-binary=:all: -r requirements-pip.txt" in text


def _workflow_text(name):
    with open(os.path.join(os.path.join(ROOT, ".github", "workflows"), name), encoding="utf-8") as fh:
        return fh.read()


def _release_source_script() -> str:
    """The shell lines of the check's one step, as GitHub runs them (they are the end of the file)."""
    text = _workflow_text("release-source.yml")
    lines = text[text.index("        run: |\n") + len("        run: |\n"):].splitlines()
    assert lines and all(not x.strip() or x.startswith(" " * 10) for x in lines)
    return "\n".join(x[10:] for x in lines) + "\n"


def test_main_takes_only_releases_from_develop_or_a_hotfix():
    """Branch model (26.12.2026): every reviewed change goes to develop; main gets only what the owner releases – a pull
    request from develop or hotfix/<name> of this repository (check "release-source", required on main). start.bat
    follows main: the merge into main is the release of the source, the installer is built by hand right after it.
    Round 1 of the second review: the check is a workflow of its own that runs again when the base of a pull request
    changes and is never skipped (a skipped job passes as a required check); both other workflows run on every pull
    request and on pushes to develop, and the release still starts by hand on main alone."""
    tests, build, source = (_workflow_text(n) for n in ("tests.yml", "build.yml", "release-source.yml"))
    for wf in (tests, build):
        on = wf[wf.index("\non:\n"):wf.index("\npermissions:")]
        assert "\n  pull_request:\n  push:\n    branches: [main, develop]\n" in on          # every pull request, both branches
        assert "types:" not in on and "branches-ignore" not in on
        assert "\n  release-source:" not in wf and "release-source.yml" in build     # the check is not a job of these
    head, job = source[:source.index("\njobs:")], source[source.index("\njobs:"):]
    on = head[head.index("\non:\n"):head.index("\npermissions:")]
    assert on.split() == ["on:", "pull_request:", "types:", "[opened,", "synchronize,", "reopened,", "edited]"]
    assert "\npermissions: {}\n" in head                       # the job needs nothing, not even to read the repository
    assert job.count("\n  release-source:\n    name: release-source\n") == 1 and job.count("\n  ") - job.count("\n   ") == 1
    assert "\n    if:" not in job and "continue-on-error" not in source      # always runs, and a failure counts
    assert "uses:" not in source and "checkout" not in job.replace("# no checkout", "")   # nothing of the pull request runs
    for name, value in (("BASE", "github.base_ref"), ("HEAD", "github.head_ref"),
                        ("HEAD_REPO", "github.event.pull_request.head.repo.full_name"),
                        ("BASE_REPO", "github.repository")):
        assert job.count("          %s: ${{ %s }}\n" % (name, value)) == 1, name     # each name gets its own value
    assert "${{" not in _release_source_script()               # names of branches only through the environment
    for line in _release_source_script().splitlines():       # … and never printed: a name could be a workflow command
        assert "echo" not in line or "$" not in line.split("echo", 1)[1], line
    assert "github.ref == 'refs/heads/main'" in build and "refs/heads/develop" not in build     # publishes: main only
    from fogscout import update
    import inspect
    assert inspect.signature(update.check).parameters["branch"].default == "main"               # start.bat: main
    assert inspect.signature(update.update).parameters["branch"].default == "main"


OWN = "senisinx/fog-scout"
RELEASE_SOURCES = [                                           # base, head, the head's repository, passes
    ("develop", "feature/x", OWN, True), ("develop", "feature/x", "someone/fork", True),      # not into main
    ("main", "develop", OWN, True), ("main", "hotfix/crash", OWN, True), ("main", "hotfix/1.59.3_fix-a", OWN, True),
    ("main", "feature/x", OWN, False), ("main", "fix/x", OWN, False), ("main", "main", OWN, False),
    ("main", "Develop", OWN, False), ("main", "develop2", OWN, False), ("main", "develop/x", OWN, False),
    ("main", "hotfix", OWN, False), ("main", "hotfix/", OWN, False), ("main", "hotfix/a/b", OWN, False),
    ("main", "xhotfix/a", OWN, False), ("main", "Hotfix/a", OWN, False), ("main", "hotfix/a b", OWN, False),
    ("main", "hotfix/a\nb", OWN, False), ("main", "hotfix/$(exit 0)", OWN, False), ("main", "hotfix/*", OWN, False),
    ("main", "", OWN, False), ("main", "develop", "", False),
    ("main", "develop", "someone/fork", False), ("main", "hotfix/a", "someone/fork", False),  # a fork's branch names
    ("main", "develop", OWN.upper(), False),
    ("", "develop", OWN, False),                              # no base: nothing can be said, so it does not pass
]


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("bash"), reason="the script runs in bash, as on GitHub")
@pytest.mark.parametrize("base, head, head_repo, passes", RELEASE_SOURCES)
def test_the_release_source_script_lets_through_only_what_it_says(base, head, head_repo, passes):
    """The real script of the workflow with a pull request's four names: 0 = may be merged, 1 = refused, nothing else."""
    env = {"PATH": os.environ["PATH"], "BASE": base, "HEAD": head, "HEAD_REPO": head_repo, "BASE_REPO": OWN}
    r = subprocess.run(["bash", "-c", _release_source_script()], env=env, capture_output=True, text=True, timeout=60)
    assert r.returncode == (0 if passes else 1), r.stdout + r.stderr


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("bash"), reason="the script runs in bash, as on GitHub")
def test_the_release_source_script_fails_without_its_names():
    """An unset name is an error (set -u), never a pass."""
    r = subprocess.run(["bash", "-c", _release_source_script()], env={"PATH": os.environ["PATH"]}, capture_output=True,
                       text=True, timeout=60)
    assert r.returncode != 0


def test_every_rule_file_is_named_in_claude_md():
    """1.50.4 (CLAUDE.md stood at 79 998 of 80 000 bytes): the long rule paragraphs of the integrations moved word for
    word to docs/regeln/ – each file must stay linked from CLAUDE.md's hard rules, or the rule would be lost."""
    with open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8") as fh:
        text = fh.read()
    rules = text[:text.index("## Architektur")]
    files = sorted(f for f in os.listdir(os.path.join(ROOT, "docs", "regeln")) if f.endswith(".md"))
    assert files and [f for f in files if f"docs/regeln/{f}" not in rules] == []


def test_claude_md_stays_a_short_map_of_every_module():
    """1.34.2 (review W4): CLAUDE.md had grown to 133 KB with rows of up to 9 600 characters of version history
    (which belongs in HISTORY.md), and two modules were missing. Now: the rules, and per module what it does and
    which names to look for – every module in the first column of an architecture row, no row over 1 600 bytes,
    the whole file under 80 KB (the hard rules alone are ~24 KB; 1.38.1 moved their version history to HISTORY.md
    and kept every normative clause)."""
    with open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8") as fh:
        text = fh.read()
    assert len(text.encode("utf-8")) < 80_000
    arch = text[text.index("## Architektur"):text.index("## Wichtige Designentscheidungen")]
    long_rows = [line[:60] for line in arch.splitlines() if len(line.encode("utf-8")) > 1600]
    assert long_rows == []
    first = " ".join(re.findall(r"(?m)^\| ([^|]+) \|", arch))
    modules = sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, "fogscout")) if f.endswith(".py"))
    assert [m for m in modules if f"`{m}.py`" not in first] == []
