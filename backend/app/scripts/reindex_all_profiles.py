"""Rebuilds the Elasticsearch index from Postgres (the source of truth).
Run after a mapping change (new indexed field) so existing profiles pick
up the new field, or any time the index and Postgres drift.

    docker compose exec backend python -m app.scripts.reindex_all_profiles
"""
from app.core.database import SessionLocal
from app.models import user_models  # noqa: F401 - Profile.user relationship needs User registered first
from app.models.profile_models import Profile
from app.services import search_service


def run() -> None:
    db = SessionLocal()
    try:
        profiles = db.query(Profile).all()
        for p in profiles:
            search_service.index_profile(p)
        print(f"Reindexed {len(profiles)} profile(s).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
