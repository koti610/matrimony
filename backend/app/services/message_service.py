from sqlalchemy import or_, and_, func
from sqlalchemy.orm import Session

from app.models.message_models import Message
from app.models.profile_models import Profile
from app.models.user_models import User
from app.services import interest_service, profile_service, safety_service


class MessageError(Exception):
    pass


def send_message(db: Session, user: User, to_profile_id, body: str) -> Message:
    from_profile_id = user.profile.id
    if from_profile_id == to_profile_id:
        raise MessageError("You can't message yourself.")
    if safety_service.is_blocked_either_way(db, from_profile_id, to_profile_id):
        raise MessageError("You can't message this profile.")
    if not interest_service.are_connected(db, from_profile_id, to_profile_id):
        raise MessageError("You can only message a profile once interest has been accepted on either side.")
    if not body.strip():
        raise MessageError("Message can't be empty.")
    if not user.is_premium:
        raise MessageError("Messaging is a paid membership feature - upgrade to a plan to start chatting.")
    if user.message_credits <= 0:
        raise MessageError("You've used all your message credits - upgrade or renew your plan for more.")
    user.message_credits -= 1
    msg = Message(from_profile_id=from_profile_id, to_profile_id=to_profile_id, body=body.strip())
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def get_thread(db: Session, profile_id, other_profile_id, before=None, limit: int = 50, mark_read: bool = True):
    """Cursor-paginated: returns up to `limit` messages older than `before`
    (or the most recent `limit` if `before` is None), oldest-first for
    display. Only marks the thread read on the initial load (before=None)
    - re-marking on every "load earlier" click would be redundant writes."""
    q = db.query(Message).filter(
        or_(
            and_(Message.from_profile_id == profile_id, Message.to_profile_id == other_profile_id),
            and_(Message.from_profile_id == other_profile_id, Message.to_profile_id == profile_id),
        )
    )
    if before is not None:
        q = q.filter(Message.created_at < before)
    msgs = q.order_by(Message.created_at.desc()).limit(limit).all()
    msgs.reverse()

    if mark_read and before is None:
        unread = db.query(Message).filter(
            Message.from_profile_id == other_profile_id, Message.to_profile_id == profile_id, Message.is_read.is_(False),
        ).all()
        for m in unread:
            m.is_read = True
        if unread:
            db.commit()
    return msgs


def list_threads(db: Session, profile_id, page: int = 1, page_size: int = 20):
    """One row per person messaged with, most recent first - the inbox."""
    partner_ids = set()
    for m in db.query(Message).filter(or_(Message.from_profile_id == profile_id, Message.to_profile_id == profile_id)).all():
        partner_ids.add(m.to_profile_id if m.from_profile_id == profile_id else m.from_profile_id)

    threads = []
    for partner_id in partner_ids:
        last = db.query(Message).filter(
            or_(
                and_(Message.from_profile_id == profile_id, Message.to_profile_id == partner_id),
                and_(Message.from_profile_id == partner_id, Message.to_profile_id == profile_id),
            )
        ).order_by(Message.created_at.desc()).first()
        unread_count = db.query(func.count(Message.id)).filter(
            Message.from_profile_id == partner_id, Message.to_profile_id == profile_id, Message.is_read.is_(False),
        ).scalar()
        partner_profile = db.get(Profile, partner_id)
        if partner_profile is None or last is None:
            continue
        threads.append({
            "profile": profile_service.to_card(partner_profile),
            "last_message": last.body, "last_message_at": last.created_at, "unread_count": unread_count or 0,
        })
    threads.sort(key=lambda t: t["last_message_at"], reverse=True)
    total = len(threads)
    start = (page - 1) * page_size
    return total, threads[start:start + page_size]
