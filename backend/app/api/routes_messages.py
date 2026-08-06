from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.schemas.message_schemas import MessageCreateIn, MessageOut, ThreadOut
from app.services import message_service, notification_service
from app.services.message_service import MessageError

router = APIRouter(prefix="/api/messages", tags=["messages"])


def _require_profile(user: User) -> str:
    if user.profile is None:
        raise HTTPException(422, "Create your profile first.")
    return user.profile.id


@router.post("", response_model=MessageOut, status_code=201)
def send_message(payload: MessageCreateIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    try:
        msg = message_service.send_message(db, profile_id, payload.to_profile_id, payload.body)
    except MessageError as exc:
        raise HTTPException(422, str(exc))
    notification_service.notify_new_message(db, msg)
    return msg


@router.get("/threads", response_model=List[ThreadOut])
def list_threads(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    return message_service.list_threads(db, profile_id)


@router.get("/thread/{other_profile_id}", response_model=List[MessageOut])
def get_thread(other_profile_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    return message_service.get_thread(db, profile_id, other_profile_id)
