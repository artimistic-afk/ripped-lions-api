from fastapi.testclient import TestClient

from config.asgi import app

client = TestClient(app)


def test_list_members_starts_empty():
    response = client.get("/api/v1/members")
    assert response.status_code == 200
    assert response.json() == []