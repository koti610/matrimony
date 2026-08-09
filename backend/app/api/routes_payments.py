from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.choices import PLAN_TIERS
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.schemas.payment_schemas import PlanOut, CheckoutIn, OrderOut, CheckoutResultOut
from app.services import payment_service
from app.services.payment_service import PaymentError

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.get("/plans", response_model=List[PlanOut])
def list_plans():
    return [PlanOut(tier=tier, **cfg) for tier, cfg in PLAN_TIERS.items()]


@router.post("/checkout", response_model=CheckoutResultOut, status_code=201)
def checkout(payload: CheckoutIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """SIMULATED checkout - no real payment is collected or charged. See
    payment_service.charge()."""
    try:
        order = payment_service.charge(db, user, payload.plan_tier)
    except PaymentError as exc:
        raise HTTPException(422, str(exc))
    return CheckoutResultOut(order=order, plan_tier=user.plan_tier, plan_expires_at=user.plan_expires_at)


@router.get("/orders", response_model=List[OrderOut])
def list_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return payment_service.list_orders(db, user.id)
