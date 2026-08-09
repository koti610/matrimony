"""One-off: grant reveal/message credits to members who were already on a
paid plan before the credit system existed (migration e935a11760ce added
the columns defaulting to 0 for everyone, including existing premium
members - without this, their plan looked active but had nothing to
spend). Safe to re-run: only touches users still sitting at 0/0/0.

Run via: docker compose exec backend python -m app.scripts.backfill_existing_premium_credits
"""
from app.core.choices import PLAN_TIERS
from app.core.database import SessionLocal
from app.models.profile_models import Profile  # noqa: F401 - resolves User.profile relationship
from app.models.user_models import User


def run():
    db = SessionLocal()
    try:
        rows = db.query(User).filter(
            User.plan_tier != "free",
            User.phone_reveal_credits == 0,
            User.email_reveal_credits == 0,
            User.message_credits == 0,
        ).all()
        for user in rows:
            plan = PLAN_TIERS.get(user.plan_tier)
            if plan is None:
                continue
            user.phone_reveal_credits = plan["phone_credits"]
            user.email_reveal_credits = plan["email_credits"]
            user.message_credits = plan["message_credits"]
            print(f"Granted {user.email}: {plan['phone_credits']} phone / {plan['email_credits']} email / {plan['message_credits']} message credits ({user.plan_tier})")
        db.commit()
        print(f"Done - updated {len(rows)} user(s).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
