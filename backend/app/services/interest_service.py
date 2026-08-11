from datetime import datetime, timedelta

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.interest_models import Interest, InterestStatus, Shortlist
from app.models.profile_models import Profile
from app.services import safety_service


class InterestError(Exception):
    pass


def daily_interest_count(db: Session, from_profile_id) -> int:
    since = datetime.utcnow() - timedelta(hours=24)
    return db.query(Interest).filter(Interest.from_profile_id == from_profile_id, Interest.created_at >= since).count()


def send_interest(db: Session, from_profile_id, to_profile_id, is_premium: bool = False) -> Interest:
    if from_profile_id == to_profile_id:
        raise InterestError("You can't send interest to your own profile.")
    if db.get(Profile, to_profile_id) is None:
        raise InterestError("Profile not found.")
    if safety_service.is_blocked_either_way(db, from_profile_id, to_profile_id):
        raise InterestError("You can't send interest to this profile.")
    if not is_premium and daily_interest_count(db, from_profile_id) >= settings.FREE_TIER_DAILY_INTEREST_LIMIT:
        raise InterestError(
            f"Free members can send up to {settings.FREE_TIER_DAILY_INTEREST_LIMIT} interests per day. Upgrade to Premium for unlimited."
        )

    existing = db.query(Interest).filter(
        Interest.from_profile_id == from_profile_id, Interest.to_profile_id == to_profile_id,
    ).first()
    if existing:
        if existing.status == InterestStatus.WITHDRAWN:
            existing.status = InterestStatus.PENDING
            db.commit()
            db.refresh(existing)
            return existing
        raise InterestError(f"Interest already {existing.status.value}.")

    # If the other profile already sent US interest, sending it back is
    # exactly an acceptance - mirrors how every matrimony site treats it.
    reverse = db.query(Interest).filter(
        Interest.from_profile_id == to_profile_id, Interest.to_profile_id == from_profile_id,
        Interest.status == InterestStatus.PENDING,
    ).first()
    if reverse:
        reverse.status = InterestStatus.ACCEPTED
        db.commit()
        db.refresh(reverse)
        return reverse

    interest = Interest(from_profile_id=from_profile_id, to_profile_id=to_profile_id, status=InterestStatus.PENDING)
    db.add(interest)
    db.commit()
    db.refresh(interest)
    return interest


def respond_to_interest(db: Session, profile_id, interest_id, accept: bool) -> Interest:
    interest = db.get(Interest, interest_id)
    if interest is None or interest.to_profile_id != profile_id:
        raise InterestError("Interest not found.")
    if interest.status != InterestStatus.PENDING:
        raise InterestError(f"Interest already {interest.status.value}.")
    interest.status = InterestStatus.ACCEPTED if accept else InterestStatus.DECLINED
    db.commit()
    db.refresh(interest)
    return interest


def withdraw_interest(db: Session, profile_id, interest_id) -> Interest:
    interest = db.get(Interest, interest_id)
    if interest is None or interest.from_profile_id != profile_id:
        raise InterestError("Interest not found.")
    interest.status = InterestStatus.WITHDRAWN
    db.commit()
    db.refresh(interest)
    return interest


def _paginate(q, page: int, page_size: int):
    total = q.count()
    rows = q.order_by(Interest.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return total, rows


def list_received(db: Session, profile_id, status=None, page: int = 1, page_size: int = 20):
    q = db.query(Interest).filter(Interest.to_profile_id == profile_id)
    if status:
        q = q.filter(Interest.status == status)
    return _paginate(q, page, page_size)


def list_sent(db: Session, profile_id, status=None, page: int = 1, page_size: int = 20):
    q = db.query(Interest).filter(Interest.from_profile_id == profile_id)
    if status:
        q = q.filter(Interest.status == status)
    return _paginate(q, page, page_size)


def are_connected(db: Session, profile_a, profile_b) -> bool:
    """True once either side has accepted the other's interest -
    messaging is gated on this."""
    return db.query(Interest).filter(
        Interest.status == InterestStatus.ACCEPTED,
        or_(
            (Interest.from_profile_id == profile_a) & (Interest.to_profile_id == profile_b),
            (Interest.from_profile_id == profile_b) & (Interest.to_profile_id == profile_a),
        ),
    ).first() is not None


def add_shortlist(db: Session, owner_profile_id, target_profile_id) -> Shortlist:
    if owner_profile_id == target_profile_id:
        raise InterestError("You can't shortlist your own profile.")
    existing = db.query(Shortlist).filter(
        Shortlist.owner_profile_id == owner_profile_id, Shortlist.target_profile_id == target_profile_id,
    ).first()
    if existing:
        return existing
    row = Shortlist(owner_profile_id=owner_profile_id, target_profile_id=target_profile_id)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def remove_shortlist(db: Session, owner_profile_id, target_profile_id) -> None:
    db.query(Shortlist).filter(
        Shortlist.owner_profile_id == owner_profile_id, Shortlist.target_profile_id == target_profile_id,
    ).delete()
    db.commit()


def list_shortlist(db: Session, owner_profile_id, page: int = 1, page_size: int = 20):
    q = db.query(Shortlist).filter(Shortlist.owner_profile_id == owner_profile_id)
    total = q.count()
    rows = q.order_by(Shortlist.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return total, rows
