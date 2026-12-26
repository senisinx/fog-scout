"""FSC-0016: what every AI service has in common (askai.py) – no network, a fake opener records the requests."""
import io
import json

import pytest

from fogscout import askai, askclaude

KEY = "sk-ant-api03-" + "x" * 40


class Opener:
    def __init__(self, reply=None):
        self.requests = []
        self.reply = reply or {"content": [{"type": "text", "text": '{"answer": "ok", "ids": ["a"]}'}]}

    def open(self, req, timeout=None):
        self.requests.append((req, timeout))
        return io.BytesIO(json.dumps(self.reply).encode())


@pytest.fixture
def opener(monkeypatch):
    o = Opener()
    monkeypatch.setattr(askai, "OPENER", o)
    return o


def test_a_request_to_claude_is_the_same_to_the_byte(opener):
    """The bytes the program sent before askai.py was split off (compared with 0c57dfea), without Anthropic's own
    stand-in for Opus since 1.58 (never a dearer model by itself). Every part a caller can use:
    the cached block, pictures, the talk so far. A change here is a change of what goes to Anthropic."""
    picture = {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": "QUJD"}}
    schema = {"type": "object", "additionalProperties": False, "required": ["a"], "properties": {"a": {"type": "string"}}}
    askai.request(KEY, "Sys ü", [askai.cached("fixed"), {"type": "text", "text": "Question: ä"}], schema)
    askai.request(KEY, "Sys", "Wish", schema, 2048, [picture], [{"role": "user", "content": "before"},
                                                                {"role": "assistant", "content": "{}"}])
    head = (b'"system": "Sys%s", "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": {"type": '
            b'"object", "additionalProperties": false, "required": ["a"], "properties": {"a": {"type": "string"}}}}}, '
            b'"messages": [')
    assert [r.data for r, _t in opener.requests] == [
        b'{"model": "claude-opus-5-6", "max_tokens": 4096, ' + head % b" \\u00fc"
        + b'{"role": "user", "content": [{"type": "text", "text": "fixed", "cache_control": {"type": "ephemeral"}}, '
          b'{"type": "text", "text": "Question: \\u00e4"}]}]}',
        b'{"model": "claude-opus-5-6", "max_tokens": 2048, ' + head % b""
        + b'{"role": "user", "content": "before"}, {"role": "assistant", "content": "{}"}, {"role": "user", "content": '
          b'[{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": "QUJD"}}, '
          b'{"type": "text", "text": "Wish"}]}]}']
    assert [t for _r, t in opener.requests] == [askai.HTTP_TIMEOUT, askai.IMAGE_TIMEOUT]
    req = opener.requests[0][0]
    assert req.full_url == "https://api.anthropic.com/v1/messages" and req.get_method() == "POST"
    assert {k.lower(): v for k, v in req.header_items()} == {
        "x-api-key": KEY, "anthropic-version": "2026-10-21", "content-type": "application/json"}


def test_a_key_carries_its_service_and_an_empty_one_is_none():
    key = askai.Key("claude", "  " + KEY + " ")
    assert key == KEY and key.service == "claude" and askai.valid_key(key)
    assert not askai.Key("claude", "") and not askai.Key("claude", None) and not askai.valid_key("")
    assert askai.Key("nonsense", KEY).service == "claude" and askai.service("nonsense") is askai.service("claude")


@pytest.mark.parametrize("key", ["", "abc", "sk-proj-" + "x" * 40, "AIza" + "x" * 35])
def test_a_key_of_another_service_is_never_sent(opener, key):
    with pytest.raises(askai.AskError) as e:
        askai.ask(key, "question", [("a", "A")])
    assert e.value.kind == "auth" and opener.requests == []


@pytest.mark.parametrize("name", askai.SERVICES)
def test_every_adapter_offers_what_askai_uses(name):
    api = askai.service(name).api
    for part in ("LABEL", "COMPANY", "HOST", "SITE", "SITE_HOST", "KEY_PREFIX", "CONSOLE_KEYS", "CONSOLE_BILLING", "price",
                 "LINES", "MODELS", "DEFAULT", "valid_key", "line_of", "model_name", "cost_usd", "cached_tokens",
                 "request_body", "post", "served", "reply_json", "error_kind", "available"):
        assert hasattr(api, part), part
    assert api.DEFAULT in api.LINES and tuple(api.MODELS) == tuple(api.LINES)
    assert all(api.line_of(m) == line for line, m in api.MODELS.items())


def test_the_packed_program_finds_the_adapters():
    """PyInstaller follows only imports it can read – none by a name put together at run time."""
    import inspect
    assert "from . import askclaude, askgemini, askopenai" in inspect.getsource(askai._adapter)
    assert askai.service("claude").api is askclaude
