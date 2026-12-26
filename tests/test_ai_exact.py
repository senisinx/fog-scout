"""FSC-0028: what the program says about the AI services is exact – costs, notices, the search, the card – the parts without
a window. The number in a test's name is the finding's (CODEX-REVIEW-002). No network, made-up keys only."""
import io
import json
import types

import pytest

from fogscout import askai
import test_ai_review
import test_askopenai
from test_ai_review import APIS, KEYS, NEWER, _answer, each_service

api, card = test_ai_review.api, test_askopenai.card                # the fixtures

MILLION = {"claude": {"input_tokens": 1_000_000}, "openai": {"input_tokens": 1_000_000},
           "gemini": {"promptTokenCount": 1_000_000}}


@pytest.fixture
def meters(monkeypatch):
    """Every service with a new counter."""
    for name in askai.SERVICES:
        monkeypatch.setattr(askai.service(name), "meter", askai.Meter(APIS[name]))


# ------------------------------------------------------------------ 26: the diagnosis
@each_service
def test_26_the_diagnosis_says_unknown_instead_of_no_cost(card, meters, name):
    c = card(ai_service=name, **({f"{name}_told": True} if name != "claude" else {}))
    m, (known, new) = askai.service(name).meter, NEWER[name]
    assert "Kosten≈0.000 $" in c._claude_diag()                     # nothing asked: nothing spent
    m.add(new, MILLION[name])
    assert "Anfragen=1" in c._claude_diag() and "Kosten≈unbekannt" in c._claude_diag() and "$" not in c._claude_diag()
    m.add(known, MILLION[name])
    price = APIS[name].price(known)[0]
    assert f"Kosten≈{price:.3f} $ (ohne 1 Anfragen mit unbekanntem Preis)" in c._claude_diag()


@each_service
def test_26_a_picked_model_without_a_known_price_is_unknown_from_the_start(card, meters, name):
    c = card(ai_service=name, **{f"{name}_model": NEWER[name][1]})
    assert "Kosten≈unbekannt" in c._claude_diag() and "$" not in c._claude_diag()


# ------------------------------------------------------------------ 11: another model answered than the one that was asked
def _answers_as(monkeypatch, name, model):
    """The service answers every request with this model's name (None: with none) and a million tokens."""
    reply = _answer(name, model)
    reply["usageMetadata" if name == "gemini" else "usage"] = MILLION[name]
    if model is None:
        del reply["modelVersion" if name == "gemini" else "model"]
    monkeypatch.setattr(askai, "OPENER", types.SimpleNamespace(
        open=lambda req, timeout=None: io.BytesIO(json.dumps(reply).encode())))


def _send(name, asked):
    askai.send(KEYS[name], {"model": asked})
    m = askai.service(name).meter
    return m.usd, m.unpriced, m.model


@each_service
def test_11_another_model_without_a_known_price_is_unknown(monkeypatch, meters, name):
    """Before: the price of the one that was asked."""
    known, new = NEWER[name]
    _answers_as(monkeypatch, name, new)
    assert _send(name, known) == (0, 1, new)


@each_service
def test_11_the_name_of_a_line_is_no_model_with_a_price(monkeypatch, meters, name):
    line = APIS[name].DEFAULT
    _answers_as(monkeypatch, name, line)
    assert APIS[name].price(line) is not None and _send(name, NEWER[name][0]) == (0, 1, line)


@each_service
def test_11_another_model_with_a_known_price_costs_its_own(monkeypatch, meters, name):
    """Not red before: also when the one that was asked has no known price."""
    known, new = NEWER[name]
    _answers_as(monkeypatch, name, known)
    price = APIS[name].price(known)[0]
    assert _send(name, new) == (pytest.approx(price), 0, known)
    cheap = min(APIS[name].PRICES, key=APIS[name].PRICES.get)
    _answers_as(monkeypatch, name, cheap)
    assert _send(name, known) == (pytest.approx(price + APIS[name].price(cheap)[0]), 0, cheap)


@pytest.mark.parametrize("name, asked, dated", [("claude", "claude-opus-5-6", "claude-opus-5-6-20261101"),
                                                ("openai", "gpt-6.2-sol", "gpt-6.2-sol-2026-11-01"),
                                                ("gemini", "gemini-helium", "gemini-helium-001")])
def test_11_the_dated_name_of_the_same_model_is_the_model_that_was_asked(monkeypatch, meters, name, asked, dated):
    """Not red before; the same for an answer that names no model."""
    price = APIS[name].price(asked)[0]
    _answers_as(monkeypatch, name, dated)
    assert _send(name, asked) == (pytest.approx(price), 0, asked)
    _answers_as(monkeypatch, name, None)
    assert _send(name, asked) == (pytest.approx(2 * price), 0, asked)


@pytest.mark.parametrize("name, asked, other", [("claude", "claude-opus-5", "claude-opus-5-9"),
                                                ("openai", "gpt-6-sol", "gpt-6.9-sol"),
                                                ("gemini", "gemini-helium", "gemini-helium-preview-11-2026")])
def test_11_a_longer_name_is_not_always_the_same_model(monkeypatch, meters, name, asked, other):
    _answers_as(monkeypatch, name, other)
    assert _send(name, asked) == (0, 1, other)


@each_service
def test_11_the_card_says_unknown_when_no_answer_had_a_known_price(card, meters, monkeypatch, name):
    known, new = NEWER[name]
    c = card(ai_service=name, **({f"{name}_told": True} if name != "claude" else {}))
    assert "unbekannt" not in c.cl_cost_var.get()
    _answers_as(monkeypatch, name, new)
    askai.send(KEYS[name], {"model": known})
    c._claude_cost_tick()
    text = c.cl_cost_var.get()
    assert "diese Sitzung unbekannt bei 1 Anfragen, diesen Monat unbekannt" in text and "$" not in text
    assert "Ohne 1 Anfragen" not in text
    _answers_as(monkeypatch, name, known)
    askai.send(KEYS[name], {"model": known})
    c._claude_cost_tick()
    text = c.cl_cost_var.get()
    assert "$ bei 2 Anfragen" in text and "Ohne 1 Anfragen" in text and "Sitzung unbekannt" not in text
