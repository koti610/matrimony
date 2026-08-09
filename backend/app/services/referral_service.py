from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.user_models import User

REWARD_DAYS = 7
REWARD_TIER = "gold"


def grant_referral_reward(db: Session, referred_user: User) -> None:
    """Called once, the first time a referred user's profile gets
    admin-approved (see routes_admin.moderate_profile) - rewards the
    referrer with REWARD_DAYS of REWARD_TIER, stacking on top of
    whatever plan they already have (mirrors payment_service.charge's
    stacking behavior so a referral reward and a real purchase compose
    the same way)."""
    if not referred_user.referred_by_user_id:
        return
    referrer = db.get(User, referred_user.referred_by_user_id)
    if referrer is None:
        return

    now = datetime.utcnow()
    current_expiry = referrer.plan_expires_at if (referrer.plan_expires_at and referrer.plan_expires_at > now) else now
    if referrer.plan_tier == "free":
        referrer.plan_tier = REWARD_TIER
    referrer.plan_expires_at = current_expiry + timedelta(days=REWARD_DAYS)
    referrer.is_premium = True
    referrer.premium_since = referrer.premium_since or now
    db.commit()
