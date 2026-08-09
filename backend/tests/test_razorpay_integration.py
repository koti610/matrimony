import hashlib
import hmac

from app.core.config import settings
from app.services import payment_service
from tests.conftest import register_and_login


class _FakeResponse:
    def __init__(self, ok, data, text=""):
        self.ok = ok
        self._data = data
        self.text = text or str(data)

    def json(self):
        return self._data


def _configure_test_keys(monkeypatch):
    monkeypatch.setattr(settings, "RAZORPAY_KEY_ID", "rzp_test_fake_key_id")
    monkeypatch.setattr(settings, "RAZORPAY_KEY_SECRET", "fake_test_secret")


def test_checkout_uses_simulated_mode_when_no_keys_configured(client, unique_email):
    token = register_and_login(client, unique_email)
    resp = client.post("/api/payments/checkout", json={"plan_tier": "gold"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 201
    assert resp.json()["mode"] == "simulated"


def test_checkout_switches_to_razorpay_when_keys_configured(client, unique_email, monkeypatch):
    _configure_test_keys(monkeypatch)
    monkeypatch.setattr(
        payment_service.requests, "post",
        lambda *a, **k: _FakeResponse(True, {"id": "order_fake123", "amount": 99900, "currency": "INR"}),
    )
    token = register_and_login(client, unique_email)
    resp = client.post("/api/payments/checkout", json={"plan_tier": "gold"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["mode"] == "razorpay"
    assert body["razorpay_order_id"] == "order_fake123"
    assert body["razorpay_key_id"] == "rzp_test_fake_key_id"
    assert body["order"] is None  # nothing activated yet - that's /verify's job

    # Plan must NOT be active yet - payment hasn't been verified.
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).json()
    assert me["plan_tier"] == "free"


def test_verify_activates_plan_with_valid_signature(client, unique_email, monkeypatch):
    _configure_test_keys(monkeypatch)
    token = register_and_login(client, unique_email)
    headers = {"Authorization": f"Bearer {token}"}

    order_id, payment_id = "order_fake456", "pay_fake456"
    signature = hmac.new(b"fake_test_secret", f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()

    resp = client.post("/api/payments/verify", json={
        "plan_tier": "diamond", "razorpay_order_id": order_id,
        "razorpay_payment_id": payment_id, "razorpay_signature": signature,
    }, headers=headers)
    assert resp.status_code == 200, resp.text
    assert resp.json()["plan_tier"] == "diamond"
    assert resp.json()["order"]["gateway"] == "razorpay"

    me = client.get("/api/auth/me", headers=headers).json()
    assert me["plan_tier"] == "diamond"


def test_verify_rejects_forged_signature(client, unique_email, monkeypatch):
    _configure_test_keys(monkeypatch)
    token = register_and_login(client, unique_email)
    resp = client.post("/api/payments/verify", json={
        "plan_tier": "gold", "razorpay_order_id": "order_x", "razorpay_payment_id": "pay_x",
        "razorpay_signature": "not-the-real-signature",
    }, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 422

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).json()
    assert me["plan_tier"] == "free"  # forged signature must not activate anything
