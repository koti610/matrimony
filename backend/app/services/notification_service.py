"""Fires an email + push notification (via email_service/push_service's
pluggable providers) when another member takes an action on your
profile. Called from the route layer (after the DB write succeeds)
rather than from the service layer, so a notification failure never
risks rolling back the actual interest/message - see
email_service.send_email's own try/except for the same reasoning one
level down."""
from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.interest_models import Interest
from app.models.message_models import Message
from app.models.profile_models import Profile
from app.models.user_models import User
from app.services import email_service, push_service


def _recipient(db: Session, profile_id) -> Optional[User]:
    profile = db.get(Profile, profile_id)
    if profile is None or profile.user is None:
        return None
    return profile.user


def notify_interest_received(db: Session, interest: Interest) -> None:
    recipient = _recipient(db, interest.to_profile_id)
    sender = db.get(Profile, interest.from_profile_id)
    if recipient is None or sender is None:
        return
    email_service.send_email(
        recipient.email, "You've received a new interest",
        f"{sender.full_name} has expressed interest in your profile on Telugu Matrimony.\n"
        f"View it at {settings.FRONTEND_URL}/interests",
    )
    push_service.notify_user(db, recipient.id, "New interest received", f"{sender.full_name} is interested in your profile.", "/interests")


def notify_interest_accepted(db: Session, interest: Interest) -> None:
    recipient = _recipient(db, interest.from_profile_id)
    accepter = db.get(Profile, interest.to_profile_id)
    if recipient is None or accepter is None:
        return
    email_service.send_email(
        recipient.email, "Your interest was accepted!",
        f"{accepter.full_name} accepted your interest. You can now message each other.\n"
        f"Start the conversation at {settings.FRONTEND_URL}/messages",
    )
    push_service.notify_user(db, recipient.id, "Interest accepted!", f"{accepter.full_name} accepted your interest.", "/messages")


def notify_new_message(db: Session, message: Message) -> None:
    recipient = _recipient(db, message.to_profile_id)
    sender = db.get(Profile, message.from_profile_id)
    if recipient is None or sender is None:
        return
    email_service.send_email(
        recipient.email, f"New message from {sender.full_name}",
        f"{sender.full_name} sent you a message on Telugu Matrimony:\n\n\"{message.body}\"\n\n"
        f"Reply at {settings.FRONTEND_URL}/messages?with={message.from_profile_id}",
    )
    push_service.notify_user(db, recipient.id, f"New message from {sender.full_name}", message.body[:120], f"/messages?with={message.from_profile_id}")
