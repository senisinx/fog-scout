"""The repository is public (security check, Oct 2026): no runtime files and nothing that looks like a secret in the
tracked files. A cheap guard, not a scanner – it only catches the obvious kinds again."""
import fnmatch
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# CLAUDE.md "Laufzeitdateien, nicht committen"
RUNTIME = re.compile(r"(^|/)((settings|youtube_queue|index_waiting)\.json(\.broken)?|\.(youtube_queue|index_waiting)\.json\..*\.tmp|(fogscout|dbdmapscout)\.log|diagnose\.txt|rounds\.jsonl|"
                     r"official\.jsonl|(rounds|official)-archive\.jsonl|update_status\.txt|(fogscout|dbdmapscout)-crash(-last)?\.txt|"
                     r"(fogscout|dbdmapscout)-matches.*\.json|(fogscout|dbdmapscout)-structure\.json)$|"
                     r"(^|/)(debug|user_maps|cache|backup|\.venv)/|^corpus/")
SECRET = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|"
                    r"github_pat_[A-Za-z0-9_]{40,}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|"
                    r"sk-ant-[a-z]{2,20}\d{0,3}-[A-Za-z0-9_-]{40,}|"      # review F-02: the user's own Claude key, of any kind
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


@pytest.mark.parametrize("own", ["youtube_queue.json", "index_waiting.json"])
def test_what_a_broken_off_write_of_the_queue_leaves_is_known(own):
    """FSC-0032: fsops.tmp_name beside youtube_queue.json – titles and upload addresses."""
    from fogscout import fsops
    name = os.path.basename(fsops.tmp_name(own))
    assert RUNTIME.search(name) and RUNTIME.search("x/" + name)
    with open(os.path.join(ROOT, ".gitignore"), encoding="utf-8") as fh:
        assert any(fnmatch.fnmatch(name, line.strip()) for line in fh if line.startswith("." + own))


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
    for kind in ("usr-", "usr01-", "oat01-"):                        # any kind, a login token as well
        assert SECRET.search(head + kind + "A" * 80 + "-x_Q"), kind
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


RELEASE_SOURCE_SHAPE = """\
name: Release source
on:
  pull_request:
    types: [opened, synchronize, reopened, edited]
    branches: [main]
permissions: {}
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number }}
  cancel-in-progress: false
jobs:
  release-source:
    name: release-source
    runs-on: ubuntu-latest
    timeout-minutes: 2
    steps:
      - name: Nach main nur von develop oder hotfix/<Name>
        env:
          BASE: ${{ github.base_ref }}
          HEAD: ${{ github.head_ref }}
          HEAD_REPO: ${{ github.event.pull_request.head.repo.full_name }}
          BASE_REPO: ${{ github.repository }}
        run: |
"""


def _bare(text: str) -> str:
    """A workflow without its comments and its empty lines."""
    lines = (re.sub(r"(^| +)#.*$", "", x).rstrip() for x in text.splitlines())
    return "".join(x + "\n" for x in lines if x)


def test_main_takes_only_releases_from_develop_or_a_hotfix():
    """Branch model (26.12.2026): every reviewed change goes to develop; main gets only what the owner releases – a pull
    request from develop or hotfix/<name> of this repository. The check is the job "release-source"; that main requires
    it is a setting of the repository, which no test here can see. start.bat follows main: with the merge the source
    is there for those users, that push builds the installer, publishing it starts by hand on main alone.
    Second review: the check is a workflow of its own, for pull requests into main only (also when a base is changed
    to main), without a condition on the job or its step (a skipped job passes as a required check), and a started
    run is not cancelled. Everything of that workflow outside its script is pinned here word for word – another
    shell, a condition, the names moved to another step, more rights: whoever changes the gate changes this as well.
    Both other workflows run on every pull request and on pushes to develop."""
    tests, build, source = (_workflow_text(n) for n in ("tests.yml", "build.yml", "release-source.yml"))
    for wf in (tests, build):
        on = re.sub(r" +#.*", "", wf[wf.index("\non:\n"):wf.index("\npermissions:") + 1])   # without the comments
        assert "\n  pull_request:\n  push:\n    branches: [main, develop]\n" in on          # every pull request, both branches
        assert "types:" not in on and "branches-ignore" not in on
        assert "paths-ignore" not in on and "paths:" not in on      # "exe" is required: a run left out would block
    folder = os.path.join(ROOT, ".github", "workflows")
    for name in sorted(os.listdir(folder)):                      # that check name comes from one job, nowhere else
        if name.endswith((".yml", ".yaml")) and name != "release-source.yml":
            assert "release-source" not in _bare(_workflow_text(name)), name
    cut = source.index("        run: |\n") + len("        run: |\n")
    assert _bare(source[:cut]) == RELEASE_SOURCE_SHAPE
    script = _release_source_script()
    assert script.splitlines()[:2] == ["set -euo pipefail", "export LC_ALL=C"]     # an error ends it; plain ASCII classes
    assert "${{" not in script                                   # names of branches only through the environment
    assert "github.ref == 'refs/heads/main'" in build and "refs/heads/develop" not in build     # publishes: main only
    from fogscout import update
    import inspect
    assert inspect.signature(update.check).parameters["branch"].default == "main"               # start.bat: main
    assert inspect.signature(update.update).parameters["branch"].default == "main"


def test_the_docs_say_what_main_and_develop_are():
    """FSC-0024: who runs the source follows main – the released state; develop is reviewed work not released yet.
    FSC-0044: the sentences on develop and the hotfix stand in the manual, the short README names main only."""
    def lines(*path):
        with open(os.path.join(ROOT, *path), encoding="utf-8") as fh:
            return fh.read().splitlines()
    for name, main_is, develop_is in (
            ("docs/MANUAL.md", r"`start\.bat` follows the branch `main` – the released state\.",
             r"`develop` is reviewed work that is not released yet; [^.]*\. [^.]*hotfix[^.]*`main`[^.]*`develop`[^.]*\."),
            ("docs/HANDBUCH.de.md", r"`start\.bat` folgt dem Zweig `main` – dem veröffentlichten Stand\.",
             r"`develop` ist geprüfte, noch nicht veröffentlichte Arbeit; [^.]*\. [^.]*Hotfix[^.]*`develop`[^.]*`main`[^.]*\.")):
        said = [x for x in lines(*name.split("/")) if "`main`" in x and "`develop`" in x]
        assert len(said) == 1, name                                   # which of the two is what: whole sentences
        assert re.search(main_is, said[0]) and re.search(develop_is, said[0]), name
        assert not re.search(main_is, said[0].replace("`main`", "`x`").replace("`develop`", "`main`")), name
    update = [x for x in lines("docs", "windows-checklist.md") if x.startswith("4. **Update:**")]
    assert len(update) == 1 and "Release-Merge nach `main`" in update[0] and "nächsten Merge" not in update[0]


OWN = "senisinx/fog-scout"
RELEASE_SOURCES = [                                           # base, head, the head's repository, this repository, passes
    ("main", "develop", OWN, OWN, True), ("main", "hotfix/crash", OWN, OWN, True),
    ("main", "hotfix/1.59.3_fix-a", OWN, OWN, True), ("main", "hotfix/A-Z.09_x", OWN, OWN, True),
    # the workflow runs for main alone; should it ever run for another base, that is no pass either
    ("develop", "feature/x", OWN, OWN, False), ("develop", "develop", OWN, OWN, False),
    ("develop", "feature/x", "someone/fork", OWN, False), ("release", "hotfix/a", OWN, OWN, False),
    ("Main", "develop", OWN, OWN, False), ("main2", "develop", OWN, OWN, False),
    ("main", "feature/x", OWN, OWN, False), ("main", "fix/x", OWN, OWN, False), ("main", "main", OWN, OWN, False),
    ("main", "Develop", OWN, OWN, False), ("main", "develop2", OWN, OWN, False), ("main", "develop/x", OWN, OWN, False),
    ("main", "hotfix", OWN, OWN, False), ("main", "hotfix/", OWN, OWN, False), ("main", "hotfix/a/b", OWN, OWN, False),
    ("main", "xhotfix/a", OWN, OWN, False), ("main", "Hotfix/a", OWN, OWN, False), ("main", "hotfix/a b", OWN, OWN, False),
    ("main", "hotfix/a\nb", OWN, OWN, False), ("main", "hotfix/$(exit 0)", OWN, OWN, False),
    ("main", "hotfix/*", OWN, OWN, False),
    ("main", "hotfix/a+b", OWN, OWN, False), ("main", "hotfix/a@b", OWN, OWN, False),     # Git takes these, the rule not
    ("main", "", OWN, OWN, False), ("main", "develop", "", OWN, False), ("main", "develop", OWN, "", False),
    ("main", "develop", "", "", False),                       # two empty names are not "the same repository"
    ("main", "develop", "someone/fork", OWN, False), ("main", "hotfix/a", "someone/fork", OWN, False),
    ("main", "develop", OWN.upper(), OWN, False),
    ("", "develop", OWN, OWN, False), ("", "", "", "", False),  # no base: nothing can be said, so it does not pass
]
REFUSALS = {"::error::No base branch – nothing can be checked", "::error::This check is for pull requests into main only",
            "::error::Pull requests into main come from this repository only",
            "::error::Pull requests into main come from develop or hotfix/<name> only – open it against develop"}


def _run_release_source(env):
    return subprocess.run(["bash", "-c", _release_source_script()], env=dict(env, PATH=os.environ["PATH"]),
                          capture_output=True, text=True, encoding="utf-8", timeout=60)


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("bash"), reason="the script runs in bash, as on GitHub")
@pytest.mark.parametrize("base, head, head_repo, base_repo, passes", RELEASE_SOURCES)
def test_the_release_source_script_lets_through_only_what_it_says(base, head, head_repo, base_repo, passes):
    """The real script of the workflow with the four names of a pull request: 0 = this check accepts it, 1 = it refuses.
    It says one of its own fixed lines or nothing – never a name it was given (a name could be a workflow command)."""
    r = _run_release_source({"BASE": base, "HEAD": head, "HEAD_REPO": head_repo, "BASE_REPO": base_repo})
    assert r.returncode == (0 if passes else 1), r.stdout + r.stderr
    assert r.stderr == "" and (r.stdout == "" if passes else r.stdout.strip() in REFUSALS), r.stdout + r.stderr


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("bash"), reason="the script runs in bash, as on GitHub")
@pytest.mark.parametrize("missing", ["BASE", "HEAD", "HEAD_REPO", "BASE_REPO", "all"])
def test_the_release_source_script_refuses_when_a_name_is_missing(missing):
    """A pull request into main that would pass, with one of its names (or all) not set at all: refused."""
    env = {"BASE": "main", "HEAD": "develop", "HEAD_REPO": OWN, "BASE_REPO": OWN}
    assert _run_release_source(env).returncode == 0
    for name in (list(env) if missing == "all" else [missing]):
        del env[name]
    r = _run_release_source(env)
    assert r.returncode != 0 and OWN not in r.stdout + r.stderr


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
