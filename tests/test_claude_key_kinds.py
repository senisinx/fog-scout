"""Claude keys of every kind (with or without a number after the word) are taken, login and session tokens are not; the
key stays out of log, diagnosis and error texts; the guide calls its step done only with a key. Made-up keys only, put
together at run time (test_repo_hygiene), no network."""
import io
import json
import logging
import types
import urllib.error

import pytest

from fogscout import app_settings, askai
import test_ai_review
import test_askopenai

api, card = test_ai_review.api, test_askopenai.card                # the fixtures
REST = "aB3dE5gH7jK9mN1pQ2rS4tU6vW8xY0zC" * 3
HEAD = "sk-" + "ant-"
KNOWN, PERSONAL, NUMBERED = (HEAD + kind + REST for kind in ("api03-", "usr-", "usr01-"))
CLAUDE = [KNOWN, PERSONAL, NUMBERED]
OTHERS = {"openai": ["sk-" + "proj-" + REST, "sk-" + "svcacct-" + REST, "sk-" + "admin-" + REST, "sk-" + REST[:48]],
          "gemini": ["AIza" + REST[:35], "AQ." + REST[:50]]}


def _valid(name, text):
    return askai.valid_key(askai.Key(name, text))


@pytest.mark.parametrize("kind", ["api03-", "admin01-", "usr-", "usr01-", "xyz-", "usr-oat01-", "usr-sid-", "oatmeal-"])
def test_a_key_of_any_kind_is_taken_and_stored(card, kind):
    c = card(claude_on=True)
    key = HEAD + kind + REST
    c.cl_key_var.set(key)
    assert c._claude_key() == key and c._claude_ready() and "Key eingetragen" in c.cl_status_var.get()


@pytest.mark.parametrize("kind", ["oat01-", "oat-", "ort01-", "ort-", "sid01-", "sid-", "oat0123-", "-", "", "USR-", "Usr01-", "u-",
                                  "01-", "usr1234-", "usr_", "ußr-"])
def test_a_token_or_a_text_of_no_kind_is_no_key(kind):
    assert not _valid("claude", HEAD + kind + REST)


@pytest.mark.parametrize("key", [PERSONAL, NUMBERED], ids=["usr", "usr01"])
def test_only_the_whole_key_is_one(key):
    start = len(key) - len(REST)
    assert _valid("claude", key[:start + 40]) and not _valid("claude", key[:start + 39])
    for wrong in ("KEY=" + key, f'"{key}"', key[:30] + " " + key[30:], key[:20] + "..." + key[-4:], key + ".", key + "=",
                  key + REST * 6):
        assert not _valid("claude", wrong), wrong


def test_no_service_takes_the_key_of_another():
    assert all(_valid("claude", k) for k in CLAUDE)
    for name, keys in OTHERS.items():
        assert all(_valid(name, k) for k in keys)
        assert [k[:9] for k in keys if _valid("claude", k)] == [] and [k[:13] for k in CLAUDE if _valid(name, k)] == []


def test_two_keys_in_a_row_are_none():
    every = CLAUDE + [k for keys in OTHERS.values() for k in keys]
    assert [(a[:13], b[:13], name) for a in every for b in every if a in CLAUDE or b in CLAUDE
            for name in askai.SERVICES if _valid(name, a + b)] == []


def test_the_beginning_in_front_of_another_key_makes_no_claude_key_of_it():
    """Before: "sk" counted as a kind, so the whole key of another service went to Anthropic."""
    behind = [k for keys in OTHERS.values() for k in keys if k.startswith("sk-")] + CLAUDE + [HEAD + "oat01-" + REST,
                                                                                               "sk-" + REST]
    assert [k[:13] for k in behind if _valid("claude", HEAD + k)] == []
    assert _valid("claude", HEAD + "skx-" + REST) and _valid("claude", HEAD + "ask-" + REST)


@pytest.mark.parametrize("key", [KNOWN, PERSONAL], ids=["api03", "usr"])
@pytest.mark.parametrize("code", [400, 401, 403, 500])
def test_the_key_is_in_no_log_error_or_diagnosis(card, monkeypatch, caplog, key, code):
    """Also when the service repeats it in its answer."""
    caplog.set_level(logging.DEBUG)
    c = card(claude_on=True)
    c.cl_key_var.set(key)
    asked = []

    def refuse(req, timeout=None):
        asked.append(req.full_url)
        assert dict(req.header_items())["X-api-key"] == key and key not in req.full_url
        raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(json.dumps(
            {"error": {"type": "invalid_request_error", "message": f"the key {key} may not do this"}}).encode()))
    monkeypatch.setattr(askai, "OPENER", types.SimpleNamespace(open=refuse))
    with pytest.raises(askai.AskError) as e:
        askai.ask(askai.Key("claude", key), "question", [("a", "A")])
    said = " ".join([caplog.text, str(e.value), repr(e.value), askai.error_text(e.value.kind), c._claude_diag(),
                     c.cl_status_var.get(), *c.log])
    assert asked and REST[:20] not in said and REST[:20] not in json.dumps(c.settings.data)


@pytest.mark.parametrize("text, done", [("", False), ("no key", False), (HEAD + "oat01-" + REST, False), (KNOWN, True),
                                        (PERSONAL, True)], ids=["empty", "text", "token", "api03", "usr"])
def test_the_step_of_the_guide_is_done_only_with_a_key(card, text, done):
    """Before: with any text, beside a status line that said it is no key."""
    c = card(claude_on=True)
    c.cl_key_var.set(text)
    assert app_settings.SettingsTab._guide_done(c, "claude", "paste") is done
