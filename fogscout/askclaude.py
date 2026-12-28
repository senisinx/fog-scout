"""Claude (Anthropic) as one of askai.py's services: how a request, its answer, its errors and its prices look there.

1.26 (user: "Vorschläge anhand der Suche … evtl. Claude API Key benutzen?" – freigegeben: lokal immer, Claude nur
optional mit eigenem Key, Standard aus). FSC-0016: the parts every service shares are in askai.py.

Rules (CLAUDE.md, harte Regel „Claude“): only ENDPOINT and, for the list of models (1.57.183: the key only, nothing
else), MODELS_URL – both api.anthropic.com, HTTPS. The key is DPAPI-protected (spotify.protect) and never logged.
"""
from __future__ import annotations

import json
import re

from .askai import MAX_TOKENS, AskError, fetch_list, one_key

LABEL = "Claude"
COMPANY = "Anthropic"
HOST = "api.anthropic.com"
SITE, SITE_HOST = "Anthropic Console", "platform.claude.com"     # for the texts: where keys and credit are
ENDPOINT = "https://api.anthropic.com/v1/messages"
MODELS_URL = "https://api.anthropic.com/v1/models?limit=1000"
API_VERSION = "2026-10-21"
# 1.36 (user: costs shown, model selectable): the lines the user can pick (setting claude_model).
# 1.57.183 (Saru, as in Fog Translate): the user picks a line, the newest model of it comes from the API's own list
# (``Models``) – a name fixed here stops working one day. MODELS is only for when there is no list to be had.
MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6", "haiku": "claude-haiku-5-5"}   # dearest first
LINES = PICKS = tuple(MODELS)
MODEL = MODELS["opus"]               # the default; effort low keeps the answer quick
# list prices in $ per million tokens – input, output, cache read (a cache write costs 1.25 × input). An estimate only: the
# API bills. FSC-0022: by the exact id from the API's list, and only what Anthropic's price page says (26.12.2026) – a
# model that is not here is never used by itself, so a new one is entered here first. Haiku 5.5: up to 100 000 tokens.
PRICES = {"claude-opus-5-6": (4.0, 20.0, 0.20), "claude-opus-5-5": (4.0, 20.0, 0.20),
          "claude-opus-5": (5.0, 25.0, 0.50), "claude-opus-4-8": (5.0, 25.0, 0.50), "claude-opus-4-7": (5.0, 25.0, 0.50),
          "claude-opus-4-6": (5.0, 25.0, 0.50), "claude-opus-4-5-20251101": (5.0, 25.0, 0.50),
          "claude-opus-4-5": (5.0, 25.0, 0.50),
          "claude-sonnet-5-6": (2.0, 10.0, 0.10), "claude-sonnet-5-5": (2.0, 10.0, 0.10), "claude-sonnet-5": (2.0, 10.0, 0.20),
          "claude-sonnet-4-6": (3.0, 15.0, 0.30), "claude-sonnet-4-5-20250929": (3.0, 15.0, 0.30),
          "claude-sonnet-4-5": (3.0, 15.0, 0.30),
          "claude-haiku-5-5": (0.10, 0.50, 0.01), "claude-haiku-4-5-20251001": (1.0, 5.0, 0.10),
          "claude-haiku-4-5": (1.0, 5.0, 0.10)}
CACHE_WRITE = 1.25
DEFAULT = "opus"
# FSC-0022 (user: never a dearer model by itself): no server-side fallback ("fallbacks") for any model – which model then
# answers is Anthropic's choice, and Sonnet 5, one of them, reads the cache at twice the price
EFFORT = "low"
KEY_PREFIX = "sk-ant-"
# FSC-0022 (1, 29): every form of a key this program takes, as a whole. Anthropic documents none of it: beginning and
# alphabet are those of the keys as they are given out (also in public scanners for leaked keys), the shortest length is
# an assumption well below theirs. The word after "sk-ant-" names the kind of key, with or without a number ("api03-",
# "usr-"); there are more kinds than are known here, so any is taken – except login and session tokens (oat, ort, sid)
# and "sk": that is the beginning of another key (or this one's, written twice), which would go to Anthropic whole
KEY_FORMS = (re.compile(r"sk-ant-(?!(?:oat|ort|sid)\d*-|sk-)[a-z]{2,20}\d{0,3}-[A-Za-z0-9_-]{40,}", re.ASCII),)
# 1.26.1 (user: "einen Button, dass man direkt auf die Seite kommt"): the Anthropic Console's pages, opened in the
# default browser on a click only (like ytupload.CONSOLE) – the program itself sends nothing there
CONSOLE_KEYS = "https://platform.claude.com/settings/keys"
CONSOLE_BILLING = "https://platform.claude.com/settings/billing"


# the whole id: line, version, perhaps the day (F12: it goes into the log and the diagnosis – no other text in it)
_NAME = re.compile(r"claude-(%s)-(\d{1,2})(?:-(\d{1,2}))?(-20\d{6})?" % "|".join(LINES), re.ASCII)


def line_of(model) -> str:
    """"opus" | "sonnet" | "haiku" from a model's name, "" for any other."""
    hit = _NAME.fullmatch(str(model or ""))
    return hit[1] if hit else ""


def version_of(model) -> tuple:
    """The model's place in its line, for "newer than"."""
    hit = _NAME.fullmatch(str(model or ""))
    return (int(hit[2]), int(hit[3] or 0)) if hit else (0,)


def model_name(model) -> str:
    """"claude-opus-5-6" → "Opus 5.6" for the settings; "" for a name of another form."""
    hit = _NAME.fullmatch(str(model or ""))
    return f"{hit[1].capitalize()} {'.'.join(x for x in hit.group(2, 3) if x)}" if hit else ""


def price(model) -> tuple | None:
    """(input, output, cache read) of a model or a line; None = not known."""
    return PRICES.get(MODELS.get(model, model))


def cost_usd(model: str, usage: dict) -> float | None:
    """1.36: what a reply cost at list price, from its ``usage`` (input, cache write/read, output tokens); None = the
    model's price is not known."""
    if price(model) is None:
        return None
    p_in, p_out, p_read = price(model)
    u = usage if isinstance(usage, dict) else {}

    def n(k):
        v = u.get(k)
        ok = isinstance(v, (int, float)) and not isinstance(v, bool)
        return float(v) if ok and 0 < v < 1e12 else 0.0      # CR-017: no NaN, no Infinity in the total, no number too large
    return (n("input_tokens") * p_in + n("cache_creation_input_tokens") * p_in * CACHE_WRITE
            + n("cache_read_input_tokens") * p_read + n("output_tokens") * p_out) / 1e6


def cached_tokens(usage) -> int:
    """Input tokens read from the cache."""
    read = usage.get("cache_read_input_tokens") if isinstance(usage, dict) else 0
    return read if isinstance(read, int) and not isinstance(read, bool) and 0 < read < 1e12 else 0


def valid_key(key: str) -> bool:
    return one_key("claude", key)


def request_body(system: str, content, schema: dict, max_tokens: int = MAX_TOKENS, images=(), model=None,
                 history=()) -> dict:
    """1.27: one Messages request with a structured answer (``schema``) – shared by the search and the editor.
    1.35: ``images`` (image blocks from ``image_block``) go before the text, as the API recommends. 1.36: ``content``
    may be a list of text blocks (``cached`` for the fixed part); ``model`` default = the picked one. 1.43.1: ``history`` = the earlier turns of one talk
    (user/assistant messages, only in memory) before the new user turn."""
    model = model or MODEL
    blocks = list(images)
    text = list(content) if isinstance(content, (list, tuple)) else [{"type": "text", "text": content}]
    user = blocks + text if blocks or isinstance(content, (list, tuple)) else content
    return {"model": model, "max_tokens": max_tokens, "system": system,
            "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": schema}},
            "messages": [dict(m) for m in history] + [{"role": "user", "content": user}]}


def headers(key: str) -> dict:
    return {"x-api-key": str(key).strip(), "anthropic-version": API_VERSION, "content-type": "application/json"}


def post(key: str, payload: dict) -> tuple[str, dict, bytes]:
    """(address, headers, bytes) of one request."""
    return ENDPOINT, headers(key), json.dumps(payload).encode("utf-8")


def served(reply: dict) -> tuple:
    """(model that answered, usage) of a reply."""
    return reply.get("model"), reply.get("usage")


def error_kind(code: int, err: dict) -> str:
    """AskError's kind for an HTTP error of the API."""
    if code == 401:
        return "auth"
    if code == 429:
        return "rate"
    if code == 402 or (code in (400, 403) and (err.get("type") == "billing_error"
                                               or "credit" in str(err.get("message", "")).lower())):
        return "quota"
    if code == 404:
        return "gone"
    if code == 403:                                  # 1.57.183: was "auth" – but the key itself is right
        return "denied"
    if code in (400, 413, 422):                 # 1.50.5: not the line – the request itself was not taken
        return "request"
    return "busy" if code >= 500 else "net"          # 500, 529 overloaded: the API's side, try again later


def reply_json(reply: dict) -> dict:
    """The JSON object of a structured answer (AskError refused/bad otherwise)."""
    if not isinstance(reply, dict):                      # CR-017: a list or a number is no answer of the API
        raise AskError("bad")
    if reply.get("stop_reason") == "refusal":
        raise AskError("refused")
    if reply.get("stop_reason") == "schema_enforcement_failed":   # 1.57.183: the 5.6 models say so themselves
        raise AskError("bad")
    if reply.get("stop_reason") == "max_tokens":         # 1.50.5: cut off – its JSON is incomplete, say why
        raise AskError("long")
    content = reply.get("content")
    if not isinstance(content, list):
        content = []
    text = "".join(str(b.get("text", "")) for b in content if isinstance(b, dict) and b.get("type") == "text")
    try:
        data = json.loads(text)
    except ValueError:
        raise AskError("bad") from None
    if not isinstance(data, dict):
        raise AskError("bad")
    return data


def available(key: str) -> list[dict]:
    """1.57.183: the models this key can use that take what is sent here (pictures, a structured answer, effort
    low), newest first: [{"id", "line", "active"}]. Only the key is sent. AskError when there is no list."""
    h = headers(key)
    del h["content-type"]
    rows = fetch_list(key, MODELS_URL, h, "data")

    def can(caps, *path) -> bool:
        for name in path:
            caps = caps.get(name) if isinstance(caps, dict) else None
        return isinstance(caps, dict) and caps.get("supported") is True
    found = []
    for m in rows:
        if not isinstance(m, dict) or not isinstance(m.get("id"), str) or len(m["id"]) > 64:
            continue
        caps, state = m.get("capabilities"), m.get("lifecycle") or "active"
        if (line_of(m["id"]) and state != "retired" and can(caps, "image_input") and can(caps, "structured_outputs")
                and can(caps, "effort", "low")):
            found.append({"id": m["id"], "line": line_of(m["id"]), "active": state == "active",
                          "created": str(m.get("created_at") or "")})
    found.sort(key=lambda m: m["created"], reverse=True)
    return found
