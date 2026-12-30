"""FSC-0016: what every AI service has in common – one request with a structured answer, who answers it, what it cost,
and the thread for the search. Until 1.57 all of it was askclaude.py; that is now the adapter for Claude.

The rules are those of docs/regeln/claude.md, whichever service it is: only on an explicit request of the user, only
the user's own key, answers used only from fixed lists. A key belongs to one service (``Key``): it travels with it from
the user's click to the request, so switching the service meanwhile cannot send it anywhere else. There is no change
from one service to another by itself. Keys, questions, pictures and answers never go into the log.

An adapter (askclaude, askopenai, askgemini) offers: ``LABEL``, ``COMPANY``, ``HOST``, ``SITE``/``SITE_HOST``/``KEY_PREFIX`` (for the
texts), ``CONSOLE_KEYS``/``CONSOLE_BILLING``, ``LINES`` (dearest first), ``MODELS`` (line → model without a list),
``PICKS`` (the lines the user can pick), ``DEFAULT``, ``PRICES`` (by exact model), ``price`` (of a model or a line; None =
not known), ``valid_key``, ``line_of``, ``version_of``, ``model_name``, ``cost_usd``, ``cached_tokens``, ``request_body``, ``post``
(address, headers, bytes), ``served`` (who answered, usage), ``reply_json``, ``error_kind``, ``available``; if it has its own words for the notice
before the first request, ``NOTICE``/``ACCEPT``. The callers
keep building text and picture blocks in Claude's form; an adapter of another service translates them.
"""
from __future__ import annotations

import contextlib
import hashlib
import http.client
import json
import logging
import queue
import re
import threading
import time
import weakref
import urllib.error
import urllib.request

from .i18n import N_, _

log = logging.getLogger("fogscout")

SERVICES = ("claude", "openai", "gemini")           # the setting's values; their adapters: _adapter
DEFAULT_SERVICE = "claude"
LIST_TIMEOUT = 10.0
LIST_WAIT = 30.0                     # so long a second question waits for the list the first one fetches (its limit: 25 s)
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
          "models": N_("{ki}: Diesem API-Key fehlt das Recht, die Liste der Modelle zu lesen („api.model.read“) – in der "
                       "{ki_site} erlauben („API-Key holen“ öffnet sie)."),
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
          "tries": N_("{ki}: Mehrere Modelle sind nicht mehr verfügbar – noch einmal versuchen, dann wird das nächste "
                      "gefragt."),
          "store": N_("Google hat „nicht speichern“ nicht angenommen – angehalten, damit dort nichts gespeichert "
                      "wird. Speichern lässt Fog Scout nie zu."),
          "restart": N_("{ki}: Die Einstellungen wurden ersetzt – bitte zuerst Fog Scout neu starten."),
          "changed": N_("KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – nichts davon benutzt. Bitte noch "
                        "einmal fragen."),
          "closed": N_("Abgebrochen."),
          "covered": N_("Das Bild hat sich inzwischen geändert – bitte neu vorschlagen."),
          "nokey": N_("Kein API-Key – unter Einstellungen → Verbindungen → {ki} eintragen."),
          "net": N_("{ki} ist nicht erreichbar – keine Internetverbindung?")}


def error_text(kind: str) -> str:
    """The translated text for an AskError kind; an unknown kind reads as "not reachable"."""
    return _(ERRORS.get(kind, ERRORS["net"]))


class AskError(Exception):
    """``kind``: auth (key wrong), rate (too many requests), quota (credit used up), net, bad (answer unusable),
    refused (the model declined); 1.50.5: long (answer cut off at max_tokens), busy (the API is overloaded or
    failed: 5xx), request (the API did not take the request: 400/404/413); 1.57.183: denied (403: the key is known
    but may not do this); FSC-0029: models (it may not read the list of models).
    FSC-0016: dearer (no model left that is not dearer than the picked one), told (the user has
    not confirmed yet where the questions go), nokey (the key was deleted meanwhile). FSC-0022: tries (MAX_TRIES models
    are gone, others are left for the next question), store (Google does not take "do not store"), restart (``block``),
    changed (``Permit``: not what the user allowed when asking). FSC-0040: covered, closed (``Permit.withdraw``);
    gone = this model is not there – only between the adapters and ``Models.deliver``. ``code``: the HTTP status or 0."""

    def __init__(self, kind: str, detail: str = "", code: int = 0):
        super().__init__(detail or kind)
        self.kind, self.code = kind, code


# none of these gets better with another model, and none of them lets a question follow a refused list of models
FINAL = ("auth", "denied", "models", "quota", "rate", "told", "nokey", "store", "restart", "changed", "covered",
         "closed")


class Key(str):
    """An API key together with the service it belongs to. "" = none, like a plain string."""
    service = DEFAULT_SERVICE
    permit = None                    # what the question it is used for was allowed (Permit)

    def __new__(cls, service: str, text: str):
        self = super().__new__(cls, str(text or "").strip())
        self.service = service if service in SERVICES else DEFAULT_SERVICE
        return self


MAX_KEY = 512                        # characters; longer than any known key


def _is_form(name: str, text: str) -> bool:
    return any(form.fullmatch(text) for form in _adapter(name).KEY_FORMS)


def one_key(name: str, key) -> bool:
    """FSC-0022 (1, 29): the text as a whole has one of the forms of this service's keys (``KEY_FORMS``: beginning,
    alphabet, length) – so no line of a configuration ("NAME=sk-…"), no blanks, no other text. The beginning of a key
    somewhere inside is no reason to refuse; only a text that is, cut in two, a whole key of this service and a whole key
    of any service is two keys glued together. Both can only be meant where the rest has a full form too: then it is
    refused."""
    k = str(key or "").strip()
    if len(k) > MAX_KEY or not _is_form(name, k):
        return False
    return not any(_is_form(name, k[:i]) and any(_is_form(other, k[i:]) for other in SERVICES)
                   for i in (hit.start() for hit in _KEY_BEGINS.finditer(k, 1)))


_KEY_BEGINS = re.compile(r"sk-|AIza|AQ\.")            # what every form of every service begins with


def _adapter(name: str):
    from . import askclaude, askgemini, askopenai           # here: the adapters import this module
    return {"claude": askclaude, "openai": askopenai, "gemini": askgemini}[name]


class Service:
    """One service in this session: its adapter, the picked line, what it cost and which of its models answer."""

    def __init__(self, name: str):
        self.name = name
        self.api = _adapter(name)
        # the user's pick (set_model); the asking threads only read it. FSC-0022: ``exact`` = one model of the line the
        # user picked by its name because its price is not known ("" = the newest known one of the line)
        self.line, self.exact = self.api.DEFAULT, ""
        self.meter = Meter(self.api)
        self.choice = Models(self)
        # the user knows that questions and pictures go to this company (App: setting <name>_told). The boxes of the
        # functions were ticked for Anthropic, so Claude counts as confirmed; ``request`` sends nothing before
        self.told = name == DEFAULT_SERVICE

    @property
    def pick(self) -> str:
        """The line or the one model the user picked."""
        return self.exact or self.line

    def unknown_price(self) -> bool:
        return self.api.price(self.pick) is None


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


_forgotten: dict = {}                # service -> how often one of its keys was deleted or replaced
_deleted: set = set()                # keys the user deleted or replaced this session (fingerprints)
_askers = weakref.WeakSet()          # the threads with a question waiting
_blocked = False


def block() -> None:
    """FSC-0022 (F05): the settings were replaced (import, reset) and count only after a restart. Until then the cards
    still show the old service while the settings name the new one – so nothing is sent at all."""
    global _blocked
    _blocked = True
    for name in SERVICES:
        service(name).choice.drop()          # FSC-0028 (Codex 20): learnt with a key that is not the settings' any more
    recheck()


def blocked() -> bool:
    """Whether the settings were replaced and only a restart helps (``block``)."""
    return _blocked


def _print(key) -> tuple:
    return service_of(key).name, hashlib.sha256(str(key).encode("utf-8")).hexdigest()


def forget(key) -> None:
    """The user deleted or replaced this key: nothing more begins with it – no list, no second try, no request that is
    being made ready, no question still waiting – and nothing keeps it."""
    with _services_lock:
        _deleted.add(_print(key))
        _forgotten[service_of(key).name] = _forgotten.get(service_of(key).name, 0) + 1
    service_of(key).choice.drop(key)
    recheck()
    for a in list(_askers):
        a.drop(key)


def keep(key) -> None:
    """The user entered this key (again)."""
    with _services_lock:
        _deleted.discard(_print(key))


def _only_kept(key) -> None:
    _allowed(_print(key), getattr(key, "permit", None))


def _allowed(who: tuple, permit) -> None:
    """AskError when nothing goes out any more with this key (``_print``) or for the question of this permit."""
    with _services_lock:
        if _blocked:
            raise AskError("restart")
        if who in _deleted:
            raise AskError("nokey", "deleted")
    if permit is not None and not permit.holds():
        raise AskError("changed")
    if getattr(permit, "withdrawn", ""):
        raise AskError(permit.withdrawn)


def mark(key) -> tuple:
    """Names a key without holding it: its service, its fingerprint and how often a key of that service was deleted."""
    if not key:
        return ()
    with _services_lock:
        return _print(key) + (_forgotten.get(service_of(key).name, 0),)


_permits = weakref.WeakSet()         # every Permit still in use
_ending = False                      # FSC-0069: the program was told to end, and that is not handled yet (end_questions)


def recheck() -> None:
    """The App calls this at every change of service, key or permission: a permit it touches is over from then on, even
    when all is as before the next time somebody asks (FSC-0022, 3)."""
    with _services_lock:
        known = list(_permits)
    for p in known:
        p.holds()


def end_questions() -> None:
    """The program ends (FSC-0040): no question goes out any more, and none waits. Said so, should it stay open after all.
    Any thread. FSC-0069: nor one that is asked from now on, by a click that was made before – until ``questions_again``."""
    global _ending
    with _services_lock:
        _ending = True
        known = list(_permits)
    for p in known:
        p.withdraw("closed")
    for a in list(_askers):
        a.end()


def questions_again() -> None:
    """The end is being handled, and every older click was: what is asked from now on is asked because the program stayed open."""
    global _ending
    with _services_lock:
        _ending = False


class Permit:
    """FSC-0022 (F04): what one question was allowed when the user asked it – this service, this key and, with
    ``pictures``, that pictures may go. It holds as long as nothing of that changes: asked before each request is sent
    (``_only_kept``) and again before its answer is used. Once it did not hold it never holds again (``recheck`` asks at
    each change, so also after there and back). ``key_of`` and ``pictures`` are the App's own functions, never ones of a
    window (the asking thread would keep it alive). ``withdrawn`` (FSC-0040): what did not go out yet does not go any more,
    while the answer to what is out already still counts."""
    withdrawn = ""

    def __init__(self, key_of, pictures=None):
        self._key_of, self.pictures = key_of, pictures
        self._over = False
        self.mark = mark(key_of())
        with _services_lock:
            _permits.add(self)
            if _ending:
                self.withdrawn = "closed"

    def key(self):
        """The key to ask with, bound to this permit ("" = not allowed). Not kept here."""
        key = self._key_of() if self.holds() else ""
        if not key or mark(key) != self.mark:
            return ""
        key = Key(service_of(key).name, key)
        key.permit = self
        return key

    def check(self) -> None:
        """AskError when the question is over – asked between the pictures that are made for it (FSC-0040)."""
        _allowed(self.mark[:2], self)

    def need(self) -> Key:
        """``key`` for the thread that asks, taken only right before the request: nothing holds it while the pictures are
        made. AskError when the question is over."""
        self.check()
        key = self.key()
        if not key:                                      # changed at this very moment
            raise AskError("changed")
        return key

    def withdraw(self, why: str) -> None:
        """The window: "covered" – the pictures of the question show or hide something else than the user does now; "closed" –
        nobody waits for its answer any more. For good; the first reason stays."""
        self.withdrawn = self.withdrawn or why

    def holds(self) -> bool:
        if not self._over and (_blocked or not self.mark or mark(self._key_of()) != self.mark
                               or not (self.pictures is None or self.pictures())):
            self._over = True
        return not self._over


class Shown:
    """FSC-0028 (8): an answer a window shows, as one thing – the state it was given for, the permit it was asked with (None:
    a template, nobody was asked), what the status says with it and what can be done with it (``result`` and the steps shown,
    ``lines``). Taken is only what is shown; it is replaced or dropped whole. ``fits(state)``: it still speaks of that state.
    ``note(state)``: what has to be said with it as things are."""

    def __init__(self, base, permit, said="", fits=None, result=None, lines=(), ops=(), mode="copy", note=None):
        self.base, self.permit, self.said, self.fits = base, permit, said, fits or (lambda now: now == base)
        self.result, self.lines, self.ops, self.mode = result, list(lines), list(ops), mode
        self.note = note or (lambda _now: "")
        self.on = True                       # shown now
        self.spot = None                     # only at this place: (recording, second) – the editor's _names_follow

    def over(self) -> bool:
        return self.permit is not None and not self.permit.holds()

    def follow(self, now, label, words: str) -> bool:
        """True: it is to be hidden or shown again (``on``). ``label`` says ``words`` instead of it, or its own again –
        unless something else was said there since (``owner``)."""
        changed, self.on = self.fits(now) != self.on, self.fits(now)
        if label.owner is self and (changed or self.on):
            label.setText(self.words(now) if self.on else words, self)
        return changed

    def words(self, now) -> str:
        return "\n".join(text for text in (self.said, self.note(now)) if text)


def valid_key(key) -> bool:
    """Whether this looks like a key of its service."""
    return service_of(key).api.valid_key(key)


def set_model(line: str, name: str = DEFAULT_SERVICE) -> str:
    """1.36: the line for every request to this service from now on, or one model of it by its exact name (anything
    else = the default; FSC-0022: a line that only steps in for another too)."""
    s = service(name)
    text = str(line or "")
    own = text if text in s.api.PICKS else s.api.line_of(text)
    s.line, s.exact = (own, "" if own == text else text) if own in s.api.PICKS else (s.api.DEFAULT, "")
    return current_model(name)


def lines_only(data: dict) -> None:
    """FSC-0022 (9): settings from a file – one model by its name whose price is not known becomes its line there; it is
    only used when the user picks it here."""
    for name in SERVICES:
        api, model = _adapter(name), data.get(name + "_model")
        if model not in api.LINES and api.line_of(model) and api.price(model) is None:
            data[name + "_model"] = api.line_of(model)


def current_model(name: str = DEFAULT_SERVICE) -> str:
    """The model that answered last for the user's pick, else the one to begin with."""
    s = service(name)
    return s.choice.used.get(s.pick) or s.exact or s.api.MODELS[s.line]


class Meter:
    """1.36: what the requests of this session cost (estimate at list price) – every ``send`` adds its reply's
    usage; the App takes the new amount once a second for the month's total. Counts only, never a question."""

    def __init__(self, api):
        self._api = api
        self._lock = threading.Lock()
        self.requests = 0
        self.unpriced = 0                    # FSC-0022: of these, the ones whose model has no known price
        self.usd = 0.0
        self.cached_tokens = 0               # input tokens read from the cache (what caching saved)
        self.model = ""                      # 1.57.183: who answered last
        self._untaken = 0.0
        self._untaken_unpriced = 0

    def add(self, model: str, usage) -> float:
        # FSC-0028 (11): only the exact name has a price – cost_usd also takes the name of a line
        c = self._api.cost_usd(model, usage) if model in self._api.PRICES else None
        read = self._api.cached_tokens(usage)
        with self._lock:
            if c is None:
                self.unpriced += 1
                self._untaken_unpriced += 1
                c = 0.0
            self.requests += 1
            self.model = str(model or "")[:80]
            self.usd += c
            self._untaken += c
            self.cached_tokens += read
        return c

    def take(self) -> float:
        """The cost added since the last take (0.0 when nothing was asked)."""
        with self._lock:
            c, self._untaken = self._untaken, 0.0
        return c

    def take_unpriced(self) -> int:
        """How many requests to a model without a known price were answered since the last take."""
        with self._lock:
            n, self._untaken_unpriced = self._untaken_unpriced, 0
        return n


def amount(v):
    """A stored counter (costs, requests) – 0 for anything that is none: another type, NaN, infinite, negative or absurdly
    large (FSC-0022, 25)."""
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v < 1e9 else 0


def book(*settings: dict) -> bool:
    """What the requests cost since the last time, into this month's total (the settings of this PC). True = there was
    something. FSC-0036: also called right before the settings are saved for the last time or replaced – what was answered
    since the last tick was missing in the total. More than one: into each, when it is not known yet which will stay."""
    month, asked = time.strftime("%Y-%m"), False
    for name in SERVICES:                        # also one switched away from while its answer was on the way
        meter = service(name).meter
        for key, new in ((name + "_spent", meter.take()), (name + "_unpriced", meter.take_unpriced())):
            if new <= 0:
                continue
            asked = True
            for data in settings:
                kept = data.get(key)
                kept = {k: amount(v) for k, v in (kept if isinstance(kept, dict) else {}).items()
                        if isinstance(k, str) and amount(v)}
                kept[month] = kept.get(month, 0) + new
                data[key] = dict(sorted(kept.items())[-12:])                       # the last twelve months
    return asked


def cached(text: str) -> dict:
    """1.36: a text block the API may keep for five minutes – the part of a request that does not change between
    questions (the search's catalogue, the statistics summary). A second question within five minutes reads it at a
    twentieth of the price; the first pays a quarter more. Too short a block is simply not cached."""
    return {"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}


def _opener():
    global OPENER
    if OPENER is None:
        from .net import strict_opener             # FSC-0022: no redirect at all, a limit for the whole request
        OPENER = strict_opener()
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


def _refusal(api, e) -> AskError:
    """What an HTTP error says; it is read and closed here (FSC-0029, 19). The body of a redirect is not the service's
    answer and not looked at (N3). Another model may only be asked when it is known what was refused: an answer that is not
    whole (15c; the announced length counts), too large or no JSON object is unusable ("bad") and ends the question, unless
    the code alone says enough. One that takes too long is a timeout."""
    code = e.code
    try:
        if 300 <= code < 400:
            return AskError("net", f"HTTP {code}", code)
        raw = e.read(MAX_ERROR_BODY + 1)
        said = _json(raw) if len(raw) <= MAX_ERROR_BODY and not _missing(e) else None
    except TimeoutError:
        return AskError("net", "TimeoutError", code)
    except (OSError, http.client.HTTPException, ValueError, RecursionError):
        said = None
    finally:
        with contextlib.suppress(Exception):             # what it said counts, however the line ends (17)
            e.close()
    err = said.get("error") if isinstance(said, dict) else None
    kind = api.error_kind(code, err if isinstance(err, dict) else {})
    if not isinstance(said, dict) and (kind in ("gone", "net") or code == 400):
        kind = "bad"
    return AskError(kind, f"HTTP {code}", code)


def _json(raw: bytes):
    """What a service answered. NaN and Infinity are no JSON, though Python reads them (FSC-0029, round 3: 15)."""
    def unknown(word):
        raise ValueError(word)
    return json.loads(raw.decode("utf-8"), parse_constant=unknown)


def _missing(answer, end: bool = True) -> bool:
    """Whether less came than the answer announced: http.client says nothing when it is read in parts – nor (``end``) when
    one that came in chunks breaks off right before its last line (net._Answer.cut, FSC-0040)."""
    return bool(getattr(answer, "length", None)) or end and bool(getattr(answer, "cut", False))


def _net_error(e, code: int = 0) -> AskError:
    """No answer; a timeout while connecting comes wrapped in a URLError (F20). ``code``: there was one, and it broke off
    while it was read – then the service was reached."""
    why = getattr(e, "reason", None)
    if isinstance(e, TimeoutError) or isinstance(why, TimeoutError):
        return AskError("net", "TimeoutError", code)
    return AskError("bad" if code else "net", type(e).__name__, code)


def _open(key, req, timeout):
    """Asked whether the key is still there and the question still allowed: now that the request is ready, and before
    every write on the line (net._Timed)."""
    req.wanted = lambda: _only_kept(key)
    req.wanted()
    return _opener().open(req, timeout=timeout)


def _fetch(key, req, timeout) -> bytes:
    """The body of the answer to one request, or AskError. That is raised only after the ``except``, and no name here keeps
    it: else it would hold the answer of the service and the request with the key until the next garbage collection (19)."""
    code = 0
    try:
        with _open(key, req, timeout) as r:
            code = getattr(r, "status", 200)
            data = r.read(MAX_BODY + 1)
            # an answer to a question that is all there but for its last line is used: it was paid for
            missing = _missing(r, end=req.get_method() == "GET")
        if len(data) > MAX_BODY:
            fault = AskError("net", "too large", code)
        elif missing:
            fault = AskError("bad", "IncompleteRead", code)
        elif code != 200:                                # a part of it (206), say: not the answer to what was asked
            fault = AskError("bad", f"HTTP {code}", code)
        else:
            return data
    except urllib.error.HTTPError as e:
        fault = _refusal(service_of(key).api, e)
    except (OSError, http.client.HTTPException) as e:
        fault = _net_error(e, code or (200 if getattr(e, "came", False) else 0))     # broken off in its head: one too
    try:
        raise fault
    finally:
        del fault


def _answered_by(api, asked: str, served) -> str:
    """Whose price an answer has (1.50.5: a server-side fallback is another model). FSC-0028 (11, owner): the one it names –
    also when its price is not known. An answer that names none (or no text, FSC-0022, 25) is one of the model that was
    asked, and so is its own name with the day or the number of the build behind it."""
    if not isinstance(served, str) or not served:
        return asked
    same = (served not in api.PRICES and re.fullmatch(re.escape(asked) + r"-\d[\d-]*", served, re.ASCII)
            and api.line_of(served) and api.version_of(served) == api.version_of(asked))
    return asked if same else served


def send(key, payload: dict, timeout: float = HTTP_TIMEOUT) -> dict:
    """POST ``payload`` to the key's service; the reply as a dict, or AskError with its kind."""
    s = service_of(key)
    _only_kept(key)                                      # asked before every single request
    url, headers, data = s.api.post(key, payload)
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    data = _fetch(key, req, timeout)
    try:
        reply = json.loads(data.decode("utf-8"))
        if isinstance(reply, dict):                      # 1.36: what it cost (estimate), also for a refusal
            served, usage = s.api.served(reply)
            s.meter.add(_answered_by(s.api, str(payload.get("model") or s.api.MODELS[s.api.DEFAULT]), served), usage)
        return reply
    except (ValueError, RecursionError):
        raise AskError("bad") from None


def fetch_list(key, url: str, headers: dict, field: str) -> list:
    """GET one of a service's own lists of models (the adapters' ``available``): the list in ``field`` of its JSON, or
    AskError – with the same kinds as a request. An empty list is one; an answer without a list is unusable (FSC-0029)."""
    req = urllib.request.Request(url, headers=headers, method="GET")
    raw = _fetch(key, req, LIST_TIMEOUT)
    try:
        rows = _json(raw).get(field)
    except (ValueError, AttributeError, RecursionError):
        rows = None
    if not isinstance(rows, list):
        raise AskError("bad", "no list", 200)
    return rows


class _Fetching:
    """FSC-0029 (15): a list of models on its way – a second question waits for it. ``error``: (kind, words, code) when it
    ended in one that is the second question's too."""

    def __init__(self):
        self.done, self.error = threading.Event(), None


class Models:
    """1.57.183 (as Fog Translate's ``models.Chooser``): which model a request goes to. The newest of the picked line;
    one the API refuses makes way for the next of its line, then for a cheaper line; one that is overloaded or silent
    rests for REST_S while another of its line answers. FSC-0022 (owner, 26.12.2026: "Nur mit bekanntem Preis"): by itself
    only a model whose exact name is in the adapter's ``PRICES`` and that costs no more than what the user picked – input,
    output and cache; none left: AskError "dearer". A newer one without a known price is only shown (``newer``). Kept for
    this session and this key only (its fingerprint, not the key); several threads ask, so the state is changed under a
    lock (never held during a request)."""

    _fetching = None

    def __init__(self, service, clock=time.monotonic):
        self._service, self._api = service, service.api
        self._clock = clock
        self._lock = threading.Lock()
        self._key, self._times = None, 0
        self._forget()

    def _forget(self):
        self._times += 1                               # FSC-0028 (Codex 06): what began before learns nothing any more
        self._listed, self._ask_again = [], None       # the API's list; when to ask for it again (None: now)
        if self._fetching is not None:
            self._fetching.done.set()                  # who waits for it looks again now, at its own key first
        self._fetching = None                          # the _Fetching of this turn, while one is asking for it
        self._resting, self._refused = {}, set()
        self._proven = set()                           # they have answered: a 400 is about the request, not the model
        self.used = {}                                 # the user's pick → the model that answered last

    def drop(self, key=None):
        """The key is gone (None: whichever it is): what was learnt with it too."""
        with self._lock:
            if key is None or self._key == _print(key):
                self._key = None
                self._forget()

    def _load(self, key: str) -> int:
        """Asks for the list of models when it is time. The number of this key's turn: what is learnt later is only
        written down while it is still the same (``_times``, under the lock). FSC-0029 (15): while one question asks, the
        others wait and take the same result; a question that is only broken off leaves the asking to the next one."""
        mark = _print(key)
        while True:
            with self._lock:
                _only_kept(key)                        # a deleted one begins no turn: it would end the new key's
                if mark != self._key:
                    self._key = mark
                    self._forget()
                turn, other = self._times, self._fetching
                if other is None:
                    if self._listed or (self._ask_again is not None and self._clock() < self._ask_again):
                        return turn
                    mine = self._fetching = _Fetching()
                    break
            came = other.done.wait(LIST_WAIT)
            _only_kept(key)                            # before anything of the other question is taken
            if not came:
                raise AskError("net", "TimeoutError")
            if other.error:
                raise AskError(*other.error)
        try:
            return self._fetch_list(key, turn, mine)
        finally:
            with self._lock:
                if self._fetching is mine:
                    self._fetching = None
            mine.done.set()

    def _fetch_list(self, key, turn: int, mine: _Fetching) -> int:
        """``_load`` for the one question that asks."""
        try:
            found = self._api.available(key)
        except AskError as e:
            _only_kept(key)                            # FSC-0040: over meanwhile – what the list said is no business of it
            # FSC-0022 (13): only without a connection (no HTTP code) or while the service is overloaded the question goes
            # out without a list; after any other answer it does not – and the next question asks for the list again
            if e.kind != "busy" and (e.kind != "net" or e.code):
                known = e.kind in FINAL or e.kind in ("bad", "request") or str(e) == "TimeoutError"
                if e.kind not in ("changed", "nokey", "covered", "closed"):      # those are about this one question
                    mine.error = e.kind if known else "bad", str(e), e.code
                if known:
                    raise
                raise AskError("bad", str(e), e.code) from None
            log.info("%s: no list of models (%s %s)", self._api.LABEL, e.kind, e)
            with self._lock:
                if turn == self._times:
                    self._ask_again = self._clock() + REST_S
            return turn
        with self._lock:
            if turn == self._times:
                self._listed, self._ask_again = found, self._clock() + REST_S
        _only_kept(key)                                # FSC-0040: before a model is picked and the request made ready
        return turn

    def candidates(self, pick: str) -> list[str]:
        """Who may answer, best first. ``pick``: a line, or the one model the user picked – that one is asked whatever
        it costs, and only if its price is known can another be known not to cost more."""
        api = self._api
        exact = "" if pick in api.LINES else pick
        with self._lock:
            now = self._clock()
            limit = api.price(pick)
            self._resting = {m: t for m, t in self._resting.items() if t > now}

            def fits(model) -> bool:
                price = api.price(model)
                return bool(limit and price) and all(p <= most for p, most in zip(price, limit))
            first = api.LINES.index(api.line_of(exact) if exact else pick)
            for x in api.LINES[first:]:
                own = [m["id"] for on in (True, False) for m in self._listed if m["line"] == x and m["active"] is on
                       and fits(m["id"])] or [m for m in (api.MODELS[x],) if fits(m)]
                if exact and x == api.LINES[first]:
                    own = [exact] + [m for m in own if m != exact]
                own = [m for m in own if m not in self._refused]
                if own:
                    return [m for m in own if m not in self._resting] or own[:1]     # all overloaded: the best again
        return []

    def newer(self) -> str:
        """The newest finished model of the picked line whose price is not known, if it is newer than the one used by
        itself ("" = none, or no list yet) – for the card in the settings. FSC-0028 (12): also newer than the one model the
        user picked, and none that was refused."""
        api, line, exact = self._api, self._service.line, self._service.exact
        with self._lock:
            rows = [m["id"] for m in self._listed if m["line"] == line and m["active"] and m["id"] not in self._refused]
        known = max([api.version_of(m) for m in rows if api.price(m)]
                    + [api.version_of(m) for m in (api.MODELS[line], exact) if m])
        new = [m for m in rows if api.price(m) is None and api.version_of(m) > known]
        return max(new, key=lambda m: (api.version_of(m), -len(m)), default="")

    def deliver(self, key: str, make, timeout: float) -> dict:
        """``send`` what ``make(model)`` builds; the reply or the AskError of the last model tried."""
        pick = self._service.pick
        turn = self._load(key)
        tried, odd, error = [], [], None
        while len(tried) < MAX_TRIES:
            model = next((m for m in self.candidates(pick) if m not in tried), None)
            if model is None:
                break
            tried.append(model)
            try:
                reply = send(key, make(model), timeout)
            except AskError as e:
                stop = e.kind == "net" and str(e) == "TimeoutError"
                with self._lock:
                    mine = turn == self._times
                    if not mine:
                        pass
                    elif e.kind == "busy" or stop:
                        self._resting[model] = self._clock() + REST_S
                    elif e.kind == "gone":
                        self._refused.add(model)
                    elif e.kind == "request" and e.code == 400 and model not in self._proven:
                        odd.append(model)              # perhaps it takes no such request – another of its line may
                    else:
                        stop = True                    # FINAL, the network …: no other model helps
                if not mine:                           # the key was erased or replaced meanwhile: no other model is asked
                    _only_kept(key)
                    raise AskError("changed") from None
                if e.kind != "gone":                   # one that is only overloaded is not a missing one
                    error = e.kind, str(e), e.code     # not itself: it holds this frame and with it the key (19)
                log.info("%s: %s did not answer (%s, %s)", self._api.LABEL, self._api.model_name(model), e.kind, e)
                if stop:                               # a timeout: waited long enough, the next question goes elsewhere
                    raise
                continue
            with self._lock:
                if turn == self._times:
                    self._proven.add(model)
                    self._refused.update(odd)          # the same request worked elsewhere: it was the model
                    self.used[pick] = model
            return reply
        if error is not None:
            raise AskError(*error)
        if any(m not in tried for m in self.candidates(pick)):
            raise AskError("tries", "MAX_TRIES")
        raise AskError("dearer", "no model left")          # every one that is known not to be dearer is gone


def _has_picture(content) -> bool:
    return isinstance(content, (list, tuple)) and any(isinstance(b, dict) and b.get("type") == "image"
                                                      for b in content)


def request(key: str, system: str, content, schema: dict, max_tokens: int = MAX_TOKENS, images=(),
            history=()) -> dict:
    """1.27: one structured request – the answer's JSON object, or AskError. 1.35: with ``images``. 1.37: pictures
    inside ``content`` (labelled stills) get the longer timeout as well. 1.43.1: ``history`` = the earlier turns of one
    talk (user/assistant messages, only in memory)."""
    s = service_of(key)
    if _blocked:
        raise AskError("restart")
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
    catalogue = list(catalogue)[:MAX_CATALOGUE]          # the same entries are sent and taken as an answer (F19)
    return parse(request(key, SYSTEM, question_blocks(question, catalogue), SCHEMA), [i for i, _t in catalogue])


def _permit_of(who):
    """The permit of a question by what it is asked with: itself, or a key bound to one (None: a bare key)."""
    return who if isinstance(who, Permit) else getattr(who, "permit", None)


class Asker(threading.Thread):
    """One question at a time in the background; a newer question replaces one still waiting. ``post(kind, **kw)``
    gets ("answer", answer=, ids=, question=), 1.35 ("stats", answer=, question=) or ("error", error=, question=); each with
    the ``permit`` its question was asked with (FSC-0028, 7: two questions may have the same words). FSC-0069: a question
    waits with its permit alone, the key is taken from it when its turn comes."""

    def __init__(self, post):
        super().__init__(daemon=True, name="askai")
        self._post = post
        self._jobs = queue.Queue()
        self.asked = self.answered = self.failed = 0          # for the diagnosis (counts only)
        self.last_error = ""
        _askers.add(self)

    def drop(self, key):
        """A question still waiting with this key: not asked any more, and said so."""
        with self._jobs.mutex:
            old = [j for j in self._jobs.queue if j is not None
                   and (j[1].mark[:2] if isinstance(j[1], Permit) else _print(j[1])) == _print(key)]
            for j in old:
                self._jobs.queue.remove(j)
        self._over(old, "nokey")

    def _over(self, jobs, why: str):
        for _what, who, question, _extra in jobs:
            self._post("error", error=why, question=question, permit=_permit_of(who))

    def clear(self) -> list:
        """Nothing waits any more; what did."""
        old = []
        while True:
            try:
                old.append(self._jobs.get_nowait())
            except queue.Empty:
                return old

    def end(self):
        """The program ends: the question that waits is over, and said so."""
        old = self.clear()
        if None in old:                                        # the word to stop stays
            self._jobs.put(None)
        self._over([j for j in old if j is not None], "closed")

    def _put(self, job):
        self.clear()                                           # only the newest question counts
        self._jobs.put(job)

    def ask(self, key: str, question: str, catalogue):
        self._put(("search", _permit_of(key) or key, question, list(catalogue)))

    def ask_stats(self, key: str, question: str, data: dict):
        """1.35: a statistics question with the summed-up round values (statsclaude.summary)."""
        self._put(("stats", _permit_of(key) or key, question, data))

    def stop(self):
        self._put(None)                                        # FSC-0040: before it stood behind the question that waited

    def run(self):
        while True:
            job = self._jobs.get()
            if job is None:
                return
            self._do(*job)
            del job                                            # nothing here holds the key while it waits

    def _do(self, what, who, question, extra):
        self.asked += 1
        permit = _permit_of(who)
        try:
            key = who.need() if isinstance(who, Permit) else who
            if what == "stats":
                from . import statsclaude
                reply = request(key, statsclaude.SYSTEM, statsclaude.blocks(question, extra), statsclaude.SCHEMA,
                                statsclaude.MAX_TOKENS)
                kind, said = "stats", {"answer": statsclaude.answer(reply)}
            else:
                answer, ids = ask(key, question, extra)
                kind, said = "answer", {"answer": answer, "ids": ids}
        except Exception as e:                                 # never let the thread die
            self.failed += 1
            self.last_error = e.kind if isinstance(e, AskError) else "bad"
            self._post("error", error=self.last_error, question=question, permit=permit)
            return
        self.answered += 1
        self.last_error = ""
        self._post(kind, question=question, permit=permit, **said)

    def diag_line(self) -> str:
        """For the diagnosis: counts and the last error kind – never the key, never a question."""
        return f"gefragt {self.asked}, beantwortet {self.answered}, Fehler {self.failed}" + \
            (f" (zuletzt {self.last_error})" if self.last_error else "")
