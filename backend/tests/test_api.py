import re

import pytest
from fastapi.testclient import TestClient

from app import main
from app.main import SCHEMES, app

client = TestClient(app)


def ask(message="farmer", language="en", **profile):
    response = client.post(
        "/api/chat", json={"message": message, "language": language, "profile": profile}
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_health():
    assert client.get("/api/health").json() == {"status": "ok", "schemes_loaded": 6}


def test_chat_has_exactly_the_agreed_fields():
    body = ask()
    assert set(body) == {"answer", "answer_source", "schemes", "follow_up"}
    assert set(body["schemes"][0]) == {
        "id", "name", "state", "summary", "benefits", "documents", "application_steps",
        "other_conditions", "source", "is_demo", "eligibility",
    }
    assert set(body["schemes"][0]["eligibility"]) == {"status", "reasons", "missing_fields"}
    assert set(body["follow_up"]) == {"field", "question", "input_type", "options"}


def test_full_conversation():
    first = ask()
    assert first["follow_up"]["field"] == "state"
    assert first["follow_up"]["options"][0] == {"value": "TG", "label": "Telangana"}

    second = ask(state="TG", occupation="farmer")
    assert second["follow_up"]["field"] == "age"

    last = ask(state="TG", occupation="farmer", age=30)
    assert last["follow_up"] is None
    assert [(s["id"], s["eligibility"]["status"]) for s in last["schemes"]] == [
        ("demo-tg-farmer", "eligible"),
        ("demo-ap-farmer", "not_eligible"),
    ]


def test_telugu_chat():
    body = ask("రైతులకు సహాయం", "te")
    assert body["follow_up"]["question"] == "మీరు ఏ రాష్ట్రంలో నివసిస్తున్నారు?"
    assert re.search("[\u0c00-\u0c7f]", body["answer"])


def test_no_match():
    body = ask("cricket score")
    assert body["schemes"] == [] and body["follow_up"] is None


@pytest.mark.parametrize(
    "body",
    [
        {"message": "   ", "language": "en"},
        {"message": "x" * 501, "language": "en"},
        {"message": "farmer", "language": "hi"},
        {"message": "farmer", "language": "en", "profile": {"age": 121}},
        {"message": "farmer", "language": "en", "profile": {"income": 5}},
    ],
)
def test_invalid_requests(body):
    response = client.post("/api/chat", json=body)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"


def test_list_and_detail():
    schemes = client.get("/api/schemes", params={"state": "AP"}).json()["schemes"]
    assert len(schemes) == 3 and {s["state"] for s in schemes} == {"AP"}
    assert client.get("/api/schemes/demo-ap-weaver").json()["id"] == "demo-ap-weaver"


def test_other_errors():
    missing = client.get("/api/schemes/nope")
    assert (missing.status_code, missing.json()["error"]["code"]) == (404, "not_found")


def test_frontend_address_is_allowed():
    response = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_demo_data_is_labelled_and_has_no_links():
    for scheme in SCHEMES:
        if scheme.is_demo:
            assert "DEMO" in scheme.name.en and "డెమో" in scheme.name.te
            assert scheme.source.url is None


def test_text_to_speech(monkeypatch):
    monkeypatch.setattr(main, "speak", lambda text, language: (b"sound", "audio/mpeg"))
    response = client.post("/api/tts", json={"text": "hello", "language": "en"})
    assert response.content == b"sound" and response.headers["content-type"] == "audio/mpeg"
    monkeypatch.setattr(main, "speak", lambda text, language: None)
    failed = client.post("/api/tts", json={"text": "hello", "language": "en"})
    assert (failed.status_code, failed.json()["error"]["code"]) == (500, "server_error")


def test_llm_adds_text_but_never_gets_the_profile(monkeypatch):
    seen = []

    class FakeExplainer:
        def explain(self, *args):
            seen.append(repr(args))
            return "Simple explanation."

    monkeypatch.setattr(main, "EXPLAINER", FakeExplainer())
    body = ask(state="TG", occupation="farmer", age=47, annual_income=123457)
    assert body["answer_source"] == "llm"
    assert body["answer"].startswith("Matching schemes found")
    assert body["answer"].endswith("Simple explanation.")
    assert "47" not in seen[0] and "123457" not in seen[0]
