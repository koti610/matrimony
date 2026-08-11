import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Text, Boolean, Index
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Message(Base):
    """Flat message log between two profiles - no separate 'conversation'
    entity, since the pair (least profile id, greatest profile id) already
    uniquely identifies a thread and this is a 1:1-only messaging model
    (matching the real product: you message a specific match, not a
    group)."""
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    to_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    body = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


Index("ix_messages_thread", Message.from_profile_id, Message.to_profile_id, Message.created_at)
