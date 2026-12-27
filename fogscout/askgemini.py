"""Gemini (Google) as one of askai.py's services: how a request, its answer, its errors and its prices look there.

FSC-0016 (user, 26.12.2026). Google's terms allow only the paid service in the EEA, Switzerland and the UK, for users of
18 or older; the program knows neither the country nor whether billing is active. So everybody confirms both once
(``NOTICE``), and before that Google is asked nothing at all, not even for its list of models (askai.Service.told).

Rules (docs/regeln/claude.md): only HOST, HTTPS, the key only in the header, never in an address. ``store`` is always off:
since 26.10.2026 Google keeps the requests of new projects for the project's log unless told otherwise.
"""
from __future__ import annotations

import json
import re

from .askai import AskError, fetch_list, one_key
from .i18n import N_

LABEL = "Gemini"
COMPANY = "Google"
HOST = "generativelanguage.googleapis.com"
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000"
# the pages for the key and the billing, opened in the browser on a click only
SITE, SITE_HOST = "Google AI Studio", "aistudio.google.com"
CONSOLE_KEYS = "https://aistudio.google.com/apikey"
CONSOLE_BILLING = "https://aistudio.google.com/billing"
KEY_PREFIX = ""                      # for the text of the card: there is more than one
# FSC-0022 (1, 29): every form of a key this program takes, as a whole. AIza and 35 characters: as the example on Google's
# page; the newer one (AQ.) is described nowhere – alphabet and shortest length are assumptions
KEY_FORMS = (re.compile(r"AIza[A-Za-z0-9_-]{35}", re.ASCII), re.compile(r"AQ\.[A-Za-z0-9_-]{20,}", re.ASCII))
# asked before the first request (the same demands as Fog Translate's, FTR-0004); {company}, {host} as in the others'
NOTICE = N_("Nur mit einem bezahlten API-Key: Er muss zu einem Google-Projekt mit aktiver Abrechnung gehören, und du "
            "musst mindestens 18 Jahre alt sein. Ob die Abrechnung aktiv ist, kann Fog Scout nicht prüfen. Was du in "
            "diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte "
            "deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet "
            "wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.")
NEEDS = N_("Gemini nur mit einem bezahlten API-Key (Google-Projekt mit aktiver Abrechnung) und ab 18 Jahren.")   # always there
ACCEPT = N_("Abrechnung ist aktiv, ich bin 18 oder älter")
MODELS = {"carbon": "gemini-4-carbon", "neon": "gemini-4-neon", "helium": "gemini-helium",
          "flash-lite": "gemini-3.5-flash-lite"}                   # dearest first; Neon only steps in for Carbon
LINES = tuple(MODELS)
PICKS = ("carbon", "helium", "flash-lite")
DEFAULT = "helium"
# list prices in $ per million tokens – input, output with the thinking, input read from the cache. FSC-0022: by the exact
# id and only what Google's price page says (26.12.2026) – a model that is not here is never used by itself
PRICES = {"gemini-4-carbon": (4.0, 20.0, 0.20), "gemini-4-neon": (3.0, 15.0, 0.15), "gemini-helium": (1.5, 7.5, 0.075),
          "gemini-3.5-flash-lite": (0.30, 2.50, 0.03)}
THINKING = "low"
MAX_TOKENS = 16384                   # the thinking counts as output too; only what is used is billed
REFUSED = ("SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "RECITATION", "ESCALATION", "PUP_LIMITED_DISABLED")
_NAME = re.compile(r"gemini-(?:(\d{1,3}(?:\.\d{1,3})?)-)?(carbon|neon|helium|flash-lite)(-\d{3})?(-preview(?:-[\d-]{1,20})?)?",
                   re.ASCII)


def valid_key(key: str) -> bool:
    return one_key("gemini", key)


def line_of(model) -> str:
    """"carbon" | "neon" | "helium" | "flash-lite" from a model's name, "" for any other."""
    hit = _NAME.fullmatch(str(model or ""))
    return hit[2] if hit else ""


def version_of(model) -> tuple:
    """The model's place in its line, for "newer than"."""
    hit = _NAME.fullmatch(str(model or ""))
    return _version(hit[1]) if hit else (0,)


def _version(text) -> tuple:
    return tuple(int(x) for x in ((text or "0") + ".0").split(".")[:2])


def model_name(model) -> str:
    """"gemini-3.5-flash-lite" → "Gemini 3.5 Flash-Lite" for the settings; "" for a name of another form."""
    hit = _NAME.fullmatch(str(model or ""))
    return " ".join(x for x in ("Gemini", hit[1], hit[2].title()) if x) if hit else ""


def price(model) -> tuple | None:
    """(input, output, cache read) of a model or a line; None = not known."""
    return PRICES.get(MODELS.get(model, model))


def _count(u, name) -> float:
    v = u.get(name) if isinstance(u, dict) else None
    ok = isinstance(v, (int, float)) and not isinstance(v, bool)
    return float(v) if ok and 0 < v < 1e12 else 0.0      # also no NaN, no Infinity, no number too large for a float


def cost_usd(model: str, usage: dict) -> float | None:
    """What a reply cost at list price (None: not known). The cached part is inside the prompt's count, the thinking is
    not in the answer's."""
    if price(model) is None:
        return None
    p_in, p_out, p_read = price(model)
    total = _count(usage, "promptTokenCount")
    read = min(_count(usage, "cachedContentTokenCount"), total)
    return ((total - read) * p_in + read * p_read
            + (_count(usage, "candidatesTokenCount") + _count(usage, "thoughtsTokenCount")) * p_out) / 1e6


def cached_tokens(usage) -> int:
    return int(_count(usage, "cachedContentTokenCount"))


def _parts(content) -> list:
    """Text and picture blocks in Claude's form → Google's."""
    if isinstance(content, str):
        return [{"text": content}]
    return [{"inlineData": {"mimeType": b["source"]["media_type"], "data": b["source"]["data"]}}
            if b.get("type") == "image" else {"text": b["text"]} for b in content]


def request_body(system: str, content, schema: dict, max_tokens: int = MAX_TOKENS, images=(), model=None,
                 history=()) -> dict:
    """One request with a structured answer (askclaude.request_body says what the parts are). ``model`` is part of the
    address there; ``post`` takes it out again."""
    turns = [{"role": "model" if m["role"] == "assistant" else "user", "parts": _parts(m["content"])} for m in history]
    return {"model": model or MODELS[DEFAULT], "systemInstruction": {"parts": [{"text": system}]},
            "contents": turns + [{"role": "user", "parts": _parts(list(images)) + _parts(content)}],
            "generationConfig": {"responseFormat": {"text": {"mimeType": "APPLICATION_JSON", "schema": schema}},
                                 "thinkingConfig": {"thinkingLevel": THINKING},
                                 "maxOutputTokens": max(MAX_TOKENS, max_tokens)},
            "store": False}


def post(key: str, payload: dict) -> tuple[str, dict, bytes]:
    """(address, headers, bytes) of one request."""
    body = {k: v for k, v in payload.items() if k != "model"}
    model = payload["model"]
    if not line_of(model):                               # it becomes part of the address
        raise AskError("request", "model name")
    return (ENDPOINT.format(model=model), {"x-goog-api-key": str(key).strip(), "content-type": "application/json"},
            json.dumps(body).encode("utf-8"))


def served(reply: dict) -> tuple:
    """(model that answered, usage) of a reply."""
    return reply.get("modelVersion"), reply.get("usageMetadata")


def _store_refused(err: dict, details: list) -> bool:
    """FSC-0022 (O5, as Fog Translate): Google does not take ``store`` – never again without it. FSC-0029 (14): in capitals
    and as the end of a longer path in any form ("generationConfig.store", "request['store']") too, or named in words."""
    found = [v for d in details if isinstance(d.get("fieldViolations"), list) for v in d["fieldViolations"]
             if isinstance(v, dict)]
    return (any(re.search(r"(?:^|\W)store\W*$", str(v.get("field")), re.IGNORECASE) for v in found)
            or any(re.search(r"\bstore\b", str(text), re.IGNORECASE)
                   for text in [err.get("message", "")] + [v.get("description", "") for v in found]))


def error_kind(code: int, err: dict) -> str:
    """AskError's kind for an HTTP error of the API."""
    details = err.get("details")
    details = [d for d in (details if isinstance(details, list) else []) if isinstance(d, dict)]
    reasons = {d.get("reason") for d in details if isinstance(d.get("reason"), str)}
    if code == 401 or "API_KEY_INVALID" in reasons:      # a wrong key comes as a 400
        return "auth"
    if code == 403 or (code == 400 and err.get("status") == "FAILED_PRECONDITION"):      # … and so does "no billing"
        return "denied"
    if code == 402:
        return "quota"
    if code == 429:
        return "rate"
    if code in (400, 404, 422) and _store_refused(err, details):       # before "gone": no other model is asked then
        return "store"
    if code == 404:
        return "gone"
    if code in (400, 413, 422):
        return "request"
    return "busy" if code >= 500 else "net"


def reply_json(reply: dict) -> dict:
    """The JSON object of a structured answer (AskError refused/long/bad otherwise)."""
    if not isinstance(reply, dict):
        raise AskError("bad")
    feedback = reply.get("promptFeedback")
    if isinstance(feedback, dict) and feedback.get("blockReason"):
        raise AskError("refused")
    found = reply.get("candidates")
    first = found[0] if isinstance(found, list) and found and isinstance(found[0], dict) else {}
    why = first.get("finishReason")
    if why in REFUSED:
        raise AskError("refused")
    if why in ("MAX_TOKENS", "CONTINUATION"):
        raise AskError("long")
    content = first.get("content")
    parts = content.get("parts") if isinstance(content, dict) else None
    try:
        data = json.loads("".join(str(p.get("text", "")) for p in (parts if isinstance(parts, list) else [])
                                  if isinstance(p, dict) and not p.get("thought")))
    except ValueError:
        raise AskError("bad") from None
    if not isinstance(data, dict):
        raise AskError("bad")
    return data


def available(key: str) -> list[dict]:
    """The models this key can use, newest first: [{"id", "line", "active"}]. Only the key is sent. The list says neither
    what a model reads nor when it ends, so only the known lines are taken; previews come after finished models."""
    found = []
    for m in fetch_list(key, MODELS_URL, {"x-goog-api-key": str(key).strip()}, "models"):
        name = m.get("name") if isinstance(m, dict) else None
        name = name.removeprefix("models/") if isinstance(name, str) and len(name) <= 80 else ""
        can = m.get("supportedGenerationMethods") if name else None
        hit = _NAME.fullmatch(name)
        if hit and isinstance(can, list) and "generateContent" in can:
            found.append({"id": name, "line": hit[2], "active": not hit[4],
                          "version": _version(hit[1])})
    return sorted(found, key=lambda m: (m["version"], -len(m["id"])), reverse=True)
