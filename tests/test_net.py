"""1.33.5 (review S9): one HTTP opener for every web request – redirects only to https, and credentials never follow
a redirect to another host (urllib's own handler copies all headers to the new address)."""
import ast
import re
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from fogscout import askai, net, relupdate, spotify, ytupload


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


@pytest.mark.parametrize("url, kept", [("https://api.example.com:443/b", True), ("https://API.example.com/b", True),
                                       ("https://api.example.com:8443/b", False), ("https://api.example.com:99999/b", False)])
def test_the_port_belongs_to_the_place_a_token_is_for(url, kept):
    req = urllib.request.Request("https://api.example.com/a", headers={"Authorization": "secret"})
    assert (_redirect(req, url).get_header("Authorization") == "secret") is kept


@pytest.mark.parametrize("header", ["Authorization", "x-api-key", "x-goog-api-key", "Cookie", "Proxy-Authorization"])
@pytest.mark.parametrize("add", ["add_header", "add_unredirected_header"])
def test_no_kind_of_key_follows_to_another_host(header, add):
    """FSC-0016: Google takes its key in x-goog-api-key – known here before the first request with one is sent."""
    req = urllib.request.Request("https://api.example.com/v1/x")
    getattr(req, add)(header, "secret")
    for url in ("https://evil.example.com/v1/x", "https://api.example.com.evil.example/v1/x"):
        new = _redirect(req, url)
        assert "secret" not in list(new.headers.values()) + list(new.unredirected_hdrs.values()), url


# Every address the program's code names, by module (FSC-0016). A new one is a decision of the user (CLAUDE.md, "Harte
# Regeln"), so it is added here by hand. The languages (i18n_*) only hold texts.
HOSTS = {
    "app_settings": {"discord.com", "github.com"},                             # contact: pages the user opens (1.63.17)
    "askclaude": {"api.anthropic.com", "platform.claude.com"},                 # requests · pages the user opens
    "askgemini": {"generativelanguage.googleapis.com", "aistudio.google.com"},
    "askopenai": {"api.openai.com", "platform.openai.com"},
    "matchguide": {"www.tampermonkey.net"},                                    # pages the user opens (FSC-0095)
    "musictrack": {"www.youtube.com"},                                         # page
    "obssetup": {"obsproject.com"},                                            # page
    "official": {"stats.deadbydaylight.com"},                                  # page
    "official": {"raw.githubusercontent.com", "stats.deadbydaylight.com"},     # pages the user opens (the script: FSC-0094)
    "relupdate": {"api.github.com", "github.com"},
    "spotify": {"127.0.0.1", "accounts.spotify.com", "api.spotify.com", "developer.spotify.com"},
    "update": {"github.com", "pypi.org"},
    "ytupload": {"127.0.0.1", "accounts.google.com", "console.cloud.google.com", "oauth2.googleapis.com",
                 "www.googleapis.com", "youtu.be"},
}
# the only modules that may use Python's own ways to the network
CLIENTS = {"askai", "net", "obsrec", "regions", "relupdate", "spotify", "ytupload"}
PACKAGE = Path(net.__file__).parent


def _modules():
    for path in sorted(PACKAGE.glob("*.py")):
        yield path.stem, ast.parse(path.read_text(encoding="utf-8"))


def test_the_program_names_no_other_address():
    found = {}
    for name, tree in _modules():
        if name.startswith("i18n_"):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                text = node.value.replace("\\.", ".")                            # a pattern: github\\.com
                for host in re.findall(r"(?i)\b(?:https?|wss?)://([\w.-]+)", text):
                    found.setdefault(name, set()).add(host.lower())
    assert found == HOSTS


def test_the_address_of_the_script_is_only_handed_to_the_browser():
    """FSC-0094: named once, used by the guide's list of links alone – and those only go to launch.open_url."""
    uses = {name for name, tree in _modules() for node in ast.walk(tree)
            if getattr(node, "attr", getattr(node, "id", "")) == "SCRIPT_URL"}
    assert uses == {"official", "matchguide"}
    text = (PACKAGE / "app_stats.py").read_text(encoding="utf-8")
    assert re.findall(r"(\S+)\(matchguide\.LINKS\[key\]\)", text) == ["launch.open_url"]


def test_only_the_known_modules_go_online():
    ways = {"urllib.request", "http.client", "http.server", "socket", "socketserver", "ssl", "ftplib", "smtplib",
            "asyncio", "requests", "PySide6.QtNetwork"}
    found = set()
    for name, tree in _modules():
        for node in ast.walk(tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                [node.module or ""] + [f"{node.module}.{a.name}" for a in node.names] \
                if isinstance(node, ast.ImportFrom) and not node.level else []
            if ways & set(names):
                found.add(name)
    assert found == CLIENTS


@pytest.mark.parametrize("mod", [spotify, ytupload])
def test_every_web_client_builds_its_opener_from_net(mod, monkeypatch):
    monkeypatch.setattr(mod, "OPENER", None)
    built = mod._opener()
    assert any(isinstance(h, net.SafeRedirect) for h in built.handlers)
    assert not any(type(h) is urllib.request.HTTPRedirectHandler for h in built.handlers)


def test_the_ai_services_get_the_one_without_redirects(monkeypatch):
    """FSC-0022 (F02): a request there has one fixed address."""
    monkeypatch.setattr(askai, "OPENER", None)
    redirects = [h for h in askai._opener().handlers if isinstance(h, urllib.request.HTTPRedirectHandler)]
    assert [type(h) for h in redirects] == [net.NoRedirect]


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
