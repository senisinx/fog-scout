"""Claude (Anthropic) as one of askai.py's services: how a request, its answer, its errors and its prices look there.

1.26 (user: "Vorschläge anhand der Suche … evtl. Claude API Key benutzen?" – freigegeben: lokal immer, Claude nur
optional mit eigenem Key, Standard aus). FSC-0016: the parts every service shares are in askai.py.

Rules (CLAUDE.md, harte Regel „Claude“): only ENDPOINT and, for the list of models (1.57.183: the key only, nothing
else), MODELS_URL – both api.anthropic.com, HTTPS. The key is DPAPI-protected (spotify.protect) and never logged.
"""
from __future__ import annotations

import json
import math

from .askai import MAX_TOKENS, AskError, fetch_list

LABEL = "Claude"
COMPANY = "Anthropic"
HOST = "api.anthropic.com"
SITE, SITE_HOST = "Anthropic Console", "platform.claude.com"     # for the texts: where keys and credit are
ENDPOINT = "https://api.anthropic.com/v1/messages"
MODELS_URL = "https://api.anthropic.com/v1/models?limit=1000"
API_VERSION = "2026-10-21"
# 1.36 (user: costs shown, model selectable): the models the user can pick (setting claude_model) and their list
# prices in $ per million tokens – input, output, cache read (a cache write costs 1.25 × input). An estimate only:
# the API bills; Anthropic's prices can change (checked 2026-12). Haiku: prompts up to 100 000 tokens.
# 1.57.183 (Saru, as in Fog Translate): the user picks a line, the newest model of it comes from the API's own list
# (``Models``) – a name fixed here stops working one day. MODELS is only for when there is no list to be had.
MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6", "haiku": "claude-haiku-5-5"}   # dearest first
LINES = tuple(MODELS)
MODEL = MODELS["opus"]               # the default; effort low keeps the answer quick
PRICES = {"opus": (4.0, 20.0, 0.20), "sonnet": (2.0, 10.0, 0.10), "haiku": (0.10, 0.50, 0.01),    # by line …
          "claude-opus-5": (5.0, 25.0, 0.50), "claude-opus-4-8": (5.0, 25.0, 0.50),               # … exceptions by id
          "claude-opus-4-7": (5.0, 25.0, 0.50), "claude-opus-4-6": (5.0, 25.0, 0.50),
          "claude-sonnet-4-6": (3.0, 15.0, 0.30)}
CACHE_WRITE = 1.25
# the server-side fallback ("default"); not on Haiku, and a newer model goes without it until it is named here. FSC-0016
# (user: never a dearer model by itself): not on Opus either – there Anthropic may answer with a dearer one
FALLBACK_MODELS = ("claude-sonnet-5-6", "claude-sonnet-5-5")
DEFAULT = "opus"
EFFORT = "low"
FALLBACK_BETA = "server-side-fallback-2026-07-01"   # a declined request is retried server-side ("default")
KEY_PREFIX = "sk-ant-"
# 1.26.1 (user: "einen Button, dass man direkt auf die Seite kommt"): the Anthropic Console's pages, opened in the
# default browser on a click only (like ytupload.CONSOLE) – the program itself sends nothing there
CONSOLE_KEYS = "https://platform.claude.com/settings/keys"
CONSOLE_BILLING = "https://platform.claude.com/settings/billing"


def line_of(model) -> str:
    """"opus" | "sonnet" | "haiku" from a model's name, "" for any other."""
    name = str(model or "")
    return next((x for x in LINES if name.startswith("claude-") and x in name), "")


def model_name(model) -> str:
    """"claude-opus-5-6" → "Opus 5.6" for the settings; "" for a name of another form."""
    line = line_of(model)
    numbers = [p for p in str(model or "").split("-") if p.isascii() and p.isdigit() and len(p) < 3]
    return f"{line.capitalize()} {'.'.join(numbers[:2])}" if line and numbers else ""


def price(model) -> tuple:
    """(input, output, cache read) of a model or a line."""
    return PRICES.get(model) or PRICES[line_of(model) or "opus"]


def cost_usd(model: str, usage: dict) -> float:
    """1.36: what a reply cost at list price, from its ``usage`` (input, cache write/read, output tokens)."""
    p_in, p_out, p_read = price(model)
    u = usage if isinstance(usage, dict) else {}

    def n(k):
        v = u.get(k)
        ok = isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0
        return float(v) if ok and math.isfinite(v) and v < 1e12 else 0.0      # CR-017: no Infinity in the total
    return (n("input_tokens") * p_in + n("cache_creation_input_tokens") * p_in * CACHE_WRITE
            + n("cache_read_input_tokens") * p_read + n("output_tokens") * p_out) / 1e6


def cached_tokens(usage) -> int:
    """Input tokens read from the cache."""
    read = usage.get("cache_read_input_tokens") if isinstance(usage, dict) else 0
    return read if isinstance(read, int) and not isinstance(read, bool) and read > 0 else 0


def valid_key(key: str) -> bool:
    k = str(key or "").strip()
    return k.startswith(KEY_PREFIX) and len(k) >= 20 and " " not in k


def request_body(system: str, content, schema: dict, max_tokens: int = MAX_TOKENS, images=(), model=None,
                 history=()) -> dict:
    """1.27: one Messages request with a structured answer (``schema``) – shared by the search and the editor.
    1.35: ``images`` (image blocks from ``image_block``) go before the text, as the API recommends. 1.36: ``content``
    may be a list of text blocks (``cached`` for the fixed part); ``model`` default = the picked one; the
    server-side fallback only where the model has it. 1.43.1: ``history`` = the earlier turns of one talk
    (user/assistant messages, only in memory) before the new user turn."""
    model = model or MODEL
    blocks = list(images)
    text = list(content) if isinstance(content, (list, tuple)) else [{"type": "text", "text": content}]
    user = blocks + text if blocks or isinstance(content, (list, tuple)) else content
    body = {"model": model, "max_tokens": max_tokens, "system": system,
            "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": schema}},
            "messages": [dict(m) for m in history] + [{"role": "user", "content": user}]}
    if model in FALLBACK_MODELS:
        body["fallbacks"] = "default"
    return body


def headers(key: str, fallback: bool = True) -> dict:
    h = {"x-api-key": str(key).strip(), "anthropic-version": API_VERSION, "content-type": "application/json"}
    if fallback:
        h["anthropic-beta"] = FALLBACK_BETA
    return h


def post(key: str, payload: dict) -> tuple[str, dict, bytes]:
    """(address, headers, bytes) of one request."""
    return ENDPOINT, headers(key, "fallbacks" in payload), json.dumps(payload).encode("utf-8")


def served(reply: dict) -> tuple:
    """(model that answered, usage) of a reply."""
    return reply.get("model"), reply.get("usage")


def error_kind(code: int, err: dict) -> str:
    """AskError's kind for an HTTP error of the API."""
    if code == 401:
        return "auth"
    if code == 429:
        return "rate"
    if code == 402 or "credit" in str(err.get("message", "")).lower():
        return "quota"
    if code == 403:                                  # 1.57.183: was "auth" – but the key itself is right
        return "denied"
    if code in (400, 404, 413, 422):                 # 1.50.5: not the line – the request itself was not taken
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
    h = headers(key, False)
    del h["content-type"]
    data = fetch_list(MODELS_URL, h)

    def can(caps, *path) -> bool:
        for name in path:
            caps = caps.get(name) if isinstance(caps, dict) else None
        return isinstance(caps, dict) and caps.get("supported") is True
    found = []
    rows = data.get("data") if isinstance(data, dict) else None
    for m in rows if isinstance(rows, list) else ():
        if not isinstance(m, dict) or not isinstance(m.get("id"), str) or len(m["id"]) > 64:
            continue
        caps, state = m.get("capabilities"), m.get("lifecycle") or "active"
        if (line_of(m["id"]) and state != "retired" and can(caps, "image_input") and can(caps, "structured_outputs")
                and can(caps, "effort", "low")):
            found.append({"id": m["id"], "line": line_of(m["id"]), "active": state == "active",
                          "created": str(m.get("created_at") or "")})
    found.sort(key=lambda m: m["created"], reverse=True)
    return found
