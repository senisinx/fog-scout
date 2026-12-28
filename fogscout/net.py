"""1.33.5 (review S9): the HTTP openers of the program – standard library only (spotify.py, ytupload.py and
relupdate.py use ``opener``, askai.py ``strict_opener``; each keeps its own ``OPENER`` the tests replace).

Redirects are followed only to https (1.33.1 audit M-2, until now only for updates), and a redirect to another host
never carries the request's ``Authorization``/``Cookie`` along – urllib's own handler copies every header of the
request to the new address, so a token for Spotify, Google or Anthropic would go wherever a redirect pointed."""
from __future__ import annotations

import contextlib
import functools
import http.client
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

SECRET_HEADERS = ("authorization", "cookie", "x-api-key", "x-goog-api-key", "proxy-authorization")


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    """https only; credentials stay with the host and port they were meant for."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not str(newurl).lower().startswith("https://"):
            raise urllib.error.URLError(f"Weiterleitung ohne HTTPS abgelehnt: {newurl}")
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and _origin(newurl) != _origin(req.full_url):
            for name in list(new.headers):
                if name.lower() in SECRET_HEADERS:
                    del new.headers[name]
            for name in list(new.unredirected_hdrs):
                if name.lower() in SECRET_HEADERS:
                    del new.unredirected_hdrs[name]
        return new


def _origin(url: str) -> tuple:
    """(scheme, host, port) – another port is another server. A port that is none is never the same as the one before."""
    parts = urllib.parse.urlsplit(str(url))
    try:
        port = parts.port or {"https": 443, "http": 80}.get(parts.scheme)
    except ValueError:
        port = object()
    return parts.scheme, (parts.hostname or "").lower(), port


# 1.57.151 (red-team round RT-02): Python's default TLS context trusts the root certificates of the machine AND of
# the current user (measured: ssl.enum_certificates("MY") lists exactly the user's two, the machine store has none).
# Any program of the user may add a root to the user's store and set the user's proxy (HKCU) – it could then answer
# as api.github.com, name its own setup with its own SHA-256, and the installed program would start that setup as
# administrator. The update requests therefore trust only roots that are in the machine's store (only administrators
# write it); the proxy stays – without a trusted root it cannot break TLS.
CERT_STORE_PROV_SYSTEM_W = 10
CERT_SYSTEM_STORE_LOCAL_MACHINE = 0x00020000
CERT_STORE_READONLY_FLAG = 0x00008000
X509_ASN_ENCODING = 1
SERVER_AUTH = "1.3.6.1.5.5.7.3.1"


def machine_roots() -> set:
    """The root certificates (DER) in Windows' store of the machine – read only. Raises OSError when the store
    cannot be opened."""
    import ctypes
    from ctypes import wintypes

    class CERT_CONTEXT(ctypes.Structure):
        _fields_ = [("dwCertEncodingType", wintypes.DWORD), ("pbCertEncoded", ctypes.POINTER(ctypes.c_ubyte)),
                    ("cbCertEncoded", wintypes.DWORD), ("pCertInfo", ctypes.c_void_p),
                    ("hCertStore", ctypes.c_void_p)]

    crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    crypt.CertOpenStore.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, ctypes.c_wchar_p]
    crypt.CertOpenStore.restype = ctypes.c_void_p
    crypt.CertEnumCertificatesInStore.argtypes = [ctypes.c_void_p, ctypes.POINTER(CERT_CONTEXT)]
    crypt.CertEnumCertificatesInStore.restype = ctypes.POINTER(CERT_CONTEXT)
    crypt.CertCloseStore.argtypes = [ctypes.c_void_p, wintypes.DWORD]
    store = crypt.CertOpenStore(CERT_STORE_PROV_SYSTEM_W, 0, None,
                                CERT_SYSTEM_STORE_LOCAL_MACHINE | CERT_STORE_READONLY_FLAG, "ROOT")
    if not store:
        raise ctypes.WinError(ctypes.get_last_error())
    out = set()
    try:
        ctx = crypt.CertEnumCertificatesInStore(store, None)
        while ctx:                                     # each call frees the context handed in
            c = ctx.contents
            if c.dwCertEncodingType & X509_ASN_ENCODING and c.cbCertEncoded:
                out.add(ctypes.string_at(c.pbCertEncoded, c.cbCertEncoded))
            ctx = crypt.CertEnumCertificatesInStore(store, ctx)
    finally:
        crypt.CertCloseStore(store, 0)
    return out


def trusted_roots(entries, machine: set) -> list:
    """Of Python's view of the ROOT store (``ssl.enum_certificates``: (bytes, encoding, trust) – trust True or the
    purposes Windows allows) those for a server's certificate that the machine's store holds. Pure."""
    out = []
    for der, encoding, trust in entries:
        if encoding == "x509_asn" and (trust is True or SERVER_AUTH in trust) and der in machine:
            out.append(der)
    return out


def machine_context():
    """A TLS context for a server (host name checked) that trusts only the machine's roots; None outside Windows
    (the default context there – no per-user store). Raises OSError when no root is found: no request then,
    rather than one that trusts more."""
    import sys
    if sys.platform != "win32":
        return None
    roots = trusted_roots(ssl.enum_certificates("ROOT"), machine_roots())
    if not roots:
        raise OSError("no root certificate in the machine's store")
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)          # verifies the chain and the host name
    ctx.load_verify_locations(cadata=b"".join(roots))
    return ctx


def opener(machine_trust: bool = False):
    """A new opener: system proxy as every urllib call, redirects through ``SafeRedirect``. ``machine_trust``
    (the update requests): TLS trusts only the machine's root certificates (``machine_context``)."""
    if machine_trust:
        ctx = machine_context()
        if ctx is not None:
            return urllib.request.build_opener(SafeRedirect, urllib.request.HTTPSHandler(context=ctx))
    return urllib.request.build_opener(SafeRedirect)


# ------------------------------------------------------------------ FSC-0022: the AI services (askai.py)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    """No redirect at all: these requests carry a key, a question and pictures and go to one fixed address each. The
    redirect is then an HTTP error like any other; neither its target nor its body is looked at."""

    def http_error_302(self, req, fp, code, msg, headers):
        return None

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


class _Timed:
    """A socket whose ``ends`` (time.monotonic) limits everything that is still sent or received together – a socket's
    own timeout begins anew with every byte. FSC-0022: ``wanted`` is called right before every single write, and one
    write is at most ``PIECE`` bytes: what it raises ends the request there (what is out already cannot be called
    back)."""
    ends = wanted = None
    came = False                                              # whether a byte of an answer did
    ended = False                                             # the other side closed the line while more was read
    PIECE = 65536

    def _left(self):
        if self.ends is not None:
            left = self.ends - time.monotonic()
            if left <= 0:
                raise TimeoutError("time limit of the whole request")
            self.settimeout(min(left, self.gettimeout() or left))

    def recv_into(self, *args, **kwargs):
        self._left()
        n = super().recv_into(*args, **kwargs)
        self.came, self.ended = self.came or n > 0, self.ended or n == 0
        return n

    def sendall(self, data, *args, **kwargs):           # through ``send`` for every piece, whatever socket is below
        with memoryview(data) as view, view.cast("B") as octets:
            done = 0
            while done < len(octets):
                with octets[done:] as rest:
                    done += self.send(rest, *args, **kwargs)

    def send(self, data, *args, **kwargs):
        if self.wanted is not None:
            self.wanted()
        self._left()                                          # after it: what asking took counts (FSC-0029, round 3: 8)
        with memoryview(data) as view, view.cast("B") as octets, octets[:self.PIECE] as piece:
            return super().send(piece, *args, **kwargs)


class TimedTls(_Timed, ssl.SSLSocket):
    pass


class TimedTcp(_Timed, socket.socket):
    pass


class _Answer(http.client.HTTPResponse):
    """FSC-0040: http.client closes the line by itself once it has read all of an answer – an error in that must not take
    along what was read. ``cut``: an answer in chunks broke off in front of its last line, which http.client lets pass."""

    def __init__(self, sock, *args, **kwargs):
        super().__init__(sock, *args, **kwargs)
        self._line = sock

    @property
    def cut(self) -> bool:
        return bool(self.chunked) and getattr(self._line, "ended", False)

    def _close_conn(self):
        with contextlib.suppress(OSError):
            super()._close_conn()


class _TimedConnect:
    """An HTTP connection with a limit for the whole request: its timeout (so long an answer may take) and ``spare``
    seconds for connecting and sending. ``wanted``: see ``_Timed`` – asked from the first byte on. FSC-0029 (21): connecting
    counts from its beginning – every address of the host, a proxy's answer and the TLS handshake share what is left. Only
    the system's look-up of the name cannot be broken off (that would take a thread of its own); its time counts, and
    nothing begins after it when the limit is over."""
    response_class = _Answer

    def __init__(self, *args, spare=15.0, wanted=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._ends, self._wanted = time.monotonic() + (self.timeout or 0) + spare, wanted
        self.__dict__.pop("_create_connection", None)         # http.client's own place for it – the method below instead
        # (not set as an attribute: the connection would hold itself, and with it the key)

    def _rest(self) -> float:
        left = self._ends - time.monotonic()
        if left <= 0:
            raise TimeoutError("time limit of the whole request")
        return min(left, self.timeout or left)

    def _create_connection(self, address, _timeout=None, source=None):
        """As ``socket.create_connection``, but all addresses together have one limit, and each is used as it was found (that
        one would look it up again, without an IPv6 address's scope)."""
        fault = OSError, ("no address",)                      # no exception in a name: it would hold this frame and the key
        for family, kind, proto, _name, where in socket.getaddrinfo(*address, 0, socket.SOCK_STREAM):
            sock = None
            try:
                sock = TimedTcp(family, kind, proto)
                sock.ends, sock.wanted = self._ends, self._wanted     # from the first byte on, also what a proxy is asked
                if source:
                    sock.bind(source)
                sock.settimeout(self._rest())
                sock.connect(where)
                sock.settimeout(self._rest())                 # the handshake has this as a whole
                return sock
            except TimeoutError:
                fault = TimeoutError, ("timed out",)
            except OSError as e:
                fault = type(e), e.args
            if sock is not None:
                sock.close()
        raise fault[0](*fault[1])

    def getresponse(self):
        """An error in the head of the answer says whether any of it had come (``came``, FSC-0029, round 3: 1)."""
        sock = self.sock                                      # http.client lets go of it before it raises
        try:
            return super().getresponse()
        except (OSError, http.client.HTTPException) as e:
            e.came = getattr(sock, "came", False)
            raise

    def _tunnel(self):
        super()._tunnel()
        self.sock.settimeout(self._rest())                    # the proxy has taken its part of it

    def connect(self):
        super().connect()
        self.sock.ends, self.sock.wanted = self._ends, self._wanted


class TimedConnection(_TimedConnect, http.client.HTTPSConnection):
    pass


class TimedHttps(urllib.request.HTTPSHandler):
    """``wanted`` of a request (an attribute set by the caller) is asked before every write."""

    def __init__(self):
        context = ssl.create_default_context()
        context.sslsocket_class = TimedTls
        super().__init__(context=context)

    def https_open(self, req):
        return self.do_open(functools.partial(TimedConnection, wanted=getattr(req, "wanted", None)), req,
                            context=self._context)


class PlainProxyLogin(urllib.error.URLError):
    """The name of this class is what the log says (askai._net_error)."""


class _Proxy(urllib.request.ProxyHandler):
    """FSC-0040: urllib talks to every proxy without TLS, also to one written as https://… . Its user name and password were
    not meant to go out like that: nothing is sent then. One without a login, or written as http://…, works as before."""

    def proxy_open(self, req, proxy, type):
        done = super().proxy_open(req, proxy, type)           # no connection yet; no login where the proxy is not used
        if str(proxy).lower().startswith("https:") and req.has_header("Proxy-authorization"):
            raise PlainProxyLogin("login of a proxy without TLS")
        return done


def strict_opener():
    """For the AI services: no redirect, one time limit for the whole request; proxy and certificates as ``opener`` – but no
    login goes to a proxy in the open that is meant to be asked with TLS."""
    return urllib.request.build_opener(NoRedirect, TimedHttps, _Proxy)
