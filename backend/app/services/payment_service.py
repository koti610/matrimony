"""Billing. Two modes, chosen automatically by whether Razorpay TEST
keys are configured (settings.RAZORPAY_KEY_ID/SECRET):

- Real (Razorpay test mode): create_razorpay_order() calls Razorpay's
  real Orders API; the frontend opens Razorpay's own hosted Checkout
  page; verify_and_activate() verifies the HMAC signature Razorpay
  returns and only then activates the plan. This is a genuinely real
  payment flow - test mode just means no real card network is touched.
- Simulated fallback (default, no keys set): charge_simulated()
  instantly succeeds and records an Order with gateway="simulated".

Neither mode ever asks this app's own UI for a card number - that's
always the gateway's hosted page in real mode, and simulated mode
collects nothing at all. See DEPLOYMENT.md for how to get test keys.
"""
import hashlib
import hmac
from datetime import datetime, timedelta

import requests
from sqlalchemy.orm import Session

from app.core.choices import PLAN_TIERS
from app.core.config import settings
from app.models.payment_models import Order
from app.models.user_models import User

RAZORPAY_API_BASE = "https://api.razorpay.com/v1"


class PaymentError(Exception):
    pass


def is_real_gateway_configured() -> bool:
    return bool(settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET)


def _get_plan(plan_tier: str) -> dict:
    plan = PLAN_TIERS.get(plan_tier)
    if plan is None:
        raise PaymentError(f"Unknown plan '{plan_tier}'.")
    return plan


def create_razorpay_order(plan_tier: str) -> dict:
    """Creates a real order via Razorpay's Orders API (test mode) - the
    frontend hands the returned order id to Razorpay's Checkout.js to
    open their real hosted payment page. Amount is in paise (INR x 100),
    per Razorpay's API."""
    plan = _get_plan(plan_tier)
    try:
        resp = requests.post(
            f"{RAZORPAY_API_BASE}/orders",
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET),
            json={"amount": plan["amount_inr"] * 100, "currency": "INR", "notes": {"plan_tier": plan_tier}},
            timeout=10,
        )
    except requests.RequestException as exc:
        raise PaymentError(f"Could not reach Razorpay: {exc}") from exc
    if not resp.ok:
        raise PaymentError(f"Razorpay order creation failed: {resp.text}")
    return resp.json()


def verify_and_activate(
    db: Session, user: User, plan_tier: str,
    razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str,
) -> Order:
    """Verifies Razorpay's HMAC-SHA256 signature (order_id|payment_id,
    signed with the key secret) before activating anything - this is
    what actually proves the payment happened, not just that the
    frontend claims it did. See Razorpay's payment verification docs."""
    plan = _get_plan(plan_tier)
    payload = f"{razorpay_order_id}|{razorpay_payment_id}".encode()
    expected = hmac.new(settings.RAZORPAY_KEY_SECRET.encode(), payload, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, razorpay_signature):
        raise PaymentError("Payment verification failed - signature mismatch.")

    order = Order(
        user_id=user.id, plan_tier=plan_tier, amount_inr=plan["amount_inr"], duration_days=plan["duration_days"],
        status="paid", gateway="razorpay", gateway_order_id=razorpay_order_id, gateway_payment_id=razorpay_payment_id,
    )
    db.add(order)
    _activate_plan(user, plan_tier, plan["duration_days"])
    db.commit()
    db.refresh(order)
    return order


def charge_simulated(db: Session, user: User, plan_tier: str) -> Order:
    plan = _get_plan(plan_tier)
    order = Order(
        user_id=user.id, plan_tier=plan_tier, amount_inr=plan["amount_inr"], duration_days=plan["duration_days"],
        status="simulated_success", gateway="simulated",
    )
    db.add(order)
    _activate_plan(user, plan_tier, plan["duration_days"])
    db.commit()
    db.refresh(order)
    return order


def _activate_plan(user: User, plan_tier: str, duration_days: int) -> None:
    now = datetime.utcnow()
    current_expiry = user.plan_expires_at if (user.plan_expires_at and user.plan_expires_at > now) else now
    user.plan_tier = plan_tier
    user.plan_expires_at = current_expiry + timedelta(days=duration_days)
    user.is_premium = True
    user.premium_since = user.premium_since or now


def list_orders(db: Session, user_id):
    return db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()


def apply_plan_expiry(user: User) -> None:
    """Downgrade to free if the plan has lapsed - called on read (see
    deps.get_current_user) rather than a cron job, since this is a demo
    app with no scheduler; a real deployment would also run this as a
    periodic job so search boosts etc. don't linger past expiry."""
    if user.plan_tier != "free" and user.plan_expires_at and user.plan_expires_at < datetime.utcnow():
        user.plan_tier = "free"
        user.is_premium = False
