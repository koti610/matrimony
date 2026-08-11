import re

from app.services import otp_service
from tests.conftest import register_and_login


def _capture_last_code(monkeypatch) -> list:
    sent = []

    def fake_send(to, subject, body):
        sent.append((to, subject, body))

    monkeypatch.setattr(otp_service.email_service, "send_email", fake_send)
    return sent


def _extract_code(body: str) -> str:
    match = re.search(r"\b(\d{6})\b", body)
    assert match, f"no 6-digit code found in: {body}"
    return match.group(1)


def test_email_verification_flow(client, unique_email, monkeypatch):
    sent = _capture_last_code(monkeypatch)
    token = register_and_login(client, unique_email)
    headers = {"Authorization": f"Bearer {token}"}

    assert len(sent) == 1  # register auto-sends a verify-email OTP
    code = _extract_code(sent[-1][2])

    resp = client.post("/api/auth/otp/verify", json={"code": "000000"}, headers=headers)
    assert resp.status_code in (400, 422)  # wrong code rejected

    resp = client.post("/api/auth/otp/verify", json={"code": code}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email_verified"] is True


def test_otp_request_rejected_once_verified(client, unique_email, monkeypatch):
    sent = _capture_last_code(monkeypatch)
    token = register_and_login(client, unique_email)
    headers = {"Authorization": f"Bearer {token}"}
    code = _extract_code(sent[-1][2])
    client.post("/api/auth/otp/verify", json={"code": code}, headers=headers)

    resp = client.post("/api/auth/otp/request", headers=headers)
    assert resp.status_code == 400


def test_forgot_password_unknown_email_still_returns_204(client):
    resp = client.post("/api/auth/password/forgot", json={"email": "nobody@telugumatrimonydemo.com"})
    assert resp.status_code == 204  # never reveals whether the account exists


def test_password_reset_flow(client, unique_email, monkeypatch):
    sent = _capture_last_code(monkeypatch)
    register_and_login(client, unique_email)

    resp = client.post("/api/auth/password/forgot", json={"email": unique_email})
    assert resp.status_code == 204
    code = _extract_code(sent[-1][2])

    resp = client.post("/api/auth/password/reset", json={"email": unique_email, "code": code, "new_password": "NewPassw0rd123"})
    assert resp.status_code == 200

    resp = client.post("/api/auth/login", json={"email": unique_email, "password": "NewPassw0rd123"})
    assert resp.status_code == 200

    resp = client.post("/api/auth/login", json={"email": unique_email, "password": "Passw0rd123"})
    assert resp.status_code == 401
