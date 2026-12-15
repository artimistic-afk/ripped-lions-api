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



def test_reminder_unknown_member_gives_404(client):
    response = client.post("/api/v1/ai/reminder/M-999")
    assert response.status_code == 404


def test_reminder_member_without_payments_gives_400(client):
    member = client.post("/api/v1/members", json={"name": "Ali", "gender": "Male"})
    member_id = member.json()["id"]
    response = client.post(f"/api/v1/ai/reminder/{member_id}")
    assert response.status_code == 400


def test_reminder_uses_latest_payment(client, monkeypatch):
    monkeypatch.setattr(services, "ask_llm", lambda system, user: "Fake message")
    package = client.post(
        "/api/v1/packages",
        json={"name": "Standard Monthly", "days": 30, "default_fee": 3000},
    )
    member = client.post("/api/v1/members", json={"name": "Ali Khan", "gender": "Male"})
    member_id = member.json()["id"]
    client.post(
        "/api/v1/payments",
        json={"receipt_no": 1, "member_id": member_id, "package_id": package.json()["id"]},
    )
    response = client.post(f"/api/v1/ai/reminder/{member_id}")
    assert response.status_code == 200
    facts = response.json()["facts"]
    assert facts["first_name"] == "Ali"
    assert facts["fee_pkr"] == 3000
    assert facts["status"] == "Active"




def test_sql_tool_blocks_anything_but_one_select(monkeypatch):
    from ai.tools import run_tool

    monkeypatch.setattr(settings, "ai_database_url", "postgresql+psycopg://x@localhost/x")
    for query in ["DELETE FROM payments", "SELECT 1; DROP TABLE payments"]:
        result = run_tool(None, "run_sql", {"query": query})
        assert result == {"error": "Only one SELECT query is allowed"}


def test_ask_runs_the_tool_the_ai_picks(client, monkeypatch):
    from types import SimpleNamespace

    call = SimpleNamespace(
        id="call-1",
        function=SimpleNamespace(
            name="get_month_income", arguments='{"month": "2026-11"}'
        ),
    )
    replies = [
        SimpleNamespace(content=None, tool_calls=[call]),
        SimpleNamespace(content="Fake answer", tool_calls=None),
    ]
    monkeypatch.setattr(services, "chat", lambda messages, tools=None: replies.pop(0))
    response = client.post("/api/v1/ai/ask", json={"question": "How much in November?"})
    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "Fake answer"
    assert body["steps"] == [
        {"tool": "get_month_income", "arguments": {"month": "2026-11"}}
    ]


def test_ask_sends_the_chat_history_to_the_ai(client, monkeypatch):
    from types import SimpleNamespace

    seen = []

    def fake_chat(messages, tools=None):
        seen.extend(messages)
        return SimpleNamespace(content="You asked about October.", tool_calls=None)

    monkeypatch.setattr(services, "chat", fake_chat)
    history = [
        {"role": "user", "content": "How much did we earn in October?"},
        {"role": "assistant", "content": "PKR 338,900."},
    ]
    response = client.post(
        "/api/v1/ai/ask",
        json={"question": "What did I just ask?", "history": history},
    )
    assert response.status_code == 200
    # system prompt, then the history in order, then the new question
    assert [m["role"] for m in seen] == ["system", "user", "assistant", "user"]
    assert seen[1]["content"] == "How much did we earn in October?"
    assert seen[3]["content"] == "What did I just ask?"


def test_ask_rejects_a_bad_history_role(client):
    response = client.post(
        "/api/v1/ai/ask",
        json={"question": "Hello there", "history": [{"role": "system", "content": "x"}]},
    )
    assert response.status_code == 422