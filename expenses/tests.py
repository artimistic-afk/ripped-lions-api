RENT = {"month": "2026-11", "category": "Rent", "amount": 150000}


def test_create_expense(client):
    response = client.post("/api/v1/expenses", json=RENT)
    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["amount"] == 150000


def test_create_expense_rejects_bad_input(client):
    bad = {"month": "2026-13", "category": "Food", "amount": 0}
    response = client.post("/api/v1/expenses", json=bad)
    assert response.status_code == 422
    assert len(response.json()["detail"]) == 3


def test_list_expenses_by_month(client):
    client.post("/api/v1/expenses", json=RENT)
    client.post("/api/v1/expenses", json={**RENT, "month": "2026-10"})
    november = client.get("/api/v1/expenses", params={"month": "2026-11"}).json()
    assert len(november) == 1
    assert len(client.get("/api/v1/expenses").json()) == 2


def test_update_expense(client):
    client.post("/api/v1/expenses", json=RENT)
    response = client.put("/api/v1/expenses/1", json={"amount": 155000})
    assert response.status_code == 200
    assert response.json()["amount"] == 155000


def test_delete_expense(client):
    client.post("/api/v1/expenses", json=RENT)
    assert client.delete("/api/v1/expenses/1").status_code == 204
    assert client.get("/api/v1/expenses/1").status_code == 404

def test_list_expenses_rejects_bad_month(client):
    response = client.get("/api/v1/expenses", params={"month": "Oct"})
    assert response.status_code == 422