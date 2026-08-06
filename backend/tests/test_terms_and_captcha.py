from tests.conftest import solve_captcha


def test_registration_requires_terms_acceptance(client, unique_email):
    resp = client.post("/api/auth/register", json={
        "email": unique_email, "password": "Passw0rd123", "accepted_terms": False, **solve_captcha(client),
    })
    assert resp.status_code == 422


def test_registration_requires_correct_captcha(client, unique_email):
    challenge = client.get("/api/auth/captcha").json()
    resp = client.post("/api/auth/register", json={
        "email": unique_email, "password": "Passw0rd123", "accepted_terms": True,
        "captcha_token": challenge["token"], "captcha_answer": "not-a-number",
    })
    assert resp.status_code == 422


def test_captcha_token_cannot_be_reused_with_forged_answer(client, unique_email):
    # A stale/foreign token should never validate regardless of answer.
    resp = client.post("/api/auth/register", json={
        "email": unique_email, "password": "Passw0rd123", "accepted_terms": True,
        "captcha_token": "not-a-real-token", "captcha_answer": "5",
    })
    assert resp.status_code == 422
