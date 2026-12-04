"""1.33.5 (review S9): one HTTP opener for every web request – redirects only to https, and credentials never follow
a redirect to another host (urllib's own handler copies all headers to the new address)."""
import urllib.error
import urllib.request

import pytest

from fogscout import askclaude, net, relupdate, spotify, ytupload


def _redirect(req, url, code=302):
    return net.SafeRedirect().redirect_request(req, None, code, "Found", {}, url)


def test_a_redirect_to_plain_http_is_refused():
    req = urllib.request.Request("https://api.spotify.com/v1/me/player/queue")
    with pytest.raises(urllib.error.URLError):
        _redirect(req, "http://example.com/x")


def test_the_token_stays_with_its_host_on_a_redirect():
    req = urllib.request.Request("https://api.spotify.com/v1/x", headers={"Authorization": "Bearer secret",
                                                                        "Accept": "application/json"})
    req.add_unredirected_header("Cookie", "a=b")
    same = _redirect(req, "https://api.spotify.com/v1/y")
    assert same.get_header("Authorization") == "Bearer secret"              # the same host keeps it
    other = _redirect(req, "https://evil.example.com/steal")
    assert other.get_header("Authorization") is None and other.get_header("Cookie") is None
    assert other.get_header("Accept") == "application/json"                 # everything else goes along
    key = urllib.request.Request("https://api.anthropic.com/v1/messages", headers={"x-api-key": "sk-ant-x"})
    assert _redirect(key, "https://other.example.com/", code=302).get_header("X-api-key") is None


@pytest.mark.parametrize("mod", [spotify, ytupload, askclaude])
def test_every_web_client_builds_its_opener_from_net(mod, monkeypatch):
    monkeypatch.setattr(mod, "OPENER", None)
    built = mod._opener()
    assert any(isinstance(h, net.SafeRedirect) for h in built.handlers)
    assert not any(type(h) is urllib.request.HTTPRedirectHandler for h in built.handlers)


def test_the_updater_uses_it_too():
    assert any(isinstance(h, net.SafeRedirect) for h in relupdate._opener().handlers)


# ---- 1.57.151 (red-team round RT-02): the update requests trust only the machine's root certificates ----

def test_only_roots_of_the_machine_that_may_vouch_for_a_server_are_trusted():
    """Python's view of ROOT holds the user's store too (measured: "MY" listed exactly the user's certificates) –
    any program of the user may add a root there. Pure: what the machine's store holds, for a server."""
    machine = {b"machine-all", b"machine-server", b"machine-mail"}
    entries = [(b"machine-all", "x509_asn", True), (b"machine-server", "x509_asn", {net.SERVER_AUTH, "1.2.3"}),
               (b"machine-mail", "x509_asn", {"1.3.6.1.5.5.7.3.4"}),        # not for servers
               (b"user-only", "x509_asn", True),                           # the planted root
               (b"machine-all", "pkcs_7_asn", True)]                       # no certificate
    assert net.trusted_roots(entries, machine) == [b"machine-all", b"machine-server"]
    assert net.trusted_roots(entries, set()) == []


def test_the_updater_asks_with_the_machines_trust(monkeypatch):
    seen = []
    monkeypatch.setattr(net, "opener", lambda machine_trust=False: seen.append(machine_trust) or "opener")
    assert relupdate._opener() == "opener" and seen == [True]


def test_without_a_root_of_the_machine_nothing_is_asked(monkeypatch):
    """Rather no update check than one that trusts more."""
    import ssl
    import sys
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(ssl, "enum_certificates", lambda store: [(b"user-only", "x509_asn", True)], raising=False)
    monkeypatch.setattr(net, "machine_roots", lambda: {b"another"})
    with pytest.raises(OSError):
        net.opener(machine_trust=True)


def test_elsewhere_the_default_trust_stays(monkeypatch):
    import sys
    monkeypatch.setattr(sys, "platform", "linux")
    assert net.machine_context() is None
    handlers = net.opener(machine_trust=True).handlers
    assert any(isinstance(h, net.SafeRedirect) for h in handlers)


@pytest.mark.skipif(__import__("sys").platform != "win32", reason="Windows' certificate store")
def test_the_machines_store_gives_a_context_that_checks_chain_and_host():
    import ssl
    roots = net.machine_roots()
    assert roots and all(isinstance(r, bytes) and r[:1] == b"\x30" for r in roots)       # DER sequences
    ctx = net.machine_context()
    assert ctx.check_hostname and ctx.verify_mode == ssl.CERT_REQUIRED
    assert 0 < ctx.cert_store_stats()["x509"] <= len(roots)
    https = [h for h in net.opener(machine_trust=True).handlers if isinstance(h, urllib.request.HTTPSHandler)]
    assert https and https[0]._context.cert_store_stats() == ctx.cert_store_stats()
