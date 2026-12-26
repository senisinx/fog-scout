"""FSC-0028: what the program says about the AI services is exact – costs, notices, the search, the card – the parts without
a window. The number in a test's name is the finding's (CODEX-REVIEW-002). No network, made-up keys only."""

import pytest

from fogscout import askai
import test_ai_review
import test_askopenai
from test_ai_review import APIS, NEWER, each_service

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
