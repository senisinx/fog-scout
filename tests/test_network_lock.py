"""The network lock of ``conftest.py`` holds (FSC-0016). Only addresses kept free for documentation."""
import os
import shutil
import socket
import subprocess
import sys
import threading
import urllib.error

import conftest
import pytest

from fogscout import net, regions

HERE = os.path.dirname(os.path.abspath(__file__))


def _taken() -> list:
    tried = conftest.NET_ATTEMPTS[:]
    conftest.NET_ATTEMPTS.clear()                          # meant to be tried: not a failure of this test
    return tried


@pytest.mark.parametrize("family,host", [(socket.AF_INET, "192.0.2.1"), (socket.AF_INET6, "2001:db8::1")])
def test_no_connection_leaves_this_pc(family, host):
    try:
        stream, datagram = socket.socket(family, socket.SOCK_STREAM), socket.socket(family, socket.SOCK_DGRAM)
    except OSError:
        pytest.skip("this system has no such sockets")
    with stream, datagram:
        for call in (lambda: stream.connect((host, 443)), lambda: stream.connect_ex((host, 443)),
                     lambda: datagram.sendto(b"x", (host, 53))):
            with pytest.raises(conftest.NoNetwork):
                call()
    assert [x.split()[0] for x in _taken()] == ["connect", "connect_ex", "sendto"]


def test_no_name_is_looked_up():
    for ask in (lambda: socket.getaddrinfo("example.invalid", 443), lambda: socket.gethostbyname("example.invalid"),
                lambda: socket.create_connection(("example.invalid", 443), 1)):
        with pytest.raises(conftest.NoNetwork):
            ask()
    assert len(_taken()) == 3


def test_the_programs_own_requests_are_stopped_also_in_a_thread(monkeypatch):
    monkeypatch.setenv("https_proxy", "http://127.0.0.1:9")            # not around it through a proxy on this PC
    seen = []

    def work():
        try:
            net.opener().open("https://example.invalid/", timeout=2)
        except urllib.error.URLError as e:
            seen.append(type(e.reason))
    t = threading.Thread(target=work, name="forgotten")
    t.start()
    t.join(10)
    tried = _taken()
    assert seen == [conftest.NoNetwork] and len(tried) == 1
    assert "example.invalid" in tried[0] and "forgotten" in tried[0]


def test_dns_and_ping_of_the_regions_are_stopped():
    """On Windows they go past Python's sockets (DnsQuery_W, IcmpSendEcho)."""
    assert regions.resolve("example.invalid") == [] and _taken()
    assert regions.udp_ping("192.0.2.1", 0.2) is None and _taken()
    assert regions.icmp_ping("192.0.2.1", 200) is None
    assert bool(_taken()) == (sys.platform == "win32")               # elsewhere it does not ping at all


def test_the_page_server_measures_nothing_in_tests():
    """The whole program is started by tests on Linux only, so this says it on every system."""
    found = regions.measure_all(["eu-central-1", "us-east-1"])
    assert set(found) == {"eu-central-1", "us-east-1"} and all(x["ms"] is None for x in found.values())
    assert _taken() == []


def test_this_pc_itself_is_allowed():
    with socket.create_server(("127.0.0.1", 0)) as server:
        with socket.create_connection(("localhost", server.getsockname()[1]), 5):
            pass
    assert _taken() == []


def test_a_try_fails_the_test_even_when_the_error_is_caught(tmp_path):
    shutil.copy(os.path.join(HERE, "conftest.py"), tmp_path)
    (tmp_path / "test_caught.py").write_text(
        "import socket\n\n\ndef test_caught():\n    try:\n        socket.create_connection(('192.0.2.1', 443), 1)\n"
        "    except OSError:\n        pass\n", encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": os.path.dirname(HERE)}
    run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(tmp_path)], cwd=tmp_path,
                         env=env, capture_output=True, timeout=120)
    assert run.returncode == 1 and b"tried to reach the network" in run.stdout, run.stdout + run.stderr
