from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_admin, get_current_user
from app.models.payment_models import Order
from app.models.profile_models import Profile, ProfileStatus
from app.models.safety_models import ReportStatus
from app.models.user_models import User
from app.schemas.profile_schemas import ProfileOut, AdminModerateIn
from app.schemas.safety_schemas import ReportOut, ReportResolveIn
from app.schemas.analytics_schemas import AnalyticsOut
from app.schemas.auth_schemas import UserAdminOut
from app.schemas.payment_schemas import AdminOrderOut, AdminPaymentRowOut, AdminPaymentsPageOut, PaymentSummaryOut
from app.services import profile_service, search_service, safety_service, analytics_service, referral_service, payment_service
from app.services.safety_service import SafetyError

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])


def _user_admin_out(user: User, db: Session) -> UserAdminOut:
    profile = user.profile
    totals = (
        db.query(func.coalesce(func.sum(Order.amount_inr), 0), func.max(Order.created_at))
        .filter(Order.user_id == user.id)
        .one()
    )
    total_paid_inr, last_payment_at = totals
    return UserAdminOut(
        id=user.id, email=user.email, phone=user.phone, is_admin=user.is_admin, is_active=user.is_active,
        email_verified=user.email_verified, phone_verified=user.phone_verified,
        is_premium=user.is_premium, plan_tier=user.plan_tier, plan_expires_at=user.plan_expires_at,
        total_paid_inr=total_paid_inr, last_payment_at=last_payment_at,
        created_at=user.created_at, profile_id=profile.id if profile else None,
        profile_full_name=profile.full_name if profile else None,
        profile_status=profile.status.value if profile else None,
    )


@router.get("/analytics", response_model=AnalyticsOut)
def get_analytics(db: Session = Depends(get_db)):
    return analytics_service.get_dashboard(db)


@router.get("/payments/summary", response_model=PaymentSummaryOut)
def payments_summary(db: Session = Depends(get_db)):
    return payment_service.get_payment_summary(db)


@router.get("/payments", response_model=AdminPaymentsPageOut)
def list_payments(
    q: Optional[str] = Query(None, description="Search by email or profile name"),
    plan_tier: Optional[str] = Query(None), gateway: Optional[str] = Query(None),
    date_from: Optional[datetime] = Query(None), date_to: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    total, rows = payment_service.list_all_orders(
        db, q=q, plan_tier=plan_tier, gateway=gateway, date_from=date_from, date_to=date_to,
        page=page, page_size=page_size,
    )
    out_rows = [
        AdminPaymentRowOut(
            id=o.id, user_id=u.id, user_email=u.email,
            profile_id=p.id if p else None, profile_full_name=p.full_name if p else None,
            plan_tier=o.plan_tier, amount_inr=o.amount_inr, duration_days=o.duration_days,
            status=o.status, gateway=o.gateway, gateway_order_id=o.gateway_order_id, gateway_payment_id=o.gateway_payment_id,
            created_at=o.created_at,
        )
        for o, u, p in rows
    ]
    return AdminPaymentsPageOut(total=total, rows=out_rows)


@router.get("/users", response_model=List[UserAdminOut])
def list_users(
    q: Optional[str] = Query(None, description="Search by email or phone"),
    page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(User)
    if q:
        like = f"%{q}%"
        query = query.filter((User.email.ilike(like)) | (User.phone.ilike(like)))
    rows = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return [_user_admin_out(u, db) for u in rows]


@router.get("/users/{user_id}/orders", response_model=List[AdminOrderOut])
def list_user_orders(user_id: str, db: Session = Depends(get_db)):
    if db.get(User, user_id) is None:
        raise HTTPException(404, "User not found.")
    return payment_service.list_orders(db, user_id)


@router.post("/users/{user_id}/suspend", response_model=UserAdminOut)
def set_user_active(
    user_id: str, is_active: bool,
    db: Session = Depends(get_db), admin: User = Depends(get_current_user),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(404, "User not found.")
    if target.is_admin:
        raise HTTPException(422, "Can't suspend an admin account.")
    if target.id == admin.id:
        raise HTTPException(422, "You can't suspend your own account.")
    target.is_active = is_active
    db.commit()
    db.refresh(target)
    return _user_admin_out(target, db)


@router.get("/profiles", response_model=List[ProfileOut])
def list_profiles(status: Optional[ProfileStatus] = Query(None), db: Session = Depends(get_db)):
    q = db.query(Profile)
    if status:
        q = q.filter(Profile.status == status)
    rows = q.order_by(Profile.created_at.desc()).all()
    return [profile_service.to_out(p) for p in rows]


@router.post("/profiles/{profile_id}/moderate", response_model=ProfileOut)
def moderate_profile(profile_id: str, payload: AdminModerateIn, db: Session = Depends(get_db)):
    profile = db.get(Profile, profile_id)
    if profile is None:
        raise HTTPException(404, "Profile not found.")
    was_approved_before = profile.status == ProfileStatus.APPROVED
    profile.status = payload.status
    profile.rejection_reason = payload.rejection_reason if payload.status == ProfileStatus.REJECTED else None
    db.commit()
    db.refresh(profile)
    search_service.index_profile(profile)

    if payload.status == ProfileStatus.APPROVED and not was_approved_before and profile.user:
        referral_service.grant_referral_reward(db, profile.user)

    return profile_service.to_out(profile)


@router.get("/verifications", response_model=List[ProfileOut])
def list_verification_requests(db: Session = Depends(get_db)):
    rows = db.query(Profile).filter(Profile.verification_status == "pending").order_by(Profile.created_at.desc()).all()
    return [profile_service.to_out(p) for p in rows]


@router.post("/profiles/{profile_id}/verify", response_model=ProfileOut)
def set_verification(profile_id: str, approve: bool, db: Session = Depends(get_db)):
    profile = db.get(Profile, profile_id)
    if profile is None:
        raise HTTPException(404, "Profile not found.")
    profile.verification_status = "verified" if approve else "rejected"
    profile.is_verified = approve
    db.commit()
    db.refresh(profile)
    search_service.index_profile(profile)
    return profile_service.to_out(profile)


@router.post("/profiles/{profile_id}/premium", response_model=ProfileOut)
def set_premium(profile_id: str, is_premium: bool, db: Session = Depends(get_db)):
    profile = db.get(Profile, profile_id)
    if profile is None or profile.user is None:
        raise HTTPException(404, "Profile not found.")
    if is_premium:
        payment_service.grant_comp_plan(profile.user, "gold")
    else:
        payment_service.revoke_premium(profile.user)
    db.commit()
    db.refresh(profile)
    return profile_service.to_out(profile)


@router.get("/reports", response_model=List[ReportOut])
def list_reports(status: Optional[ReportStatus] = Query(None), db: Session = Depends(get_db)):
    rows = safety_service.list_reports(db, status)
    out = []
    for r in rows:
        reporter = db.get(Profile, r.reporter_profile_id)
        reported = db.get(Profile, r.reported_profile_id)
        out.append(ReportOut(
            id=r.id, reporter_profile_id=r.reporter_profile_id, reported_profile_id=r.reported_profile_id,
            reason=r.reason, details=r.details, status=r.status, created_at=r.created_at,
            reporter=profile_service.to_card(reporter) if reporter else None,
            reported=profile_service.to_card(reported) if reported else None,
        ))
    return out


@router.post("/reports/{report_id}/resolve", response_model=ReportOut)
def resolve_report(report_id: str, payload: ReportResolveIn, db: Session = Depends(get_db)):
    try:
        r = safety_service.resolve_report(db, report_id, payload.status)
    except SafetyError as exc:
        raise HTTPException(404, str(exc))
    reporter = db.get(Profile, r.reporter_profile_id)
    reported = db.get(Profile, r.reported_profile_id)
    return ReportOut(
        id=r.id, reporter_profile_id=r.reporter_profile_id, reported_profile_id=r.reported_profile_id,
        reason=r.reason, details=r.details, status=r.status, created_at=r.created_at,
        reporter=profile_service.to_card(reporter) if reporter else None,
        reported=profile_service.to_card(reported) if reported else None,
    )
