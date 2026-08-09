from tests.conftest import register_and_login, admin_token


def test_get_vapid_public_key(client):
    resp = client.get("/api/push/vapid-public-key")
    assert resp.status_code == 200
    assert len(resp.json()["public_key"]) > 20


def test_push_subscribe_and_unsubscribe(client, unique_email):
    token = register_and_login(client, unique_email)
    headers = {"Authorization": f"Bearer {token}"}
    endpoint = f"https://fcm.googleapis.com/fcm/send/fake-{unique_email}"

    resp = client.post("/api/push/subscribe", json={
        "endpoint": endpoint, "p256dh_key": "fake_p256dh_key_value", "auth_key": "fake_auth_key",
    }, headers=headers)
    assert resp.status_code == 204

    # Re-subscribing the same endpoint (e.g. browser re-registers) should upsert, not error.
    resp = client.post("/api/push/subscribe", json={
        "endpoint": endpoint, "p256dh_key": "updated_key", "auth_key": "fake_auth_key",
    }, headers=headers)
    assert resp.status_code == 204

    resp = client.request("DELETE", "/api/push/subscribe", params={"endpoint": endpoint}, headers=headers)
    assert resp.status_code == 204


def test_contact_form_submission_and_admin_view(client):
    resp = client.post("/api/contact", json={
        "name": "Test Visitor", "email": "visitor@example.com", "subject": "Question about plans", "message": "How do I upgrade?",
    })
    assert resp.status_code == 201
    assert resp.json()["is_resolved"] is False
    msg_id = resp.json()["id"]

    admin = admin_token(client)
    headers = {"Authorization": f"Bearer {admin}"}
    resp = client.get("/api/admin/contact-messages", headers=headers)
    assert resp.status_code == 200
    assert any(m["id"] == msg_id for m in resp.json())

    resp = client.post(f"/api/admin/contact-messages/{msg_id}/resolve", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["is_resolved"] is True


def test_contact_form_requires_all_fields(client):
    resp = client.post("/api/contact", json={"name": "X", "email": "not-an-email", "subject": "S", "message": "M"})
    assert resp.status_code == 422
