from app.core.config import settings
from tests.conftest import register_and_login, create_profile, approve_profile


def _setup_pair(client, unique_email):
    a_email = f"a-{unique_email}"
    a_token = register_and_login(client, a_email)
    a_profile = create_profile(client, a_token, "Interest Sender", "male")
    approve_profile(client, a_profile["id"])

    b_email = f"b-{unique_email}"
    b_token = register_and_login(client, b_email)
    b_profile = create_profile(client, b_token, "Interest Receiver", "female")
    approve_profile(client, b_profile["id"])
    return (a_token, a_profile), (b_token, b_profile)


def test_interest_accept_then_message_flow(client, unique_email):
    (a_token, a_profile), (b_token, b_profile) = _setup_pair(client, unique_email)

    resp = client.post("/api/interests", json={"to_profile_id": b_profile["id"]}, headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 201
    interest = resp.json()
    assert interest["status"] == "pending"

    # Can't message before acceptance.
    resp = client.post("/api/messages", json={"to_profile_id": b_profile["id"], "body": "hi"}, headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 422

    resp = client.post(f"/api/interests/{interest['id']}/accept", headers={"Authorization": f"Bearer {b_token}"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "accepted"

    resp = client.post("/api/messages", json={"to_profile_id": b_profile["id"], "body": "Hello!"}, headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 201

    resp = client.get(f"/api/messages/thread/{b_profile['id']}", headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 200
    assert len(resp.json()["results"]) == 1
    assert resp.json()["has_more"] is False


def test_stranger_cannot_message_without_accepted_interest(client, unique_email):
    (a_token, a_profile), (b_token, b_profile) = _setup_pair(client, unique_email)
    resp = client.post("/api/messages", json={"to_profile_id": b_profile["id"], "body": "hi"}, headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 422


def test_free_tier_daily_interest_limit(client, unique_email, monkeypatch):
    monkeypatch.setattr(settings, "FREE_TIER_DAILY_INTEREST_LIMIT", 1)

    a_email = f"limit-{unique_email}"
    a_token = register_and_login(client, a_email)
    create_profile(client, a_token, "Limited Sender", "male")

    targets = []
    for i in range(2):
        t_email = f"target{i}-{unique_email}"
        t_token = register_and_login(client, t_email)
        p = create_profile(client, t_token, f"Target {i}", "female")
        approve_profile(client, p["id"])
        targets.append(p)

    resp = client.post("/api/interests", json={"to_profile_id": targets[0]["id"]}, headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 201

    resp = client.post("/api/interests", json={"to_profile_id": targets[1]["id"]}, headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 422
    assert "Premium" in resp.json()["detail"]
