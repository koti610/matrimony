"""One-off backfill for the demo accounts seeded by seed_demo_profiles.py:
adds star_nakshatra/raasi_moon_sign (so horoscope compatibility has data
to work with) and partner preferences (so match_service.composite_score
has a real basis instead of always falling back to its neutral 50%).
Not needed for real member profiles - they fill these in themselves via
the profile wizard. Safe to re-run.

    docker compose exec backend python -m app.scripts.backfill_demo_horoscope_and_preferences
"""
from app.core.database import SessionLocal
from app.models.profile_models import Profile
from app.models.user_models import User
from app.services import search_service, profile_service
from app.services.horoscope_service import NAKSHATRAS, RASHIS


def run() -> None:
    db = SessionLocal()
    try:
        rows = (
            db.query(Profile)
            .join(User, User.id == Profile.user_id)
            .filter(User.email.ilike("%.demo@telugumatrimonydemo.com"))
            .order_by(Profile.created_at)
            .all()
        )
        if not rows:
            print("No demo profiles found - run seed_demo_profiles first.")
            return

        for i, profile in enumerate(rows):
            profile.star_nakshatra = NAKSHATRAS[i % len(NAKSHATRAS)]
            profile.raasi_moon_sign = RASHIS[i % len(RASHIS)]

            age = profile_service.compute_age(profile.date_of_birth) or 28
            profile.pref_age_min = max(18, age - 5)
            profile.pref_age_max = age + 5
            profile.pref_height_min_cm = 150
            profile.pref_height_max_cm = 190
            profile.pref_marital_status = ["never_married"]
            profile.pref_religion = [profile.religion] if profile.religion else None
            profile.pref_location = profile.state or profile.city

            db.commit()
            db.refresh(profile)
            search_service.index_profile(profile)
            print(f"backfilled: {profile.full_name} - {profile.star_nakshatra}/{profile.raasi_moon_sign}, "
                  f"prefers age {profile.pref_age_min}-{profile.pref_age_max}")

        print(f"\nDone. Backfilled {len(rows)} demo profiles.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
