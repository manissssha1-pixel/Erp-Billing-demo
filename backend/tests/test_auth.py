def test_login_success(client, create_user):
    create_user(email="admin@test.local", password="Admin@123", role_name="Admin")

    response = client.post("/api/v1/auth/login", json={"email": "admin@test.local", "password": "Admin@123"})

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "admin@test.local"
    assert body["user"]["role"] == "Admin"


def test_login_with_wrong_password_is_rejected(client, create_user):
    create_user(email="admin@test.local", password="Admin@123", role_name="Admin")

    response = client.post("/api/v1/auth/login", json={"email": "admin@test.local", "password": "wrong-password"})

    assert response.status_code == 401


def test_login_with_unknown_email_is_rejected(client):
    response = client.post("/api/v1/auth/login", json={"email": "nobody@test.local", "password": "whatever"})

    assert response.status_code == 401


def test_me_requires_authentication(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_me_returns_current_user(client, login_as):
    headers = login_as(role_name="Finance", email="finance@test.local")

    response = client.get("/api/v1/auth/me", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "finance@test.local"
    assert body["role"] == "Finance"
