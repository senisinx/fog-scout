"""1.26 (user: "Vorschläge anhand der Suche … evtl. Claude API Key benutzen?" – freigegeben: lokal immer, Claude nur
optional mit eigenem Key, Standard aus): the palette asks Claude which of Fog Scout's own entries fit a question
("wie mache ich die Karte grösser?").

Rules (CLAUDE.md, harte Regel „Claude-Suche“):
- Only on an explicit request of the user (Enter on "Claude fragen …"), never per key press.
- Only ENDPOINT and, for the list of models (1.57.183: the key only, nothing else), MODELS_URL – both
  api.anthropic.com, HTTPS. Sent: the question and the catalogue of the program's own entries
  (id + title of settings, pages, actions) – never rounds, maps played, killers, paths, servers or game data.
- The answer is used only as ids that exist in that catalogue (``parse``); nothing Claude writes is run.
- The key is DPAPI-protected (spotify.protect) and never logged; the question is never logged either.
- Only the standard library (urllib), like spotify.py and ytupload.py.
"""
from __future__ import annotations

import json
import logging
import math
import queue
import threading
import time
import urllib.error
import urllib.request

from .i18n import N_, _

log = logging.getLogger("fogscout")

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
# the server-side fallback ("default"); not on Haiku, and a newer model goes without it until it is named here
FALLBACK_MODELS = ("claude-opus-5-6", "claude-sonnet-5-6", "claude-opus-5-5", "claude-sonnet-5-5")
LIST_TIMEOUT = 10.0
MAX_TRIES = 4                        # models tried for one request
REST_S = 600.0                       # so long an overloaded model is left alone, and a missing list not asked for again
_model = ["opus"]                    # the picked line (set_model); one list cell – the asking threads only read it
EFFORT = "low"
FALLBACK_BETA = "server-side-fallback-2026-07-01"   # a declined request is retried server-side ("default")
# 1.50.5 (review): the models think before they answer and the thinking counts towards max_tokens – with 1024 a
# longer answer could end cut off (stop_reason "max_tokens", shown as "unreadable"). Only used tokens are billed.
MAX_TOKENS = 4096
# 1.50.5 (review): the request is not streamed, so the timeout is the whole time the model may take – 20 s / 60 s
# ended a slow answer as "no internet". Not measured against the API (no key in the review); the user waits in a
# thread and can go on working.
HTTP_TIMEOUT = 45.0
IMAGE_TIMEOUT = 150.0                # 1.35: a request with a picture uploads more and takes longer
MAX_BODY = 1024 * 1024        # 1.38.57 (security review): a larger answer is a network error (a reply is a few KB)
MAX_ERROR_BODY = 64 * 1024    # … an error answer is read only this far
MAX_IDS = 5
MAX_QUESTION = 300                   # characters of the question sent at most
MAX_CATALOGUE = 600                  # entries sent at most
KEY_PREFIX = "sk-ant-"
# 1.35 (user's release of 3.11.2026: pictures on a click, one switch per function): a picture goes only as a JPEG
# made in memory, its long side at most IMAGE_SIDE px (what the model looks at anyway – more only costs), never a file
IMAGE_SIDE = 1568
IMAGE_QUALITY = 85
MAX_IMAGE_BYTES = 3_000_000          # the encoded picture at most (the API takes 5 MB per picture)
# 1.26.1 (user: "einen Button, dass man direkt auf die Seite kommt"): the Anthropic Console's pages, opened in the
# default browser on a click only (like ytupload.CONSOLE) – the program itself sends nothing there
CONSOLE_KEYS = "https://platform.claude.com/settings/keys"
CONSOLE_BILLING = "https://platform.claude.com/settings/billing"

SYSTEM = ("You help users of Fog Scout, a desktop companion app for the game Dead by Daylight, find things in the "
          "app. You get the user's question and a catalogue of the app's settings, pages and actions as lines "
          "'id<TAB>title'. Pick up to five catalogue entries that best answer the question, best first, and write "
          "one short sentence in the language of the question that tells the user what to do. Use only ids from "
          "the catalogue; if nothing fits, return no ids and say so.")

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["answer", "ids"],
          "properties": {"answer": {"type": "string"},
                         "ids": {"type": "array", "items": {"type": "string"}}}}

OPENER = None                        # urllib opener; the tests set a fake one


# 1.38.3: the user's words for AskError.kind – one table for the search, the clip editor and the image editor (there
# were three copies of the same texts)
ERRORS = {"auth": N_("Claude: Der API-Key wird nicht angenommen – unter Einstellungen → Verbindungen prüfen "
                     "(„API-Key holen“ öffnet die Anthropic Console)."),
          "denied": N_("Claude: Dieser API-Key darf keine Anfragen senden – in der Anthropic Console prüfen "
                       "(„API-Key holen“ öffnet sie)."),
          "rate": N_("Claude: Zu viele Anfragen – gleich noch einmal versuchen."),
          "quota": N_("Claude: Kein Guthaben mehr auf dem API-Konto – Einstellungen → Verbindungen → "
                      "„Guthaben aufladen“."),
          "refused": N_("Claude hat die Frage abgelehnt."),
          "bad": N_("Claude hat unverständlich geantwortet."),
          "long": N_("Claude: Die Antwort wurde abgeschnitten – die Frage enger stellen und noch einmal versuchen."),
          "busy": N_("Claude ist gerade überlastet – in ein paar Minuten noch einmal versuchen."),
          "request": N_("Claude hat die Anfrage nicht angenommen – zu gross oder vom gewählten Modell nicht "
                        "unterstützt."),
          "net": N_("Claude ist nicht erreichbar – keine Internetverbindung?")}


def error_text(kind: str) -> str:
    """The translated text for an AskError kind; an unknown kind reads as "not reachable"."""
    return _(ERRORS.get(kind, ERRORS["net"]))


class AskError(Exception):
    """``kind``: auth (key wrong), rate (too many requests), quota (credit used up), net, bad (answer unusable),
    refused (the model declined); 1.50.5: long (answer cut off at max_tokens), busy (the API is overloaded or
    failed: 5xx), request (the API did not take the request: 400/404/413); 1.57.183: denied (403: the key is known
    but may not do this)."""

    def __init__(self, kind: str, detail: str = ""):
        super().__init__(detail or kind)
        self.kind = kind


def set_model(key: str) -> str:
    """1.36: the line for every request from now on ("opus" | "sonnet" | "haiku"; anything else = the default)."""
    _model[0] = str(key) if str(key or "") in MODELS else "opus"
    return current_model()


def current_model() -> str:
    """The model that answered last in the picked line, else the one to begin with."""
    return CHOICE.used.get(_model[0]) or MODELS[_model[0]]


def line_of(model) -> str:
    """"opus" | "sonnet" | "haiku" from a model's name, "" for any other."""
    name = str(model or "")
    return next((x for x in LINES if name.startswith("claude-") and x in name), "")


def model_name(model) -> str:
    """"claude-opus-5-6" → "Opus 5.6" for the settings; "" for a name of another form."""
    line = line_of(model)
    numbers = [p for p in str(model or "").split("-") if p.isascii() and p.isdigit() and len(p) < 3]
    return f"{line.capitalize()} {'.'.join(numbers[:2])}" if line and numbers else ""


def cost_usd(model: str, usage: dict) -> float:
    """1.36: what a reply cost at list price, from its ``usage`` (input, cache write/read, output tokens)."""
    p_in, p_out, p_read = PRICES.get(model) or PRICES[line_of(model) or "opus"]
    u = usage if isinstance(usage, dict) else {}

    def n(k):
        v = u.get(k)
        ok = isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0
        return float(v) if ok and math.isfinite(v) and v < 1e12 else 0.0      # CR-017: no Infinity in the total
    return (n("input_tokens") * p_in + n("cache_creation_input_tokens") * p_in * CACHE_WRITE
            + n("cache_read_input_tokens") * p_read + n("output_tokens") * p_out) / 1e6


class Meter:
    """1.36: what the requests of this session cost (estimate at list price) – every ``send`` adds its reply's
    usage; the App takes the new amount once a second for the month's total. Counts only, never a question."""

    def __init__(self):
        self._lock = threading.Lock()
        self.requests = 0
        self.usd = 0.0
        self.cached_tokens = 0               # input tokens read from the cache (what caching saved)
        self.model = ""                      # 1.57.183: who answered last
        self._untaken = 0.0

    def add(self, model: str, usage) -> float:
        c = cost_usd(model, usage)
        read = (usage or {}).get("cache_read_input_tokens") if isinstance(usage, dict) else 0
        with self._lock:
            self.requests += 1
            self.model = str(model or "")
            self.usd += c
            self._untaken += c
            self.cached_tokens += int(read) if isinstance(read, int) and read > 0 else 0
        return c

    def take(self) -> float:
        """The cost added since the last take (0.0 when nothing was asked)."""
        with self._lock:
            c, self._untaken = self._untaken, 0.0
        return c


METER = Meter()


def cached(text: str) -> dict:
    """1.36: a text block the API may keep for five minutes – the part of a request that does not change between
    questions (the search's catalogue, the statistics summary). A second question within five minutes reads it at a
    twentieth of the price; the first pays a quarter more. Too short a block is simply not cached."""
    return {"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}


def valid_key(key: str) -> bool:
    k = str(key or "").strip()
    return k.startswith(KEY_PREFIX) and len(k) >= 20 and " " not in k


def _opener():
    global OPENER
    if OPENER is None:
        from .net import opener                    # 1.33.5 (S9): https-only redirects, no token to another host
        OPENER = opener()
    return OPENER


def image_block(img, side: int = IMAGE_SIDE) -> dict:
    """1.35: a PIL picture as an image content block – RGB, the long side at most ``side`` (IMAGE_SIDE), JPEG in
    memory, base64 without line breaks. Nothing is written to disk. ValueError when it stays too large. 1.37: the
    highlight search sends many small stills (highlights.STILL_SIDE)."""
    import base64
    import io

    from PIL import Image
    pic = img.convert("RGB")
    side = max(64, min(int(side), IMAGE_SIDE))
    if max(pic.size) > side:
        pic = pic.copy()
        pic.thumbnail((side, side), Image.LANCZOS)
    buf = io.BytesIO()
    pic.save(buf, "JPEG", quality=IMAGE_QUALITY)
    data = buf.getvalue()
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError("picture too large")
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                        "data": base64.standard_b64encode(data).decode("ascii")}}


def request_body(system: str, content, schema: dict, max_tokens: int = MAX_TOKENS, images=(), model=None,
                 history=()) -> dict:
    """1.27: one Messages request with a structured answer (``schema``) – shared by the search and the editor.
    1.35: ``images`` (image blocks from ``image_block``) go before the text, as the API recommends. 1.36: ``content``
    may be a list of text blocks (``cached`` for the fixed part); ``model`` default = the picked one; the
    server-side fallback only where the model has it. 1.43.1: ``history`` = the earlier turns of one talk
    (user/assistant messages, only in memory) before the new user turn."""
    model = model or current_model()
    blocks = list(images)
    text = list(content) if isinstance(content, (list, tuple)) else [{"type": "text", "text": content}]
    user = blocks + text if blocks or isinstance(content, (list, tuple)) else content
    body = {"model": model, "max_tokens": max_tokens, "system": system,
            "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": schema}},
            "messages": [dict(m) for m in history] + [{"role": "user", "content": user}]}
    if model in FALLBACK_MODELS:
        body["fallbacks"] = "default"
    return body


def body(question: str, catalogue) -> dict:
    """The search's request body. ``catalogue``: [(id, title)] – only the program's own entries. 1.36: the catalogue
    is its own cached block (the same for every question), the question comes after it."""
    lines = "\n".join(f"{i}\t{t}" for i, t in list(catalogue)[:MAX_CATALOGUE])
    return request_body(SYSTEM, [cached(f"Catalogue:\n{lines}"),
                                 {"type": "text", "text": f"Question: {str(question or '').strip()[:MAX_QUESTION]}"}],
                        SCHEMA)


def headers(key: str, fallback: bool = True) -> dict:
    h = {"x-api-key": str(key).strip(), "anthropic-version": API_VERSION, "content-type": "application/json"}
    if fallback:
        h["anthropic-beta"] = FALLBACK_BETA
    return h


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


def parse(reply: dict, known) -> tuple[str, list[str]]:
    """(answer, ids) from the API's reply – ids only from ``known``, at most MAX_IDS, no repeats."""
    data = reply_json(reply)
    known = set(known)
    ids = []
    for i in data.get("ids") or ():
        if isinstance(i, str) and i in known and i not in ids:
            ids.append(i)
    return str(data.get("answer") or "").strip()[:400], ids[:MAX_IDS]


def send(key: str, payload: dict, timeout: float = HTTP_TIMEOUT) -> dict:
    """POST ``payload`` to ENDPOINT; the reply as a dict, or AskError with its kind."""
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode("utf-8"),
                                 headers=headers(key, "fallbacks" in payload), method="POST")
    try:
        with _opener().open(req, timeout=timeout) as r:
            data = r.read(MAX_BODY + 1)
            if len(data) > MAX_BODY:
                raise AskError("net", "too large")
            reply = json.loads(data.decode("utf-8"))
        if isinstance(reply, dict):                      # 1.36: what it cost (estimate), also for a refusal
            # 1.50.5: priced as the model that answered (a server-side fallback is another model) when it is known
            served = reply.get("model")
            METER.add(served if line_of(served) else str(payload.get("model") or MODEL), reply.get("usage"))
        return reply
    except urllib.error.HTTPError as e:
        code = e.code
        try:
            err = json.loads(e.read(MAX_ERROR_BODY + 1)[:MAX_ERROR_BODY].decode("utf-8")).get("error") or {}
        except (ValueError, OSError, AttributeError):
            err = {}
        if not isinstance(err, dict):
            err = {}
        if code == 401:
            raise AskError("auth", "HTTP 401") from None
        if code == 429:
            raise AskError("rate", "HTTP 429") from None
        if code == 402 or "credit" in str(err.get("message", "")).lower():
            raise AskError("quota", f"HTTP {code}") from None
        if code == 403:                                  # 1.57.183: was "auth" – but the key itself is right
            raise AskError("denied", "HTTP 403") from None
        if code in (400, 404, 413, 422):                 # 1.50.5: not the line – the request itself was not taken
            raise AskError("request", f"HTTP {code}") from None
        if code >= 500:                                  # 500, 529 overloaded: the API's side, try again later
            raise AskError("busy", f"HTTP {code}") from None
        raise AskError("net", f"HTTP {code}") from None
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        raise AskError("net", type(e).__name__) from None
    except ValueError:
        raise AskError("bad") from None


def available(key: str) -> list[dict]:
    """1.57.183: the models this key can use that take what is sent here (pictures, a structured answer, effort
    low), newest first: [{"id", "line", "active"}]. Only the key is sent. AskError when there is no list."""
    h = headers(key, False)
    del h["content-type"]
    req = urllib.request.Request(MODELS_URL, headers=h, method="GET")
    try:
        with _opener().open(req, timeout=LIST_TIMEOUT) as r:
            raw = r.read(MAX_BODY + 1)
        if len(raw) > MAX_BODY:
            raise AskError("net", "too large")
        data = json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise AskError("auth" if e.code == 401 else "net", f"HTTP {e.code}") from None
    except (urllib.error.URLError, OSError) as e:
        raise AskError("net", type(e).__name__) from None
    except ValueError:
        raise AskError("bad") from None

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


class Models:
    """1.57.183 (as Fog Translate's ``models.Chooser``): which model a request goes to. The newest of the picked line;
    one the API refuses makes way for the next of its line, then for a cheaper line – never a dearer one; one that is
    overloaded or silent rests for REST_S while another of its line answers. Kept for this session and this key only;
    several threads ask, so the state is changed under a lock (never held during a request)."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._key = None
        self._forget()

    def _forget(self):
        self._listed, self._ask_again = [], None       # the API's list; when to ask for it again (None: now)
        self._resting, self._refused = {}, set()
        self._proven = set()                           # they have answered: a 400 is about the request, not the model
        self.used = {}                                 # line → the model that answered last

    def _load(self, key: str):
        with self._lock:
            if key != self._key:
                self._key = key
                self._forget()
            if self._listed or (self._ask_again is not None and self._clock() < self._ask_again):
                return
            self._ask_again = self._clock() + REST_S
        try:
            found = available(key)
        except AskError as e:
            if e.kind == "auth":
                with self._lock:
                    self._ask_again = None
                raise
            log.info("Claude: no list of models (%s %s)", e.kind, e)
            return
        with self._lock:
            if key == self._key:
                self._listed = found

    def candidates(self, line: str) -> list[str]:
        """Who may answer, best first."""
        with self._lock:
            now = self._clock()
            self._resting = {m: t for m, t in self._resting.items() if t > now}
            for x in LINES[LINES.index(line):]:
                own = [m["id"] for on in (True, False) for m in self._listed if m["line"] == x and m["active"] is on]
                own = [m for m in own or [MODELS[x]] if m not in self._refused]
                if own:
                    return [m for m in own if m not in self._resting] or own[:1]     # all overloaded: the best again
        return []

    def deliver(self, key: str, payload: dict, timeout: float) -> dict:
        """``send`` with the model filled in; the reply or the AskError of the last model tried."""
        line = _model[0]
        self._load(key)
        tried, odd, error = [], [], AskError("request", "no model")
        while len(tried) < MAX_TRIES:
            model = next((m for m in self.candidates(line) if m not in tried), None)
            if model is None:
                break
            tried.append(model)
            try:
                reply = send(key, for_model(payload, model), timeout)
            except AskError as e:
                error, detail = e, str(e)
                stop = e.kind == "net" and detail == "TimeoutError"
                with self._lock:
                    if e.kind == "busy" or stop:
                        self._resting[model] = self._clock() + REST_S
                    elif detail == "HTTP 404":
                        self._refused.add(model)
                    elif detail == "HTTP 400" and model not in self._proven:
                        odd.append(model)              # perhaps it takes no such request – another of its line may
                    else:
                        stop = True                    # the key, a limit, the network …: no other model helps
                log.info("Claude: %s did not answer (%s, %s)", model, e.kind, detail)
                if stop:                               # a timeout: waited long enough, the next question goes elsewhere
                    raise
                continue
            with self._lock:
                self._proven.add(model)
                self._refused.update(odd)              # the same request worked elsewhere: it was the model
                self.used[line] = model
            return reply
        raise error


CHOICE = Models()


def for_model(payload: dict, model: str) -> dict:
    """``payload`` for ``model`` – with the server-side fallback only where the model has it."""
    out = {k: v for k, v in payload.items() if k != "fallbacks"}
    out["model"] = model
    if model in FALLBACK_MODELS:
        out["fallbacks"] = "default"
    return out


def _has_picture(content) -> bool:
    return isinstance(content, (list, tuple)) and any(isinstance(b, dict) and b.get("type") == "image"
                                                      for b in content)


def request(key: str, system: str, content, schema: dict, max_tokens: int = MAX_TOKENS, images=(),
            history=()) -> dict:
    """1.27: one structured request – the answer's JSON object, or AskError. 1.35: with ``images``. 1.37: pictures
    inside ``content`` (labelled stills) get the longer timeout as well. 1.43.1: ``history`` (request_body)."""
    pictures = bool(images) or _has_picture(content) or any(_has_picture(m.get("content")) for m in history)
    return reply_json(CHOICE.deliver(key, request_body(system, content, schema, max_tokens, images, history=history),
                                     IMAGE_TIMEOUT if pictures else HTTP_TIMEOUT))


def ask(key: str, question: str, catalogue) -> tuple[str, list[str]]:
    """The search: one request; (answer, ids) or AskError."""
    catalogue = list(catalogue)
    return parse(CHOICE.deliver(key, body(question, catalogue), HTTP_TIMEOUT), [i for i, _t in catalogue])


class Asker(threading.Thread):
    """One question at a time in the background; a newer question replaces one still waiting. ``post(kind, **kw)``
    gets ("answer", answer=, ids=, question=), 1.35 ("stats", answer=, question=) or ("error", error=, question=)."""

    def __init__(self, post):
        super().__init__(daemon=True, name="askclaude")
        self._post = post
        self._jobs = queue.Queue()
        self.asked = self.answered = self.failed = 0          # for the diagnosis (counts only)
        self.last_error = ""

    def _put(self, job):
        while True:                                            # only the newest question counts
            try:
                self._jobs.get_nowait()
            except queue.Empty:
                break
        self._jobs.put(job)

    def ask(self, key: str, question: str, catalogue):
        self._put(("search", key, question, list(catalogue)))

    def ask_stats(self, key: str, question: str, data: dict):
        """1.35: a statistics question with the summed-up round values (statsclaude.summary)."""
        self._put(("stats", key, question, data))

    def stop(self):
        self._jobs.put(None)

    def run(self):
        while True:
            job = self._jobs.get()
            if job is None:
                return
            what, key, question, extra = job
            self.asked += 1
            try:
                if what == "stats":
                    from . import statsclaude
                    reply = request(key, statsclaude.SYSTEM, statsclaude.blocks(question, extra), statsclaude.SCHEMA,
                                    statsclaude.MAX_TOKENS)
                    self.answered += 1
                    self.last_error = ""
                    self._post("stats", answer=statsclaude.answer(reply), question=question)
                    continue
                answer, ids = ask(key, question, extra)
            except AskError as e:
                self.failed += 1
                self.last_error = e.kind
                self._post("error", error=e.kind, question=question)
                continue
            except Exception:                                  # never let the thread die
                self.failed += 1
                self.last_error = "bad"
                self._post("error", error="bad", question=question)
                continue
            self.answered += 1
            self.last_error = ""
            self._post("answer", answer=answer, ids=ids, question=question)

    def diag_line(self) -> str:
        """For the diagnosis: counts and the last error kind – never the key, never a question."""
        return f"gefragt {self.asked}, beantwortet {self.answered}, Fehler {self.failed}" + \
            (f" (zuletzt {self.last_error})" if self.last_error else "")
