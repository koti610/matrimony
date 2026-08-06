from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.schemas.profile_schemas import SearchFiltersIn, SearchResultOut
from app.services import search_service, profile_service, safety_service

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("/profiles", response_model=SearchResultOut)
def search_profiles(filters: SearchFiltersIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile is None:
        raise HTTPException(422, "Create your profile before searching for matches.")
    filters.page = max(1, filters.page)
    filters.page_size = min(50, max(1, filters.page_size))
    excluded = safety_service.mutually_blocked_profile_ids(db, user.profile.id)
    result = search_service.search_profiles(
        filters, user.profile.gender.value, exclude_profile_id=user.profile.id, exclude_profile_ids=excluded,
    )
    cards = [profile_service.card_from_es_hit(h) for h in result["hits"]]
    return SearchResultOut(total=result["total"], page=filters.page, page_size=filters.page_size, results=cards)
