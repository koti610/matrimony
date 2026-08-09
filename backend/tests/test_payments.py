from tests.conftest import register_and_login, create_profile


def test_list_plans(client):
    resp = client.get("/api/payments/plans")
    assert resp.status_code == 200
    tiers = {p["tier"] for p in resp.json()}
    assert tiers == {"gold", "diamond", "platinum"}


def test_checkout_activates_plan_and_records_order(client, unique_email):
    token = register_and_login(client, unique_email)
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.post("/api/payments/checkout", json={"plan_tier": "gold"}, headers=headers)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["plan_tier"] == "gold"
    assert body["order"]["status"] == "simulated_success"

    me = client.get("/api/auth/me", headers=headers).json()
    assert me["plan_tier"] == "gold"
    assert me["is_premium"] is True

    orders = client.get("/api/payments/orders", headers=headers).json()
    assert len(orders) == 1
    assert orders[0]["plan_tier"] == "gold"


def test_checkout_unknown_plan_rejected(client, unique_email):
    token = register_and_login(client, unique_email)
    resp = client.post("/api/payments/checkout", json={"plan_tier": "not_a_plan"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 422


def test_boost_requires_diamond_or_platinum(client, unique_email):
    token = register_and_login(client, unique_email)
    headers = {"Authorization": f"Bearer {token}"}
    create_profile(client, token, "Boost Candidate", "male")

    resp = client.post("/api/profiles/me/boost", headers=headers)
    assert resp.status_code == 402  # still on free plan

    client.post("/api/payments/checkout", json={"plan_tier": "diamond"}, headers=headers)
    resp = client.post("/api/profiles/me/boost", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["is_boosted"] is True
