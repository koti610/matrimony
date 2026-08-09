import time

from tests.conftest import register_and_login, create_profile, approve_profile, admin_token, solve_captcha


def test_recommendations_returns_ranked_matches(client, unique_email):
    male_token = register_and_login(client, f"a-{unique_email}")
    create_profile(client, male_token, "Rec Seeker", "male", pref_religion=["Hindu"])

    female_token = register_and_login(client, f"b-{unique_email}")
    female_profile = create_profile(client, female_token, "Rec Target", "female", religion="Hindu")
    approve_profile(client, female_profile["id"])

    time.sleep(1)
    resp = client.get("/api/search/recommendations", headers={"Authorization": f"Bearer {male_token}"})
    assert resp.status_code == 200
    names = [r["full_name"] for r in resp.json()]
    assert "Rec Target" in names


def test_referral_reward_granted_on_first_approval(client, unique_email):
    referrer_email = f"referrer-{unique_email}"
    referrer_token = register_and_login(client, referrer_email)
    create_profile(client, referrer_token, "Referrer", "male")
    referrer_code = client.get("/api/auth/me", headers={"Authorization": f"Bearer {referrer_token}"}).json()["referral_code"]

    resp = client.post("/api/auth/register", json={
        "email": f"referred-{unique_email}", "password": "Passw0rd123", "accepted_terms": True,
        "referral_code": referrer_code, **solve_captcha(client),
    })
    assert resp.status_code == 201
    referred_token = resp.json()["access_token"]
    referred_profile = create_profile(client, referred_token, "Referred Member", "female")

    admin = admin_token(client)
    resp = client.post(
        f"/api/admin/profiles/{referred_profile['id']}/moderate", json={"status": "approved"},
        headers={"Authorization": f"Bearer {admin}"},
    )
    assert resp.status_code == 200

    referrer_me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {referrer_token}"}).json()
    assert referrer_me["plan_tier"] == "gold"
    assert referrer_me["is_premium"] is True
