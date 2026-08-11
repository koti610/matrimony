from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.profile_models import Profile
from app.models.safety_models import Block, Report


class SafetyError(Exception):
    pass


def block_profile(db: Session, blocker_id, blocked_id) -> Block:
    if str(blocker_id) == str(blocked_id):
        raise SafetyError("You can't block your own profile.")
    if db.get(Profile, blocked_id) is None:
        raise SafetyError("Profile not found.")
    existing = db.query(Block).filter(
        Block.blocker_profile_id == blocker_id, Block.blocked_profile_id == blocked_id,
    ).first()
    if existing:
        return existing
    row = Block(blocker_profile_id=blocker_id, blocked_profile_id=blocked_id)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def unblock_profile(db: Session, blocker_id, blocked_id) -> None:
    db.query(Block).filter(
        Block.blocker_profile_id == blocker_id, Block.blocked_profile_id == blocked_id,
    ).delete()
    db.commit()


def list_blocked(db: Session, blocker_id):
    return db.query(Block).filter(Block.blocker_profile_id == blocker_id).order_by(Block.created_at.desc()).all()


def is_blocked_either_way(db: Session, profile_a, profile_b) -> bool:
    return db.query(Block).filter(
        or_(
            (Block.blocker_profile_id == profile_a) & (Block.blocked_profile_id == profile_b),
            (Block.blocker_profile_id == profile_b) & (Block.blocked_profile_id == profile_a),
        )
    ).first() is not None


def mutually_blocked_profile_ids(db: Session, profile_id):
    """Every profile id blocked in either direction relative to
    profile_id - a block hides both parties from each other's search
    results, not just one-way. Fed into the search exclusion filter
    (see search_service.search_profiles)."""
    blocked_by_me = db.query(Block.blocked_profile_id).filter(Block.blocker_profile_id == profile_id).all()
    blocked_me = db.query(Block.blocker_profile_id).filter(Block.blocked_profile_id == profile_id).all()
    return [str(r[0]) for r in blocked_by_me] + [str(r[0]) for r in blocked_me]


REPORT_REASONS = {"fake_profile", "inappropriate_content", "harassment", "already_married", "other"}


def report_profile(db: Session, reporter_id, reported_id, reason: str, details: str | None) -> Report:
    if str(reporter_id) == str(reported_id):
        raise SafetyError("You can't report your own profile.")
    if reason not in REPORT_REASONS:
        raise SafetyError("Invalid report reason.")
    if db.get(Profile, reported_id) is None:
        raise SafetyError("Profile not found.")
    row = Report(reporter_profile_id=reporter_id, reported_profile_id=reported_id, reason=reason, details=details)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def list_reports(db: Session, status=None):
    q = db.query(Report)
    if status:
        q = q.filter(Report.status == status)
    return q.order_by(Report.created_at.desc()).all()


def resolve_report(db: Session, report_id, status) -> Report:
    report = db.get(Report, report_id)
    if report is None:
        raise SafetyError("Report not found.")
    report.status = status
    db.commit()
    db.refresh(report)
    return report
