import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class CallLog(Base):
    """One row per in-app call attempt - browser-to-browser WebRTC, signaled
    through our own websocket (see routes_calls.py). No PSTN/telephony
    provider involved and no real phone number is ever exchanged, which is
    what actually achieves "number masking" here rather than needing a
    telephony provider's masking product."""
    __tablename__ = "call_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    caller_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    callee_profile_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    call_type = Column(String(10), nullable=False, default="video")  # video | audio
    status = Column(String(20), nullable=False, default="initiated")  # initiated | connected | missed | ended
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    ended_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
