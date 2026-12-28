"""1.57.114: keep the download counts of the GitHub releases (.github/workflows/build.yml, job ``release``).

    python tools/release_downloads.py RELEASES.json KEPT_DIR OUT.md NEW_TAG

The job removes every older ``build-<N>`` release once the new one exists (1.33.4) – and with it GitHub's download
counts. Before that, this script carries them over: RELEASES.json is the answer of
``GET /repos/{owner}/{repo}/releases``, OUT.md becomes the last line of the text of the new release NEW_TAG: a comment
nobody sees on the page. Up to 1.61.13 the counts were a file of the release, ``downloads.json``, which people took for
something to download; KEPT_DIR holds those of older releases (``<tag>.json``). Every build keeps the highest count seen
for it (a count only grows); the new release counts on its own page until the next one carries it over. Prints the
total of setup downloads. Standard library only; reads nothing but the given files, never the network."""
import json
import os
import re
import sys

FORMAT = "fogscout-downloads"
TAG = re.compile(r"^build-([0-9]{1,9})$")
SETUP = re.compile(r"^FogScout-Setup-([0-9][0-9.]{0,30})\.exe$")
LINE = re.compile(r"^<!-- fogscout-downloads (\{[^\r\n]*\}) -->[ \t]*\r?$", re.M)
MAX_COUNT = 10 ** 12


def _count(value) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= MAX_COUNT else 0


def _entry(raw) -> dict:
    """One build, checked: version text, setup and checksum downloads."""
    raw = raw if isinstance(raw, dict) else {}
    version = raw.get("version")
    version = version if isinstance(version, str) and re.fullmatch(r"[0-9][0-9.]{0,30}", version) else ""
    return {"version": version, "setup": _count(raw.get("setup")), "sha256": _count(raw.get("sha256"))}


def _merge(builds: dict, tag: str, entry: dict) -> None:
    old = builds.get(tag)
    if old is None:
        builds[tag] = entry
        return
    builds[tag] = {"version": entry["version"] or old["version"], "setup": max(old["setup"], entry["setup"]),
                   "sha256": max(old["sha256"], entry["sha256"])}


def read_kept(data) -> dict:
    """The builds an earlier release lists; anything not as this script writes it is left out."""
    builds = {}
    if isinstance(data, dict) and data.get("format") == FORMAT and isinstance(data.get("builds"), dict):
        for tag, raw in data["builds"].items():
            if isinstance(tag, str) and TAG.match(tag):
                _merge(builds, tag, _entry(raw))
    return builds


def from_release(release) -> tuple:
    """(tag, entry) of one of our releases, or (None, None)."""
    if not isinstance(release, dict):
        return None, None
    tag = release.get("tag_name")
    if not isinstance(tag, str) or not TAG.match(tag):
        return None, None
    entry = {"version": "", "setup": 0, "sha256": 0}
    for a in release.get("assets") or []:
        name = a.get("name") if isinstance(a, dict) else None
        m = SETUP.match(name) if isinstance(name, str) else None
        if m:
            entry["version"], entry["setup"] = m.group(1), _count(a.get("download_count"))
        elif isinstance(name, str) and SETUP.match(name[:-len(".sha256")] if name.endswith(".sha256") else ""):
            entry["sha256"] = _count(a.get("download_count"))
    return tag, entry


def combine(releases, kept, new_tag: str) -> dict:
    """The counts for ``new_tag``: the earlier ones merged, then every other release's own counts."""
    builds = {}
    for data in kept:
        for tag, entry in read_kept(data).items():
            _merge(builds, tag, entry)
    for release in releases if isinstance(releases, list) else []:
        tag, entry = from_release(release)
        if tag and tag != new_tag:
            _merge(builds, tag, entry)
    builds.pop(new_tag, None)
    order = sorted(builds, key=lambda t: int(TAG.match(t).group(1)))
    return {"format": FORMAT, "builds": {t: builds[t] for t in order},
            "total": sum(builds[t]["setup"] for t in order)}


def from_notes(release):
    """The counts an earlier release carries in its text (``line``); None: it has none. More than one, or one that cannot be
    read, is an error: nothing goes on without the earlier counts."""
    body = release.get("body")
    found = LINE.findall(body) if isinstance(body, str) else []
    if len(found) > 1:
        raise ValueError("more than one line of counts")
    data = json.loads(found[0]) if found else None
    if found and (data.get("format") != FORMAT or not isinstance(data.get("builds"), dict)):
        raise ValueError("not the counts of this program")
    return data


def line(result) -> str:
    """The counts as the last line of the notes of a release: a comment, seen by nobody who reads the page."""
    return "<!-- %s %s -->\n" % (FORMAT, json.dumps(result, separators=(",", ":")))


def carried(releases, files: dict, new_tag: str) -> list:
    """What the earlier releases hand over; ``files``: {tag: the downloads.json of a release from before}. One that hands over
    nothing stops the job: it is deleted afterwards."""
    kept = list(files.values())
    for release in releases:
        tag = release.get("tag_name") if isinstance(release, dict) else None
        if not isinstance(tag, str) or not TAG.match(tag) or tag == new_tag:
            continue
        try:
            data = from_notes(release)
        except (ValueError, AttributeError) as e:
            raise ValueError("%s: %s" % (tag, e)) from None
        if data is None and tag not in files:
            raise ValueError("%s: no counts in its text and no downloads.json" % tag)
        if data is not None:
            kept.append(data)
    return kept


def main(argv) -> int:
    if len(argv) != 4 or not TAG.match(argv[3]):
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[0], encoding="utf-8") as fh:
        releases = json.load(fh)
    if not isinstance(releases, list):
        raise ValueError("no list of releases")
    files = {}
    for name in sorted(os.listdir(argv[1])):
        with open(os.path.join(argv[1], name), encoding="utf-8") as fh:
            files[name[:-len(".json")]] = json.load(fh)       # a broken file stops the job: nothing is deleted then
    try:
        result = combine(releases, carried(releases, files, argv[3]), argv[3])
    except ValueError as e:
        print("::error::Download-Zahlen früherer Releases nicht lesbar (%s) – nichts veröffentlicht, nichts gelöscht" % e,
              file=sys.stderr)
        return 1
    with open(argv[2], "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line(result))
    print(result["total"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
