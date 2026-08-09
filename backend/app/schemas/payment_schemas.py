from datetime import datetime
from typing import List
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class PlanOut(BaseModel):
    tier: str
    label: str
    amount_inr: int
    duration_days: int
    perks: List[str]


class CheckoutIn(BaseModel):
    plan_tier: str


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    plan_tier: str
    amount_inr: int
    duration_days: int
    status: str
    created_at: datetime


class CheckoutResultOut(BaseModel):
    order: OrderOut
    plan_tier: str
    plan_expires_at: datetime
