from datetime import date, datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.interest_models import Interest
from app.models.message_models import Message
from app.models.profile_models import Profile, ProfileStatus, Gender
from app.models.safety_models import Report, ReportStatus
from app.models.user_models import User


def get_dashboard(db: Session) -> dict:
    total_users = db.query(func.count(User.id)).scalar()
    total_profiles = db.query(func.count(Profile.id)).scalar()

    profiles_by_status = {s.value: 0 for s in ProfileStatus}
    for status, count in db.query(Profile.status, func.count(Profile.id)).group_by(Profile.status).all():
        profiles_by_status[status.value if hasattr(status, "value") else status] = count

    gender_breakdown = {g.value: 0 for g in Gender}
    for gender, count in db.query(Profile.gender, func.count(Profile.id)).group_by(Profile.gender).all():
        gender_breakdown[gender.value if hasattr(gender, "value") else gender] = count

    verified_count = db.query(func.count(Profile.id)).filter(Profile.is_verified.is_(True)).scalar()
    premium_count = db.query(func.count(User.id)).filter(User.is_premium.is_(True)).scalar()
    total_interests = db.query(func.count(Interest.id)).scalar()
    total_messages = db.query(func.count(Message.id)).scalar()
    pending_reports = db.query(func.count(Report.id)).filter(Report.status == ReportStatus.PENDING).scalar()

    since = datetime.utcnow() - timedelta(days=29)
    rows = (
        db.query(func.date(User.created_at).label("day"), func.count(User.id))
        .filter(User.created_at >= since)
        .group_by("day")
        .all()
    )
    counts_by_day = {d.isoformat() if isinstance(d, date) else str(d): c for d, c in rows}
    today = datetime.utcnow().date()
    signups_last_30_days = [
        {"date": (today - timedelta(days=i)).isoformat(), "count": counts_by_day.get((today - timedelta(days=i)).isoformat(), 0)}
        for i in range(29, -1, -1)
    ]

    return {
        "total_users": total_users,
        "total_profiles": total_profiles,
        "profiles_by_status": profiles_by_status,
        "gender_breakdown": gender_breakdown,
        "verified_count": verified_count,
        "premium_count": premium_count,
        "total_interests": total_interests,
        "total_messages": total_messages,
        "pending_reports": pending_reports,
        "signups_last_30_days": signups_last_30_days,
    }
