from typing import Dict, List
from pydantic import BaseModel


class SignupDayOut(BaseModel):
    date: str
    count: int


class AnalyticsOut(BaseModel):
    total_users: int
    total_profiles: int
    profiles_by_status: Dict[str, int]
    gender_breakdown: Dict[str, int]
    verified_count: int
    premium_count: int
    total_interests: int
    total_messages: int
    pending_reports: int
    signups_last_30_days: List[SignupDayOut]
