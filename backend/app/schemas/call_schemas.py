from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel

from app.schemas.profile_schemas import ProfileCardOut


class CallLogOut(BaseModel):
    id: UUID
    call_type: str
    status: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    outgoing: bool
    other_profile: Optional[ProfileCardOut] = None
