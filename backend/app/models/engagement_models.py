import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class ProfileView(Base):
    """One row per (viewer, viewed) pair, upserted on each view - powers
    'who viewed you'. Deduped per pair rather than logging every visit so
    repeat browsing by the same person doesn't inflate the count."""
    __tablename__ = "profile_views"
    __table_args__ = (UniqueConstraint("viewer_profile_id", "viewed_profile_id", name="uq_profile_view_pair"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    viewer_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    viewed_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    view_count = Column(Integer, default=1, nullable=False)
    first_viewed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_viewed_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
