from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.schemas.message_schemas import MessageCreateIn, MessageOut, ThreadListOut, MessageListOut
from app.services import message_service, notification_service
from app.services.message_service import MessageError

router = APIRouter(prefix="/api/messages", tags=["messages"])

THREAD_PAGE_SIZE = 50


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


@router.get("/threads", response_model=ThreadListOut)
def list_threads(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=50),
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    profile_id = _require_profile(user)
    total, rows = message_service.list_threads(db, profile_id, page, page_size)
    return ThreadListOut(total=total, page=page, page_size=page_size, results=rows)


@router.get("/thread/{other_profile_id}", response_model=MessageListOut)
def get_thread(
    other_profile_id: str, before: Optional[datetime] = Query(None),
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    profile_id = _require_profile(user)
    # Fetch one extra row to know whether there's more history to page
    # through, without a separate count query.
    msgs = message_service.get_thread(db, profile_id, other_profile_id, before=before, limit=THREAD_PAGE_SIZE + 1)
    has_more = len(msgs) > THREAD_PAGE_SIZE
    if has_more:
        msgs = msgs[1:]
    return MessageListOut(has_more=has_more, results=msgs)
