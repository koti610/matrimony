from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import require_admin
from app.core.rate_limit import limiter
from app.models.contact_models import ContactMessage
from app.schemas.contact_schemas import ContactMessageIn, ContactMessageOut
from app.services import email_service

router = APIRouter(prefix="/api/contact", tags=["contact"])


@router.post("", response_model=ContactMessageOut, status_code=201)
@limiter.limit(settings.RATE_LIMIT_CONTACT)
def submit_contact_message(request: Request, payload: ContactMessageIn, db: Session = Depends(get_db)):
    msg = ContactMessage(name=payload.name, email=payload.email, subject=payload.subject, message=payload.message)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    email_service.send_email(
        settings.DEFAULT_ADMIN_EMAIL, f"[Contact] {payload.subject}",
        f"From: {payload.name} <{payload.email}>\n\n{payload.message}",
    )
    return msg


admin_router = APIRouter(prefix="/api/admin/contact-messages", tags=["admin"], dependencies=[Depends(require_admin)])


@admin_router.get("", response_model=List[ContactMessageOut])
def list_contact_messages(db: Session = Depends(get_db)):
    return db.query(ContactMessage).order_by(ContactMessage.is_resolved, ContactMessage.created_at.desc()).all()


@admin_router.post("/{message_id}/resolve", response_model=ContactMessageOut)
def resolve_contact_message(message_id: str, db: Session = Depends(get_db)):
    msg = db.get(ContactMessage, message_id)
    if msg is None:
        raise HTTPException(404, "Message not found.")
    msg.is_resolved = True
    db.commit()
    db.refresh(msg)
    return msg
