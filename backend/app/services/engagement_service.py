from datetime import datetime

from sqlalchemy.orm import Session

from app.models.engagement_models import ProfileView


def record_view(db: Session, viewer_profile_id, viewed_profile_id) -> None:
    if viewer_profile_id == viewed_profile_id:
        return
    row = db.query(ProfileView).filter(
        ProfileView.viewer_profile_id == viewer_profile_id, ProfileView.viewed_profile_id == viewed_profile_id,
    ).first()
    if row:
        row.view_count += 1
        row.last_viewed_at = datetime.utcnow()
    else:
        db.add(ProfileView(viewer_profile_id=viewer_profile_id, viewed_profile_id=viewed_profile_id))
    db.commit()


def viewer_count(db: Session, profile_id) -> int:
    return db.query(ProfileView).filter(ProfileView.viewed_profile_id == profile_id).count()


def list_viewers(db: Session, profile_id, limit: int = 50):
    return (
        db.query(ProfileView)
        .filter(ProfileView.viewed_profile_id == profile_id)
        .order_by(ProfileView.last_viewed_at.desc())
        .limit(limit)
        .all()
    )
