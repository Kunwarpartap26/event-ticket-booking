USER = {"name": "Asha", "email": "asha@example.com", "password": "Str0ng@pass"}


def test_register_returns_user_without_password(client):
    response = client.post("/api/auth/register", json={**USER, "role": "admin"})

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == USER["email"]
    assert body["role"] == "user"
    assert "password" not in body and "password_hash" not in body


def test_register_duplicate_email_returns_409(client):
    client.post("/api/auth/register", json=USER)
    response = client.post("/api/auth/register", json=USER)

    assert response.status_code == 409


def test_login_returns_bearer_token(client):
    client.post("/api/auth/register", json=USER)
    response = client.post(
        "/api/auth/login",
        json={"email": USER["email"], "password": USER["password"]},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_wrong_password_returns_401(client):
    client.post("/api/auth/register", json=USER)
    response = client.post(
        "/api/auth/login", json={"email": USER["email"], "password": "Wrong@123"}
    )

    assert response.status_code == 401


def test_me_returns_logged_in_user(client, user):
    response = client.get("/api/auth/me", headers=user)

    assert response.json()["role"] == "user"
    assert client.get("/api/auth/me").status_code == 401
