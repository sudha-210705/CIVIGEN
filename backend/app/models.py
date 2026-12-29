"""Data shapes. The API models must match docs/API.md."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Language = Literal["en", "te"]
State = Literal["TG", "AP"]
Occupation = Literal[
    "farmer", "student", "weaver", "self_employed", "salaried",
    "daily_wage", "homemaker", "unemployed", "retired", "other",
]
ProfileField = Literal["state", "age", "occupation", "annual_income"]
Status = Literal["eligible", "not_eligible", "need_more_info"]


class Strict(BaseModel):
    """Reject unknown fields, so typing mistakes are noticed instead of ignored."""

    model_config = ConfigDict(extra="forbid")


class Profile(Strict):
    state: State | None = None
    age: int | None = Field(default=None, ge=0, le=120)
    occupation: Occupation | None = None
    annual_income: int | None = Field(default=None, ge=0)


# --- Stored scheme data (both languages) ---

class Text(Strict):
    en: str
    te: str


class Rule(Strict):
    field: ProfileField
    op: Literal["min", "max", "in"]
    value: int | list[str]

    @model_validator(mode="after")
    def check_value(self):
        numeric = self.field in ("age", "annual_income")
        if numeric != (self.op in ("min", "max")) or numeric != isinstance(self.value, int):
            raise ValueError(f"rule for {self.field} has the wrong op or value")
        if not numeric:
            if not self.value:
                raise ValueError(f"rule for {self.field} needs at least one value")
            for item in self.value:
                Profile.model_validate({self.field: item})
        return self


class Source(Strict):
    title: str
    url: str | None


class SchemeRecord(Strict):
    id: str
    state: State
    name: Text
    summary: Text
    benefits: list[Text]
    documents: list[Text]
    application_steps: list[Text]
    other_conditions: list[Text]
    keywords: list[str]
    # An empty list would make everyone "eligible", so at least one rule is required.
    rules: list[Rule] = Field(min_length=1)
    source: Source
    is_demo: bool
    # Needed for official schemes. Not sent to the frontend.
    document: str | None = None  # file name in data/official/documents
    verified_by: str | None = None  # who compared the rules with the document

    @model_validator(mode="after")
    def check_official(self):
        if not self.is_demo:
            if not (self.document and self.verified_by):
                raise ValueError(f"{self.id}: official schemes need document and verified_by")
            if not (self.source.url or "").startswith(("http://", "https://")):
                raise ValueError(f"{self.id}: official schemes need a web link")
        return self


# --- API requests and responses ---

class ChatRequest(Strict):
    message: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)
    ]
    language: Language
    profile: Profile = Profile()


class TtsRequest(Strict):
    text: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]
    language: Language


class Reason(BaseModel):
    field: ProfileField
    passed: bool | None
    text: str


class Eligibility(BaseModel):
    status: Status
    reasons: list[Reason]
    missing_fields: list[ProfileField]


class Scheme(BaseModel):
    id: str
    name: str
    state: State
    summary: str
    benefits: list[str]
    documents: list[str]
    application_steps: list[str]
    other_conditions: list[str]
    source: Source
    is_demo: bool


class SchemeResult(Scheme):
    eligibility: Eligibility


class SchemeList(BaseModel):
    schemes: list[Scheme]


class Option(BaseModel):
    value: str
    label: str


class FollowUp(BaseModel):
    field: ProfileField
    question: str
    input_type: Literal["number", "choice"]
    options: list[Option]


class ChatResponse(BaseModel):
    answer: str
    answer_source: Literal["template", "llm"]
    schemes: list[SchemeResult]
    follow_up: FollowUp | None


class Health(BaseModel):
    status: Literal["ok"]
    schemes_loaded: int
