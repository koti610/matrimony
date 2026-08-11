from tests.conftest import register_and_login, create_profile, approve_profile, admin_token, TINY_PNG_BYTES


def test_verification_request_and_admin_approval(client, unique_email):
    token = register_and_login(client, unique_email)
    profile = create_profile(client, token, "Verify Me", "male")
    approve_profile(client, profile["id"])

    resp = client.post(
        "/api/profiles/me/verification/request", headers={"Authorization": f"Bearer {token}"},
        files={"document": ("id.png", TINY_PNG_BYTES, "image/png")},
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["verification_status"] == "pending"
    assert resp.json()["verification_document_url"]

    admin = admin_token(client)
    resp = client.get("/api/admin/verifications", headers={"Authorization": f"Bearer {admin}"})
    assert resp.status_code == 200
    assert any(p["id"] == profile["id"] for p in resp.json())

    resp = client.post(
        f"/api/admin/profiles/{profile['id']}/verify", params={"approve": True}, headers={"Authorization": f"Bearer {admin}"},
    )
    assert resp.status_code == 200
    assert resp.json()["is_verified"] is True
    assert resp.json()["verification_status"] == "verified"


def test_non_admin_cannot_access_admin_routes(client, unique_email):
    token = register_and_login(client, unique_email)
    resp = client.get("/api/admin/profiles", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 403


def test_admin_can_grant_premium(client, unique_email):
    token = register_and_login(client, unique_email)
    profile = create_profile(client, token, "Premium Candidate", "male")

    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.json()["is_premium"] is False

    admin = admin_token(client)
    resp = client.post(
        f"/api/admin/profiles/{profile['id']}/premium", params={"is_premium": True}, headers={"Authorization": f"Bearer {admin}"},
    )
    assert resp.status_code == 200

    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.json()["is_premium"] is True


def test_viewers_gated_behind_premium(client, unique_email):
    owner_token = register_and_login(client, f"owner-{unique_email}")
    owner_profile = create_profile(client, owner_token, "Viewed Profile", "female")
    approve_profile(client, owner_profile["id"])

    viewer_token = register_and_login(client, f"viewer-{unique_email}")
    create_profile(client, viewer_token, "Casual Viewer", "male")
    client.get(f"/api/profiles/{owner_profile['id']}", headers={"Authorization": f"Bearer {viewer_token}"})

    resp = client.get("/api/profiles/me/viewers", headers={"Authorization": f"Bearer {owner_token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_viewers"] == 1
    assert body["viewers"] is None  # free tier - identities hidden

    admin = admin_token(client)
    client.post(
        f"/api/admin/profiles/{owner_profile['id']}/premium", params={"is_premium": True},
        headers={"Authorization": f"Bearer {admin}"},
    )
    resp = client.get("/api/profiles/me/viewers", headers={"Authorization": f"Bearer {owner_token}"})
    assert resp.json()["viewers"] is not None
    assert resp.json()["viewers"][0]["profile"]["full_name"] == "Casual Viewer"
