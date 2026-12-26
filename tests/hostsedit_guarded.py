"""The admin helper as a process of its own – for tests, with the hosts file out of reach (FSC-0003, finding 7).

conftest's lock on hostsedit.hosts_path() holds in the pytest process only. A test that starts the helper as a program
starts this file instead: the same script, but whatever would lead it to the hosts file ends the process with ``GUARD``
at once – also when a check that comes before it is gone one day. DBDMS_HOSTS_FILE stays without effect on Windows; no
switch of the program is involved.

    python -I -S hostsedit_guarded.py <job.json> <result.json>
    python -I -S hostsedit_guarded.py --reach path|dir|open      (does the guard hold? opens nothing itself)
"""
import importlib.util
import os
import sys

GUARD = 77
SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout", "hostsedit.py")


def stop(*_a, **_k):
    os._exit(GUARD)


def watch(event, args):
    """Second lock, for a way that asks neither hosts_path() nor system_dir(): no file under …/etc is opened."""
    if event == "open" and isinstance(args[0], (str, bytes)):
        path = os.fsdecode(args[0]).replace("\\", "/").lower()
        if "/drivers/etc/" in path or path.startswith("/etc/hosts"):
            stop()


def load():
    spec = importlib.util.spec_from_file_location("hostsedit", SCRIPT)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    helper.hosts_path = helper.system_dir = stop
    sys.addaudithook(watch)
    return helper


if __name__ == "__main__":
    helper = load()
    if sys.argv[1:2] == ["--reach"]:
        {"path": helper.hosts_path, "dir": helper.system_dir,
         "open": lambda: sys.audit("open", r"C:\Windows\System32\drivers\etc\hosts", "r", 0)}[sys.argv[2]]()
        sys.exit(0)
    sys.exit(helper.main(sys.argv))
