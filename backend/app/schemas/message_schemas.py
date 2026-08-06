from datetime import datetime
from uuid import UUID
from pydantic import BaseModel

from app.schemas.profile_schemas import ProfileCardOut


class MessageCreateIn(BaseModel):
    to_profile_id: UUID
    body: str


class MessageOut(BaseModel):
    id: UUID
    from_profile_id: UUID
    to_profile_id: UUID
    body: str
    is_read: bool
    created_at: datetime


class ThreadOut(BaseModel):
    """One row per person you've messaged with - the messaging inbox list."""
    profile: ProfileCardOut
    last_message: str
    last_message_at: datetime
    unread_count: int
