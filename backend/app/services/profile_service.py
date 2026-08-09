import io
from datetime import date, datetime
from typing import Optional

from fastapi import UploadFile
from PIL import Image
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.text_utils import normalize_free_text
from app.models.contact_reveal_models import ContactReveal
from app.models.profile_models import Profile, ProfileStatus
from app.models.user_models import User
from app.schemas.profile_schemas import ProfileCardOut, ProfileOut
from app.services import search_service, storage_service, moderation_service
from app.services.moderation_service import ModerationError


class ProfileError(Exception):
    pass


def _is_boosted(profile: Profile) -> bool:
    return bool(profile.boost_until and profile.boost_until > datetime.utcnow())


_NORMALIZED_TEXT_FIELDS = ("city", "caste", "sub_caste")


def compute_age(dob: Optional[date]) -> Optional[int]:
    if dob is None:
        return None
    today = date.today()
    years = today.year - dob.year
    if (today.month, today.day) < (dob.month, dob.day):
        years -= 1
    return years


def to_out(profile: Profile) -> ProfileOut:
    out = ProfileOut.model_validate(profile, from_attributes=True)
    out.age = compute_age(profile.date_of_birth)
    out.is_premium = bool(profile.user and profile.user.is_premium)
    out.is_boosted = _is_boosted(profile)
    return out


def primary_photo_url(profile: Profile) -> Optional[str]:
    for p in profile.photos or []:
        if p.get("is_primary"):
            return p.get("url")
    return (profile.photos or [{}])[0].get("url") if profile.photos else None


def to_card(profile: Profile) -> ProfileCardOut:
    return ProfileCardOut(
        id=profile.id, full_name=profile.full_name, age=compute_age(profile.date_of_birth),
        height_cm=profile.height_cm, religion=profile.religion, caste=profile.caste,
        mother_tongue=profile.mother_tongue, city=profile.city, state=profile.state,
        highest_education=profile.highest_education, occupation=profile.occupation,
        marital_status=profile.marital_status, primary_photo=primary_photo_url(profile),
        photo_privacy=profile.photo_privacy, is_verified=bool(profile.is_verified), is_boosted=_is_boosted(profile),
    )


def card_from_es_hit(hit: dict) -> ProfileCardOut:
    return ProfileCardOut(
        id=hit["profile_id"], full_name=hit["full_name"], age=hit.get("age"),
        height_cm=hit.get("height_cm"), religion=hit.get("religion"), caste=hit.get("caste"),
        mother_tongue=hit.get("mother_tongue"), city=hit.get("city"), state=hit.get("state"),
        highest_education=hit.get("highest_education"), occupation=hit.get("occupation"),
        marital_status=hit.get("marital_status"), primary_photo=hit.get("primary_photo"),
        photo_privacy=hit.get("photo_privacy") or "all_members", is_verified=bool(hit.get("is_verified")),
        is_boosted=bool(hit.get("is_boosted")),
    )


def get_profile_or_404(db: Session, profile_id) -> Profile:
    profile = db.get(Profile, profile_id)
    if profile is None:
        raise ProfileError("Profile not found.")
    return profile


def create_or_update_profile(db: Session, user_id, payload: dict, existing: Optional[Profile]) -> Profile:
    try:
        moderation_service.check_text(payload.get("about_me"))
    except ModerationError as exc:
        raise ProfileError(str(exc))
    for field in _NORMALIZED_TEXT_FIELDS:
        if field in payload:
            payload[field] = normalize_free_text(payload[field])
    if existing is None:
        profile = Profile(user_id=user_id, photos=[], **payload)
        db.add(profile)
    else:
        for field, value in payload.items():
            setattr(existing, field, value)
        # Editing a profile after rejection puts it back in the review
        # queue rather than silently staying rejected or auto-approving.
        if existing.status == ProfileStatus.REJECTED:
            existing.status = ProfileStatus.PENDING
            existing.rejection_reason = None
        profile = existing
    db.commit()
    db.refresh(profile)
    search_service.index_profile(profile)
    return profile


def save_photo(profile: Profile, file: UploadFile, content: bytes) -> str:
    if len(content) > settings.UPLOAD_MAX_BYTES:
        raise ProfileError(f"Photo exceeds the {settings.UPLOAD_MAX_BYTES // (1024*1024)}MB limit.")
    ext = (file.filename or "").rsplit(".", 1)[-1].lower() if "." in (file.filename or "") else ""
    if f".{ext}" not in (".jpg", ".jpeg", ".png", ".webp"):
        raise ProfileError("Only JPG, PNG, or WEBP photos are allowed.")

    # Validate in-memory before it ever touches storage: rejects anything
    # that isn't actually a valid image (a renamed non-image file won't
    # decode), regardless of whether storage ends up being local disk or S3.
    try:
        Image.open(io.BytesIO(content)).verify()
    except Exception:
        raise ProfileError("That file isn't a valid image.")

    try:
        moderation_service.check_photo(content)
    except ModerationError as exc:
        raise ProfileError(str(exc))

    return storage_service.get_provider().save(profile.id, file.filename or "photo", content)


def add_photo(db: Session, profile: Profile, url: str, is_primary: bool) -> Profile:
    photos = list(profile.photos or [])
    if is_primary or not photos:
        for p in photos:
            p["is_primary"] = False
        photos.append({"url": url, "is_primary": True})
    else:
        photos.append({"url": url, "is_primary": False})
    profile.photos = photos
    db.commit()
    db.refresh(profile)
    search_service.index_profile(profile)
    return profile


def remove_photo(db: Session, profile: Profile, url: str) -> Profile:
    photos = [p for p in (profile.photos or []) if p.get("url") != url]
    if photos and not any(p.get("is_primary") for p in photos):
        photos[0]["is_primary"] = True
    profile.photos = photos
    db.commit()
    db.refresh(profile)
    storage_service.get_provider().delete(url)
    search_service.index_profile(profile)
    return profile


def spend_contact_credit(db: Session, viewer: User, profile: Profile, owner_allows: bool) -> tuple:
    """Reveals `profile`'s phone/email to `viewer`, spending one credit per
    contact type the first time - re-viewing an already-unlocked profile
    is free. Free members (is_premium False) never see either, regardless
    of `owner_allows` or leftover credits - see routes_profiles.view_profile.
    Returns (phone_or_none, email_or_none)."""
    if not owner_allows or not viewer.is_premium or profile.user is None:
        return None, None

    reveal = db.query(ContactReveal).filter_by(viewer_user_id=viewer.id, target_profile_id=profile.id).first()
    if reveal is None:
        reveal = ContactReveal(viewer_user_id=viewer.id, target_profile_id=profile.id)
        db.add(reveal)

    phone_value = None
    if profile.user.phone:
        if reveal.revealed_phone:
            phone_value = profile.user.phone
        elif viewer.phone_reveal_credits > 0:
            viewer.phone_reveal_credits -= 1
            reveal.revealed_phone = True
            phone_value = profile.user.phone

    email_value = None
    if profile.user.email:
        if reveal.revealed_email:
            email_value = profile.user.email
        elif viewer.email_reveal_credits > 0:
            viewer.email_reveal_credits -= 1
            reveal.revealed_email = True
            email_value = profile.user.email

    db.commit()
    return phone_value, email_value
