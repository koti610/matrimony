from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_admin
from app.schemas.success_story_schemas import SuccessStoryIn, SuccessStoryOut
from app.services import success_story_service

router = APIRouter(prefix="/api/success-stories", tags=["content"])


@router.get("", response_model=List[SuccessStoryOut])
def list_success_stories(db: Session = Depends(get_db)):
    """Public - no auth required, this is marketing content."""
    return success_story_service.list_published(db)


admin_router = APIRouter(prefix="/api/admin/success-stories", tags=["admin"], dependencies=[Depends(require_admin)])


@admin_router.get("", response_model=List[SuccessStoryOut])
def admin_list_success_stories(db: Session = Depends(get_db)):
    return success_story_service.list_all(db)


@admin_router.post("", response_model=SuccessStoryOut, status_code=201)
def admin_create_success_story(payload: SuccessStoryIn, db: Session = Depends(get_db)):
    return success_story_service.create(db, payload.model_dump())


@admin_router.delete("/{story_id}", status_code=204)
def admin_delete_success_story(story_id: str, db: Session = Depends(get_db)):
    success_story_service.delete(db, story_id)
