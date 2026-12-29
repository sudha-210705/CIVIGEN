"""Rule-based eligibility check. No LLM is used here, so results are exact and testable."""

from .models import Eligibility, FollowUp, Language, Option, Profile, Reason, Rule
from .texts import CHOICES, QUESTIONS, RULES

# Ask the detail that rules out the most schemes first.
QUESTION_ORDER = ("state", "occupation", "age", "annual_income")


def _format_indian(number: int) -> str:
    """Write 250000 as 2,50,000."""
    digits = str(number)
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return ",".join([*groups, tail])


def _passes(rule: Rule, answer) -> bool | None:
    if answer is None:
        return None
    if rule.op == "min":
        return answer >= rule.value
    if rule.op == "max":
        return answer <= rule.value
    return answer in rule.value


def _describe(rule: Rule, language: Language) -> str:
    if isinstance(rule.value, int):
        value = _format_indian(rule.value)
    else:
        value = ", ".join(CHOICES[rule.field][item][language] for item in rule.value)
    return RULES[(rule.field, rule.op)][language].format(value=value)


def check(rules: list[Rule], profile: Profile, language: Language = "en") -> Eligibility:
    reasons = [
        Reason(
            field=rule.field,
            passed=_passes(rule, getattr(profile, rule.field)),
            text=_describe(rule, language),
        )
        for rule in rules
    ]
    unknown = {reason.field for reason in reasons if reason.passed is None}
    if any(reason.passed is False for reason in reasons):
        status = "not_eligible"
    elif unknown:
        status = "need_more_info"
    else:
        status = "eligible"
    return Eligibility(
        status=status,
        reasons=reasons,
        missing_fields=[field for field in QUESTION_ORDER if field in unknown],
    )


def next_question(results: list[Eligibility], language: Language) -> FollowUp | None:
    """Ask for one missing detail, and only if it can still change a result."""
    needed = {
        field
        for result in results
        if result.status == "need_more_info"
        for field in result.missing_fields
    }
    for field in QUESTION_ORDER:
        if field in needed:
            choices = CHOICES.get(field, {})
            return FollowUp(
                field=field,
                question=QUESTIONS[field][language],
                input_type="choice" if choices else "number",
                options=[
                    Option(value=value, label=label[language])
                    for value, label in choices.items()
                ],
            )
    return None
