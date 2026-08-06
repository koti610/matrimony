import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Block(Base):
    """One profile blocking another - hides the blocked profile from the
    blocker's search results and prevents interest/messages in either
    direction (see search_service, interest_service, message_service)."""
    __tablename__ = "blocks"
    __table_args__ = (UniqueConstraint("blocker_profile_id", "blocked_profile_id", name="uq_block_pair"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    blocker_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    blocked_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class ReportStatus(str, enum.Enum):
    PENDING = "pending"
    REVIEWED = "reviewed"
    ACTIONED = "actioned"


class Report(Base):
    """A member flagging another profile for admin review - separate from
    Block (which is a private, self-service action) since a report needs
    a human moderator to look at it."""
    __tablename__ = "reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reporter_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    reported_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    reason = Column(String(50), nullable=False)  # fake_profile | inappropriate_content | harassment | already_married | other
    details = Column(Text, nullable=True)
    status = Column(Enum(ReportStatus, values_callable=lambda o: [e.value for e in o]), nullable=False, default=ReportStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
