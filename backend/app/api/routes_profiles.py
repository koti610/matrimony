from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.models.profile_models import Profile, ProfileStatus
from app.schemas.profile_schemas import ProfileCreate, ProfileUpdate, ProfileOut
from app.schemas.safety_schemas import BlockOut, ReportIn, ReportOut
from app.schemas.engagement_schemas import ViewersSummaryOut, ViewerOut, CompatibilityOut
from app.services import (
    profile_service, interest_service, safety_service, engagement_service, horoscope_service,
    search_service, match_service,
)
from app.services.profile_service import ProfileError
from app.services.safety_service import SafetyError
from app.services.horoscope_service import HoroscopeError

router = APIRouter(prefix="/api/profiles", tags=["profiles"])


def _require_profile(user: User) -> Profile:
    if user.profile is None:
        raise HTTPException(422, "Create your profile first.")
    return user.profile


@router.get("/me", response_model=ProfileOut)
def get_my_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile is None:
        raise HTTPException(404, "No profile yet - create one first.")
    return profile_service.to_out(user.profile)


@router.put("/me", response_model=ProfileOut)
def save_my_profile(payload: ProfileCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        profile = profile_service.create_or_update_profile(db, user.id, payload.model_dump(), user.profile)
    except ProfileError as exc:
        raise HTTPException(422, str(exc))
    return profile_service.to_out(profile)


@router.post("/me/photos", response_model=ProfileOut)
async def upload_photo(
    file: UploadFile = File(...), is_primary: bool = Query(False),
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    if user.profile is None:
        raise HTTPException(422, "Create your profile before uploading photos.")
    content = await file.read()
    try:
        url = profile_service.save_photo(user.profile, file, content)
        profile = profile_service.add_photo(db, user.profile, url, is_primary)
    except ProfileError as exc:
        raise HTTPException(422, str(exc))
    return profile_service.to_out(profile)


@router.delete("/me/photos", response_model=ProfileOut)
def delete_photo(url: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile is None:
        raise HTTPException(404, "No profile yet.")
    profile = profile_service.remove_photo(db, user.profile, url)
    return profile_service.to_out(profile)


@router.post("/me/verification/request", response_model=ProfileOut)
async def request_verification(
    document: UploadFile = File(...), user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    profile = _require_profile(user)
    if profile.verification_status == "verified":
        raise HTTPException(400, "Profile is already verified.")
    content = await document.read()
    try:
        url = profile_service.save_photo(profile, document, content)
    except ProfileError as exc:
        raise HTTPException(422, str(exc))
    profile.verification_document_url = url
    profile.verification_status = "pending"
    db.commit()
    db.refresh(profile)
    return profile_service.to_out(profile)


@router.get("/me/viewers", response_model=ViewersSummaryOut)
def list_my_viewers(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _require_profile(user)
    total = engagement_service.viewer_count(db, profile.id)
    if not user.is_premium:
        # Free tier sees the count as a teaser, not the identities -
        # standard "who viewed you" paywall on real matrimony sites.
        return ViewersSummaryOut(total_viewers=total, viewers=None)
    rows = engagement_service.list_viewers(db, profile.id)
    viewers = []
    for r in rows:
        viewer_profile = db.get(Profile, r.viewer_profile_id)
        if viewer_profile:
            viewers.append(ViewerOut(profile=profile_service.to_card(viewer_profile), view_count=r.view_count, last_viewed_at=r.last_viewed_at))
    return ViewersSummaryOut(total_viewers=total, viewers=viewers)


@router.get("/me/blocked", response_model=List[BlockOut])
def list_blocked(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _require_profile(user)
    rows = safety_service.list_blocked(db, profile.id)
    out = []
    for r in rows:
        target = db.get(Profile, r.blocked_profile_id)
        if target:
            out.append(BlockOut(id=r.id, created_at=r.created_at, profile=profile_service.to_card(target)))
    return out


@router.get("/{profile_id}", response_model=ProfileOut)
def view_profile(profile_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.get(Profile, profile_id)
    if profile is None or (profile.status != ProfileStatus.APPROVED and profile.user_id != user.id and not user.is_admin):
        raise HTTPException(404, "Profile not found.")

    is_owner = profile.user_id == user.id
    if not is_owner and user.profile and safety_service.is_blocked_either_way(db, user.profile.id, profile.id):
        raise HTTPException(404, "Profile not found.")

    if not is_owner and user.profile:
        engagement_service.record_view(db, user.profile.id, profile.id)

    out = profile_service.to_out(profile)
    viewer_profile_id = user.profile.id if user.profile else None
    connected = bool(viewer_profile_id) and interest_service.are_connected(db, viewer_profile_id, profile.id)

    if not is_owner and profile.photo_privacy == "connections_only" and not connected:
        out.photos = []
    if not is_owner and not user.is_admin:
        out.verification_document_url = None

    if is_owner:
        out.revealed_phone = profile.user.phone if profile.user else None
        out.revealed_email = profile.user.email if profile.user else None
    elif user.is_admin:
        # Moderation context, not a member action - same bypass as
        # verification_document_url above. Doesn't spend a credit.
        out.revealed_phone = profile.user.phone if profile.user else None
        out.revealed_email = profile.user.email if profile.user else None
    elif profile.user:
        can_reveal = (
            profile.contact_visible == "all_members"
            or (profile.contact_visible == "connections_only" and connected)
            or (profile.contact_visible == "premium_only" and user.is_premium)
        )
        out.revealed_phone, out.revealed_email = profile_service.spend_contact_credit(db, user, profile, can_reveal)

    if not is_owner and user.profile:
        try:
            out.compatibility_percentage = match_service.composite_score(user.profile, profile)
        except Exception:
            pass
    return out


@router.post("/{profile_id}/block", response_model=BlockOut, status_code=201)
def block_profile(profile_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _require_profile(user)
    try:
        row = safety_service.block_profile(db, profile.id, profile_id)
    except SafetyError as exc:
        raise HTTPException(422, str(exc))
    target = db.get(Profile, profile_id)
    return BlockOut(id=row.id, created_at=row.created_at, profile=profile_service.to_card(target))


@router.delete("/{profile_id}/block", status_code=204)
def unblock_profile(profile_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _require_profile(user)
    safety_service.unblock_profile(db, profile.id, profile_id)


@router.post("/{profile_id}/report", response_model=ReportOut, status_code=201)
def report_profile(profile_id: str, payload: ReportIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _require_profile(user)
    try:
        row = safety_service.report_profile(db, profile.id, profile_id, payload.reason, payload.details)
    except SafetyError as exc:
        raise HTTPException(422, str(exc))
    return row


@router.get("/{profile_id}/compatibility", response_model=CompatibilityOut)
def compatibility(profile_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _require_profile(user)
    other = db.get(Profile, profile_id)
    if other is None:
        raise HTTPException(404, "Profile not found.")
    try:
        result = horoscope_service.compute_compatibility(
            profile.star_nakshatra, other.star_nakshatra, profile.dosham, other.dosham,
            profile.raasi_moon_sign, other.raasi_moon_sign,
        )
    except HoroscopeError as exc:
        raise HTTPException(422, str(exc))
    return CompatibilityOut(**result)


@router.post("/me/boost", response_model=ProfileOut)
def boost_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Spotlight the profile in search for a period tied to the member's
    plan tier - a Diamond/Platinum perk, not a separate purchase."""
    profile = _require_profile(user)
    boost_days = {"diamond": 7, "platinum": 30}.get(user.plan_tier)
    if boost_days is None:
        raise HTTPException(402, "Profile boost is a Diamond or Platinum plan perk.")
    profile.boost_until = datetime.utcnow() + timedelta(days=boost_days)
    db.commit()
    db.refresh(profile)
    search_service.index_profile(profile)
    return profile_service.to_out(profile)
