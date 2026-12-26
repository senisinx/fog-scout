"""FSC-0016: what every AI service has in common – one request with a structured answer, who answers it, what it cost,
and the thread for the search. Until 1.57 all of it was askclaude.py; that is now the adapter for Claude.

The rules are those of docs/regeln/claude.md, whichever service it is: only on an explicit request of the user, only
the user's own key, answers used only from fixed lists. A key belongs to one service (``Key``): it travels with it from
the user's click to the request, so switching the service meanwhile cannot send it anywhere else. There is no change
from one service to another by itself. Keys, questions, pictures and answers never go into the log.

An adapter (askclaude, askopenai, askgemini) offers: ``LABEL``, ``COMPANY``, ``HOST``, ``SITE``/``SITE_HOST``/``KEY_PREFIX`` (for the
texts), ``CONSOLE_KEYS``/``CONSOLE_BILLING``, ``LINES`` (dearest first), ``MODELS`` (line → model without a list),
``DEFAULT``, ``price`` (of a model or a line), ``valid_key``, ``line_of``, ``model_name``, ``cost_usd``, ``cached_tokens``, ``request_body``, ``post``
(address, headers, bytes), ``served`` (who answered, usage), ``reply_json``, ``error_kind``, ``available``; if it has its own words for the notice
before the first request, ``NOTICE``/``ACCEPT``. The callers
keep building text and picture blocks in Claude's form; an adapter of another service translates them.
"""
from __future__ import annotations

import hashlib
import json
import logging
import queue
import threading
import time
import urllib.error
import urllib.request

from .i18n import N_, _

log = logging.getLogger("fogscout")

SERVICES = ("claude", "openai", "gemini")           # the setting's values; their adapters: _adapter
DEFAULT_SERVICE = "claude"
LIST_TIMEOUT = 10.0
MAX_TRIES = 4                        # models tried for one request
REST_S = 600.0                       # so long an overloaded model is left alone, and a missing list not asked for again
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
# 1.35 (user's release of 3.11.2026: pictures on a click, one switch per function): a picture goes only as a JPEG
# made in memory, its long side at most IMAGE_SIDE px (what the model looks at anyway – more only costs), never a file
IMAGE_SIDE = 1568
IMAGE_QUALITY = 85
MAX_IMAGE_BYTES = 3_000_000          # the encoded picture at most (the API takes 5 MB per picture)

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
ERRORS = {"auth": N_("{ki}: Der API-Key wird nicht angenommen – unter Einstellungen → Verbindungen prüfen "
                     "(„API-Key holen“ öffnet die {ki_site})."),
          "denied": N_("{ki}: Dieser API-Key darf keine Anfragen senden – in der {ki_site} prüfen "
                       "(„API-Key holen“ öffnet sie)."),
          "rate": N_("{ki}: Zu viele Anfragen – gleich noch einmal versuchen."),
          "quota": N_("{ki}: Kein Guthaben mehr auf dem API-Konto – Einstellungen → Verbindungen → "
                      "„Guthaben aufladen“."),
          "refused": N_("{ki} hat die Frage abgelehnt."),
          "bad": N_("{ki} hat unverständlich geantwortet."),
          "long": N_("{ki}: Die Antwort wurde abgeschnitten – die Frage enger stellen und noch einmal versuchen."),
          "busy": N_("{ki} ist gerade überlastet – in ein paar Minuten noch einmal versuchen."),
          "request": N_("{ki} hat die Anfrage nicht angenommen – zu gross oder vom gewählten Modell nicht "
                        "unterstützt."),
          "dearer": N_("{ki}: Kein gleich teures oder günstigeres Modell verfügbar – angehalten, damit kein teureres "
                       "benutzt wird. Unter Einstellungen → Verbindungen lässt sich ein anderes Modell wählen."),
          "told": N_("{ki}: Bitte zuerst bestätigen, wohin Fragen und Bilder gehen – unter Einstellungen → "
                     "Verbindungen „Key prüfen“ klicken."),
          "nokey": N_("Kein API-Key – unter Einstellungen → Verbindungen → {ki} eintragen."),
          "net": N_("{ki} ist nicht erreichbar – keine Internetverbindung?")}


def error_text(kind: str) -> str:
    """The translated text for an AskError kind; an unknown kind reads as "not reachable"."""
    return _(ERRORS.get(kind, ERRORS["net"]))


class AskError(Exception):
    """``kind``: auth (key wrong), rate (too many requests), quota (credit used up), net, bad (answer unusable),
    refused (the model declined); 1.50.5: long (answer cut off at max_tokens), busy (the API is overloaded or
    failed: 5xx), request (the API did not take the request: 400/404/413); 1.57.183: denied (403: the key is known
    but may not do this). FSC-0016: dearer (no model left that is not dearer than the picked one), told (the user has
    not confirmed yet where the questions go), nokey (the key was deleted meanwhile)."""

    def __init__(self, kind: str, detail: str = ""):
        super().__init__(detail or kind)
        self.kind = kind


class Key(str):
    """An API key together with the service it belongs to. "" = none, like a plain string."""
    service = DEFAULT_SERVICE

    def __new__(cls, service: str, text: str):
        self = super().__new__(cls, str(text or "").strip())
        self.service = service if service in SERVICES else DEFAULT_SERVICE
        return self


def _adapter(name: str):
    from . import askclaude, askgemini, askopenai           # here: the adapters import this module
    return {"claude": askclaude, "openai": askopenai, "gemini": askgemini}[name]


class Service:
    """One service in this session: its adapter, the picked line, what it cost and which of its models answer."""

    def __init__(self, name: str):
        self.name = name
        self.api = _adapter(name)
        self.line = self.api.DEFAULT             # the picked line (set_model); the asking threads only read it
        self.meter = Meter(self.api)
        self.choice = Models(self)
        # the user knows that questions and pictures go to this company (App: setting <name>_told). The boxes of the
        # functions were ticked for Anthropic, so Claude counts as confirmed; ``request`` sends nothing before
        self.told = name == DEFAULT_SERVICE


_SERVICES: dict = {}
_services_lock = threading.RLock()


def service(name: str = DEFAULT_SERVICE) -> Service:
    """The service of this name, made on first use; an unknown name is Claude."""
    name = name if name in SERVICES else DEFAULT_SERVICE
    with _services_lock:
        if name not in _SERVICES:
            _SERVICES[name] = Service(name)
        return _SERVICES[name]


def service_of(key) -> Service:
    return service(getattr(key, "service", DEFAULT_SERVICE))


_deleted: set = set()                # keys the user deleted this session (fingerprints)


def _print(key) -> tuple:
    return service_of(key).name, hashlib.sha256(str(key).encode("utf-8")).hexdigest()


def forget(key) -> None:
    """The user deleted this key: a request under way in a thread sends nothing more with it (list, second try)."""
    with _services_lock:
        _deleted.add(_print(key))


def keep(key) -> None:
    """The user entered this key (again)."""
    with _services_lock:
        _deleted.discard(_print(key))


def _only_kept(key) -> None:
    with _services_lock:
        if _deleted and _print(key) in _deleted:
            raise AskError("nokey", "deleted")


def valid_key(key) -> bool:
    """Whether this looks like a key of its service."""
    return service_of(key).api.valid_key(key)


def set_model(line: str, name: str = DEFAULT_SERVICE) -> str:
    """1.36: the line for every request to this service from now on (anything unknown = its default)."""
    s = service(name)
    s.line = str(line) if str(line or "") in s.api.MODELS else s.api.DEFAULT
    return current_model(name)


def current_model(name: str = DEFAULT_SERVICE) -> str:
    """The model that answered last in the picked line, else the one to begin with."""
    s = service(name)
    return s.choice.used.get(s.line) or s.api.MODELS[s.line]


class Meter:
    """1.36: what the requests of this session cost (estimate at list price) – every ``send`` adds its reply's
    usage; the App takes the new amount once a second for the month's total. Counts only, never a question."""

    def __init__(self, api):
        self._api = api
        self._lock = threading.Lock()
        self.requests = 0
        self.usd = 0.0
        self.cached_tokens = 0               # input tokens read from the cache (what caching saved)
        self.model = ""                      # 1.57.183: who answered last
        self._untaken = 0.0

    def add(self, model: str, usage) -> float:
        c = self._api.cost_usd(model, usage)
        read = self._api.cached_tokens(usage)
        with self._lock:
            self.requests += 1
            self.model = str(model or "")
            self.usd += c
            self._untaken += c
            self.cached_tokens += read
        return c

    def take(self) -> float:
        """The cost added since the last take (0.0 when nothing was asked)."""
        with self._lock:
            c, self._untaken = self._untaken, 0.0
        return c


def cached(text: str) -> dict:
    """1.36: a text block the API may keep for five minutes – the part of a request that does not change between
    questions (the search's catalogue, the statistics summary). A second question within five minutes reads it at a
    twentieth of the price; the first pays a quarter more. Too short a block is simply not cached."""
    return {"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}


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


def _error_body(e) -> dict:
    try:
        err = json.loads(e.read(MAX_ERROR_BODY + 1)[:MAX_ERROR_BODY].decode("utf-8")).get("error") or {}
    except (ValueError, OSError, AttributeError):
        err = {}
    return err if isinstance(err, dict) else {}


def send(key, payload: dict, timeout: float = HTTP_TIMEOUT) -> dict:
    """POST ``payload`` to the key's service; the reply as a dict, or AskError with its kind."""
    s = service_of(key)
    _only_kept(key)                                      # asked before every single request
    url, headers, data = s.api.post(key, payload)
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with _opener().open(req, timeout=timeout) as r:
            data = r.read(MAX_BODY + 1)
            if len(data) > MAX_BODY:
                raise AskError("net", "too large")
            reply = json.loads(data.decode("utf-8"))
        if isinstance(reply, dict):                      # 1.36: what it cost (estimate), also for a refusal
            # 1.50.5: priced as the model that answered (a server-side fallback is another model) when it is known
            served, usage = s.api.served(reply)
            s.meter.add(served if s.api.line_of(served) else str(payload.get("model") or s.api.MODELS[s.api.DEFAULT]),
                        usage)
        return reply
    except urllib.error.HTTPError as e:
        err = _error_body(e)
        code = 404 if err.get("code") == "model_not_found" else e.code       # OpenAI: also with 400 and 403
        raise AskError(s.api.error_kind(code, err), f"HTTP {code}") from None
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        raise AskError("net", type(e).__name__) from None
    except ValueError:
        raise AskError("bad") from None


def fetch_list(url: str, headers: dict):
    """GET one of a service's own lists of models (the adapters' ``available``): its JSON, or AskError."""
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with _opener().open(req, timeout=LIST_TIMEOUT) as r:
            raw = r.read(MAX_BODY + 1)
        if len(raw) > MAX_BODY:
            raise AskError("net", "too large")
        return json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise AskError("auth" if e.code == 401 else "net", f"HTTP {e.code}") from None
    except (urllib.error.URLError, OSError) as e:
        raise AskError("net", type(e).__name__) from None
    except ValueError:
        raise AskError("bad") from None


class Models:
    """1.57.183 (as Fog Translate's ``models.Chooser``): which model a request goes to. The newest of the picked line;
    one the API refuses makes way for the next of its line, then for a cheaper line – never a dearer one (FSC-0016: nor an
    older model of the line that costs more than the line does today; none left: AskError "dearer"); one that is
    overloaded or silent rests for REST_S while another of its line answers. Kept for this session and this key only;
    several threads ask, so the state is changed under a lock (never held during a request)."""

    def __init__(self, service, clock=time.monotonic):
        self._service, self._api = service, service.api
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
        _only_kept(key)
        try:
            found = self._api.available(key)
        except AskError as e:
            if e.kind == "auth":
                with self._lock:
                    self._ask_again = None
                raise
            log.info("%s: no list of models (%s %s)", self._api.LABEL, e.kind, e)
            return
        with self._lock:
            if key == self._key:
                self._listed = found

    def candidates(self, line: str) -> list[str]:
        """Who may answer, best first."""
        with self._lock:
            now = self._clock()
            limit = self._api.price(line)[:2]
            self._resting = {m: t for m, t in self._resting.items() if t > now}
            for x in self._api.LINES[self._api.LINES.index(line):]:
                own = [m["id"] for on in (True, False) for m in self._listed if m["line"] == x and m["active"] is on
                       and all(p <= most for p, most in zip(self._api.price(m["id"]), limit))]
                own = [m for m in own or [self._api.MODELS[x]] if m not in self._refused]
                if own:
                    return [m for m in own if m not in self._resting] or own[:1]     # all overloaded: the best again
        return []

    def deliver(self, key: str, make, timeout: float) -> dict:
        """``send`` what ``make(model)`` builds; the reply or the AskError of the last model tried."""
        line = self._service.line
        self._load(key)
        tried, odd, error = [], [], AskError("dearer", "no model")
        while len(tried) < MAX_TRIES:
            model = next((m for m in self.candidates(line) if m not in tried), None)
            if model is None:
                break
            tried.append(model)
            try:
                reply = send(key, make(model), timeout)
            except AskError as e:
                error, detail = e, str(e)
                stop = e.kind == "net" and detail == "TimeoutError"
                with self._lock:
                    if e.kind == "busy" or stop:
                        self._resting[model] = self._clock() + REST_S
                    elif detail == "HTTP 404":
                        self._refused.add(model)
                    elif detail == "HTTP 400" and model not in self._proven and e.kind not in ("auth", "denied"):
                        odd.append(model)              # perhaps it takes no such request – another of its line may
                    else:
                        stop = True                    # the key, a limit, the network …: no other model helps
                log.info("%s: %s did not answer (%s, %s)", self._api.LABEL, model, e.kind, detail)
                if stop:                               # a timeout: waited long enough, the next question goes elsewhere
                    raise
                continue
            with self._lock:
                self._proven.add(model)
                self._refused.update(odd)              # the same request worked elsewhere: it was the model
                self.used[line] = model
            return reply
        if str(error) == "HTTP 404":                       # every one that is not dearer is gone: stop and say so
            raise AskError("dearer", "no model left")
        raise error


def _has_picture(content) -> bool:
    return isinstance(content, (list, tuple)) and any(isinstance(b, dict) and b.get("type") == "image"
                                                      for b in content)


def request(key: str, system: str, content, schema: dict, max_tokens: int = MAX_TOKENS, images=(),
            history=()) -> dict:
    """1.27: one structured request – the answer's JSON object, or AskError. 1.35: with ``images``. 1.37: pictures
    inside ``content`` (labelled stills) get the longer timeout as well. 1.43.1: ``history`` = the earlier turns of one
    talk (user/assistant messages, only in memory)."""
    s = service_of(key)
    if not s.api.valid_key(key):                         # never a key to a service it does not belong to
        raise AskError("auth", "no key of this service")
    if not s.told:                                       # here, not in the windows: no caller can forget it
        raise AskError("told")
    pictures = bool(images) or _has_picture(content) or any(_has_picture(m.get("content")) for m in history)
    return s.api.reply_json(s.choice.deliver(
        key, lambda model: s.api.request_body(system, content, schema, max_tokens, images, model, history),
        IMAGE_TIMEOUT if pictures else HTTP_TIMEOUT))


def question_blocks(question: str, catalogue) -> list[dict]:
    """The search's text. ``catalogue``: [(id, title)] – only the program's own entries. 1.36: the catalogue is its own
    cached block (the same for every question), the question comes after it."""
    lines = "\n".join(f"{i}\t{t}" for i, t in list(catalogue)[:MAX_CATALOGUE])
    return [cached(f"Catalogue:\n{lines}"),
            {"type": "text", "text": f"Question: {str(question or '').strip()[:MAX_QUESTION]}"}]


def parse(data: dict, known) -> tuple[str, list[str]]:
    """(answer, ids) from the search's answer – ids only from ``known``, at most MAX_IDS, no repeats."""
    known = set(known)
    ids = []
    for i in data.get("ids") or ():
        if isinstance(i, str) and i in known and i not in ids:
            ids.append(i)
    return str(data.get("answer") or "").strip()[:400], ids[:MAX_IDS]


def ask(key: str, question: str, catalogue) -> tuple[str, list[str]]:
    """The search: one request; (answer, ids) or AskError."""
    catalogue = list(catalogue)
    return parse(request(key, SYSTEM, question_blocks(question, catalogue), SCHEMA), [i for i, _t in catalogue])


class Asker(threading.Thread):
    """One question at a time in the background; a newer question replaces one still waiting. ``post(kind, **kw)``
    gets ("answer", answer=, ids=, question=), 1.35 ("stats", answer=, question=) or ("error", error=, question=)."""

    def __init__(self, post):
        super().__init__(daemon=True, name="askai")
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
