from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_models import User
from app.schemas.profile_schemas import SearchFiltersIn, SearchResultOut, ProfileCardOut
from app.services import search_service, profile_service, safety_service, match_service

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
    cards = []
    for hit in result["hits"]:
        card = profile_service.card_from_es_hit(hit)
        try:
            card.compatibility_percentage = match_service.composite_score(user.profile, hit)
        except Exception:
            pass
        cards.append(card)
    return SearchResultOut(total=result["total"], page=filters.page, page_size=filters.page_size, results=cards)


@router.get("/recommendations", response_model=list[ProfileCardOut])
def recommendations(limit: int = Query(10, ge=1, le=30), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """"Today's matches" - a ranked feed built from the member's own
    stated partner preferences, rather than a manual search. Pulls a
    wider pool from Elasticsearch (approved, opposite-gender, not
    blocked) then ranks by match_service's composite score - the pool
    itself isn't preference-filtered so a good match outside the
    member's stated range can still surface, just ranked lower."""
    if user.profile is None:
        raise HTTPException(422, "Create your profile before viewing recommendations.")
    excluded = safety_service.mutually_blocked_profile_ids(db, user.profile.id)
    filters = SearchFiltersIn(page=1, page_size=50)
    result = search_service.search_profiles(
        filters, user.profile.gender.value, exclude_profile_id=user.profile.id, exclude_profile_ids=excluded,
    )
    scored = []
    for hit in result["hits"]:
        try:
            score = match_service.composite_score(user.profile, hit)
        except Exception:
            score = 50
        scored.append((score, hit))
    scored.sort(key=lambda t: t[0], reverse=True)

    cards = []
    for score, hit in scored[:limit]:
        card = profile_service.card_from_es_hit(hit)
        card.compatibility_percentage = score
        cards.append(card)
    return cards
