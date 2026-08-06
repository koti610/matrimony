import time

from tests.conftest import register_and_login, create_profile, approve_profile, admin_token


def _setup_pair(client, unique_email):
    a_token = register_and_login(client, f"a-{unique_email}")
    a_profile = create_profile(client, a_token, "Blocker", "male")
    approve_profile(client, a_profile["id"])

    b_token = register_and_login(client, f"b-{unique_email}")
    b_profile = create_profile(client, b_token, "Blocked Target", "female")
    approve_profile(client, b_profile["id"])
    return (a_token, a_profile), (b_token, b_profile)


def test_block_prevents_interest_and_hides_from_search(client, unique_email):
    (a_token, a_profile), (b_token, b_profile) = _setup_pair(client, unique_email)

    resp = client.post(f"/api/profiles/{b_profile['id']}/block", headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 201

    resp = client.post("/api/interests", json={"to_profile_id": b_profile["id"]}, headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 422

    time.sleep(1)
    resp = client.post("/api/search/profiles", json={"page": 1, "page_size": 20}, headers={"Authorization": f"Bearer {a_token}"})
    names = [r["full_name"] for r in resp.json()["results"]]
    assert "Blocked Target" not in names

    resp = client.delete(f"/api/profiles/{b_profile['id']}/block", headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 204


def test_report_profile_and_admin_resolves_it(client, unique_email):
    (a_token, a_profile), (b_token, b_profile) = _setup_pair(client, unique_email)

    resp = client.post(
        f"/api/profiles/{b_profile['id']}/report", json={"reason": "fake_profile", "details": "seems fake"},
        headers={"Authorization": f"Bearer {a_token}"},
    )
    assert resp.status_code == 201
    report = resp.json()
    assert report["status"] == "pending"

    admin = admin_token(client)
    resp = client.get("/api/admin/reports", params={"status": "pending"}, headers={"Authorization": f"Bearer {admin}"})
    assert resp.status_code == 200
    assert any(r["id"] == report["id"] for r in resp.json())

    resp = client.post(
        f"/api/admin/reports/{report['id']}/resolve", json={"status": "actioned"},
        headers={"Authorization": f"Bearer {admin}"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "actioned"


def test_cannot_report_own_profile(client, unique_email):
    token = register_and_login(client, unique_email)
    profile = create_profile(client, token, "Self Reporter", "male")
    resp = client.post(
        f"/api/profiles/{profile['id']}/report", json={"reason": "other"}, headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422
