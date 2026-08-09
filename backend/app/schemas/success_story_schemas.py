from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel


class SuccessStoryIn(BaseModel):
    couple_names: str
    story_text: str
    wedding_year: Optional[str] = None
    city: Optional[str] = None
    is_published: bool = True


class SuccessStoryOut(BaseModel):
    id: UUID
    couple_names: str
    story_text: str
    wedding_year: Optional[str] = None
    city: Optional[str] = None
    is_sample: bool
    is_published: bool
    created_at: datetime
