from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class PlanOut(BaseModel):
    tier: str
    label: str
    amount_inr: int
    duration_days: int
    phone_credits: int
    email_credits: int
    message_credits: int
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
    gateway: str
    created_at: datetime


class AdminOrderOut(OrderOut):
    """Same as OrderOut plus the gateway's own payment reference - useful
    for admins reconciling a payment against Razorpay's dashboard."""
    gateway_order_id: Optional[str] = None
    gateway_payment_id: Optional[str] = None


class CheckoutResponseOut(BaseModel):
    """POST /payments/checkout returns one of two shapes depending on
    whether a real gateway is configured:
    - mode="razorpay": razorpay_* fields are set, nothing is activated
      yet - the frontend opens Razorpay Checkout, then calls /verify.
    - mode="simulated": order/plan_expires_at are set immediately, the
      plan is already active - no further call needed."""
    mode: str
    plan_tier: str
    amount_inr: int
    razorpay_order_id: Optional[str] = None
    razorpay_key_id: Optional[str] = None
    currency: Optional[str] = None
    order: Optional[OrderOut] = None
    plan_expires_at: Optional[datetime] = None


class VerifyPaymentIn(BaseModel):
    plan_tier: str
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class VerifyPaymentOut(BaseModel):
    order: OrderOut
    plan_tier: str
    plan_expires_at: datetime


class RevenueDayOut(BaseModel):
    date: str
    amount_inr: int


class PlanRevenueOut(BaseModel):
    count: int
    amount_inr: int


class PaymentSummaryOut(BaseModel):
    total_today: int
    total_this_week: int
    total_this_month: int
    total_this_year: int
    total_all_time: int
    total_transactions: int
    revenue_last_30_days: List[RevenueDayOut]
    revenue_by_plan: Dict[str, PlanRevenueOut]


class AdminPaymentRowOut(BaseModel):
    id: UUID
    user_id: UUID
    user_email: str
    profile_id: Optional[UUID] = None
    profile_full_name: Optional[str] = None
    plan_tier: str
    amount_inr: int
    duration_days: int
    status: str
    gateway: str
    gateway_order_id: Optional[str] = None
    gateway_payment_id: Optional[str] = None
    created_at: datetime


class AdminPaymentsPageOut(BaseModel):
    total: int
    rows: List[AdminPaymentRowOut]
