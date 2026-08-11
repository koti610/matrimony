from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.models.profile_models import Profile
from app.models.interest_models import InterestStatus
from app.schemas.interest_schemas import (
    InterestCreateIn, InterestOut, InterestListOut, ShortlistCreateIn, ShortlistOut, ShortlistListOut,
)
from app.services import interest_service, profile_service, notification_service
from app.services.interest_service import InterestError

router = APIRouter(prefix="/api/interests", tags=["interests"])


def _require_profile(user: User) -> str:
    if user.profile is None:
        raise HTTPException(422, "Create your profile first.")
    return user.profile.id


def _interest_out(db: Session, interest, viewer_profile_id) -> InterestOut:
    other_id = interest.to_profile_id if interest.from_profile_id == viewer_profile_id else interest.from_profile_id
    other = db.get(Profile, other_id)
    return InterestOut(
        id=interest.id, from_profile_id=interest.from_profile_id, to_profile_id=interest.to_profile_id,
        status=interest.status, created_at=interest.created_at, updated_at=interest.updated_at,
        profile=profile_service.to_card(other),
    )


@router.post("", response_model=InterestOut, status_code=201)
def send_interest(payload: InterestCreateIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    try:
        interest = interest_service.send_interest(db, profile_id, payload.to_profile_id, is_premium=user.is_premium)
    except InterestError as exc:
        raise HTTPException(422, str(exc))
    notification_service.notify_interest_received(db, interest)
    return _interest_out(db, interest, profile_id)


@router.post("/{interest_id}/accept", response_model=InterestOut)
def accept_interest(interest_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    try:
        interest = interest_service.respond_to_interest(db, profile_id, interest_id, accept=True)
    except InterestError as exc:
        raise HTTPException(422, str(exc))
    notification_service.notify_interest_accepted(db, interest)
    return _interest_out(db, interest, profile_id)


@router.post("/{interest_id}/decline", response_model=InterestOut)
def decline_interest(interest_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    try:
        interest = interest_service.respond_to_interest(db, profile_id, interest_id, accept=False)
    except InterestError as exc:
        raise HTTPException(422, str(exc))
    return _interest_out(db, interest, profile_id)


@router.post("/{interest_id}/withdraw", response_model=InterestOut)
def withdraw_interest(interest_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    try:
        interest = interest_service.withdraw_interest(db, profile_id, interest_id)
    except InterestError as exc:
        raise HTTPException(422, str(exc))
    return _interest_out(db, interest, profile_id)


@router.get("/received", response_model=InterestListOut)
def received(
    status: Optional[InterestStatus] = Query(None), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=50),
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    profile_id = _require_profile(user)
    total, rows = interest_service.list_received(db, profile_id, status, page, page_size)
    return InterestListOut(total=total, page=page, page_size=page_size, results=[_interest_out(db, r, profile_id) for r in rows])


@router.get("/sent", response_model=InterestListOut)
def sent(
    status: Optional[InterestStatus] = Query(None), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=50),
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    profile_id = _require_profile(user)
    total, rows = interest_service.list_sent(db, profile_id, status, page, page_size)
    return InterestListOut(total=total, page=page, page_size=page_size, results=[_interest_out(db, r, profile_id) for r in rows])


shortlist_router = APIRouter(prefix="/api/shortlist", tags=["shortlist"])


@shortlist_router.post("", response_model=ShortlistOut, status_code=201)
def add_shortlist(payload: ShortlistCreateIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    try:
        row = interest_service.add_shortlist(db, profile_id, payload.target_profile_id)
    except InterestError as exc:
        raise HTTPException(422, str(exc))
    target = db.get(Profile, row.target_profile_id)
    return ShortlistOut(id=row.id, created_at=row.created_at, profile=profile_service.to_card(target))


@shortlist_router.delete("/{target_profile_id}", status_code=204)
def remove_shortlist(target_profile_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile_id = _require_profile(user)
    interest_service.remove_shortlist(db, profile_id, target_profile_id)


@shortlist_router.get("", response_model=ShortlistListOut)
def list_shortlist(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=50),
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    profile_id = _require_profile(user)
    total, rows = interest_service.list_shortlist(db, profile_id, page, page_size)
    out = []
    for r in rows:
        target = db.get(Profile, r.target_profile_id)
        if target:
            out.append(ShortlistOut(id=r.id, created_at=r.created_at, profile=profile_service.to_card(target)))
    return ShortlistListOut(total=total, page=page, page_size=page_size, results=out)
