from tests.conftest import register_and_login


def test_login_gets_rate_limited_after_repeated_failures(client, unique_email):
    register_and_login(client, unique_email)

    statuses = []
    for _ in range(8):
        resp = client.post("/api/auth/login", json={"email": unique_email, "password": "WrongPassword123"})
        statuses.append(resp.status_code)

    assert 401 in statuses  # legitimate wrong-password rejections
    assert 429 in statuses  # rate limiter kicks in before all 8 complete
