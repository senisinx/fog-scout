"""1.33.5 (review S9): the one HTTP opener of the program – standard library only (spotify.py, ytupload.py,
askclaude.py and relupdate.py use it; each keeps its own ``OPENER`` the tests replace).

Redirects are followed only to https (1.33.1 audit M-2, until now only for updates), and a redirect to another host
never carries the request's ``Authorization``/``Cookie`` along – urllib's own handler copies every header of the
request to the new address, so a token for Spotify, Google or Anthropic would go wherever a redirect pointed."""
from __future__ import annotations

import urllib.error
import urllib.parse
import urllib.request

SECRET_HEADERS = ("authorization", "cookie", "x-api-key", "x-goog-api-key", "proxy-authorization")


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    """https only; credentials stay with the host they were meant for."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not str(newurl).lower().startswith("https://"):
            raise urllib.error.URLError(f"Weiterleitung ohne HTTPS abgelehnt: {newurl}")
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and _host(newurl) != _host(req.full_url):
            for name in list(new.headers):
                if name.lower() in SECRET_HEADERS:
                    del new.headers[name]
            for name in list(new.unredirected_hdrs):
                if name.lower() in SECRET_HEADERS:
                    del new.unredirected_hdrs[name]
        return new


def _host(url: str) -> str:
    return (urllib.parse.urlsplit(str(url)).hostname or "").lower()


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
    import ssl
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
