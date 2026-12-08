MONTHLY = {"name": "Monthly", "days": 30, "default_fee": 3000}


def test_create_package(client):
    response = client.post("/api/v1/packages", json=MONTHLY)
    assert response.status_code == 201
    assert response.json()["days"] == 30
    assert response.json()["is_active"] is True


def test_duplicate_package_name_is_rejected(client):
    client.post("/api/v1/packages", json=MONTHLY)
    response = client.post("/api/v1/packages", json=MONTHLY)
    assert response.status_code == 409


def test_list_packages_shortest_first(client):
    client.post("/api/v1/packages", json={**MONTHLY, "name": "Quarterly", "days": 90})
    client.post("/api/v1/packages", json=MONTHLY)
    names = [p["name"] for p in client.get("/api/v1/packages").json()]
    assert names == ["Monthly", "Quarterly"]


def test_update_package_fee(client):
    client.post("/api/v1/packages", json=MONTHLY)
    response = client.put("/api/v1/packages/1", json={"default_fee": 3500})
    assert response.status_code == 200
    assert response.json()["default_fee"] == 3500