from users.security import hash_password, verify_password

NEW_USER = {"username": "ahmed", "full_name": "Ahmed Khan", "password": "secret123"}


def login(client, username, password):
    form = {"username": username, "password": password}
    return client.post("/api/v1/auth/login", data=form)


def make_owner_and_log_in(anon_client):
    """Create an owner straight in the database (like the script), then log in."""
    from config.asgi import app
    from config.database import get_db
    from users.models import User

    db = next(app.dependency_overrides[get_db]())
    db.add(
        User(
            username="boss",
            full_name="Gym Owner",
            password_hash=hash_password("owner-pass"),
            role="owner",
        )
    )
    db.commit()
    token = login(anon_client, "boss", "owner-pass").json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_password_is_hashed_not_stored():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert verify_password("secret123", hashed)
    assert not verify_password("wrong", hashed)


def test_without_token_gives_401(anon_client):
    response = anon_client.get("/api/v1/members")
    assert response.status_code == 401


def test_fake_token_gives_401(anon_client):
    headers = {"Authorization": "Bearer not-a-real-token"}
    response = anon_client.get("/api/v1/members", headers=headers)
    assert response.status_code == 401


def test_login_and_use_token(anon_client):
    headers = make_owner_and_log_in(anon_client)
    assert anon_client.get("/api/v1/members", headers=headers).status_code == 200
    me = anon_client.get("/api/v1/auth/me", headers=headers).json()
    assert me["username"] == "boss"
    assert "password_hash" not in me


def test_wrong_password_gives_401(anon_client):
    make_owner_and_log_in(anon_client)
    assert login(anon_client, "boss", "wrong-pass").status_code == 401


def test_owner_adds_staff_who_can_log_in(anon_client):
    owner = make_owner_and_log_in(anon_client)
    response = anon_client.post("/api/v1/users", json=NEW_USER, headers=owner)
    assert response.status_code == 201
    assert response.json()["role"] == "staff"
    assert login(anon_client, "ahmed", "secret123").status_code == 200


def test_staff_cannot_manage_users(anon_client):
    owner = make_owner_and_log_in(anon_client)
    anon_client.post("/api/v1/users", json=NEW_USER, headers=owner)
    token = login(anon_client, "ahmed", "secret123").json()["access_token"]
    staff = {"Authorization": f"Bearer {token}"}
    assert anon_client.get("/api/v1/users", headers=staff).status_code == 403
    assert anon_client.get("/api/v1/members", headers=staff).status_code == 200


def test_switched_off_user_cannot_log_in(anon_client):
    owner = make_owner_and_log_in(anon_client)
    anon_client.post("/api/v1/users", json=NEW_USER, headers=owner)
    anon_client.put("/api/v1/users/ahmed", json={"is_active": False}, headers=owner)
    assert login(anon_client, "ahmed", "secret123").status_code == 401


def test_owner_cannot_lock_themselves_out(anon_client):
    owner = make_owner_and_log_in(anon_client)
    response = anon_client.put(
        "/api/v1/users/boss", json={"is_active": False}, headers=owner
    )
    assert response.status_code == 400


def test_duplicate_username_gives_409(client):
    client.post("/api/v1/users", json=NEW_USER)
    assert client.post("/api/v1/users", json=NEW_USER).status_code == 409