from ai import services
from config.settings import settings


def test_insights_without_key_gives_503(client, monkeypatch):
    monkeypatch.setattr(settings, "groq_api_key", "")
    response = client.get("/api/v1/ai/insights?month=2026-11")
    assert response.status_code == 503


def test_insights_uses_real_numbers(client, monkeypatch):
    monkeypatch.setattr(services, "ask_llm", lambda system, user: "Fake insight")
    response = client.get("/api/v1/ai/insights?month=2026-11")
    assert response.status_code == 200
    body = response.json()
    assert body["insights"] == "Fake insight"
    assert body["facts"]["income"]["total_income"] == 0


def test_insights_bad_month_gives_422(client):
    response = client.get("/api/v1/ai/insights?month=Nov")
    assert response.status_code == 422