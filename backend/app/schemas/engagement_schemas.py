from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel

from app.schemas.profile_schemas import ProfileCardOut


class ViewerOut(BaseModel):
    profile: ProfileCardOut
    view_count: int
    last_viewed_at: datetime


class ViewersSummaryOut(BaseModel):
    total_viewers: int
    viewers: Optional[List[ViewerOut]] = None  # None for free tier - see routes_profiles.list_my_viewers


class CompatibilityOut(BaseModel):
    score: float
    max_score: int
    percentage: int
    factors: Dict[str, Optional[float]]
    gana_a: str
    gana_b: str
    gana_points: int
    nadi_a: str
    nadi_b: str
    nadi_dosha: bool
    nadi_points: int
    manglik_mismatch: bool
    note: str
