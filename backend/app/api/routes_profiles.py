from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.models.profile_models import Profile, ProfileStatus
from app.schemas.profile_schemas import ProfileCreate, ProfileUpdate, ProfileOut
from app.services import profile_service, interest_service
from app.services.profile_service import ProfileError

router = APIRouter(prefix="/api/profiles", tags=["profiles"])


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


@router.get("/{profile_id}", response_model=ProfileOut)
def view_profile(profile_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.get(Profile, profile_id)
    if profile is None or (profile.status != ProfileStatus.APPROVED and profile.user_id != user.id and not user.is_admin):
        raise HTTPException(404, "Profile not found.")

    out = profile_service.to_out(profile)
    is_owner = profile.user_id == user.id
    if not is_owner and profile.photo_privacy == "connections_only":
        viewer_profile_id = user.profile.id if user.profile else None
        connected = viewer_profile_id and interest_service.are_connected(db, viewer_profile_id, profile.id)
        if not connected:
            out.photos = []
    return out
