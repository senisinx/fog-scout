"""The part "What is new" of a GitHub release, made of news/<version>.md (.github/workflows/build.yml, job ``release``).

    python tools/release_notes.py <version>          prints it: English open, the other languages to unfold
    python tools/release_notes.py --check [<version>] says what is wrong with the note (default: the version of
                                                     fogscout/__init__.py); exit 1 when something is

Without a note, or with one that is not whole (fogscout.whatsnew.problems), it prints nothing and ends with 1. Standard
library only; fogscout/__init__.py sets environment variables and loads nothing else."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from fogscout import __version__, whatsnew  # noqa: E402


def main(argv, root: str = ROOT) -> int:
    check = argv[:1] == ["--check"]
    rest = argv[1:] if check else argv
    if len(rest) > 1 or not (rest or check) or rest and rest[0].startswith("-"):
        print(__doc__, file=sys.stderr)
        return 2
    version = rest[0] if rest else __version__
    text = whatsnew.note(root, version)
    wrong = whatsnew.problems(text) if text else ["there is no such file"]
    for line in wrong:
        # always UTF-8: a Windows console (cp1252) cannot encode every sentence, and the script died with it
        sys.stderr.buffer.write(f"::error::news/{version}.md – {line}\n".encode("utf-8"))
    if wrong:
        return 1
    out = f"news/{version}.md: {len(whatsnew.points(text)['en'])} points" if check else whatsnew.release_page(text)
    sys.stdout.buffer.write((out + "\n").encode("utf-8"))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
