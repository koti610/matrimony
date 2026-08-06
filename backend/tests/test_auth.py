from tests.conftest import register_and_login, admin_token, solve_captcha


def test_register_and_login(client, unique_email):
    token = register_and_login(client, unique_email)
    assert token

    resp = client.post("/api/auth/login", json={"email": unique_email, "password": "Passw0rd123"})
    assert resp.status_code == 200
    assert resp.json()["user"]["email"] == unique_email
    assert resp.json()["user"]["email_verified"] is False


def test_register_duplicate_email_rejected(client, unique_email):
    register_and_login(client, unique_email)
    resp = client.post("/api/auth/register", json={
        "email": unique_email, "password": "Passw0rd123", "accepted_terms": True, **solve_captcha(client),
    })
    assert resp.status_code == 409


def test_register_weak_password_rejected(client, unique_email):
    resp = client.post("/api/auth/register", json={
        "email": unique_email, "password": "short", "accepted_terms": True, **solve_captcha(client),
    })
    assert resp.status_code == 422


def test_login_wrong_password_rejected(client, unique_email):
    register_and_login(client, unique_email)
    resp = client.post("/api/auth/login", json={"email": unique_email, "password": "WrongPass123"})
    assert resp.status_code == 401


def test_me_requires_token(client):
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401


def test_me_returns_current_user(client, unique_email):
    token = register_and_login(client, unique_email)
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == unique_email


def test_default_admin_account_works(client):
    token = admin_token(client)
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["is_admin"] is True
