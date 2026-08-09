from tests.conftest import register_and_login, create_profile, admin_token


def test_delete_account_requires_correct_password(client, unique_email):
    token = register_and_login(client, unique_email)
    resp = client.request("DELETE", "/api/auth/me", json={"password": "WrongPassword123"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401

    # Account must still exist and work.
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200


def test_delete_account_removes_everything(client, unique_email):
    token = register_and_login(client, unique_email)
    create_profile(client, token, "Delete Me", "male")

    resp = client.request("DELETE", "/api/auth/me", json={"password": "Passw0rd123"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 204

    # Token is now dead - the user row is gone.
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401

    # Can register fresh with the same email.
    token2 = register_and_login(client, unique_email)
    assert token2


def test_admin_can_list_and_suspend_users(client, unique_email):
    token = register_and_login(client, unique_email)
    admin = admin_token(client)
    headers = {"Authorization": f"Bearer {admin}"}

    resp = client.get("/api/admin/users", params={"q": unique_email}, headers=headers)
    assert resp.status_code == 200
    users = resp.json()
    assert any(u["email"] == unique_email for u in users)
    target = next(u for u in users if u["email"] == unique_email)
    assert target["is_active"] is True

    resp = client.post(f"/api/admin/users/{target['id']}/suspend", params={"is_active": False}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False

    # Suspended user is immediately locked out, even with a still-valid token.
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401

    # And can't log back in either.
    resp = client.post("/api/auth/login", json={"email": unique_email, "password": "Passw0rd123"})
    assert resp.status_code == 403

    # Reactivate.
    resp = client.post(f"/api/admin/users/{target['id']}/suspend", params={"is_active": True}, headers=headers)
    assert resp.status_code == 200
    resp = client.post("/api/auth/login", json={"email": unique_email, "password": "Passw0rd123"})
    assert resp.status_code == 200


def test_admin_cannot_suspend_admin_or_self(client, unique_email):
    admin = admin_token(client)
    headers = {"Authorization": f"Bearer {admin}"}
    me = client.get("/api/auth/me", headers=headers).json()

    resp = client.post(f"/api/admin/users/{me['id']}/suspend", params={"is_active": False}, headers=headers)
    assert resp.status_code == 422
