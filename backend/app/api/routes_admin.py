from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_admin
from app.models.profile_models import Profile, ProfileStatus
from app.models.safety_models import ReportStatus
from app.schemas.profile_schemas import ProfileOut, AdminModerateIn
from app.schemas.safety_schemas import ReportOut, ReportResolveIn
from app.schemas.analytics_schemas import AnalyticsOut
from app.services import profile_service, search_service, safety_service, analytics_service, referral_service
from app.services.safety_service import SafetyError

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/analytics", response_model=AnalyticsOut)
def get_analytics(db: Session = Depends(get_db)):
    return analytics_service.get_dashboard(db)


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
    profile.user.is_premium = is_premium
    profile.user.premium_since = datetime.utcnow() if is_premium else None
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
