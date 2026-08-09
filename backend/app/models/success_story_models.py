import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class SuccessStory(Base):
    """Admin-managed testimonial shown on the public success-stories page.
    is_sample=True marks entries seeded as placeholder content (illustrated,
    not a real photo, text says so explicitly) so operators know which rows
    to replace with real stories before launch - see seed_success_stories.py."""
    __tablename__ = "success_stories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    couple_names = Column(String(200), nullable=False)
    story_text = Column(Text, nullable=False)
    wedding_year = Column(String(10), nullable=True)
    city = Column(String(100), nullable=True)
    is_sample = Column(Boolean, nullable=False, default=False)
    is_published = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
