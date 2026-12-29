import pytest
from pydantic import ValidationError

from app.eligibility import check, next_question
from app.models import Profile, Rule

RULES = [
    Rule(field="state", op="in", value=["TG"]),
    Rule(field="occupation", op="in", value=["farmer", "weaver"]),
    Rule(field="age", op="min", value=18),
    Rule(field="age", op="max", value=60),
    Rule(field="annual_income", op="max", value=250000),
]
GOOD = {"state": "TG", "occupation": "farmer", "age": 40, "annual_income": 100000}


def status(**changes):
    return check(RULES, Profile(**{**GOOD, **changes})).status


def test_all_conditions_met():
    assert status() == "eligible"


@pytest.mark.parametrize(
    "changes, expected",
    [
        ({"age": 17}, "not_eligible"),
        ({"age": 18}, "eligible"),
        ({"age": 60}, "eligible"),
        ({"age": 61}, "not_eligible"),
        ({"annual_income": 0}, "eligible"),
        ({"annual_income": 250000}, "eligible"),
        ({"annual_income": 250001}, "not_eligible"),
        ({"state": "AP"}, "not_eligible"),
        ({"occupation": "weaver"}, "eligible"),
        ({"occupation": "student"}, "not_eligible"),
    ],
)
def test_limits(changes, expected):
    assert status(**changes) == expected


@pytest.mark.parametrize("field", GOOD)
def test_missing_detail_is_never_guessed(field):
    result = check(RULES, Profile(**{**GOOD, field: None}))
    assert result.status == "need_more_info"
    assert result.missing_fields == [field]


def test_failed_condition_wins_over_missing_detail():
    assert status(state="AP", age=None) == "not_eligible"


def test_questions_are_asked_one_at_a_time_in_order():
    profile, asked = {}, []
    while question := next_question([check(RULES, Profile(**profile))], "en"):
        asked.append(question.field)
        profile[question.field] = GOOD[question.field]
    assert asked == ["state", "occupation", "age", "annual_income"]


def test_no_question_when_the_answer_cannot_change_the_result():
    assert next_question([check(RULES, Profile(state="AP"))], "en") is None


def test_reasons_use_the_chosen_language_and_indian_number_format():
    english = check(RULES, Profile(**GOOD), "en").reasons[-1].text
    telugu = check(RULES, Profile(**GOOD), "te").reasons[-1].text
    assert english == "Yearly family income: up to ₹2,50,000"
    assert "ఆదాయం" in telugu


@pytest.mark.parametrize(
    "bad",
    [
        {"field": "age", "op": "in", "value": ["18"]},
        {"field": "state", "op": "min", "value": 1},
        {"field": "state", "op": "in", "value": ["Telangana"]},
        {"field": "occupation", "op": "in", "value": []},
    ],
)
def test_badly_written_rules_are_rejected(bad):
    with pytest.raises(ValidationError):
        Rule(**bad)
