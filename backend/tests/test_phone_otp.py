import re

from app.services import otp_service
from tests.conftest import register_and_login


def _capture_sms(monkeypatch):
    sent = []
    monkeypatch.setattr(otp_service.sms_service, "send_sms", lambda to, body: sent.append((to, body)))
    return sent


def test_phone_otp_flow(client, unique_email, monkeypatch):
    sent = _capture_sms(monkeypatch)
    token = register_and_login(client, unique_email)
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.put("/api/auth/phone", json={"phone": "+919876500001"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["phone_verified"] is False

    resp = client.post("/api/auth/otp/phone/request", headers=headers)
    assert resp.status_code == 204
    assert len(sent) == 1
    code = re.search(r"\b(\d{6})\b", sent[-1][1]).group(1)

    resp = client.post("/api/auth/otp/phone/verify", json={"code": "000000"}, headers=headers)
    assert resp.status_code == 422

    resp = client.post("/api/auth/otp/phone/verify", json={"code": code}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["phone_verified"] is True


def test_cannot_request_phone_otp_without_a_phone(client, unique_email):
    token = register_and_login(client, unique_email)
    resp = client.post("/api/auth/otp/phone/request", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 422


def test_duplicate_phone_rejected(client, unique_email):
    a_token = register_and_login(client, f"a-{unique_email}")
    b_token = register_and_login(client, f"b-{unique_email}")
    client.put("/api/auth/phone", json={"phone": "+919876500002"}, headers={"Authorization": f"Bearer {a_token}"})
    resp = client.put("/api/auth/phone", json={"phone": "+919876500002"}, headers={"Authorization": f"Bearer {b_token}"})
    assert resp.status_code == 409
