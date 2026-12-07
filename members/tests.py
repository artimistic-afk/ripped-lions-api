def test_list_members_starts_empty(client):
    response = client.get("/api/v1/members")
    assert response.status_code == 200
    assert response.json() == []


def test_create_member(client):
    response = client.post(
        "/api/v1/members",
        json={"name": "  zeeshan   ali ", "gender": "Male", "phone": "0300-1234567"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == "M-101"
    assert body["name"] == "Zeeshan Ali"


def test_create_member_rejects_bad_input(client):
    response = client.post(
        "/api/v1/members",
        json={"name": "x", "gender": "M", "phone": "12345"},
    )
    assert response.status_code == 422


def test_created_member_appears_in_list(client):
    client.post("/api/v1/members", json={"name": "Ali", "gender": "Male"})
    client.post("/api/v1/members", json={"name": "Sara", "gender": "Female"})
    names = [m["name"] for m in client.get("/api/v1/members").json()]
    assert names == ["Ali", "Sara"]