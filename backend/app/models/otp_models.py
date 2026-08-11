import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, ForeignKey, String, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class OTPPurpose(str, enum.Enum):
    VERIFY_EMAIL = "verify_email"
    VERIFY_PHONE = "verify_phone"
    RESET_PASSWORD = "reset_password"


class OTPCode(Base):
    """Short-lived, single-use code emailed to a user - covers both email
    verification and password reset so both flows share one table, one
    expiry/attempt-tracking mechanism, and one cleanup path."""
    __tablename__ = "otp_codes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    purpose = Column(Enum(OTPPurpose, values_callable=lambda o: [e.value for e in o]), nullable=False)
    code_hash = Column(String(255), nullable=False)
    attempt_count = Column(Integer, default=0, nullable=False)  # invalidated after too many wrong guesses
    used = Column(Boolean, default=False, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
