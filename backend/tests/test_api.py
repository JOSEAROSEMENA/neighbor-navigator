import anthropic
import httpx2
import pytest
from fastapi.testclient import TestClient

from app import main
from tests.fakes import FakeClaude, final_answer

api = TestClient(main.app)
BODY = {"need": "Needs groceries this week", "zip_code": "00102"}


def use_fake(monkeypatch, fake):
    monkeypatch.setattr(main, "get_claude_client", lambda: fake)


def test_health():
    assert api.get("/api/health").json() == {"status": "ok", "resources_loaded": 40}


def test_match_returns_verified_results(monkeypatch):
    use_fake(monkeypatch, FakeClaude([final_answer({
        "status": "matches",
        "matches": [{"resource_id": "R001", "why_it_matches": "Serves 00102."}],
        "client_summary": "Go to Eastside Community Pantry.",
        "no_match_reason": "",
    })]))
    response = api.post("/api/match", json=BODY)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "matches"
    assert data["matches"][0]["resource"]["name"] == "Eastside Community Pantry"


def test_invalid_input_is_rejected_before_calling_claude(monkeypatch):
    fake = FakeClaude([])
    use_fake(monkeypatch, fake)
    assert api.post("/api/match", json={"need": "x", "zip_code": "123"}).status_code == 422
    assert fake.calls == []


def test_ai_problem_returns_friendly_message(monkeypatch):
    use_fake(monkeypatch, FakeClaude([final_answer("oops")]))
    response = api.post("/api/match", json=BODY)
    assert response.status_code == 502
    assert "try again" in response.json()["detail"]


@pytest.mark.parametrize("error_class, status", [
    (anthropic.RateLimitError, 503),
    (anthropic.AuthenticationError, 500),
    (anthropic.InternalServerError, 502),
])
def test_claude_api_errors_map_to_safe_messages(monkeypatch, error_class, status):
    def boom(**kwargs):
        response = httpx2.Response(418, request=httpx2.Request("POST", "https://api.anthropic.com"))
        raise error_class("upstream detail the volunteer should not see", response=response, body=None)

    fake = FakeClaude([])
    fake.messages.create = boom
    use_fake(monkeypatch, fake)

    response = api.post("/api/match", json=BODY)
    assert response.status_code == status
    assert "upstream detail" not in response.json()["detail"]
