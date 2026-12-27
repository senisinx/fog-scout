"""For the installer step of .github/workflows/build.yml only: is the hosts file the same after it as before?

    python tools/ci_hosts.py before      in front of the step
    python tools/ci_hosts.py after       behind the uninstaller

That step installs, starts and uninstalls the real program. Its start and its uninstaller both read the hosts file, and
the uninstaller would write if a section of ours were in it. The owner allows this strictly to read, and only on GitHub's
throw-away runners: anywhere else this ends with 3 before it even asks for the path. 0 = as it should be, 1 = not,
2 = called wrongly. Neither the file nor its checksum is ever printed.
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import hostsedit  # noqa: E402

NOTE = "fogscout-hosts-before.txt"
SAME, CHANGED, WRONG, ELSEWHERE = 0, 1, 2, 3


def _look() -> tuple:
    """(the file, checksum and which of the program's fixed names lie beside it). The folder is not listed."""
    path = hostsedit.hosts_path()
    with open(path, "rb") as fh:
        data = fh.read()
    beside = "".join("1" if os.path.lexists(path + end) else "0" for end in
                     (hostsedit.BACKUP_SUFFIX, hostsedit.OLD_BACKUP_SUFFIX, hostsedit.BACKUP_PART))
    return data, hashlib.sha256(data).hexdigest() + " " + beside


def _say(problem: str) -> int:
    print(f"::error::{problem}")
    return CHANGED


def main(words) -> int:
    if list(words) not in (["before"], ["after"]):
        print("ci_hosts.py before | after")
        return WRONG
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        print("Kein Wegwerf-Rechner von GitHub: nichts gelesen")
        return ELSEWHERE
    try:
        note = os.path.join(os.environ["RUNNER_TEMP"], NOTE)
        data, now = _look()
        if words[0] == "before":
            if any(mark.encode("latin-1") in data for mark in (hostsedit.BEGIN, hostsedit.OLD_BEGIN)):
                return _say("In der hosts-Datei steht schon ein Abschnitt von Fog Scout")
            with open(note, "w", encoding="ascii") as fh:
                fh.write(now)
        else:
            with open(note, encoding="ascii") as fh:
                if fh.read() != now:
                    return _say("Der Installer-Test hat die hosts-Datei oder eine Sicherung daneben verändert")
    except (OSError, KeyError, ValueError) as e:
        return _say(f"hosts-Datei nicht geprüft ({type(e).__name__})")
    print("hosts-Datei geprüft: " + ("kein Abschnitt von Fog Scout" if words[0] == "before" else "unverändert"))
    return SAME


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
