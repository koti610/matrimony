import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class InterestStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    WITHDRAWN = "withdrawn"


class Interest(Base):
    """One profile expressing interest in another - the core matrimony
    matchmaking action. Messaging is gated on status == ACCEPTED (see
    message_service.py), matching how every real matrimony site works:
    you can't message a stranger, only someone who's accepted your
    interest (or whose interest you accepted)."""
    __tablename__ = "interests"
    __table_args__ = (UniqueConstraint("from_profile_id", "to_profile_id", name="uq_interest_pair"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    to_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(Enum(InterestStatus, values_callable=lambda o: [e.value for e in o]), nullable=False, default=InterestStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Shortlist(Base):
    """A profile bookmarking another for later - no interest/acceptance
    implied, purely a personal saved-list like a browser bookmark."""
    __tablename__ = "shortlists"
    __table_args__ = (UniqueConstraint("owner_profile_id", "target_profile_id", name="uq_shortlist_pair"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    target_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
