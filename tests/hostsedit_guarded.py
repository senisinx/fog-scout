"""The admin helper as a process of its own – for tests, with the hosts file out of reach (FSC-0003, FSC-0025).

conftest's lock on hostsedit.hosts_path() holds in the pytest process only. A test that starts the helper as a program
starts this file instead: the same script, but whatever would lead it to the hosts file ends the process with ``GUARD``
at once. The lock on files is there before the script is loaded, so it also holds for what a module does while loading.
DBDMS_HOSTS_FILE stays without effect on Windows; no switch of the program is involved.

    python -I -S hostsedit_guarded.py v2 allow eu-west-1       (a valid order: must end with GUARD)
    python -I -S hostsedit_guarded.py --reach path|dir|open      (does the guard hold? opens nothing itself)
    python -I -S hostsedit_guarded.py --load <script>            (another script in the helper's place)
"""
import importlib.util
import os
import sys

GUARD = 77
SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout", "hostsedit.py")


def stop(*_a, **_k):
    os._exit(GUARD)


def watch(event, args):
    """For a way that asks neither hosts_path() nor system_dir(): no file under …/etc is opened."""
    if event == "open" and isinstance(args[0], (str, bytes)):
        path = os.fsdecode(args[0]).replace("\\", "/").lower()
        if "/drivers/etc/" in path or path.startswith("/etc/hosts"):
            stop()


def load(script=SCRIPT):
    sys.addaudithook(watch)                                      # first: nothing of the script has run yet
    spec = importlib.util.spec_from_file_location("hostsedit", script)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    helper.hosts_path = helper.system_dir = stop
    return helper


if __name__ == "__main__":
    if sys.argv[1:2] == ["--load"]:
        load(sys.argv[2])
        sys.exit(0)
    helper = load()
    if sys.argv[1:2] == ["--reach"]:
        {"path": helper.hosts_path, "dir": helper.system_dir,
         "open": lambda: sys.audit("open", r"C:\Windows\System32\drivers\etc\hosts", "r", 0)}[sys.argv[2]]()
        sys.exit(0)
    sys.exit(helper.main(sys.argv))
