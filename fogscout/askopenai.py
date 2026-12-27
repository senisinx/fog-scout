"""ChatGPT (OpenAI) as one of askai.py's services: how a request, its answer, its errors and its prices look there.

FSC-0016 (user, 26.12.2026: ChatGPT and Gemini beside Claude). The callers build their text and picture blocks in
Claude's form; here they become a request of the Responses API and the answer comes back in the form they know.

Rules (docs/regeln/claude.md): only ENDPOINT and, with nothing but the key, MODELS_URL – both api.openai.com, HTTPS.
``store`` is always off, so OpenAI keeps no conversation for later requests. The key goes only into the header.
"""
from __future__ import annotations

import json
import re
from datetime import date

from .askai import AskError, fetch_list, one_key

LABEL = "ChatGPT"
COMPANY = "OpenAI"
HOST = "api.openai.com"
ENDPOINT = "https://api.openai.com/v1/responses"
MODELS_URL = "https://api.openai.com/v1/models"
# the pages for the key and the credit, opened in the browser on a click only
SITE, SITE_HOST = "OpenAI Platform", "platform.openai.com"
CONSOLE_KEYS = "https://platform.openai.com/api-keys"
CONSOLE_BILLING = "https://platform.openai.com/settings/organization/billing/overview"
KEY_PREFIX = "sk-"
# FSC-0022 (1, 29): every form of a key this program takes, as a whole: of a project, a service account or an
# administrator; the older one of letters and digits only; and any other with OpenAI's mark in its middle. OpenAI documents
# none of it: beginnings and alphabet are those of the keys as they are given out, the shortest lengths are assumptions
KEY_FORMS = (re.compile(r"sk-(?:proj|svcacct|admin|None)-[A-Za-z0-9_-]{40,}", re.ASCII),
             re.compile(r"sk-[A-Za-z0-9]{40,}", re.ASCII),
             re.compile(r"sk-(?!ant-)[A-Za-z0-9_-]{16,}T3BlbkFJ[A-Za-z0-9_-]{16,}", re.ASCII))
MODELS = {"astra": "gpt-6.3-astra", "sol": "gpt-6.2-sol", "terra": "gpt-6.1-terra", "luna": "gpt-6-luna"}   # dearest first
LINES = PICKS = tuple(MODELS)
DEFAULT = "sol"
# list prices in $ per million tokens – input, output, input read from the cache. FSC-0022: by the exact id and only what
# OpenAI's price page says (26.12.2026; up to 272 000 tokens) – a model that is not here is never used by itself
PRICES = {"gpt-6.3-astra": (8.0, 40.0, 0.40), "gpt-6.2-astra": (8.0, 40.0, 0.40), "gpt-6-astra": (10.0, 50.0, 1.0),
          "gpt-6.2-sol": (2.0, 10.0, 0.10), "gpt-6.1-sol": (2.0, 10.0, 0.10), "gpt-6-sol": (2.0, 10.0, 0.20),
          "gpt-5.6-sol": (5.0, 30.0, 0.50),
          "gpt-6.1-terra": (1.0, 5.0, 0.05), "gpt-5.6-terra": (2.0, 12.0, 0.20),
          "gpt-6-luna": (0.10, 0.50, 0.01), "gpt-5.6-luna": (0.20, 1.20, 0.02)}
CACHE_WRITE = 1.25
EFFORT = "low"
# 429 is also "no credit" or a spend limit – trying again soon does not help (code; insufficient_quota is a type)
NO_CREDIT = ("insufficient_quota", "credit_balance_exhausted", "billing_not_active", "api_key_spend_limit_exceeded",
             "project_spend_limit_exceeded", "organization_spend_limit_exceeded", "organization_usage_limit_exceeded")
MAX_TOKENS = 16384                   # the thinking counts as output too; only what is used is billed
_NAME = re.compile(r"gpt-(\d{1,3}(?:\.\d{1,3})?)-(%s)(-\d{4}-\d\d-\d\d)?" % "|".join(LINES), re.ASCII)


def valid_key(key: str) -> bool:
    return one_key("openai", key)


def line_of(model) -> str:
    """"astra" | "sol" | "terra" | "luna" from a model's name, "" for any other."""
    hit = _NAME.fullmatch(str(model or ""))
    return hit[2] if hit else ""


def version_of(model) -> tuple:
    """The model's place in its line, for "newer than"."""
    hit = _NAME.fullmatch(str(model or ""))
    return _version(hit[1]) if hit else (0,)


def _version(text: str) -> tuple:
    return tuple(int(x) for x in (text + ".0").split(".")[:2])


def model_name(model) -> str:
    """"gpt-6.2-sol" → "GPT-6.2 Sol" for the settings; "" for a name of another form."""
    hit = _NAME.fullmatch(str(model or ""))
    return f"GPT-{hit[1]} {hit[2].capitalize()}" if hit else ""


def price(model) -> tuple | None:
    """(input, output, cache read) of a model or a line; None = not known."""
    return PRICES.get(MODELS.get(model, model))


def _count(u, name) -> float:
    v = u.get(name) if isinstance(u, dict) else None
    ok = isinstance(v, (int, float)) and not isinstance(v, bool)
    return float(v) if ok and 0 < v < 1e12 else 0.0      # also no NaN, no Infinity, no number too large for a float


def cost_usd(model: str, usage: dict) -> float | None:
    """What a reply cost at list price (None: not known). Unlike Claude's, ``input_tokens`` holds what came from or went
    to the cache."""
    if price(model) is None:
        return None
    p_in, p_out, p_read = price(model)
    details = usage.get("input_tokens_details") if isinstance(usage, dict) else None
    total = _count(usage, "input_tokens")
    read = min(_count(details, "cached_tokens"), total)
    written = min(_count(details, "cache_write_tokens"), total - read)
    return ((total - read - written) * p_in + read * p_read + written * p_in * CACHE_WRITE
            + _count(usage, "output_tokens") * p_out) / 1e6


def cached_tokens(usage) -> int:
    return int(_count(usage.get("input_tokens_details") if isinstance(usage, dict) else None, "cached_tokens"))


def strict_schema(schema):
    """The same schema as OpenAI's strict mode wants it: every field is required, one that was optional may be null
    instead (``reply_json`` takes the null out again, so the callers see what they always see)."""
    if isinstance(schema, list):
        return [strict_schema(v) for v in schema]
    if not isinstance(schema, dict):
        return schema
    out = {k: strict_schema(v) for k, v in schema.items() if k != "properties"}
    if "properties" in schema:
        needed = schema.get("required") or []
        out["properties"] = {k: strict_schema(v) if k in needed else _nullable(strict_schema(v))
                             for k, v in schema["properties"].items()}
        out["required"] = list(schema["properties"])
        out["additionalProperties"] = False
    return out


def _nullable(schema: dict) -> dict:
    out = dict(schema)
    kinds = out.get("type")
    out["type"] = (list(kinds) if isinstance(kinds, list) else [kinds]) + ["null"]
    if "enum" in out:
        out["enum"] = list(out["enum"]) + [None]
    return out


def _without_null(value):
    if isinstance(value, dict):
        return {k: _without_null(v) for k, v in value.items() if v is not None}
    return [_without_null(v) for v in value] if isinstance(value, list) else value


def _parts(content) -> list:
    """Text and picture blocks in Claude's form → OpenAI's. ``detail`` original: the coordinates of a censor box are
    those of the picture that was sent."""
    if isinstance(content, str):
        return [{"type": "input_text", "text": content}]
    out = []
    for b in content:
        if b.get("type") == "image":
            src = b["source"]
            out.append({"type": "input_image", "image_url": f"data:{src['media_type']};base64,{src['data']}",
                        "detail": "original"})
        else:
            out.append({"type": "input_text", "text": b["text"]})
    return out


def _message(m: dict) -> dict:
    role, content = m["role"], m["content"]
    if role == "assistant":                              # its own earlier answer: plain text
        text = content if isinstance(content, str) else "".join(str(b.get("text", "")) for b in content)
        return {"role": role, "content": text}
    return {"role": role, "content": _parts(content)}


def request_body(system: str, content, schema: dict, max_tokens: int = MAX_TOKENS, images=(), model=None,
                 history=()) -> dict:
    """One request with a structured answer (askclaude.request_body says what the parts are)."""
    return {"model": model or MODELS[DEFAULT], "instructions": system,
            "input": [_message(m) for m in history] + [{"role": "user", "content": _parts(list(images)) + _parts(content)}],
            "text": {"format": {"type": "json_schema", "name": "answer", "strict": True, "schema": strict_schema(schema)}},
            "reasoning": {"effort": EFFORT}, "max_output_tokens": max(MAX_TOKENS, max_tokens), "store": False}


def post(key: str, payload: dict) -> tuple[str, dict, bytes]:
    """(address, headers, bytes) of one request."""
    return (ENDPOINT, {"Authorization": "Bearer " + str(key).strip(), "content-type": "application/json"},
            json.dumps(payload).encode("utf-8"))


def served(reply: dict) -> tuple:
    """(model that answered, usage) of a reply."""
    return reply.get("model"), reply.get("usage")


def error_kind(code: int, err: dict) -> str:
    """AskError's kind for an HTTP error of the API. FSC-0029 (N4): a restricted key without a right comes as a 401 or a 403
    that names the right ("Missing scopes: api.model.read") – that is no wrong key."""
    said = str(err.get("message", "")).lower()
    if code in (401, 403) and "missing scope" in said:
        return "models" if "api.model.read" in said else "denied"
    if code == 401:
        return "auth"
    if code == 402 or (code in (400, 403, 429) and (err.get("code") in NO_CREDIT or err.get("type") in NO_CREDIT)):
        return "quota"                                   # a 429 is too many requests, a spend limit – or no credit
    if code == 429:
        return "rate"
    if code == 404 or (code in (400, 403) and err.get("code") == "model_not_found"):
        return "gone"
    if code == 403:
        return "denied"
    if code in (400, 413, 422):
        return "request"
    return "busy" if code >= 500 else "net"


def reply_json(reply: dict) -> dict:
    """The JSON object of a structured answer (AskError refused/long/busy/bad otherwise)."""
    if not isinstance(reply, dict):
        raise AskError("bad")
    output = reply.get("output")
    parts = [p for item in (output if isinstance(output, list) else []) if isinstance(item, dict)
             and item.get("type") == "message" and isinstance(item.get("content"), list)
             for p in item["content"] if isinstance(p, dict)]
    why = reply.get("incomplete_details")
    why = why.get("reason") if isinstance(why, dict) else None
    if why == "content_filter" or any(p.get("type") == "refusal" for p in parts):
        raise AskError("refused")
    if why == "max_output_tokens":
        raise AskError("long")
    if reply.get("status") == "failed":
        raise AskError("busy")
    try:
        data = json.loads("".join(str(p.get("text", "")) for p in parts if p.get("type") == "output_text"))
    except ValueError:
        raise AskError("bad") from None
    if not isinstance(data, dict):
        raise AskError("bad")
    return _without_null(data)


def available(key: str) -> list[dict]:
    """The models this key can use, newest first: [{"id", "line", "active"}]. Only the key is sent. The list does not
    say what a model can do, so only the known lines are taken; one with a shutdown date comes after the others."""
    data = fetch_list(key, MODELS_URL, {"Authorization": "Bearer " + str(key).strip()})
    today, found = date.today().isoformat(), []
    rows = data.get("data") if isinstance(data, dict) else None
    for m in rows if isinstance(rows, list) else ():
        name = m.get("id") if isinstance(m, dict) else None
        hit = _NAME.fullmatch(name) if isinstance(name, str) and len(name) <= 64 else None
        ends = str(m.get("shutdown_date") or "")[:10] if hit else ""
        if hit and not (ends and ends <= today):
            found.append({"id": name, "line": hit[2], "active": not ends,
                          "version": _version(hit[1])})
    return sorted(found, key=lambda m: (m["version"], -len(m["id"])), reverse=True)
