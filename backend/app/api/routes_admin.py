from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_admin
from app.models.profile_models import Profile, ProfileStatus
from app.schemas.profile_schemas import ProfileOut, AdminModerateIn
from app.services import profile_service, search_service

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])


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
    profile.status = payload.status
    profile.rejection_reason = payload.rejection_reason if payload.status == ProfileStatus.REJECTED else None
    db.commit()
    db.refresh(profile)
    search_service.index_profile(profile)
    return profile_service.to_out(profile)
