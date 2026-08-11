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
from datetime import date, datetime, timedelta
from typing import Optional

import requests
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.choices import PLAN_TIERS
from app.core.config import settings
from app.models.payment_models import Order
from app.models.profile_models import Profile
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
    _activate_plan(user, plan_tier, plan)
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
    _activate_plan(user, plan_tier, plan)
    db.commit()
    db.refresh(order)
    return order


def _activate_plan(user: User, plan_tier: str, plan: dict) -> None:
    now = datetime.utcnow()
    current_expiry = user.plan_expires_at if (user.plan_expires_at and user.plan_expires_at > now) else now
    user.plan_tier = plan_tier
    user.plan_expires_at = current_expiry + timedelta(days=plan["duration_days"])
    user.is_premium = True
    user.premium_since = user.premium_since or now
    user.phone_reveal_credits = (user.phone_reveal_credits or 0) + plan["phone_credits"]
    user.email_reveal_credits = (user.email_reveal_credits or 0) + plan["email_credits"]
    user.message_credits = (user.message_credits or 0) + plan["message_credits"]


def grant_comp_plan(user: User, plan_tier: str) -> None:
    """Admin-granted premium (no purchase, no Order row - see
    routes_admin.set_premium) - activates exactly like a real purchase
    would, so the member gets real credits and an expiry instead of a
    bare is_premium flag with nothing to spend and no expiry to lapse."""
    plan = _get_plan(plan_tier)
    _activate_plan(user, plan_tier, plan)


def revoke_premium(user: User) -> None:
    """Counterpart to grant_comp_plan(). Leaves any credit balance as-is
    (matching how real-purchase credits are never clawed back) - but
    since is_premium gates all credit-spending, nothing is usable until
    premium is granted again."""
    user.is_premium = False
    user.plan_tier = "free"
    user.plan_expires_at = None
    user.premium_since = None


def list_orders(db: Session, user_id):
    return db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()


def get_payment_summary(db: Session) -> dict:
    """Revenue rollups for the admin payment dashboard. All Order rows
    represent completed charges (simulated or real) - there's no
    pending/failed state recorded, so summing amount_inr is a true
    revenue total, not a "requested" total."""
    now = datetime.utcnow()
    today_start = datetime(now.year, now.month, now.day)
    week_start = today_start - timedelta(days=today_start.weekday())
    month_start = datetime(now.year, now.month, 1)
    year_start = datetime(now.year, 1, 1)

    def sum_since(since: datetime) -> int:
        return db.query(func.coalesce(func.sum(Order.amount_inr), 0)).filter(Order.created_at >= since).scalar()

    total_all_time = db.query(func.coalesce(func.sum(Order.amount_inr), 0)).scalar()
    total_transactions = db.query(func.count(Order.id)).scalar()

    since_30 = now - timedelta(days=29)
    rows = (
        db.query(func.date(Order.created_at).label("day"), func.coalesce(func.sum(Order.amount_inr), 0))
        .filter(Order.created_at >= since_30)
        .group_by("day")
        .all()
    )
    amounts_by_day = {d.isoformat() if isinstance(d, date) else str(d): a for d, a in rows}
    today = now.date()
    revenue_last_30_days = [
        {"date": (today - timedelta(days=i)).isoformat(), "amount_inr": amounts_by_day.get((today - timedelta(days=i)).isoformat(), 0)}
        for i in range(29, -1, -1)
    ]

    revenue_by_plan = {
        plan_tier: {"count": count, "amount_inr": amount}
        for plan_tier, count, amount in (
            db.query(Order.plan_tier, func.count(Order.id), func.coalesce(func.sum(Order.amount_inr), 0))
            .group_by(Order.plan_tier)
            .all()
        )
    }

    return {
        "total_today": sum_since(today_start),
        "total_this_week": sum_since(week_start),
        "total_this_month": sum_since(month_start),
        "total_this_year": sum_since(year_start),
        "total_all_time": total_all_time,
        "total_transactions": total_transactions,
        "revenue_last_30_days": revenue_last_30_days,
        "revenue_by_plan": revenue_by_plan,
    }


def list_all_orders(
    db: Session, q: Optional[str] = None, plan_tier: Optional[str] = None, gateway: Optional[str] = None,
    date_from: Optional[datetime] = None, date_to: Optional[datetime] = None,
    page: int = 1, page_size: int = 50,
):
    """Every payment across every member, joined with the paying user and
    their profile name - for the admin payments table (not to be confused
    with list_orders(), which is one member's own order history)."""
    query = db.query(Order, User, Profile).join(User, Order.user_id == User.id).outerjoin(Profile, Profile.user_id == User.id)
    if q:
        like = f"%{q}%"
        query = query.filter((User.email.ilike(like)) | (Profile.full_name.ilike(like)))
    if plan_tier:
        query = query.filter(Order.plan_tier == plan_tier)
    if gateway:
        query = query.filter(Order.gateway == gateway)
    if date_from:
        query = query.filter(Order.created_at >= date_from)
    if date_to:
        query = query.filter(Order.created_at <= date_to)
    total = query.count()
    rows = query.order_by(Order.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return total, rows


def apply_plan_expiry(user: User) -> None:
    """Downgrade to free if the plan has lapsed - called on read (see
    deps.get_current_user) rather than a cron job, since this is a demo
    app with no scheduler; a real deployment would also run this as a
    periodic job so search boosts etc. don't linger past expiry."""
    if user.plan_tier != "free" and user.plan_expires_at and user.plan_expires_at < datetime.utcnow():
        user.plan_tier = "free"
        user.is_premium = False
