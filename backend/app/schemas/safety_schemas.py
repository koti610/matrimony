from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.safety_models import ReportStatus
from app.schemas.profile_schemas import ProfileCardOut


class BlockOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime
    profile: ProfileCardOut


class ReportIn(BaseModel):
    reason: str
    details: Optional[str] = None


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    reporter_profile_id: UUID
    reported_profile_id: UUID
    reason: str
    details: Optional[str] = None
    status: ReportStatus
    created_at: datetime
    reporter: Optional[ProfileCardOut] = None
    reported: Optional[ProfileCardOut] = None


class ReportResolveIn(BaseModel):
    status: ReportStatus
