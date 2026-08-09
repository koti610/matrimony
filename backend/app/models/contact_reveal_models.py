import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class ContactReveal(Base):
    """Tracks which (viewer, profile) pairs have already spent a credit to
    unlock phone/email - so re-viewing an already-unlocked profile is free
    and each distinct profile only ever costs one credit per contact type,
    see profile_service.spend_contact_credit()."""
    __tablename__ = "contact_reveals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    viewer_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    revealed_phone = Column(Boolean, default=False, nullable=False)
    revealed_email = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (UniqueConstraint("viewer_user_id", "target_profile_id", name="uq_contact_reveal_viewer_target"),)
