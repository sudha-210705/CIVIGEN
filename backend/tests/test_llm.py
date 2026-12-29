from types import SimpleNamespace

import pytest

from app.llm import Explainer, hide_personal_numbers, is_grounded


def explainer(reply):
    calls = []

    def create(**options):
        calls.append(options)
        if isinstance(reply, Exception):
            raise reply
        return SimpleNamespace(output_text=reply)

    result = Explainer()
    result.client = SimpleNamespace(interactions=SimpleNamespace(create=create))
    return result, calls


def test_no_key_means_no_llm():
    assert Explainer().explain("q", "s", "en") is None


@pytest.mark.parametrize(
    "answer, grounded",
    [
        ("You get ₹10,000.", True),
        ("You get 10000 rupees.", True),
        ("₹౧౦,౦౦౦ వస్తుంది.", True),
        ("You get ₹1,00,000.", False),
        ("No numbers here.", True),
    ],
)
def test_numbers_must_be_in_the_sources(answer, grounded):
    assert is_grounded(answer, "Benefit: ₹10,000 each year") is grounded


def test_good_answer_is_used_and_cached():
    llm, calls = explainer("You get 500.")
    assert llm.explain("q", "Benefit 500", "te") == "You get 500."
    assert llm.explain("q", "Benefit 500", "te") == "You get 500."
    assert len(calls) == 1
    assert "Telugu" in calls[0]["system_instruction"] and calls[0]["store"] is False


@pytest.mark.parametrize("reply", ["You get 999.", "", None, RuntimeError("quota")])
def test_bad_answers_fall_back(reply):
    assert explainer(reply)[0].explain("q", "Benefit 500", "en") is None


def test_personal_numbers_are_hidden():
    llm, calls = explainer("ok")
    llm.explain("I am 45, phone 98765 43210, aadhaar 1234-5678-9012, a@b.com", "s", "en")
    sent = calls[0]["input"]
    assert "45" in sent
    for secret in ("43210", "9012", "a@b.com"):
        assert secret not in sent
    assert hide_personal_numbers("income 250000") == "income 250000"
