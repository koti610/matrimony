from datetime import datetime
from typing import List
from uuid import UUID
from pydantic import BaseModel, ConfigDict

from app.models.interest_models import InterestStatus
from app.schemas.profile_schemas import ProfileCardOut


class InterestCreateIn(BaseModel):
    to_profile_id: UUID


class InterestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    from_profile_id: UUID
    to_profile_id: UUID
    status: InterestStatus
    created_at: datetime
    updated_at: datetime
    profile: ProfileCardOut  # the OTHER party's card - see interest_service


class ShortlistCreateIn(BaseModel):
    target_profile_id: UUID


class ShortlistOut(BaseModel):
    id: UUID
    created_at: datetime
    profile: ProfileCardOut


class InterestListOut(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[InterestOut]


class ShortlistListOut(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[ShortlistOut]
