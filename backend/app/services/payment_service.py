"""SIMULATED billing. There is no real payment gateway wired in here -
charge() always succeeds and records an Order with status
"simulated_success". This exists to give the checkout flow, plan
gating, and admin visibility the same shape they'd have against a real
gateway, so wiring up Razorpay/Stripe later is a matter of replacing
charge()'s body with a real API call (and handling real failure/webhook
cases) rather than restructuring the app. See DEPLOYMENT.md.

PAYMENT_PROVIDER=simulated is the only mode implemented - there is no
"real" branch to flip to yet, unlike email/SMS/storage's provider
pattern, precisely because faking a payment gateway integration would
be worse than being explicit that none exists.
"""
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.core.choices import PLAN_TIERS
from app.models.payment_models import Order
from app.models.user_models import User


class PaymentError(Exception):
    pass


def charge(db: Session, user: User, plan_tier: str) -> Order:
    plan = PLAN_TIERS.get(plan_tier)
    if plan is None:
        raise PaymentError(f"Unknown plan '{plan_tier}'.")

    order = Order(
        user_id=user.id, plan_tier=plan_tier, amount_inr=plan["amount_inr"],
        duration_days=plan["duration_days"], status="simulated_success",
    )
    db.add(order)

    now = datetime.utcnow()
    current_expiry = user.plan_expires_at if (user.plan_expires_at and user.plan_expires_at > now) else now
    user.plan_tier = plan_tier
    user.plan_expires_at = current_expiry + timedelta(days=plan["duration_days"])
    user.is_premium = True
    user.premium_since = user.premium_since or now

    db.commit()
    db.refresh(order)
    return order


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
