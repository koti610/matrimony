from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.choices import PLAN_TIERS
from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.schemas.payment_schemas import (
    PlanOut, CheckoutIn, OrderOut, CheckoutResponseOut, VerifyPaymentIn, VerifyPaymentOut,
)
from app.services import payment_service
from app.services.payment_service import PaymentError

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.get("/plans", response_model=List[PlanOut])
def list_plans():
    return [PlanOut(tier=tier, **cfg) for tier, cfg in PLAN_TIERS.items()]


@router.post("/checkout", response_model=CheckoutResponseOut, status_code=201)
def checkout(payload: CheckoutIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Starts a checkout. If Razorpay TEST keys are configured, creates a
    real Razorpay order and returns what the frontend needs to open
    Razorpay's own hosted Checkout - nothing is activated yet, that
    happens in /verify once Razorpay confirms payment. Otherwise falls
    back to the simulated flow, which activates immediately."""
    try:
        if payment_service.is_real_gateway_configured():
            razorpay_order = payment_service.create_razorpay_order(payload.plan_tier)
            return CheckoutResponseOut(
                mode="razorpay", plan_tier=payload.plan_tier, amount_inr=razorpay_order["amount"] // 100,
                razorpay_order_id=razorpay_order["id"], razorpay_key_id=settings.RAZORPAY_KEY_ID,
                currency=razorpay_order["currency"],
            )
        order = payment_service.charge_simulated(db, user, payload.plan_tier)
        return CheckoutResponseOut(
            mode="simulated", plan_tier=user.plan_tier, amount_inr=order.amount_inr,
            order=order, plan_expires_at=user.plan_expires_at,
        )
    except PaymentError as exc:
        raise HTTPException(422, str(exc))


@router.post("/verify", response_model=VerifyPaymentOut)
def verify_payment(payload: VerifyPaymentIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Called by the frontend after Razorpay Checkout completes - verifies
    the payment really happened (HMAC signature) before activating the plan."""
    try:
        order = payment_service.verify_and_activate(
            db, user, payload.plan_tier, payload.razorpay_order_id, payload.razorpay_payment_id, payload.razorpay_signature,
        )
    except PaymentError as exc:
        raise HTTPException(422, str(exc))
    return VerifyPaymentOut(order=order, plan_tier=user.plan_tier, plan_expires_at=user.plan_expires_at)


@router.get("/orders", response_model=List[OrderOut])
def list_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return payment_service.list_orders(db, user.id)
